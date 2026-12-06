#!/usr/bin/env python3
"""Universal GPU-Profile-Aware Reference & Shot Renderer with Lip-Sync Lock (8GB / 16GB / 20GB / 32GB VRAM)."""

from __future__ import annotations

import argparse
import copy
import json
import math
import os
import shutil
import subprocess
import time
import urllib.request
import uuid
from pathlib import Path
from tempfile import TemporaryDirectory

REPO_ROOT = Path(__file__).resolve().parents[1]


def ffmpeg(*args) -> None:
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


def ffprobe_stream(path: Path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_frames", "-of", "json", str(path)]
    )
    return json.loads(out)["streams"][0]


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
    name = f"CartoonCreator_{path.stem}_{abs(hash(str(path))) % 100000}{path.suffix}"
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


def build_barrier(graph: dict, prefix: str, item_refs: list[list]) -> str:
    if len(item_refs) <= 10:
        cid = f"{prefix}_list_all"
        graph[cid] = {"class_type": "CreateList", "inputs": {f"inputs.input{i}": r for i, r in enumerate(item_refs)}}
        return cid
    chunks = []
    for c_i in range(0, len(item_refs), 10):
        sub = item_refs[c_i : c_i + 10]
        cid = f"{prefix}_c_{c_i // 10}"
        graph[cid] = {"class_type": "CreateList", "inputs": {f"inputs.input{i}": r for i, r in enumerate(sub)}}
        chunks.append([cid, 0])
    top = f"{prefix}_list_all"
    graph[top] = {"class_type": "CreateList", "inputs": {f"inputs.input{i}": r for i, r in enumerate(chunks)}}
    return top


def build_shot_prompt(shot: dict, bible_map: dict, pic_roles: list[str]) -> str:
    style_pos = bible_map["_style"]["positive"]
    style_neg = bible_map["_style"]["negative"]
    macro = not shot.get("appearance_ids") or "makro" in shot.get("camera_action", "").lower()

    if macro:
        style_pos = style_pos.replace("deliberately limited facial features, ", "")
        style_neg += ", people, person, character, face, head"

    parts = [f"Use <Picture {i}> as the locked {r}." for i, r in enumerate(pic_roles, 1)]
    parts.append("Use <Video 1> strictly for camera framing, staging, and motion in the target 2D cartoon style.")
    parts.append(style_pos)

    if not macro:
        for aid in shot.get("appearance_ids", []):
            parts.append(f"Character ({aid}): {bible_map[aid]['prompt']}")
        lip_mode = shot.get("lip_sync_mode", "no_speech_ambient")
        speakers = shot.get("speaking_characters", [])
        if lip_mode == "on_screen_speech" and speakers:
            silent = [c for c in shot.get("characters", []) if c not in speakers]
            rule = f"LIP-SYNC ACTIVE: ONLY {', '.join(speakers)} speaks on screen (\"{shot.get('spoken_text', '')}\") matching <Video 1>."
            if silent:
                rule += f" {', '.join(silent)} listens silently with mouth completely CLOSED."
            parts.append(rule)
        else:
            parts.append(
                "LIP-SYNC LOCK (NO ON-SCREEN SPEECH): Any voice, phone call, TV audio, or noise is OFF-SCREEN. "
                "Visible characters are SILENT and MUST keep mouths completely CLOSED with zero lip flapping!"
            )
            style_neg += ", talking mouth, open speaking mouth, flapping lips"

    parts.append(f"Setting: {bible_map[shot['location_id']]['prompt']}")
    parts.append(f"Action: {shot.get('camera_action', '')}.")
    return " ".join(parts) + " Avoid: " + style_neg


def load_gpu_profile(workdir: Path) -> dict:
    prof_file = workdir / "gpu_profile.json"
    if not prof_file.exists():
        subprocess.run(["python3", str(REPO_ROOT / "tools/detect_gpu_and_select_workflow.py"), "--workdir", str(workdir)], check=True)
    prof = json.loads(prof_file.read_text())
    wf_template = json.loads(Path(prof["workflow_file"]).read_text())
    prof["wf_template"] = wf_template
    return prof


