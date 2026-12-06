#!/usr/bin/env python3
"""Per-location QC contact sheets and Stage 4 final assembly into Output/."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

REPO_ROOT = Path(__file__).resolve().parents[1]


def ffmpeg(*args) -> None:
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


def ffprobe_json(path: Path) -> dict:
    return json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)]))


def build_qc(wd: Path, loc_filter: str | None) -> int:
    bible = json.loads((wd / "bible.json").read_text())
    bmap = {it["id"]: it for sec in ("characters", "appearances", "locations", "props") for it in bible[sec]}
    shots = sorted(json.loads((wd / "shot_list.json").read_text())["shots"], key=lambda s: s["start_time"])
    qc_dir = wd / "analysis/shot_qc"
    qc_dir.mkdir(parents=True, exist_ok=True)

    by_loc: dict[str, list[dict]] = {}
    for s in shots:
        if (wd / "shots_rendered" / f"{s['shot_id']}.mp4").exists():
            by_loc.setdefault(s["location_id"], []).append(s)

    built = 0
    for lid, lshots in sorted(by_loc.items()):
        if loc_filter and lid != loc_filter:
            continue
        with TemporaryDirectory(prefix=f"qc-{lid}-") as tmp:
            tdir = Path(tmp)
            rows = []
            for r_i, s in enumerate(lshots):
                sid = s["shot_id"]
                mp4 = wd / "shots_rendered" / f"{sid}.mp4"
                nf = max(1, int(next(st for st in ffprobe_json(mp4)["streams"] if st["codec_type"] == "video")["nb_frames"]))
                loc_png = wd / bmap[lid]["reference_file"]
                ref_png = wd / (bmap[s["appearance_ids"][0]]["reference_file"] if s.get("appearance_ids") else s["keyframe"])
                cells = [tdir / f"r{r_i}_{k}.png" for k in range(5)]
                cvf = "scale=320:180:force_original_aspect_ratio=decrease,pad=320:204:(ow-iw)/2:0:color=0x1e2226"
                lip_tag = s.get("lip_sync_mode", "")[:10]
                ffmpeg("-i", loc_png, "-vf", f"{cvf},drawtext=text='LOC {lid}':x=6:y=184:fontsize=11:fontcolor=white", "-frames:v", 1, cells[0])
                ffmpeg("-i", ref_png, "-vf", f"{cvf},drawtext=text='REF {sid} [{lip_tag}]':x=6:y=184:fontsize=11:fontcolor=white", "-frames:v", 1, cells[1])
                for c_k, fn in ((2, 0), (3, nf // 2), (4, max(0, nf - 1))):
                    ffmpeg("-i", mp4, "-vf", f"select='eq(n\\,{fn})',{cvf},drawtext=text='{sid} f={fn}':x=6:y=184:fontsize=11:fontcolor=white", "-vsync", "0", "-frames:v", 1, cells[c_k])
                rpng = tdir / f"row_{r_i:03d}.png"
                ffmpeg("-i", cells[0], "-i", cells[1], "-i", cells[2], "-i", cells[3], "-i", cells[4], "-filter_complex", "[0:v][1:v][2:v][3:v][4:v]hstack=inputs=5", "-frames:v", 1, rpng)
                rows.append(rpng)
            out_s = qc_dir / f"{lid}.png"
            if len(rows) == 1:
                ffmpeg("-i", rows[0], "-frames:v", 1, out_s)
            else:
                ins = [x for rp in rows for x in ("-i", rp)]
                stks = "".join(f"[{i}:v]" for i in range(len(rows)))
                ffmpeg(*ins, "-filter_complex", f"{stks}vstack=inputs={len(rows)}", "-frames:v", 1, out_s)
            built += 1
    return built


def assemble(wd: Path, out_mp4: Path) -> None:
    sl = json.loads((wd / "shot_list.json").read_text())
    fps_str = sl["source_master"]["r_frame_rate"]
    shots = sorted(sl["shots"], key=lambda s: s["start_time"])
    missing = [s["shot_id"] for s in shots if not (wd / "shots_rendered" / f"{s['shot_id']}.mp4").exists()]
    if missing:
        raise SystemExit(f"Missing {len(missing)} shots: {missing[:8]}")
    concat = wd / "shots_rendered/timeline.ffconcat"
    concat.write_text("ffconcat version 1.0\n" + "".join(f"file '{s['shot_id']}.mp4'\n" for s in shots))
    wav = wd / "audio/original_audio.wav"
    adur = float(ffprobe_json(wav)["format"]["duration"])
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_mp4.with_suffix(".part.mp4")
    ffmpeg(
        "-f", "concat", "-safe", "0", "-i", concat, "-i", wav,
        "-filter_complex", f"[0:v]fps={fps_str},tpad=stop_mode=clone:stop_duration=0.5,trim=duration={adur:.6f},setpts=PTS-STARTPTS[v]",
        "-map", "[v]", "-map", "1:a:0",
        "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "17",
        "-pix_fmt", "yuv420p", "-r", fps_str,
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "44100", "-movflags", "+faststart",
        tmp,
    )
    tmp.replace(out_mp4)
    prev = out_mp4.with_name(out_mp4.stem + "_timeline_preview.png")
    step = max(1.0, adur / 20.0)
    ffmpeg("-i", out_mp4, "-vf", f"fps=1/{step:.3f},scale=384:216,tile=5x4:padding=4:margin=4:color=0x16191c", "-frames:v", "1", prev)
    print(f"[FINAL_OK] output={out_mp4} | duration={adur:.2f}s | preview={prev}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["qc", "assemble", "both"])
    parser.add_argument("--workdir", required=True)
    parser.add_argument("--location", default=None)
    parser.add_argument("--output", default=None)
    args = parser.parse_args()
    wd = Path(args.workdir)
    if args.action in ("qc", "both"):
        n = build_qc(wd, args.location)
        print(f"[QC_OK] Built {n} location QC sheets in {wd / 'analysis/shot_qc'}")
    if args.action in ("assemble", "both"):
        out = Path(args.output) if args.output else (REPO_ROOT / "Output" / f"{wd.name}_cartoon_final.mp4")
        assemble(wd, out)


if __name__ == "__main__":
    main()
