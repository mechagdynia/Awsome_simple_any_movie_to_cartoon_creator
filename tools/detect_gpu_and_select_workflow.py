#!/usr/bin/env python3
"""Auto-detect GPU & VRAM (ComfyUI API / sysfs ROCm / nvidia-smi), assign 8gb/16gb/20gb/32gb workflow, and verify models without forced downloads."""

from __future__ import annotations

import argparse
import glob
import json
import os
import subprocess
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def detect_via_comfy(comfy_url: str) -> tuple[str, float] | None:
    try:
        with urllib.request.urlopen(comfy_url.rstrip("/") + "/system_stats", timeout=4) as resp:
            data = json.loads(resp.read().decode())
        devs = data.get("devices") or []
        if devs:
            best = max(devs, key=lambda d: d.get("vram_total", 0))
            vram_gb = round(best.get("vram_total", 0) / (1024 ** 3), 2)
            return best.get("name", "ComfyUI GPU"), vram_gb
    except Exception:
        pass
    return None


def detect_via_nvidia_smi() -> tuple[str, float] | None:
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
            stderr=subprocess.DEVNULL, text=True, timeout=4,
        ).strip()
        if out:
            name, mem_mb = [x.strip() for x in out.splitlines()[0].split(",", 1)]
            return name, round(float(mem_mb) / 1024.0, 2)
    except Exception:
        pass
    return None


def detect_via_sysfs_rocm() -> tuple[str, float] | None:
    best_bytes = 0
    best_card = "AMD/DRM GPU"
    for p in glob.glob("/sys/class/drm/card*/device/mem_info_vram_total"):
        try:
            val = int(Path(p).read_text().strip())
            if val > best_bytes:
                best_bytes = val
                prod = Path(p).parent / "product_name"
                if prod.exists():
                    best_card = prod.read_text().strip()
        except Exception:
            pass
    if best_bytes > 0:
        return best_card, round(best_bytes / (1024 ** 3), 2)
    return None


def select_tier(vram_gb: float) -> str:
    if vram_gb >= 30.0:
        return "32gb"
    if vram_gb >= 19.5:
        return "20gb"
    if vram_gb >= 14.5:
        return "16gb"
    return "8gb"


def check_models(tier_cfg: dict, models_dir: Path) -> dict:
    found, missing = [], []
    if not models_dir.exists():
        return {"models_dir": str(models_dir), "exists": False, "found": [], "missing_any_of": []}
    for mset in tier_cfg.get("accepted_model_sets", []):
        for cat in ("unet", "text_encoder", "vae", "loras"):
            candidates = mset.get(cat, [])
            if not candidates:
                continue
            hit = [c for c in candidates if (models_dir / c).exists()]
            if hit:
                found.extend(hit)
            else:
                missing.append({"category": cat, "accepts_any_of": candidates})
    return {"models_dir": str(models_dir), "exists": True, "found": sorted(set(found)), "missing": missing}


def load_dotenv(repo_root: Path) -> None:
    env_file = repo_root / ".env"
    if env_file.is_file():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def main() -> None:
    load_dotenv(REPO_ROOT)
    parser = argparse.ArgumentParser()
    parser.add_argument("--comfy-url", default=os.environ.get("COMFY_URL", "http://127.0.0.1:8188"))
    parser.add_argument("--models-dir", default=os.environ.get("AI_MODELS_DIR", "./comfyui/models"))
    parser.add_argument("--workdir", default=None, help="Optional project workdir to write gpu_profile.json")
    parser.add_argument("--force-tier", choices=["8gb", "16gb", "20gb", "32gb"], default=None)
    args = parser.parse_args()

    manifest = json.loads((REPO_ROOT / "install/models_manifest.json").read_text())
    det = (
        detect_via_comfy(args.comfy_url)
        or detect_via_nvidia_smi()
        or detect_via_sysfs_rocm()
        or ("Unknown GPU (fallback 8GB)", 8.0)
    )
    gpu_name, vram_gb = det
    tier = args.force_tier or select_tier(vram_gb)
    tier_cfg = manifest["vram_profiles"][tier]
    wf_rel = tier_cfg["workflow_file"]
    model_audit = check_models(tier_cfg, Path(args.models_dir))

    result = {
        "detected_gpu": gpu_name,
        "detected_vram_gb": vram_gb,
        "assigned_tier": tier,
        "workflow_file": str(REPO_ROOT / wf_rel),
        "comfy_url": args.comfy_url,
        "render_params": tier_cfg["render_params"],
        "recommended_comfyui_flags": tier_cfg["comfyui_flags"],
        "model_audit": model_audit,
    }

    if args.workdir:
        wd = Path(args.workdir)
        wd.mkdir(parents=True, exist_ok=True)
        (wd / "gpu_profile.json").write_text(json.dumps(result, indent=2) + "\n")

    missing_cnt = len(model_audit.get("missing", []))
    print(
        f"[GPU_PROFILE] gpu='{gpu_name}' | vram={vram_gb}GB -> tier={tier} | "
        f"workflow={wf_rel} | batch={tier_cfg['render_params']['batch_size']} | "
        f"res={tier_cfg['render_params']['gen_width']}x{tier_cfg['render_params']['gen_height']} | "
        f"missing_model_groups={missing_cnt}"
    )
    if missing_cnt:
        print(f"  [INFO] Missing model groups for {tier} (NOT auto-installing): {json.dumps(model_audit['missing'])}")


if __name__ == "__main__":
    main()
