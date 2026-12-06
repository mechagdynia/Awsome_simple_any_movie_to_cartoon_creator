#!/usr/bin/env python3
"""Final Pre-Delivery Two-Step QC & Automated ComfyUI Repair Pipeline.

Runs right before final assembly to catch and repair remaining visual/audio-sync defects
in TWO dedicated ComfyUI workflow steps depending on defect class:

- STEP 1 (workflows/repair/repair_step1_structure_and_refs.json):
    Repairs:
      * duplicate_characters  (strange twin/cloned characters from 2-view sheets)
      * duplicate_props       (extra duplicated props pasted into background)
      * reference_mismatch    (glaring palette/layout drift vs approved reference plate)

- STEP 2 (workflows/repair/repair_step2_speaker_lipsync.json):
    Repairs:
      * wrong_actor_lipsync   (wrong character speaking in multi-actor shots)
      * silent_actor_flapping (mouth moving on ambient sound, phone listener, TV, or voiceover)
    Edits the already-rendered cartoon clip (<Video 1>) in-place using AudioVAE (minimax_h3_audio_vae_fp32.safetensors)
    + MiniMaxH3AddGuide(frame_idx=0) + single-actor speaker card (<Picture 1>) + reference voice print (<Audio 2>),
    keeping the silent listener (<Picture 2>) 100% motionless in mouth!
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
import subprocess
import time
import urllib.request
import uuid
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def ffmpeg(*args) -> None:
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


def snap_h3_frames(n: int) -> int:
    n = max(5, n)
    while n % 17 != 5:
        n += 1
    return n


def api_post(url: str, path: str, payload: dict) -> dict:
    req = urllib.request.Request(url + path, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode())


def api_get(url: str, path: str) -> dict:
    with urllib.request.urlopen(url + path, timeout=60) as resp:
        return json.loads(resp.read().decode())


def upload_image(comfy_url: str, path: Path, cache: dict[Path, str]) -> str:
    path = path.resolve()
    if path in cache:
        return cache[path]
    boundary = uuid.uuid4().hex
    name = f"QCRepair_{path.stem}_{abs(hash(str(path))) % 100000}{path.suffix}"
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{name}\"\r\nContent-Type: image/png\r\n\r\n".encode()
        + path.read_bytes()
        + f"\r\n--{boundary}--\r\n".encode()
    )
    req = urllib.request.Request(comfy_url + "/upload/image", data=body, headers={"Content-Type": "multipart/form-data; boundary=" + boundary})
    with urllib.request.urlopen(req, timeout=60) as resp:
        uploaded = json.loads(resp.read().decode())["name"]
    cache[path] = uploaded
    return uploaded


def single_actor_card(sheet_png: Path, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        ffmpeg("-i", sheet_png, "-vf", "crop=iw/2:ih:0:0,pad=768:576:(ow-iw)/2:(oh-ih)/2:color=0xd2d2d0", "-frames:v", 1, dest)
    return dest


def detect_shot_defects(mp4_path: Path, shot: dict, loc_ref_png: Path) -> dict[str, list[str]]:
    W, H = 320, 180
    raw = subprocess.check_output(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-i", str(mp4_path), "-vf", f"scale={W}:{H},format=rgb24", "-f", "rawvideo", "-"])
    fsz = W * H * 3
    n = len(raw) // fsz
    step1_issues, step2_issues = [], []
    if n < 2:
        return {"step1": step1_issues, "step2": step2_issues}

    mid = raw[(n // 2) * fsz : (n // 2 + 1) * fsz]
    loc_raw = subprocess.check_output(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-i", str(loc_ref_png), "-vf", f"scale={W}:{H},format=rgb24", "-f", "rawvideo", "-"])
    if len(loc_raw) >= fsz and not shot.get("characters"):
        mean_diff = sum(abs(a - b) for a, b in zip(mid[:fsz:12], loc_raw[:fsz:12])) / (fsz // 12)
        if mean_diff > 92.0:
            step1_issues.append(f"reference_mismatch(diff={mean_diff:.1f})")

    col_hits = [0] * W
    for y in range(24, 118):
        ro = y * W * 3
        for x in range(16, W - 16):
            i = ro + x * 3
            if mid[i] > 235 and mid[i + 1] > 235 and mid[i + 2] > 235:
                col_hits[x] += 1
    peaks = sorted([(sum(col_hits[x - 8 : x + 9]), x) for x in range(20, W - 20) if sum(col_hits[x - 8 : x + 9]) >= 28], reverse=True)
    centers = []
    for _, x in peaks:
        if all(abs(x - cx) >= 54 for cx in centers):
            centers.append(x)
    centers.sort()

    expected_n = len(shot.get("characters", []))
    if expected_n == 1 and len(centers) >= 2:
        step1_issues.append(f"duplicate_characters(expected=1,detected={len(centers)})")

    lip_mode = shot.get("lip_sync_mode", "no_speech_ambient")
    speakers = shot.get("speaking_characters", [])
    active_talkers = 0
    for idx_f, cx in enumerate(centers):
        eys = [y for y in range(22, 122) if sum(1 for x in range(max(0, cx - 16), min(W, cx + 17)) if mid[(y * W + x) * 3] > 235) >= 5]
        if not eys:
            continue
        my0, my1 = min(H - 12, max(eys) + 4), min(H - 4, max(eys) + 26)
        mx0, mx1 = max(0, cx - 15), min(W, cx + 16)
        area = max(1, (my1 - my0) * (mx1 - mx0))
        open_cnt, diff_sum = 0, 0.0
        for fi in range(n - 1):
            b0, b1 = fi * fsz, (fi + 1) * fsz
            da, dk = 0, 0
            for y in range(my0, my1):
                ro = y * W * 3
                for x in range(mx0, mx1):
                    p = ro + x * 3
                    da += abs(raw[b0 + p] - raw[b1 + p])
                    if raw[b0 + p] < 52 and raw[b0 + p + 1] < 45:
                        dk += 1
            diff_sum += da / area
            if dk >= 9:
                open_cnt += 1
        open_ratio = open_cnt / max(1, n - 1)
        avg_diff = diff_sum / max(1, n - 1)
        if open_ratio >= 0.30 and avg_diff >= 3.8:
            active_talkers += 1
            if lip_mode != "on_screen_speech":
                step2_issues.append(f"silent_shot_talking(face_{idx_f},open={open_ratio:.2f})")
    if lip_mode == "on_screen_speech" and expected_n >= 2 and len(speakers) == 1 and active_talkers != 1:
        step2_issues.append(f"wrong_actor_lipsync(active_talkers={active_talkers},expected=1)")

    return {"step1": step1_issues, "step2": step2_issues}


def run_step2_audiovae_repair(wd: Path, shot_ids: list[str], comfy_url: str, comfy_in: Path, comfy_out: Path) -> None:
    """Execute repair_step2_speaker_lipsync.json editing <Video 1> in-place with AudioVAE + speaker voice prints."""
    wf_tpl = json.loads((REPO_ROOT / "workflows/repair/repair_step2_speaker_lipsync.json").read_text())["template_nodes"]
    bible = json.loads((wd / "bible.json").read_text())
    bmap = {it["id"]: it for sec in ("characters", "appearances", "locations", "props") for it in bible[sec]}
    sl = json.loads((wd / "shot_list.json").read_text())
    fps_str = sl["source_master"]["r_frame_rate"]
    fps_val = eval(fps_str)
    shots_map = {s["shot_id"]: s for s in sl["shots"]}
    boards = wd / "references/boards"
    up_cache: dict[Path, str] = {}

    for sid in shot_ids:
        sh = shots_map[sid]
        raw_f = max(1, round(sh["end_time"] * fps_val) - round(sh["start_time"] * fps_val))
        h3_f = snap_h3_frames(raw_f)
        rendered_mp4 = wd / "shots_rendered" / f"{sid}.mp4"
        vname = f"{wd.name}_s2in_{sid}_{h3_f}f.mp4"
        aname = f"{wd.name}_s2aud_{sid}_{h3_f}f.wav"
        pad = max(0, h3_f - raw_f)
        vf = "scale=640:352:flags=lanczos,setpts=N/24/TB" + (f",trim=end_frame={raw_f},tpad=stop_mode=clone:stop={pad}" if pad else "")
        ffmpeg("-i", rendered_mp4, "-an", "-vf", vf, "-frames:v", h3_f, "-c:v", "libx264", "-preset", "ultrafast", "-crf", 16, comfy_in / vname)

        dur_h3 = h3_f / 24.0
        if sh.get("lip_sync_mode") != "on_screen_speech":
            ffmpeg("-f", "lavfi", "-i", f"anullsrc=r=32000:cl=stereo:d={dur_h3:.4f}", "-c:a", "pcm_s16le", comfy_in / aname)
        else:
            ffmpeg("-ss", f"{sh['start_time']:.4f}", "-t", f"{max(0.1, sh['end_time'] - sh['start_time']):.4f}", "-i", wd / "audio/original_audio.wav", "-af", f"highpass=f=100,lowpass=f=7000,apad=whole_dur={dur_h3:.4f}", "-ac", "2", "-ar", "32000", comfy_in / aname)

        graph = copy.deepcopy(wf_tpl)
        graph["lv"] = {"class_type": "LoadVideo", "inputs": {"file": vname}}
        graph["vc"] = {"class_type": "GetVideoComponents", "inputs": {"video": ["lv", 0]}}
        graph["la"] = {"class_type": "LoadAudio", "inputs": {"audio": aname}}

        ref_in, ref_aud_in = {}, {}
        apps = sh.get("appearance_ids", [])
        speakers = sh.get("speaking_characters", [])
        if sh.get("lip_sync_mode") == "on_screen_speech" and speakers:
            spk = speakers[0]
            spk_app = next((a for a in apps if bmap[a].get("character_id") == spk), apps[0])
            c_spk = single_actor_card(wd / bmap[spk_app]["reference_file"], boards / f"sv_{spk_app}.png")
            graph["li_0"] = {"class_type": "LoadImage", "inputs": {"image": upload_image(comfy_url, c_spk, up_cache)}}
            ref_in["ref_images.ref_image_0"] = ["li_0", 0]
            vref = sh.get("speaker_voice_refs", {}).get(spk)
            if vref and (comfy_in / vref).exists():
                graph["la_spk"] = {"class_type": "LoadAudio", "inputs": {"audio": vref}}
                ref_aud_in["ref_audios.ref_audio_0"] = ["la_spk", 0]
            others = [a for a in apps if a != spk_app]
            if others:
                c_lst = single_actor_card(wd / bmap[others[0]]["reference_file"], boards / f"sv_{others[0]}.png")
                graph["li_1"] = {"class_type": "LoadImage", "inputs": {"image": upload_image(comfy_url, c_lst, up_cache)}}
                ref_in["ref_images.ref_image_1"] = ["li_1", 0]
            prompt = (
                f"Edit <Video 1> so ONLY the character shown in <Picture 1> speaks \"{sh.get('spoken_text', '')}\" from <Audio 1>, "
                "matching mouth movements strictly to the words and pauses of <Audio 1>. Every other character MUST keep their mouth "
                "completely closed and still! Preserve all characters, outfits, props, framing, and background from <Video 1>."
            )
        else:
            if apps:
                c0 = single_actor_card(wd / bmap[apps[0]]["reference_file"], boards / f"sv_{apps[0]}.png")
                graph["li_0"] = {"class_type": "LoadImage", "inputs": {"image": upload_image(comfy_url, c0, up_cache)}}
                ref_in["ref_images.ref_image_0"] = ["li_0", 0]
            prompt = (
                "Edit <Video 1> to match silent audio <Audio 1>: NO character speaks on screen! Keep EVERY character's mouth "
                "completely CLOSED and motionless from start to finish while preserving characters, props, framing, and background."
            )

        graph["p"] = {"class_type": "PrimitiveStringMultiline", "inputs": {"value": prompt}}
        graph["cond"] = {
            "class_type": "MiniMaxH3ReferenceToVideo",
            "inputs": {"clip": ["128", 0], "vae": ["119", 0], "audio_vae": ["120", 0], "prompt": ["p", 0], "width": 640, "height": 352, "length": h3_f, "ref_image_size": "match", **ref_in, "ref_videos.ref_video_0": ["vc", 0], "ref_video_audios.ref_video_audio_0": ["la", 0], **ref_aud_in},
        }
        graph["ag"] = {"class_type": "MiniMaxH3AddGuide", "inputs": {"positive": ["cond", 0], "latent": ["cond", 1], "audio_vae": ["120", 0], "audio": ["la", 0], "frame_idx": 0}}
        graph["n"] = {"class_type": "RandomNoise", "inputs": {"noise_seed": sh["render_seed"] + 202}}
        graph["g"] = {"class_type": "BasicGuider", "inputs": {"model": ["674", 0], "conditioning": ["ag", 0]}}
        graph["s"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["n", 0], "guider": ["g", 0], "sampler": ["123", 0], "sigmas": ["124", 0], "latent_image": ["cond", 1]}}
        graph["dec"] = {"class_type": "VAEDecode", "inputs": {"samples": ["s", 0], "vae": ["119", 0]}}
        graph["tr"] = {"class_type": "ImageFromBatch", "inputs": {"image": ["dec", 0], "batch_index": 0, "length": raw_f}}
        graph["save"] = {"class_type": "SaveImage", "inputs": {"images": ["tr", 0], "filename_prefix": f"{wd.name}/s2fix/{sid}/f"}}

        job = api_post(comfy_url, "/prompt", {"prompt": graph, "client_id": wd.name})["prompt_id"]
        while True:
            hist = api_get(comfy_url, f"/history/{job}")
            if job in hist:
                cdir = wd / "frames_rendered" / f"{sid}_s2fix"
                shutil.rmtree(cdir, ignore_errors=True)
                cdir.mkdir(parents=True, exist_ok=True)
                for fi, im in enumerate(hist[job]["outputs"]["save"]["images"]):
                    shutil.move(str(comfy_out / im["subfolder"] / im["filename"]), str(cdir / f"{fi:05d}.png"))
                ffmpeg("-framerate", fps_str, "-i", cdir / "%05d.png", "-frames:v", raw_f, "-vf", "scale=1920:1080:flags=lanczos:out_color_matrix=bt709,setsar=1", "-r", fps_str, "-c:v", "libx264", "-preset", "fast", "-crf", 17, "-pix_fmt", "yuv420p", rendered_mp4)
                break
            time.sleep(3)
        (comfy_in / vname).unlink(missing_ok=True)
        (comfy_in / aname).unlink(missing_ok=True)


def main() -> None:
    env_file = REPO_ROOT / ".env"
    if env_file.is_file():
        for ln in env_file.read_text().splitlines():
            if ln.strip() and not ln.strip().startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["audit", "repair_step1", "repair_step2", "all"])
    parser.add_argument("--workdir", required=True)
    parser.add_argument("--comfy-url", default=os.environ.get("COMFY_URL", "http://127.0.0.1:8188"))
    parser.add_argument("--comfy-in", default=os.environ.get("COMFY_INPUT_DIR", "./comfyui/input"))
    parser.add_argument("--comfy-out", default=os.environ.get("COMFY_OUTPUT_DIR", "./comfyui/output"))
    args = parser.parse_args()

    wd = Path(args.workdir)
    bible = json.loads((wd / "bible.json").read_text())
    bmap = {it["id"]: it for sec in ("characters", "appearances", "locations", "props") for it in bible[sec]}
    sl = json.loads((wd / "shot_list.json").read_text())
    audit_file = wd / "analysis/pre_delivery_qc_report.json"

    if args.mode in ("audit", "all") or not audit_file.exists():
        s1_list, s2_list = [], []
        for s in sl["shots"]:
            sid = s["shot_id"]
            mp4 = wd / "shots_rendered" / f"{sid}.mp4"
            if not mp4.exists():
                continue
            res = detect_shot_defects(mp4, s, wd / bmap[s["location_id"]]["reference_file"])
            if res["step1"]:
                s1_list.append({"shot_id": sid, "issues": res["step1"]})
            if res["step2"]:
                s2_list.append({"shot_id": sid, "issues": res["step2"]})
        report = {"step1_structure_and_refs": s1_list, "step2_speaker_lipsync": s2_list}
        audit_file.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
        print(f"[FINAL_QC_AUDIT] step1_flagged={len(s1_list)} | step2_flagged={len(s2_list)} | report={audit_file}")
    else:
        report = json.loads(audit_file.read_text())

    if args.mode in ("repair_step1", "all") and report["step1_structure_and_refs"]:
        sids = [x["shot_id"] for x in report["step1_structure_and_refs"]]
        print(f"[REPAIR_STEP1] Repairing {len(sids)} structure/duplicate/ref shots: {sids}")
        subprocess.run(["python3", str(REPO_ROOT / "tools/render_pipeline.py"), "--workdir", str(wd), "--phase", "shots", "--overwrite", "--shots", *sids], check=True)

    if args.mode in ("repair_step2", "all") and report["step2_speaker_lipsync"]:
        sids = [x["shot_id"] for x in report["step2_speaker_lipsync"]]
        print(f"[REPAIR_STEP2] Repairing {len(sids)} speaker-lipsync shots via AudioVAE in-place R2V edit: {sids}")
        run_step2_audiovae_repair(wd, sids, args.comfy_url.rstrip("/"), Path(args.comfy_in), Path(args.comfy_out))


if __name__ == "__main__":
    main()
