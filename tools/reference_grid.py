#!/usr/bin/env python3
"""Build the reference contact sheet from PNG files listed in the bible."""

import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", default=str(Path(__file__).resolve().parents[1]))
    args = parser.parse_args()
    global ROOT
    ROOT = Path(args.workdir)
    bible = json.loads((ROOT / "bible.json").read_text())
    all_entries = [entry for group in ("characters", "appearances", "locations", "props") for entry in bible[group]]
    entries = [entry for entry in all_entries if (ROOT / entry["reference_file"]).is_file()]
    if not entries:
        raise SystemExit("No reference PNG files are available.")
    complete = len(entries) == len(all_entries)
    dest = ROOT / ("references/preview_grid.png" if complete else "references/qc/preview_in_progress.png")
    columns = min(4, (len(entries) + 1) // 2)
    rows = (len(entries) + columns - 1) // columns
    with TemporaryDirectory(prefix="film006-references-") as directory:
        folder = Path(directory)
        for index, entry in enumerate(entries):
            caption = f'{entry["id"]}  {entry["seed"]}'
            ffmpeg(
                "-i", ROOT / entry["reference_file"], "-frames:v", 1,
                "-vf", "scale=384:216:force_original_aspect_ratio=decrease,"
                "pad=384:246:(ow-iw)/2:0:color=0x202428,"
                f"drawtext=text='{caption}':x=8:y=223:fontsize=15:fontcolor=white,format=rgb24",
                folder / f"{index:03d}.png",
            )
        ffmpeg(
            "-framerate", 1, "-i", folder / "%03d.png", "-frames:v", 1,
            "-vf", f"tile={columns}x{rows}:nb_frames={len(entries)}:padding=4:margin=4:color=0x16191c",
            dest,
        )
    print(f"{len(entries)}/{len(all_entries)} PNG · {dest}")


if __name__ == "__main__":
    main()
