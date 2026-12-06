#!/usr/bin/env python3
"""Export transparent RGBA front/profile PNG layers and compute foot anchors for all character appearances."""

from __future__ import annotations

import hashlib
import json
import struct
import subprocess
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_png_rgba(path: Path) -> tuple[int, int, bytes]:
    """Use ffmpeg rawvideo rgba pipe to read exact pixels without external Python imaging deps."""
    probe = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height", "-of", "json", str(path),
        ]
    )
    st = json.loads(probe)["streams"][0]
    w, h = int(st["width"]), int(st["height"])
    raw = subprocess.check_output(
        [
            "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
            "-i", str(path), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgba", "-",
        ]
    )
    return w, h, raw


def corner_hex(path: Path) -> str:
    w, h, raw = read_png_rgba(path)
    # Average 4 corners (offset 4px inward) to get exact solid backdrop color
    coords = [(4, 4), (w - 5, 4), (4, h - 5), (w - 5, h - 5)]
    rs, gs, bs = [], [], []
    for x, y in coords:
        idx = (y * w + x) * 4
        rs.append(raw[idx])
        gs.append(raw[idx + 1])
        bs.append(raw[idx + 2])
    r = sorted(rs)[1]
    g = sorted(gs)[1]
    b = sorted(bs)[1]
    return f"{r:02x}{g:02x}{b:02x}"


def foot_anchor(png_path: Path) -> list[int]:
    w, h, raw = read_png_rgba(png_path)
    max_y = -1
    xs_at_bottom: list[int] = []
    for y in range(h - 1, -1, -1):
        row_xs = []
        row_off = y * w * 4
        for x in range(w):
            if raw[row_off + x * 4 + 3] > 128:
                row_xs.append(x)
        if row_xs:
            if max_y == -1:
                max_y = y
            if y >= max_y - 3:
                xs_at_bottom.extend(row_xs)
            else:
                break
    if max_y == -1 or not xs_at_bottom:
        return [w // 2, h - 20]
    avg_x = sum(xs_at_bottom) // len(xs_at_bottom)
    return [avg_x, max_y]


def export_sheet_layers(sheet: Path, app_id: str, overwrite: bool = False) -> tuple[str, str, list[int], list[int]]:
    layers_dir = ROOT / "references/layers"
    layers_dir.mkdir(parents=True, exist_ok=True)
    front = layers_dir / f"{app_id}_front.png"
    profile = layers_dir / f"{app_id}_profile.png"
    if overwrite:
        front.unlink(missing_ok=True)
        profile.unlink(missing_ok=True)
    if not (front.exists() and profile.exists()):
        hex_bg = corner_hex(sheet)
        subprocess.run(
            ["bash", str(ROOT / "tools/export_cutout_layers.sh"), str(sheet), str(layers_dir / app_id), hex_bg, "1"],
            check=True,
        )
    a_front = foot_anchor(front)
    a_prof = foot_anchor(profile)
    return (
        f"references/layers/{app_id}_front.png",
        f"references/layers/{app_id}_profile.png",
        a_front,
        a_prof,
    )


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", default=str(Path(__file__).resolve().parents[1]))
    args = parser.parse_args()
    global ROOT
    ROOT = Path(args.workdir)
    bible_path = ROOT / "bible.json"
    bible = json.loads(bible_path.read_text())
    count = 0
    for app in bible["appearances"]:
        sheet = ROOT / app["reference_file"]
        if not sheet.exists():
            continue
        f_rel, p_rel, af, ap = export_sheet_layers(sheet, app["id"], overwrite=True)
        app["layers"] = {"front": f_rel, "right_profile": p_rel}
        app["layer_anchors_px"] = {"front": af, "right_profile": ap}
        sha = hashlib.sha256(sheet.read_bytes()).hexdigest()
        app.setdefault("qc", {})["sha256"] = sha
        count += 1
    bible_path.write_text(json.dumps(bible, ensure_ascii=False, indent=2) + "\n")
    print(f"Exported RGBA cutout layers and foot anchors for {count} appearances.")


if __name__ == "__main__":
    main()
