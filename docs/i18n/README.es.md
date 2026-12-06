<div align="right">

**🌐 Language:** [English](../../README.md) | [Polski](README.pl.md) | [简体中文](README.zh-CN.md) | **Español** | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português](README.pt.md) | [বাংলা](README.bn.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md)

</div>

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)

Pipeline universal de animación por IA sin deriva visual (**ComfyUI Headless + FFmpeg + Whisper ASR + RealESRGAN**) que convierte cualquier película o tráiler ubicado en `Input/` en una animación 1080p coherente en el estilo elegido (p. ej., *recortes de papel 2D estilo South Park*, *Anime 90s*, *Claymation*, *Cómic Noir*), guardando el resultado final en `Output/`.

> **Requisito imprescindible:** Debe tener **ComfyUI instalado y en ejecución** (localmente o en Docker con la API HTTP activa, por defecto `http://127.0.0.1:8188`, configurable en `.env`) además de **FFmpeg**.

---

## 🎬 Vídeo de demostración (resultado puro en una sola pasada)

[![Vídeo Demo](https://img.youtube.com/vi/ppiYHcLp-mY/maxresdefault.jpg)](https://youtu.be/ppiYHcLp-mY)

- **Ver en YouTube:** https://youtu.be/ppiYHcLp-mY
- **Sin retoques manuales:** Este vídeo **no fue editado ni corregido manualmente** — es el resultado directo obtenido tras **una única ejecución automática** del programa.

---

## 🤖 Inteligencia mínima del Agente de IA (Modelos Cloud y Locales)

- **Modelos Cloud probados:** Verificado de principio a fin en **Gemini 4 Carbon (Medium)** y **GPT 6.2 Sol (High)**.
- **Inteligencia mínima de modelo IA local:** Como toda la lógica está preprogramada en `tools/`, basta un **modelo local multimodal (Visión + Tool-Calling) de clase 24B–32B** — p. ej. **Qwen3-VL-30B / Qwen3.8-27B (Q4_K_M+)**, **Gemma 3 27B IT** o **Mistral Small 3.1 24B+** (o un LLM `14B–27B` si la revisión visual QC la realiza un humano).

---

## Entorno de hardware y software probado

| Componente | Versión / Especificación probada |
| :--- | :--- |
| **Tarjeta gráfica (GPU)** | **AMD Radeon AI PRO R9700 (32 GB VRAM)** + 64 GB RAM *(compatible con GPUs NVIDIA CUDA y AMD ROCm desde 8 GB VRAM)* |
| **Sistema operativo** | Ubuntu `26.04.1 LTS` (Linux Kernel `7.0.0-44-generic`, x86_64) |
| **ComfyUI (Requerido)** | **ComfyUI `v0.46.0`** (`comfyui-frontend-package 1.59.6`, modo Headless API) |
| **Python (Orquestador CLI)** | Probado en **`Python 3.14.4`** *(100% biblioteca estándar — compatible con **`Python >= 3.10`**)* |
| **Python + PyTorch (en ComfyUI)** | **`Python 3.12.3`**, **`PyTorch 2.15.0+rocm10.2.0`** (HIP/ROCm `7.17`; compatible con CUDA 12.x) |
| **Vídeo y escalado** | **`FFmpeg 8.0.1`** + opcional `realesrgan-ncnn-vulkan` (`realesr-animevideov3`) |

---

## Características principales

1. **Cero deriva visual (`Master Reference Pack` + `Bible Lock`):** Genera y bloquea hojas de personajes (con capas PNG RGBA), fondos vacíos y objetos antes de animar.
2. **Mapeo preciso Voz-Actor antes del renderizado (`AudioVAE` + `F0 Pitch` + `MFCC`):** Evita movimientos de boca falsos provocados por ruido ambiental, televisión de fondo, voces al otro lado del teléfono o narración en off, vinculando cada voz al actor correcto desde la primera pasada.
3. **Control de calidad y reparación en 2 pasos antes de la entrega (`tools/final_pre_delivery_qc_and_repair.py`):** Paso 1 corrige personajes/objetos duplicados y desviaciones de referencia; Paso 2 corrige el lip-sync del actor con `AudioVAE`.
4. **Detección automática de GPU (`8 GB / 16 GB / 20 GB / 32 GB VRAM`):** Selecciona el workflow óptimo sin descargas forzadas de modelos.
5. **Ahorro de tokens y despertar reactivo (`tools/run_quiet_and_wakeup.py`):** Consume **0 tokens** durante las colas de ComfyUI y despierta al agente al terminar mediante `[WAKEUP_SUMMARY]`.

---

## 📦 Modelos necesarios desde Hugging Face

Descargue únicamente los modelos correspondientes a su GPU y colóquelos en `ComfyUI/models/` (comandos CLI en [`install/MODELS_MANIFEST.md`](../../install/MODELS_MANIFEST.md)):

| Archivo de modelo | Fuente en Hugging Face | Carpeta en `ComfyUI/models/` | Perfil |
| :--- | :--- | :--- | :--- |
| `minimax_h3_ref2va_pruned_int8_convrot.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors) | `unet/` | **20 GB & 32 GB+** |
| `minimax_h3_ref2va_pruned-Q4_K.gguf` | [`unsloth/MiniMax-H3-GGUF`](https://huggingface.co/unsloth/MiniMax-H3-GGUF) | `unet/` | **8 GB & 16 GB** (GGUF) |
| `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors) | `text_encoders/` | **16 / 20 / 32 GB** *(8 GB: GGUF Q2/Q4)* |
| `minimax_h3_video_vae_fp16.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/vae/minimax_h3_video_vae_fp16.safetensors) | `vae/` | Video VAE |
| `minimax_h3_audio_vae_fp32.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/vae/minimax_h3_audio_vae_fp32.safetensors) | `vae/` | AudioVAE (Lip-Sync) |
| `minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/loras/minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors) | `loras/` | Ref2V Turbo LoRA |
| `minimax_h3_style_transfer_v1.0_r64.safetensors` | [`Alissonerdx/Minimax-H3-ComfyUI`](https://huggingface.co/Alissonerdx/Minimax-H3-ComfyUI/blob/main/loras/minimax_h3_style_transfer_v1.0_r64.safetensors) | `loras/` | Style Transfer LoRA |
| `openai/whisper-large-v3-turbo` | [`openai/whisper-large-v3-turbo`](https://huggingface.co/openai/whisper-large-v3-turbo) | `audio_encoders/openai_whisper-large-v3-turbo/` | Whisper ASR |

---

## Inicio rápido

```bash
cp .env.example .env
bash install/check_environment.sh
cp /ruta/a/tu_pelicula.mp4 Input/
```
Ejecútelo con su agente de IA usando [`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md) o mediante los comandos CLI del README principal.

## Licencia

Publicado bajo la **Licencia MIT** — consulte [LICENSE](../../LICENSE).
