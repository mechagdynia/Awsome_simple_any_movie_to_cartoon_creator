# Hugging Face Models & ComfyUI Manifest (`MODELS_MANIFEST.md`)

> **Important Policy:** This repository **never force-downloads models** behind your back. You only need to download the weights matching **your detected GPU VRAM tier** (`8 GB`, `16 GB`, `20 GB`, or `32 GB+`). Run `python3 tools/detect_gpu_and_select_workflow.py` first to see your assigned tier.

---

## 1. Core Models Shared Across MiniMax-H3 Tiers (16 GB / 20 GB / 32 GB VRAM)

Download from Hugging Face and place in your `ComfyUI/models/` subfolders:

| File to Download | Hugging Face Repository & Direct Link | Target Folder in ComfyUI | Purpose |
| :--- | :--- | :--- | :--- |
| `minimax_h3_video_vae_fp16.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/vae/minimax_h3_video_vae_fp16.safetensors) | `models/vae/` | Video VAE encoder/decoder |
| `minimax_h3_audio_vae_fp32.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/vae/minimax_h3_audio_vae_fp32.safetensors) | `models/vae/` | Audio VAE for speaker-bound lip-sync |
| `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors) | `models/text_encoders/` | Quantized multimodal encoder (~15 GB VRAM) |
| `minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/loras/minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors) | `models/loras/` | Fast 4–8 step Ref2V Turbo LoRA |
| `minimax_h3_style_transfer_v1.0_r64.safetensors` | [`Alissonerdx/Minimax-H3-ComfyUI`](https://huggingface.co/Alissonerdx/Minimax-H3-ComfyUI/blob/main/loras/minimax_h3_style_transfer_v1.0_r64.safetensors) | `models/loras/` | Consistent 2D/cartoon style transfer LoRA |
| `openai/whisper-large-v3-turbo` *(full repo)* | [`openai/whisper-large-v3-turbo`](https://huggingface.co/openai/whisper-large-v3-turbo) | `models/audio_encoders/openai_whisper-large-v3-turbo/` | Word-timestamp ASR & lip-sync lock |

---

## 2. Main Video UNET / Diffusion Weights (Pick ONE Matching Your GPU Tier)

### Tier A — **20 GB** & **32 GB+ VRAM** (`workflow_20gb_vram.json` / `workflow_32gb_vram.json`)
- **Download:** [`minimax_h3_ref2va_pruned_int8_convrot.safetensors`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors) from [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3)
- **Target folder:** `ComfyUI/models/unet/minimax_h3_ref2va_pruned_int8_convrot.safetensors`

### Tier B — **16 GB VRAM** (`workflow_16gb_vram.json`)
- **Download:** [`minimax_h3_ref2va_pruned-Q4_K.gguf`](https://huggingface.co/unsloth/MiniMax-H3-GGUF/blob/main/minimax_h3_ref2va_pruned-Q4_K.gguf) *(or `minimax_h3_fl2va_pruned-Q4_K.gguf`)* from [`unsloth/MiniMax-H3-GGUF`](https://huggingface.co/unsloth/MiniMax-H3-GGUF)
- **Target folder:** `ComfyUI/models/unet/` *(requires `ComfyUI-GGUF` custom node)*

### Tier C — **8 GB VRAM** (`workflow_8gb_vram.json`, minimum 32 GB system RAM)
- **UNET:** [`minimax_h3_fl2va_pruned-Q4_K.gguf`](https://huggingface.co/unsloth/MiniMax-H3-GGUF/blob/main/minimax_h3_fl2va_pruned-Q4_K.gguf) *(or `Q3_K`)* from [`unsloth/MiniMax-H3-GGUF`](https://huggingface.co/unsloth/MiniMax-H3-GGUF) → `ComfyUI/models/unet/`
- **CPU Text Encoder:** [`qwen3vl_32b_minimax_h3-Q2_K_M.gguf`](https://huggingface.co/unsloth/MiniMax-H3-GGUF/blob/main/qwen3vl_32b_minimax_h3-Q2_K_M.gguf) *(or `Q4_K_M`)* from [`unsloth/MiniMax-H3-GGUF`](https://huggingface.co/unsloth/MiniMax-H3-GGUF) → `ComfyUI/models/text_encoders/`

---

## 3. Optional CLI Download Commands (`huggingface-cli`)

For **20 GB / 32 GB+ VRAM** setups:
```bash
hf download Comfy-Org/MiniMax-H3 \
  diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors \
  text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors \
  vae/minimax_h3_video_vae_fp16.safetensors \
  vae/minimax_h3_audio_vae_fp32.safetensors \
  loras/minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors \
  --local-dir ./comfyui/models

# Move diffusion model into models/unet/ if your ComfyUI uses unet/
mv ./comfyui/models/diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors ./comfyui/models/unet/

hf download Alissonerdx/Minimax-H3-ComfyUI \
  loras/minimax_h3_style_transfer_v1.0_r64.safetensors \
  --local-dir ./comfyui/models

hf download openai/whisper-large-v3-turbo \
  --local-dir ./comfyui/models/audio_encoders/openai_whisper-large-v3-turbo
```
