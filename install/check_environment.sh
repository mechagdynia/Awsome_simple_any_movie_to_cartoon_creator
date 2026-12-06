#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "=== Awsome_simple_any_movie_to_cartoon_creator :: Environment Check ==="
command -v ffmpeg >/dev/null && echo "[OK] ffmpeg: $(command -v ffmpeg)" || echo "[MISSING] ffmpeg"
command -v ffprobe >/dev/null && echo "[OK] ffprobe: $(command -v ffprobe)" || echo "[MISSING] ffprobe"
command -v python3 >/dev/null && echo "[OK] python3: $(python3 --version)" || echo "[MISSING] python3"

python3 "$REPO_ROOT/tools/detect_gpu_and_select_workflow.py"
