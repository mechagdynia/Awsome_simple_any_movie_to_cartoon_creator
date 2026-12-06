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

## Inicio rápido

```bash
cp .env.example .env
bash install/check_environment.sh
cp /ruta/a/tu_pelicula.mp4 Input/
```
Ejecútelo con su agente de IA usando [`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md) o mediante los comandos CLI del README principal.

## Licencia

Publicado bajo la **Licencia MIT** — consulte [LICENSE](../../LICENSE).