def main() -> None:
    env_file = REPO_ROOT / ".env"
    if env_file.is_file():
        for ln in env_file.read_text().splitlines():
            if ln.strip() and not ln.strip().startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", required=True)
    parser.add_argument("--phase", choices=["references", "shots"], required=True)
    parser.add_argument("--shots", nargs="*")
    parser.add_argument("--comfy-in", default=os.environ.get("COMFY_INPUT_DIR", "./comfyui/input"))
    parser.add_argument("--comfy-out", default=os.environ.get("COMFY_OUTPUT_DIR", "./comfyui/output"))
    parser.add_argument("--realesrgan", default=os.environ.get("REALESRGAN_BIN", "realesrgan-ncnn-vulkan"))
    parser.add_argument("--realesrgan-models", default=str(Path(os.environ.get("AI_MODELS_DIR", "./comfyui/models")) / "upscale_models"))
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    wd = Path(args.workdir)
    prof = load_gpu_profile(wd)
    comfy_url = prof["comfy_url"].rstrip("/")
    rparams = prof["render_params"]
    wf_base = prof["wf_template"]["template_nodes"]
    model_out_node = "674" if "674" in wf_base else "620"

    bible = json.loads((wd / "bible.json").read_text())
    bible_map = {"_style": bible["style_contract"]}
    for sec in ("characters", "appearances", "locations", "props"):
        for it in bible[sec]:
            bible_map[it["id"]] = it

    if args.phase == "references":
        pending = [
            it for sec in ("characters", "appearances", "locations", "props")
            for it in bible[sec]
            if args.overwrite or not (wd / it["reference_file"]).exists()
        ]
        if not pending:
            print("[REFS_OK] All references already exist.")
            return
        bsize = max(1, rparams["batch_size"])
        for b_i in range(0, len(pending), bsize):
            sub = pending[b_i : b_i + bsize]
            graph = copy.deepcopy(wf_base)
            conds = []
            for idx, entry in enumerate(sub):
                is_char = entry["reference_file"].startswith("references/characters/")
                p_nid, c_nid = f"p_{idx}", f"c_{idx}"
                graph[p_nid] = {"class_type": "PrimitiveStringMultiline", "inputs": {"value": entry["prompt"] + " Avoid: " + entry["negative_prompt"]}}
                graph[c_nid] = {
                    "class_type": "MiniMaxH3ReferenceToVideo",
                    "inputs": {"clip": ["128", 0], "prompt": [p_nid, 0], "width": 768, "height": 576 if is_char else 448, "length": 5, "ref_image_size": "match"},
                }
                conds.append([c_nid, 0])
            c_bar = build_barrier(graph, "s1", conds) if rparams["stage_barrier"] and len(sub) > 1 else None
            lats = []
            for idx, entry in enumerate(sub):
                c_src = [f"gc_{idx}", 0] if c_bar else [f"c_{idx}", 0]
                if c_bar:
                    graph[f"gc_{idx}"] = {"class_type": "GetItemFromList", "inputs": {"list": [c_bar, 0], "index": idx}}
                graph[f"n_{idx}"] = {"class_type": "RandomNoise", "inputs": {"noise_seed": entry["seed"]}}
                graph[f"g_{idx}"] = {"class_type": "BasicGuider", "inputs": {"model": [model_out_node, 0], "conditioning": c_src}}
                graph[f"s_{idx}"] = {
                    "class_type": "SamplerCustomAdvanced",
                    "inputs": {"noise": [f"n_{idx}", 0], "guider": [f"g_{idx}", 0], "sampler": ["123", 0], "sigmas": ["124", 0], "latent_image": [f"c_{idx}", 1]},
                }
                lats.append([f"s_{idx}", 0])
            l_bar = build_barrier(graph, "s2", lats) if rparams["stage_barrier"] and len(sub) > 1 else None
            for idx, entry in enumerate(sub):
                l_src = [f"gl_{idx}", 0] if l_bar else [f"s_{idx}", 0]
                if l_bar:
                    graph[f"gl_{idx}"] = {"class_type": "GetItemFromList", "inputs": {"list": [l_bar, 0], "index": idx}}
                graph[f"d_{idx}"] = {"class_type": "VAEDecode", "inputs": {"samples": l_src, "vae": ["119", 0]}}
                graph[f"f_{idx}"] = {"class_type": "ImageFromBatch", "inputs": {"image": [f"d_{idx}", 0], "batch_index": 0, "length": 1}}
                graph[f"save_{idx}"] = {"class_type": "SaveImage", "inputs": {"images": [f"f_{idx}", 0], "filename_prefix": f"{wd.name}/refs/{entry['id']}"}}
            job = api_post(comfy_url, "/prompt", {"prompt": graph, "client_id": wd.name})["prompt_id"]
            while True:
                hist = api_get(comfy_url, f"/history/{job}")
                if job in hist:
                    outs = hist[job]["outputs"]
                    for idx, entry in enumerate(sub):
                        inf = outs[f"save_{idx}"]["images"][0]
                        src = Path(args.comfy_out) / inf["subfolder"] / inf["filename"]
                        dst = wd / entry["reference_file"]
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src, dst)
                    break
                time.sleep(3)
        print(f"[REFS_OK] Generated {len(pending)} references using tier={prof['assigned_tier']}.")
        return

    # Shots phase
    if bible.get("generation_status", {}).get("references") != "approved":
        raise SystemExit("STOP GATE: Approve references in bible.json before rendering shots!")

    sl = json.loads((wd / "shot_list.json").read_text())
    fps_str = sl["source_master"]["r_frame_rate"]
    fps_val = eval(fps_str)
    guide_480p = Path(sl["guide_480p"])
    shots = sl["shots"]
    if args.shots:
        shots = [s for s in shots if s["shot_id"] in set(args.shots)]

    (wd / "shots_rendered").mkdir(parents=True, exist_ok=True)
    (wd / "frames_rendered").mkdir(parents=True, exist_ok=True)
    boards = wd / "references/boards"
    boards.mkdir(parents=True, exist_ok=True)

    # Prepare chunks according to active GPU VRAM profile
    gen_w, gen_h = rparams["gen_width"], rparams["gen_height"]
    max_chunk = rparams["max_chunk_frames"]
    bsize = max(1, rparams["batch_size"])

    all_tasks = []
    shot_map = {}
    for sh in shots:
        sid = sh["shot_id"]
        target_f = max(1, round(sh["end_time"] * fps_val) - round(sh["start_time"] * fps_val))
        out_shot = wd / "shots_rendered" / f"{sid}.mp4"
        if out_shot.exists() and not args.overwrite:
            continue
        refs, roles = [], []
        # Single-view cutouts per actor (<Picture 1>, <Picture 2>) to prevent twin clones and separate speaker roles cleanly!
        for a_i, aid in enumerate(sh.get("appearance_ids", [])[:2]):
            sv_card = boards / f"sv_{aid}_front.png"
            if not sv_card.exists():
                ffmpeg("-i", wd / bible_map[aid]["reference_file"], "-vf", "crop=iw/2:ih:0:0,pad=768:576:(ow-iw)/2:(oh-ih)/2:color=0xd2d2d0", "-frames:v", 1, sv_card)
            refs.append(sv_card)
            roles.append(f"single character {aid} (do not duplicate)")
        refs.append(wd / bible_map[sh["location_id"]]["reference_file"])
        roles.append("empty background plate")
        if len(refs) < 4:
            kf_s = boards / f"kf_{sid}.png"
            if not kf_s.exists():
                ffmpeg("-i", wd / sh["keyframe"], "-vf", "scale=512:288", "-frames:v", 1, kf_s)
            refs.append(kf_s)
            roles.append("composition guide")

        offset, c_idx, chs = 0, 0, []
        while offset < target_f:
            rem = target_f - offset
            cnt = rem if rem <= max_chunk + 8 else max_chunk
            h3_f = snap_h3_frames(cnt)
            gname = f"{wd.name}_{sid}_c{c_idx:02d}_{h3_f}f.mp4"
            gpath = Path(args.comfy_in) / gname
            if not gpath.exists():
                pad = max(0, h3_f - cnt)
                vf = f"fps={fps_str},scale=512:288:flags=lanczos,setpts=N/24/TB"
                if pad:
                    vf += f",trim=end_frame={cnt},tpad=stop_mode=clone:stop={pad}"
                ffmpeg("-ss", f"{sh['start_time'] + offset / fps_val:.6f}", "-i", guide_480p, "-an", "-vf", vf, "-frames:v", h3_f, "-c:v", "libx264", "-preset", "ultrafast", "-crf", 18, gpath)
            t = {"shot": sh, "name": f"{sid}_c{c_idx:02d}", "raw_frames": cnt, "h3_frames": h3_f, "guide": gname, "refs": refs, "roles": roles, "out_mp4": wd / "frames_rendered" / f"{sid}_c{c_idx:02d}.mp4"}
            chs.append(t)
            if args.overwrite or not t["out_mp4"].exists():
                all_tasks.append(t)
            offset += cnt
            c_idx += 1
        shot_map[sid] = (sh, chs, target_f)

    up_cache: dict[Path, str] = {}
    models_root = Path(os.environ.get("AI_MODELS_DIR", "./comfyui/models"))
    has_audio_vae = (models_root / "vae/minimax_h3_audio_vae_fp32.safetensors").exists()
    for b_i in range(0, len(all_tasks), bsize):
        batch = all_tasks[b_i : b_i + bsize]
        graph = copy.deepcopy(wf_base)
        if has_audio_vae and rparams.get("stage_barrier", False):
            graph["120"] = {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_audio_vae_fp32.safetensors"}}
        img_nodes: dict[str, str] = {}
        aud_nodes: dict[str, str] = {}
        conds = []
        for idx, t in enumerate(batch):
            r_in = {}
            for r_k, rp in enumerate(t["refs"]):
                un = upload_image(comfy_url, rp, up_cache)
                if un not in img_nodes:
                    nid = f"li_{len(img_nodes)}"
                    graph[nid] = {"class_type": "LoadImage", "inputs": {"image": un}}
                    img_nodes[un] = nid
                r_in[f"ref_images.ref_image_{r_k}"] = [img_nodes[un], 0]
            graph[f"lv_{idx}"] = {"class_type": "LoadVideo", "inputs": {"file": t["guide"]}}
            graph[f"vc_{idx}"] = {"class_type": "GetVideoComponents", "inputs": {"video": [f"lv_{idx}", 0]}}
            graph[f"vs_{idx}"] = {"class_type": "ImageScaleToMaxDimension", "inputs": {"upscale_method": "area", "largest_size": 512, "image": [f"vc_{idx}", 0]}}
            graph[f"p_{idx}"] = {"class_type": "PrimitiveStringMultiline", "inputs": {"value": build_shot_prompt(t["shot"], bible_map, t["roles"])}}

            c_inputs = {"clip": ["128", 0], "vae": ["119", 0], "prompt": [f"p_{idx}", 0], "width": gen_w, "height": gen_h, "length": t["h3_frames"], "ref_image_size": "match", **r_in, "ref_videos.ref_video_0": [f"vs_{idx}", 0]}
            if "120" in graph:
                sh = t["shot"]
                aname = f"{wd.name}_{t['name']}_aud.wav"
                apath = Path(args.comfy_in) / aname
                dur_h3 = t["h3_frames"] / 24.0
                if not apath.exists():
                    if sh.get("lip_sync_mode") != "on_screen_speech":
                        ffmpeg("-f", "lavfi", "-i", f"anullsrc=r=32000:cl=stereo:d={dur_h3:.4f}", "-c:a", "pcm_s16le", apath)
                    else:
                        ffmpeg("-ss", f"{sh['start_time']:.4f}", "-t", f"{max(0.1, sh['end_time'] - sh['start_time']):.4f}", "-i", wd / "audio/original_audio.wav", "-af", f"highpass=f=100,lowpass=f=7000,apad=whole_dur={dur_h3:.4f}", "-ac", "2", "-ar", "32000", apath)
                graph[f"la_{idx}"] = {"class_type": "LoadAudio", "inputs": {"audio": aname}}
                c_inputs["audio_vae"] = ["120", 0]
                c_inputs["ref_video_audios.ref_video_audio_0"] = [f"la_{idx}", 0]
                spks = sh.get("speaking_characters", [])
                if spks:
                    vref = sh.get("speaker_voice_refs", {}).get(spks[0])
                    if vref and (Path(args.comfy_in) / vref).exists():
                        if vref not in aud_nodes:
                            aud_nodes[vref] = f"vr_{len(aud_nodes)}"
                            graph[aud_nodes[vref]] = {"class_type": "LoadAudio", "inputs": {"audio": vref}}
                        c_inputs["ref_audios.ref_audio_0"] = [aud_nodes[vref], 0]
                graph[f"c_{idx}"] = {"class_type": "MiniMaxH3ReferenceToVideo", "inputs": c_inputs}
                graph[f"ag_{idx}"] = {"class_type": "MiniMaxH3AddGuide", "inputs": {"positive": [f"c_{idx}", 0], "latent": [f"c_{idx}", 1], "audio_vae": ["120", 0], "audio": [f"la_{idx}", 0], "frame_idx": 0}}
                conds.append([f"ag_{idx}", 0])
            else:
                graph[f"c_{idx}"] = {"class_type": "MiniMaxH3ReferenceToVideo", "inputs": c_inputs}
                conds.append([f"c_{idx}", 0])
        c_bar = build_barrier(graph, "s1", conds) if rparams["stage_barrier"] and len(batch) > 1 else None
        lats = []
        for idx, t in enumerate(batch):
            c_src = [f"gc_{idx}", 0] if c_bar else [f"c_{idx}", 0]
            if c_bar:
                graph[f"gc_{idx}"] = {"class_type": "GetItemFromList", "inputs": {"list": [c_bar, 0], "index": idx}}
            graph[f"n_{idx}"] = {"class_type": "RandomNoise", "inputs": {"noise_seed": t["shot"]["render_seed"]}}
            graph[f"g_{idx}"] = {"class_type": "BasicGuider", "inputs": {"model": [model_out_node, 0], "conditioning": c_src}}
            graph[f"s_{idx}"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": [f"n_{idx}", 0], "guider": [f"g_{idx}", 0], "sampler": ["123", 0], "sigmas": ["124", 0], "latent_image": [f"c_{idx}", 1]}}
            lats.append([f"s_{idx}", 0])
        l_bar = build_barrier(graph, "s2", lats) if rparams["stage_barrier"] and len(batch) > 1 else None
        for idx, t in enumerate(batch):
            l_src = [f"gl_{idx}", 0] if l_bar else [f"s_{idx}", 0]
            if l_bar:
                graph[f"gl_{idx}"] = {"class_type": "GetItemFromList", "inputs": {"list": [l_bar, 0], "index": idx}}
            graph[f"d_{idx}"] = {"class_type": "VAEDecode", "inputs": {"samples": l_src, "vae": ["119", 0]}}
            graph[f"tr_{idx}"] = {"class_type": "ImageFromBatch", "inputs": {"image": [f"d_{idx}", 0], "batch_index": 0, "length": t["raw_frames"]}}
            graph[f"save_{idx}"] = {"class_type": "SaveImage", "inputs": {"images": [f"tr_{idx}", 0], "filename_prefix": f"{wd.name}/shots/{t['name']}/f"}}
        job = api_post(comfy_url, "/prompt", {"prompt": graph, "client_id": wd.name})["prompt_id"]
        while True:
            hist = api_get(comfy_url, f"/history/{job}")
            if job in hist:
                outs = hist[job]["outputs"]
                for idx, t in enumerate(batch):
                    cdir = wd / "frames_rendered" / t["name"]
                    shutil.rmtree(cdir, ignore_errors=True)
                    cdir.mkdir(parents=True, exist_ok=True)
                    for f_i, im in enumerate(outs[f"save_{idx}"]["images"]):
                        shutil.move(str(Path(args.comfy_out) / im["subfolder"] / im["filename"]), str(cdir / f"{f_i:05d}.png"))
                    src_dir = cdir
                    if Path(args.realesrgan).exists():
                        up_dir = cdir.parent / f"{t['name']}_up"
                        shutil.rmtree(up_dir, ignore_errors=True)
                        up_dir.mkdir()
                        r = subprocess.run([args.realesrgan, "-i", str(cdir), "-o", str(up_dir), "-m", args.realesrgan_models, "-n", "realesr-animevideov3", "-s", "2", "-f", "png"], capture_output=True)
                        if r.returncode == 0:
                            src_dir = up_dir
                    ffmpeg("-framerate", fps_str, "-i", src_dir / "%05d.png", "-frames:v", t["raw_frames"], "-vf", "scale=1920:1080:flags=lanczos:out_color_matrix=bt709,setsar=1", "-r", fps_str, "-c:v", "libx264", "-preset", "fast", "-crf", 17, "-pix_fmt", "yuv420p", t["out_mp4"])
                    if src_dir != cdir:
                        shutil.rmtree(src_dir, ignore_errors=True)
                break
            time.sleep(3)

    for sid, (sh, chs, tf) in shot_map.items():
        dest = wd / "shots_rendered" / f"{sid}.mp4"
        if len(chs) == 1:
            shutil.copy2(chs[0]["out_mp4"], dest)
        else:
            cf = wd / "frames_rendered" / f"{sid}.ffconcat"
            cf.write_text("ffconcat version 1.0\n" + "".join(f"file '{c['out_mp4'].name}'\n" for c in chs))
            ffmpeg("-f", "concat", "-safe", 0, "-i", cf, "-c", "copy", dest)
    print(f"[SHOTS_OK] Completed {len(shot_map)} shots on tier={prof['assigned_tier']}.")


if __name__ == "__main__":
    main()
