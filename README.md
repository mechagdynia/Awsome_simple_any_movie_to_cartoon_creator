

https://github.com/user-attachments/assets/57e59bf3-6a34-4122-83f3-9586afdbf5ad

<div align="right">

**🌐 Language:** **English** | [Polski](docs/i18n/README.pl.md) | [简体中文](docs/i18n/README.zh-CN.md) | [Español](docs/i18n/README.es.md) | [हिन्दी](docs/i18n/README.hi.md) | [العربية](docs/i18n/README.ar.md) | [Português](docs/i18n/README.pt.md) | [বাংলা](docs/i18n/README.bn.md) | [Русский](docs/i18n/README.ru.md) | [日本語](docs/i18n/README.ja.md) | [Deutsch](docs/i18n/README.de.md) | [Français](docs/i18n/README.fr.md)

</div>

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A universal, zero-drift AI animation production pipeline (**ComfyUI Headless + FFmpeg + Whisper ASR + RealESRGAN**) that converts any live-action movie or trailer placed in `Input/` into a consistent 1080p animated film in your chosen visual style (e.g., *South Park 2D Paper Cutout*, *90s Anime Cel-Shading*, *Claymation*, *Noir Comic*), outputting the finished master to `Output/`.

> **Core Prerequisite:** You **must have ComfyUI installed and running** (locally or in Docker with HTTP API enabled, default `http://127.0.0.1:8188` — configurable via `.env` based on `.env.example`) along with **FFmpeg** installed on your system.

---

## 🎬 Demo Video (Raw Single-Pass Output)

