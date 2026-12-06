# Wymagane komponenty i modele (`MODELS_MANIFEST.md`)

> **Ważne:** Projekt **nie pobiera i nie doinstalowuje na siłę** modeli pod wszystkie karty graficzne. Potrzebujesz wyłącznie zestawu wag odpowiadającego wykrytej u Ciebie karcie (`8GB`, `16GB`, `20GB` lub `32GB` VRAM). Skrypt `python3 tools/detect_gpu_and_select_workflow.py` sam wskaże Twój profil.

---

## 1. Narzędzia bazowe (wspólne dla wszystkich kart)
- **FFmpeg + FFprobe** (z obsługą `libx264`, `librsvg`/SVG, `scdet`, `silencedetect`).
- **ComfyUI** (w wersji `>= 0.40`, uruchomione headless np. na `http://127.0.0.1:8189` lub `8188`).
- **Moduł Audio-to-Text (do blokady fałszywego lip-syncu):**
  - `audio_encoders/openai_whisper-large-v3-turbo` *(rekomendowany)* **lub** `musetalk/whisper` (`whisper-tiny` / `whisper-base`) **lub** `faster-whisper`.
- **Upscaler wideo do 1080p:**
  - `realesrgan-ncnn-vulkan` (wagi `realesr-animevideov3` w `upscale_models/`) — z automatycznym fallbackiem do `ffmpeg lanczos`, jeśli binarka nie jest zainstalowana.

---

## 2. Modele ComfyUI w zależności od karty graficznej

### A. Karta 8 GB VRAM (`workflow_8gb_vram.json`)
- **UNET / Diffusion:** `unet/minimax_h3_fl2va_pruned-Q4_K.gguf` *(lub `unet/Wan2.2-T2V-A14B-LowNoise-Q4_K_M.gguf` / `ltx-video-2b-fp8`)*
- **Text Encoder (na CPU):** `text_encoders/umt5-xxl-encoder-Q3_K_M.gguf` *(wymagane min. 32 GB RAM)*
- **VAE:** `vae/wan_2.1_vae.safetensors` lub `vae/minimax_h3_video_vae_fp16.safetensors`
- **Custom Nodes:** `ComfyUI-GGUF`

### B. Karta 16 GB VRAM (`workflow_16gb_vram.json`)
- **UNET:** `unet/minimax_h3_fl2va_pruned-Q4_K.gguf` *(lub `minimax_h3_ref2va_pruned_int8_convrot.safetensors` z flagą `--lowvram`)*
- **Text Encoder:** `text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors`
- **VAE:** `vae/minimax_h3_video_vae_fp16.safetensors`
- **LoRA:** `loras/minimax_h3_style_transfer_v1.0_r64.safetensors` + `loras/minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors`

### C. Karta 20–24 GB VRAM (`workflow_20gb_vram.json`)
- **UNET:** `unet/minimax_h3_ref2va_pruned_int8_convrot.safetensors`
- **Text Encoder:** `text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors`
- **VAE:** `vae/minimax_h3_video_vae_fp16.safetensors`
- **LoRA:** `minimax_h3_style_transfer_v1.0_r64.safetensors` + `minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors`
- **Flagi ComfyUI:** `--cache-none --reserve-vram 1.5` (gwarantuje zwolnienie enkodera `14.96 GB` przed załadowaniem UNET `19.99 GB`).

### D. Karta 32 GB+ VRAM (`workflow_32gb_vram.json` — pełna prędkość Stage-Barrier)
- Te same wagi co w profilu 20 GB (`minimax_h3_ref2va_pruned_int8_convrot.safetensors` + `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` + `minimax_h3_video_vae_fp16.safetensors` + 2× LoRA), ale uruchamiane z `batch_size=15` i barierami `CreateList` → `GetItemFromList` przy `lowvram patches: 0`.
