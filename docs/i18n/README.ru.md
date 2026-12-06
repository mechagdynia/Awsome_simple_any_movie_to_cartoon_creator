<div align="right">

**🌐 Language:** [English](../../README.md) | [Polski](README.pl.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português](README.pt.md) | [বাংলা](README.bn.md) | **Русский** | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md)

</div>

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)

Универсальный конвейер ИИ-анимации без дрейфа стиля и персонажей (**ComfyUI Headless + FFmpeg + Whisper ASR + RealESRGAN**), преобразующий любой фильм или трейлер из папки `Input/` в цельную 1080p анимацию в выбранном визуальном стиле (например, *бумажная 2D-аппликация в стиле South Park*, *аниме 90-х*, *пластилиновая анимация*, *нуар-комикс*) с сохранением готового фильма в `Output/`.

> **Обязательное требование:** На вашей системе **должен быть установлен и запущен ComfyUI** (локально или в Docker с включенным HTTP API, по умолчанию `http://127.0.0.1:8188` — настраивается через `.env`), а также **FFmpeg**.

---

## 🎬 Демо-видео (сырой результат за один проход)

[![Demo Video](https://img.youtube.com/vi/ppiYHcLp-mY/maxresdefault.jpg)](https://youtu.be/ppiYHcLp-mY)

- **Смотреть на YouTube:** https://youtu.be/ppiYHcLp-mY
- **Без ручной доработки:** Это видео **не редактировалось и не исправлялось вручную** — это прямой результат **одного автоматического прохода программы**.

---

## 🤖 Требования к интеллекту ИИ-агента (облачные и локальные модели)

- **Протестированные модели:** Полностью протестировано на **Gemini 4 Carbon (Medium)** и **GPT 6.2 Sol (High)**.
- **Минимальный локальный ИИ-агент:** Так как все скрипты уже готовы в `tools/`, для запуска автоматизации достаточно **локальной мультимодальной модели (Vision + Tool-Calling) класса 24B–32B** — например **Qwen3-VL-30B / Qwen3.8-27B (Q4_K_M+)**, **Gemma 3 27B IT** или **Mistral Small 3.1 24B+**.

---

## Протестированная конфигурация оборудования и ПО

| Компонент | Протестированная версия / спецификация |
| :--- | :--- |
| **Видеокарта (GPU)** | **AMD Radeon AI PRO R9700 (32 GB VRAM)** + 64 GB ОЗУ *(поддерживаются карты NVIDIA CUDA и AMD ROCm от 8 GB VRAM)* |
| **Операционная система** | Ubuntu `26.04.1 LTS` (Linux Kernel `7.0.0-44-generic`, x86_64) |
| **ComfyUI (Обязательно)** | **ComfyUI `v0.46.0`** (`comfyui-frontend-package 1.59.6`, режим Headless API) |
| **Python (CLI-оркестратор)** | Протестировано на **`Python 3.14.4`** *(100% стандартная библиотека — совместимо с **`Python >= 3.10`**)* |
| **Python + PyTorch (внутри ComfyUI)** | **`Python 3.12.3`**, **`PyTorch 2.15.0+rocm10.2.0`** (HIP/ROCm `7.17`; совместимо с CUDA 12.x) |
| **Видео и апскейлинг** | **`FFmpeg 8.0.1`** + опционально `realesrgan-ncnn-vulkan` (`realesr-animevideov3`) |

---

## Ключевые особенности

1. **Нулевой дрейф (`Master Reference Pack` + `Bible Lock`):** До рендера анимации создаются и фиксируются листы персонажей (со слоями PNG RGBA), пустые фоны локаций и реквизит.
2. **Точная привязка Голос-Актёр ДО рендера (`AudioVAE` + `F0 Pitch` + `MFCC`):** Исключает ложное шевеление губами от фонового шума, телевизора, голоса собеседника в телефоне или закадрового голоса, определяя пол и тембр говорящего актёра заранее.
3. **Двухэтапный контроль качества и автоисправление перед сборкой (`tools/final_pre_delivery_qc_and_repair.py`):** Шаг 1 устраняет дублирование персонажей/предметов; Шаг 2 исправляет липсинк конкретного актёра через `AudioVAE`.
4. **Автоопределение GPU (`8 GB / 16 GB / 20 GB / 32 GB VRAM`):** Подбирает подходящий workflow без принудительного скачивания моделей.
5. **Экономия токенов ИИ-агента (`tools/run_quiet_and_wakeup.py`):** Расходует **0 токенов** во время работы очереди ComfyUI и будит агента сводкой `[WAKEUP_SUMMARY]`.

---

## 📦 Модели для скачивания с Hugging Face

Скачайте только веса под ваш объём VRAM и поместите их в `ComfyUI/models/` (CLI-команды в [`install/MODELS_MANIFEST.md`](../../install/MODELS_MANIFEST.md)):

| Файл модели | Репозиторий Hugging Face | Папка в `ComfyUI/models/` | Профиль |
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

## Быстрый старт

```bash
cp .env.example .env
bash install/check_environment.sh
cp /path/to/movie.mp4 Input/
```
Запустите конвейер через ИИ-агента с [`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md) или пошагово из CLI.

## Лицензия

Распространяется под **лицензией MIT** — подробности в файле [LICENSE](../../LICENSE).
