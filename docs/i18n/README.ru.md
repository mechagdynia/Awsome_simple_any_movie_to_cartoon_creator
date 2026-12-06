<div align="right">

**🌐 Language:** [English](../../README.md) | [Polski](README.pl.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português](README.pt.md) | [বাংলা](README.bn.md) | **Русский** | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md)

</div>

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)

Универсальный конвейер ИИ-анимации без дрейфа стиля и персонажей (**ComfyUI Headless + FFmpeg + Whisper ASR + RealESRGAN**), преобразующий любой фильм или трейлер из папки `Input/` в цельную 1080p анимацию в выбранном визуальном стиле (например, *бумажная 2D-аппликация в стиле South Park*, *аниме 90-х*, *пластилиновая анимация*, *нуар-комикс*) с сохранением готового фильма в `Output/`.

> **Обязательное требование:** На вашей системе **должен быть установлен и запущен ComfyUI** (локально или в Docker с включенным HTTP API, по умолчанию `http://127.0.0.1:8188` — настраивается через `.env`), а также **FFmpeg**.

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

## Быстрый старт

```bash
cp .env.example .env
bash install/check_environment.sh
cp /path/to/movie.mp4 Input/
```
Запустите конвейер через ИИ-агента с [`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md) или пошагово из CLI.

## Лицензия

Распространяется под **лицензией MIT** — подробности в файле [LICENSE](../../LICENSE).