[![Raw Single-Pass Demo Video](https://img.youtube.com/vi/ppiYHcLp-mY/maxresdefault.jpg)](https://youtu.be/ppiYHcLp-mY)

- **Watch on YouTube:** https://youtu.be/ppiYHcLp-mY
- **Zero manual post-editing:** This video was **not manually retouched or edited afterward** — it is the raw, direct result produced after **a single automated pass** of this pipeline.

---

## 🤖 AI Agent Intelligence Requirements (Cloud & Local LLMs)

Because all heavy lifting (scene detection, GPU workflow selection, silent ComfyUI queue management, Whisper `F0`/`MFCC` lip-sync binding, and FFmpeg assembly) is pre-packaged into ready-to-run CLI scripts inside `tools/`, the orchestrating AI agent does **not** need to write pipeline code from scratch.

- **Tested Frontier / Cloud Agents:** Verified end-to-end on **Gemini 4 Carbon (Medium)** and **GPT 6.2 Sol (High)**.
- **Minimum Local AI Agent Intelligence:** To run the full automation locally (executing CLI steps from `SYSTEM_PROMPT.md`, structuring `bible.json` / `shot_list.json`, and visually inspecting `preview_grid.png` & QC contact sheets), a **24B–32B class multimodal (Vision + Tool-Calling) local model** is sufficient — e.g., **Qwen3-VL-30B / Qwen3.8-27B (Q4_K_M+)**, **Gemma 3 27B IT**, or **Mistral Small 3.1 24B+** (or a `14B–27B` coding/tool-use LLM if visual QC sheets are reviewed by a human).

---

## Tested Hardware & Software Environment

This pipeline was built and production-tested end-to-end on the following configuration:

| Component | Tested Version / Specification |
| :--- | :--- |
| **Graphics Card (GPU)** | **AMD Radeon AI PRO R9700 (32 GB VRAM)** + 64 GB System RAM *(NVIDIA CUDA & AMD ROCm GPUs from 8 GB VRAM upward are supported)* |
| **Operating System** | Ubuntu `26.04.1 LTS` (Linux Kernel `7.0.0-44-generic`, x86_64) |
| **ComfyUI (Required)** | **ComfyUI `v0.46.0`** (`comfyui-frontend-package 1.59.6`, `comfyui-workflow-templates 0.11.111`, Headless API mode) |
| **Python (CLI Orchestrator)** | Tested on **`Python 3.14.4`** *(uses 100% Python standard library — compatible with **`Python >= 3.10`**)* |
| **Python + PyTorch (inside ComfyUI)** | **`Python 3.12.3`**, **`PyTorch 2.15.0+rocm10.2.0`** (HIP/ROCm `7.17`; compatible with PyTorch `>= 2.4` on CUDA 12.x) |
| **Video & Upscaling** | **`FFmpeg 8.0.1`** + optional `realesrgan-ncnn-vulkan` (`realesr-animevideov3`) |

---

## Key Features

1. **Zero Identity & Set Drift (`Master Reference Pack` + `Bible Lock`):** Before rendering a single animated frame, the pipeline generates and locks character turnarounds (with RGBA PNG cutout layers), empty background plates, and isolated props.
2. **Pre-Render Speaker-to-Actor Lip-Sync Mapping (`AudioVAE` + `F0 Pitch` + `MFCC`):**
   - `tools/transcribe_and_build_lipsync_map.py` runs **before** shot generation (zero double work): extracts exact word timestamps via Whisper, measures fundamental vocal frequency `F0` (male / female / child voice gender), extracts reference voice prints (`references/voices/voice_*.wav`), and matches speaker timbre via MFCC.
   - Prevents mouth flapping caused by ambient noise, background TV/radio, telephone voices from the other end of the line, song vocals, or off-screen voiceover.
   - Binds each visible actor as an isolated single-pose card (`<Picture 1>`, `<Picture 2>`) paired with their voice print (`<Audio>`) and timeline-anchored audio (`minimax_h3_audio_vae_fp32.safetensors` + `MiniMaxH3AddGuide`).
3. **Two-Step Pre-Delivery QC & Automated ComfyUI Repair (`tools/final_pre_delivery_qc_and_repair.py`):**
   - **Step 1 (`workflows/repair/repair_step1_structure_and_refs.json`):** Detects and repairs cloned/duplicate characters, duplicated props, and reference palette/layout mismatches.
   - **Step 2 (`workflows/repair/repair_step2_speaker_lipsync.json`):** Detects and repairs wrong-actor lip-sync or listener mouth movement in-place using `AudioVAE` + speaker voice prints.
4. **Automatic GPU Detection (`8 GB / 16 GB / 20 GB / 32 GB VRAM`) — No Forced Downloads:**
   - `tools/detect_gpu_and_select_workflow.py` detects your GPU VRAM and selects the matching ComfyUI workflow profile without force-downloading multi-gigabyte models.
5. **Token-Diet & Reactive Queue Wakeup (`tools/run_quiet_and_wakeup.py`):**
   - Designed for AI coding agents: redirects verbose logs to `logs/*.log`, waits locally at **0 LLM tokens** until the entire ComfyUI queue finishes, writes `wakeup_signal.json`, and prints a compact 3-line `[WAKEUP_SUMMARY]` to wake the agent.

---

## GPU Requirements & Automatic VRAM Profiles

| Workflow Profile | Min VRAM | Example GPUs | Pipeline Strategy | Est. Time / Shot |
| :--- | :--- | :--- | :--- | :--- |
| **`workflow_8gb_vram.json`** *(Minimum)* | **8 GB VRAM** (+ 32 GB RAM) | RTX 3060 Ti / 3070, RTX 4060, RX 6600 XT / 7600 | Quantized GGUF Q4 + CPU text encoder offload, `480×272` base, `22`-frame chunks + Vulkan 1080p upscale | ~180–260 s |
| **`workflow_16gb_vram.json`** *(Recommended)* | **16 GB VRAM** (+ 32 GB RAM) | RTX 4060 Ti 16GB, RTX 4070 Ti Super, RTX 5070 Ti, RX 7800 XT / 9070 XT | `MiniMax-H3 Q4_K` / `INT8 --lowvram` + `NVFP4` encoder, `512×288` base, `39`-frame chunks | ~110–150 s |
| **`workflow_20gb_vram.json`** *(High)* | **20–24 GB VRAM** (+ 32–64 GB RAM) | RTX 3090, RTX 4090, RX 7900 XT / 7900 XTX | `MiniMax-H3 Ref2VA INT8` + `Qwen3VL-32B NVFP4` with `--cache-none`, `576×320`, `56`-frame chunks | ~75–95 s |
| **`workflow_32gb_vram.json`** *(Flagship)* | **32 GB+ VRAM** (+ 64 GB RAM) | **AMD Radeon AI PRO R9700 (32 GB)**, RTX 5090 (32 GB), RTX 6000 Ada | Full-VRAM (`lowvram patches: 0`) + **Stage-Barrier Batching** (`batch_size=15`), `640×352`, `90`-frame chunks | **~45–55 s** |

---

## 📦 Models Required from Hugging Face

Download only the weights matching your GPU tier and place them inside your `ComfyUI/models/` directory (full CLI commands in [`install/MODELS_MANIFEST.md`](install/MODELS_MANIFEST.md)):

| Model File | Hugging Face Source | Target Path in `ComfyUI/models/` | Required For |
| :--- | :--- | :--- | :--- |
| `minimax_h3_ref2va_pruned_int8_convrot.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors) | `unet/` | **20 GB & 32 GB+** profiles |
| `minimax_h3_ref2va_pruned-Q4_K.gguf` *(or `fl2va-Q4_K`)* | [`unsloth/MiniMax-H3-GGUF`](https://huggingface.co/unsloth/MiniMax-H3-GGUF) | `unet/` | **8 GB & 16 GB** GGUF profiles |
| `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors) | `text_encoders/` | **16 GB / 20 GB / 32 GB** profiles *(8 GB uses GGUF Q2/Q4 from `unsloth/MiniMax-H3-GGUF`)* |
| `minimax_h3_video_vae_fp16.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/vae/minimax_h3_video_vae_fp16.safetensors) | `vae/` | All tiers (Video VAE) |
| `minimax_h3_audio_vae_fp32.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/vae/minimax_h3_audio_vae_fp32.safetensors) | `vae/` | All tiers (Speaker Lip-Sync AudioVAE) |
| `minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/loras/minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors) | `loras/` | Fast 4–8 step Ref2V Turbo LoRA |
| `minimax_h3_style_transfer_v1.0_r64.safetensors` | [`Alissonerdx/Minimax-H3-ComfyUI`](https://huggingface.co/Alissonerdx/Minimax-H3-ComfyUI/blob/main/loras/minimax_h3_style_transfer_v1.0_r64.safetensors) | `loras/` | Consistent 2D style transfer LoRA |
| `openai/whisper-large-v3-turbo` | [`openai/whisper-large-v3-turbo`](https://huggingface.co/openai/whisper-large-v3-turbo) | `audio_encoders/openai_whisper-large-v3-turbo/` | Word-timestamp ASR & anti-false-lipsync |

---

## Quick Start

1. **Configure & Verify Your Environment** (ComfyUI must be installed and running):
   ```bash
   cp .env.example .env   # Adjust COMFY_URL and model directories if needed
   bash install/check_environment.sh
   ```
2. **Drop Your Source Movie into `Input/`:**
   ```bash
   cp /path/to/your_movie.mp4 Input/
   ```
3. **Run with an AI Agent (using [`SYSTEM_PROMPT.md`](SYSTEM_PROMPT.md)) or Step-by-Step via CLI:**
   ```bash
   python3 tools/detect_gpu_and_select_workflow.py --workdir work/project_01
   python3 tools/stage1_scene_audit.py --input Input/your_movie.mp4 --workdir work/project_01
   python3 tools/transcribe_and_build_lipsync_map.py --workdir work/project_01
   python3 tools/render_pipeline.py --workdir work/project_01 --phase references
   python3 tools/render_pipeline.py --workdir work/project_01 --phase shots
   python3 tools/final_pre_delivery_qc_and_repair.py all --workdir work/project_01
   python3 tools/qc_and_assemble.py both --workdir work/project_01 --output Output/project_01_final.mp4
   ```

See **[FAQ.md](FAQ.md)** and **[install/MODELS_MANIFEST.md](install/MODELS_MANIFEST.md)** for troubleshooting and model details.

---

## License

Released under the **MIT License** — see [LICENSE](LICENSE) for details.

