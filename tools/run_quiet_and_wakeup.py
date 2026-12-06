#!/usr/bin/env python3
"""Token-saving silent queue runner & reactive wakeup notifier.

Runs any long ComfyUI / FFmpeg production command while:
1. Redirecting verbose progress/logs to workdir/logs/<label>.log (0 context bloat).
2. Waiting locally until the subprocess AND any active ComfyUI queue items finish (0 LLM polling tokens).
3. Writing workdir/wakeup_signal.json and printing a compact 4-line [WAKEUP_SUMMARY] on exit so the host agent wakes up automatically.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def wait_comfy_queue_empty(comfy_url: str, timeout_s: int = 7200) -> None:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(comfy_url.rstrip("/") + "/queue", timeout=10) as resp:
                q = json.loads(resp.read().decode())
            running = len(q.get("queue_running", []))
            pending = len(q.get("queue_pending", []))
            if running == 0 and pending == 0:
                return
        except Exception:
            return
        time.sleep(4)


def main() -> None:
    env_file = Path(__file__).resolve().parents[1] / ".env"
    if env_file.is_file():
        for ln in env_file.read_text().splitlines():
            if ln.strip() and not ln.strip().startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", required=True)
    parser.add_argument("--label", default="job")
    parser.add_argument("--comfy-url", default=os.environ.get("COMFY_URL", "http://127.0.0.1:8188"))
    parser.add_argument("cmd", nargs=argparse.REMAINDER)
    args = parser.parse_args()

    cmd = args.cmd
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        raise SystemExit("Usage: run_quiet_and_wakeup.py --workdir <dir> --label <name> -- <command...>")

    wd = Path(args.workdir)
    log_dir = wd / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / f"{args.label}.log"
    signal_file = wd / "wakeup_signal.json"

    t0 = time.monotonic()
    with log_file.open("w") as lf:
        proc = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT)

    if proc.returncode == 0:
        wait_comfy_queue_empty(args.comfy_url)

    elapsed = round(time.monotonic() - t0, 1)
    tail_lines = []
    try:
        tail_lines = [ln.strip() for ln in log_file.read_text(errors="replace").splitlines() if ln.strip()][-3:]
    except Exception:
        pass

    payload = {
        "status": "done" if proc.returncode == 0 else "failed",
        "exit_code": proc.returncode,
        "label": args.label,
        "elapsed_sec": elapsed,
        "log_file": str(log_file),
        "last_lines": tail_lines,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    signal_file.write_text(json.dumps(payload, indent=2) + "\n")

    print(f"[WAKEUP_SUMMARY] label={args.label} | status={payload['status']} | exit={proc.returncode} | elapsed={elapsed}s")
    print(f"[WAKEUP_LOG] {log_file}")
    if tail_lines:
        print(f"[WAKEUP_TAIL] {' || '.join(tail_lines)}")
    sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
