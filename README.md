<div align="right">

**Language:** **English** | [Polski](docs/i18n/README.pl.md) | [简体中文](docs/i18n/README.zh-CN.md) | [Español](docs/i18n/README.es.md) | [हिन्दी](docs/i18n/README.hi.md) | [العربية](docs/i18n/README.ar.md) | [Português](docs/i18n/README.pt.md) | [বাংলা](docs/i18n/README.bn.md) | [Русский](docs/i18n/README.ru.md) | [日本語](docs/i18n/README.ja.md) | [Deutsch](docs/i18n/README.de.md) | [Français](docs/i18n/README.fr.md)

</div>

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

<table>
  <tr>
    <td width="320" valign="top">
      <video src="https://github.com/user-attachments/assets/57e59bf3-6a34-4122-83f3-9586afdbf5ad#t=122" width="300" controls muted playsinline></video>
      <p><em>Raw single-pass output — no manual post-editing.</em></p>
    </td>
    <td valign="top">
      <h3>What it does</h3>
      <p>A decent AI slop maker :-) — headless video-to-animation pipeline (<strong>ComfyUI + MiniMax-H3 + Whisper + FFmpeg + RealESRGAN</strong>). Drop a live-action clip or trailer into <code>Input/</code>, pick a style (<em>South Park 2D Paper Cutout</em>, <em>90s Anime Cel-Shading</em>, <em>Claymation</em>, <em>Noir Comic</em>, etc.), and get a consistent 1080p animated video in <code>Output/</code>.</p>
      <h3>Basics &amp; Requirements</h3>
      <ul>
        <li><strong>Prerequisites:</strong> Running ComfyUI instance with HTTP API enabled (local or Docker, default <code>http://127.0.0.1:8188</code>, configurable in <code>.env</code>) + <code>ffmpeg</code>.</li>
        <li><strong>GPU:</strong> NVIDIA CUDA or AMD ROCm — <strong>8 GB VRAM min</strong>, 16–32 GB recommended.</li>
        <li><strong>Disk space:</strong> <strong>~35–55 GB</strong> free (depends on GGUF vs INT8 weights + temp frames).</li>
        <li><strong>Agent-driven setup:</strong> Point your AI coding agent at <a href="SYSTEM_PROMPT.md"><code>SYSTEM_PROMPT.md</code></a> — it checks the environment, picks the right VRAM profile, and runs the CLI scripts in <code>tools/</code> for you.</li>
      </ul>
      <h3>Highlights</h3>
      <ul>
        <li><strong>Zero drift:</strong> Locks character turnarounds, props, and empty background plates before rendering shots.</li>
        <li><strong>Smart lip-sync:</strong> Whisper + F0 pitch + MFCC voice prints prevent mouth flapping on background audio, music, or off-screen voices.</li>
        <li><strong>Auto QC &amp; repair:</strong> Automatically detects and fixes cloned characters or wrong-actor lip-sync before final assembly.</li>
        <li><strong>0-token waiting:</strong> Pipes logs to disk and sleeps locally until ComfyUI finishes the queue, waking the agent with a 3-line summary.</li>
      </ul>
    </td>
  </tr>
</table>

---

## Quick Start

1. Configure and verify your environment (ComfyUI must be installed and running):
   ```bash
   cp .env.example .env   # Adjust COMFY_URL and model directories if needed
   bash install/check_environment.sh
   ```
2. Drop your source movie into `Input/`:
   ```bash
   cp /path/to/your_movie.mp4 Input/
   ```
3. Run with an AI agent (using [`SYSTEM_PROMPT.md`](SYSTEM_PROMPT.md)) or step-by-step via CLI:
   ```bash
   python3 tools/detect_gpu_and_select_workflow.py --workdir work/project_01
   python3 tools/stage1_scene_audit.py --input Input/your_movie.mp4 --workdir work/project_01
   python3 tools/transcribe_and_build_lipsync_map.py --workdir work/project_01
   python3 tools/render_pipeline.py --workdir work/project_01 --phase references
   python3 tools/render_pipeline.py --workdir work/project_01 --phase shots
   python3 tools/final_pre_delivery_qc_and_repair.py all --workdir work/project_01
   python3 tools/qc_and_assemble.py both --workdir work/project_01 --output Output/project_01_final.mp4
   ```

See [FAQ.md](FAQ.md) and [install/MODELS_MANIFEST.md](install/MODELS_MANIFEST.md) for troubleshooting and model download commands.

---

## How it works

1. **Reference & Bible Lock (`Master Reference Pack` + `Bible Lock`):** Before rendering any shot, the pipeline generates and locks character turnarounds (RGBA PNG cutout layers), empty background plates, and isolated props so characters and sets don't drift between cuts.
2. **Pre-render Lip-Sync Mapping (`tools/transcribe_and_build_lipsync_map.py`):**
   - Runs before shot generation: extracts word timestamps via Whisper, measures fundamental vocal frequency (`F0` for male/female/child voice), saves reference voice prints (`references/voices/voice_*.wav`), and matches speaker timbre via MFCC.
   - Prevents mouth flapping on ambient noise, background TV/radio, phone voices, music vocals, or off-screen narration.
   - Binds each visible actor as an isolated pose card (`<Picture 1>`, `<Picture 2>`) paired with their voice print (`<Audio>`) via `minimax_h3_audio_vae_fp32.safetensors` + `MiniMaxH3AddGuide`.
3. **Two-Step QC & Auto-Repair (`tools/final_pre_delivery_qc_and_repair.py`):**
   - Step 1 (`workflows/repair/repair_step1_structure_and_refs.json`): Catches and fixes duplicated characters, duplicated props, and palette/layout mismatches.
   - Step 2 (`workflows/repair/repair_step2_speaker_lipsync.json`): Fixes wrong-actor lip-sync or listener mouth movement in-place using `AudioVAE` + speaker voice prints.
4. **Automatic GPU Detection (`tools/detect_gpu_and_select_workflow.py`):** Detects VRAM (`8 / 16 / 20 / 32 GB`) and picks the matching workflow profile without force-downloading weights.
5. **0-Token Queue Wait (`tools/run_quiet_and_wakeup.py`):** Built for coding agents — pipes verbose logs to `logs/*.log`, waits locally at 0 LLM tokens until ComfyUI finishes, writes `wakeup_signal.json`, and prints a 3-line `[WAKEUP_SUMMARY]`.

---

## GPU Profiles

| Workflow Profile | Min VRAM | Example GPUs | Pipeline Strategy | Est. Time / Shot |
| :--- | :--- | :--- | :--- | :--- |
| `workflow_8gb_vram.json` *(Minimum)* | 8 GB (+ 32 GB RAM) | RTX 3060 Ti / 3070, RTX 4060, RX 6600 XT / 7600 | Quantized GGUF Q4 + CPU text encoder offload, `480×272` base, `22`-frame chunks + Vulkan 1080p upscale | ~180–260 s |
| `workflow_16gb_vram.json` *(Recommended)* | 16 GB (+ 32 GB RAM) | RTX 4060 Ti 16GB, RTX 4070 Ti Super, RTX 5070 Ti, RX 7800 XT / 9070 XT | `MiniMax-H3 Q4_K` / `INT8 --lowvram` + `NVFP4` encoder, `512×288` base, `39`-frame chunks | ~110–150 s |
| `workflow_20gb_vram.json` *(High)* | 20–24 GB (+ 32–64 GB RAM) | RTX 3090, RTX 4090, RX 7900 XT / XTX | `MiniMax-H3 Ref2VA INT8` + `Qwen3VL-32B NVFP4` with `--cache-none`, `576×320`, `56`-frame chunks | ~75–95 s |
| `workflow_32gb_vram.json` *(Flagship)* | 32 GB+ (+ 64 GB RAM) | AMD Radeon AI PRO R9700 (32 GB), RTX 5090 (32 GB), RTX 6000 Ada | Full-VRAM (`lowvram patches: 0`) + Stage-Barrier Batching (`batch_size=15`), `640×352`, `90`-frame chunks | ~45–55 s |

---

## Models Required (Hugging Face)

Download only the weights matching your GPU tier into `ComfyUI/models/` (full CLI commands in [`install/MODELS_MANIFEST.md`](install/MODELS_MANIFEST.md)):

| Model File | Hugging Face Source | Target Path in `ComfyUI/models/` | Required For |
| :--- | :--- | :--- | :--- |
| `minimax_h3_ref2va_pruned_int8_convrot.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors) | `unet/` | 20 GB & 32 GB+ profiles |
| `minimax_h3_ref2va_pruned-Q4_K.gguf` *(or `fl2va-Q4_K`)* | [`unsloth/MiniMax-H3-GGUF`](https://huggingface.co/unsloth/MiniMax-H3-GGUF) | `unet/` | 8 GB & 16 GB GGUF profiles |
| `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors) | `text_encoders/` | 16 / 20 / 32 GB profiles *(8 GB uses GGUF Q2/Q4 from `unsloth/MiniMax-H3-GGUF`)* |
| `minimax_h3_video_vae_fp16.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/vae/minimax_h3_video_vae_fp16.safetensors) | `vae/` | All tiers (Video VAE) |
| `minimax_h3_audio_vae_fp32.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/vae/minimax_h3_audio_vae_fp32.safetensors) | `vae/` | All tiers (Speaker Lip-Sync AudioVAE) |
| `minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/loras/minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors) | `loras/` | Fast 4–8 step Ref2V Turbo LoRA |
| `minimax_h3_style_transfer_v1.0_r64.safetensors` | [`Alissonerdx/Minimax-H3-ComfyUI`](https://huggingface.co/Alissonerdx/Minimax-H3-ComfyUI/blob/main/loras/minimax_h3_style_transfer_v1.0_r64.safetensors) | `loras/` | Consistent 2D style transfer LoRA |
| `openai/whisper-large-v3-turbo` | [`openai/whisper-large-v3-turbo`](https://huggingface.co/openai/whisper-large-v3-turbo) | `audio_encoders/openai_whisper-large-v3-turbo/` | Word-timestamp ASR & anti-false-lipsync |

---

## AI Agent Requirements

All heavy lifting lives in `tools/`, so the orchestrating agent doesn't write pipeline code from scratch — it runs the CLI steps from [`SYSTEM_PROMPT.md`](SYSTEM_PROMPT.md), fills out `bible.json` / `shot_list.json`, and checks `preview_grid.png` and QC contact sheets.

- **Tested Cloud Agents:** Gemini 4 Carbon (Medium), GPT 6.2 Sol (High).
- **Local Models:** Any 24B–32B multimodal (Vision + Tool-Calling) model works — e.g., `Qwen3-VL-30B` / `Qwen3.8-27B` (Q4_K_M+), `Gemma 3 27B IT`, or `Mistral Small 3.1 24B+` (or a 14B–27B coding/tool-use model if you inspect QC sheets manually).

---

## Tested Environment

| Component | Tested Version / Specification |
| :--- | :--- |
| GPU | AMD Radeon AI PRO R9700 (32 GB VRAM) + 64 GB RAM *(CUDA & ROCm from 8 GB VRAM supported)* |
| OS | Ubuntu `26.04.1 LTS` (Linux Kernel `7.0.0-44-generic`, x86_64) |
| ComfyUI | `v0.46.0` (`comfyui-frontend-package 1.59.6`, `comfyui-workflow-templates 0.11.111`, Headless API mode) |
| Python (CLI) | `Python 3.14.4` *(100% stdlib — compatible with `Python >= 3.10`)* |
| Python + PyTorch (ComfyUI) | `Python 3.12.3`, `PyTorch 2.15.0+rocm10.2.0` (HIP/ROCm `7.17`; compatible with PyTorch `>= 2.4` on CUDA 12.x) |
| Video & Upscaling | `FFmpeg 8.0.1` + optional `realesrgan-ncnn-vulkan` (`realesr-animevideov3`) |

---

## License

MIT License — see [LICENSE](LICENSE).

---

## Full Demo Video (YouTube)

[![Full Demo on YouTube](https://img.youtube.com/vi/ppiYHcLp-mY/maxresdefault.jpg)](https://youtu.be/ppiYHcLp-mY)

Watch on YouTube: https://youtu.be/ppiYHcLp-mY
