#!/usr/bin/env python3
"""Stage 1: Auto-discover input movie from Input/, create 480p motion proxy if needed, extract master WAV, detect cuts, keyframes, and contact sheets."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def ffmpeg(*args) -> None:
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


def probe_video(path: Path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)]
    )
    info = json.loads(out)
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    return {
        "path": str(path.resolve()),
        "width": int(vs["width"]),
        "height": int(vs["height"]),
        "r_frame_rate": vs["r_frame_rate"],
        "duration": float(info["format"]["duration"]),
        "nb_frames": int(vs.get("nb_frames") or round(float(info["format"]["duration"]) * eval(vs["r_frame_rate"]))),
    }


def discover_inputs(input_dir: Path, explicit: str | None) -> tuple[Path, Path | None]:
    if explicit:
        p = Path(explicit)
        return p, None
    vids = sorted(
        [p for p in input_dir.iterdir() if p.suffix.lower() in (".mp4", ".mkv", ".mov", ".webm")],
        key=lambda p: probe_video(p)["height"],
        reverse=True,
    )
    if not vids:
        raise SystemExit(f"No video files found in {input_dir}! Place an MP4/MKV/MOV inside Input/.")
    master = vids[0]
    proxy = vids[-1] if len(vids) > 1 and probe_video(vids[-1])["height"] <= 540 else None
    return master, proxy


def detect_cuts(video: Path, threshold: float = 6.0) -> list[float]:
    proc = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-i", str(video), "-vf", f"scdet=s=1:t={threshold}", "-an", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    cuts = []
    for m in re.finditer(r"lavfi\.scd\.time:\s*([0-9.]+)", proc.stderr):
        t = float(m.group(1))
        if not cuts or t - cuts[-1] >= 0.18:
            cuts.append(t)
    return cuts


def seed_for(key: str) -> int:
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:4], "big")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=None, help="Optional explicit video path (defaults to highest-res in Input/)")
    parser.add_argument("--workdir", required=True)
    parser.add_argument("--scdet-threshold", type=float, default=6.0)
    args = parser.parse_args()

    wd = Path(args.workdir)
    for sub in ("audio", "frames_raw", "analysis/contact_sheets", "references/characters", "references/locations", "references/props", "workflows", "logs"):
        (wd / sub).mkdir(parents=True, exist_ok=True)

    master, proxy = discover_inputs(REPO_ROOT / "Input", args.input)
    meta = probe_video(master)

    if proxy is None:
        proxy = wd / "analysis/guide_480p.mp4"
        if not proxy.exists():
            ffmpeg("-i", master, "-vf", "scale=854:480:flags=lanczos", "-c:v", "libx264", "-preset", "fast", "-crf", 20, "-an", proxy)

    wav_out = wd / "audio/original_audio.wav"
    if not wav_out.exists():
        ffmpeg("-i", master, "-vn", "-c:a", "pcm_s24le", "-ar", 44100, "-ac", 2, wav_out)

    cuts = detect_cuts(master, args.scdet_threshold)
    boundaries = [0.0] + [c for c in cuts if 0.18 < c < meta["duration"] - 0.15] + [meta["duration"]]

    shots = []
    for idx in range(len(boundaries) - 1):
        s, e = round(boundaries[idx], 6), round(boundaries[idx + 1], 6)
        sid = f"shot_{idx + 1:03d}"
        mid = (s + e) / 2.0
        kf = f"frames_raw/{sid}.png"
        if not (wd / kf).exists():
            ffmpeg("-ss", f"{mid:.6f}", "-i", master, "-frames:v", 1, wd / kf)
        shots.append({
            "shot_id": sid,
            "start_time": s,
            "end_time": e,
            "duration": round(e - s, 6),
            "keyframe": kf,
            "location_id": "loc_pending",
            "characters": [],
            "appearance_ids": [],
            "props": [],
            "camera_action": "",
            "lip_sync_mode": "no_speech_ambient",
            "speaking_characters": [],
            "spoken_text": "",
            "render_seed": seed_for(f"{wd.name}_{sid}"),
        })

    # Contact sheets (25 per sheet, 5x5)
    per_sheet = 25
    for sh_i in range(math.ceil(len(shots) / per_sheet)):
        chunk = shots[sh_i * per_sheet : (sh_i + 1) * per_sheet]
        sheet_out = wd / f"analysis/contact_sheets/sheet_{sh_i + 1:02d}.png"
        ins, flt = [], []
        for k, item in enumerate(chunk):
            ins.extend(["-i", wd / item["keyframe"]])
            lbl = f"{item['shot_id']} ({item['start_time']:.1f}-{item['end_time']:.1f}s)"
            flt.append(
                f"[{k}:v]scale=384:216,pad=384:244:0:0:color=0x1b1e22,"
                f"drawtext=text='{lbl}':x=8:y=222:fontsize=14:fontcolor=white[v{k}]"
            )
        pad_n = per_sheet - len(chunk)
        for p_i in range(pad_n):
            idx = len(chunk) + p_i
            ins.extend(["-f", "lavfi", "-i", "color=c=0x111316:s=384x244"])
            flt.append(f"[{idx}:v]trim=end_frame=1[v{idx}]")
        v_in = "".join(f"[v{i}]" for i in range(per_sheet))
        lay = "|".join(f"{(i % 5) * 384}_{(i // 5) * 244}" for i in range(per_sheet))
        ffmpeg(*ins, "-filter_complex", ";".join(flt) + f";{v_in}xstack=inputs={per_sheet}:layout={lay}[out]", "-map", "[out]", "-frames:v", 1, sheet_out)

    shot_list = {
        "source_master": meta,
        "guide_480p": str(Path(proxy).resolve()),
        "total_shots": len(shots),
        "shots": shots,
    }
    (wd / "shot_list.json").write_text(json.dumps(shot_list, indent=2, ensure_ascii=False) + "\n")
    print(f"[STAGE1_OK] master={master.name} | duration={meta['duration']:.2f}s | shots={len(shots)} | sheets={math.ceil(len(shots)/per_sheet)}")


if __name__ == "__main__":
    main()
