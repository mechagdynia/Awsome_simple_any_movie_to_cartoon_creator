<div align="right">

**🌐 Language:** [English](../../README.md) | [Polski](README.pl.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português](README.pt.md) | [বাংলা](README.bn.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | **Deutsch** | [Français](README.fr.md)

</div>

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)

Universelle, driftfreie KI-Animations-Pipeline (**ComfyUI Headless + FFmpeg + Whisper ASR + RealESRGAN**), die jeden Realfilm oder Trailer im Ordner `Input/` in eine konsistente 1080p-Animation im gewünschten Kunststil (z. B. *South Park 2D-Papierschnitt*, *90er-Anime*, *Claymation*, *Noir-Comic*) umwandelt und das fertige Video in `Output/` speichert.

> **Wichtige Voraussetzung:** **ComfyUI muss vorab installiert sein und laufen** (lokal oder in Docker mit aktivierter HTTP-API, Standard `http://127.0.0.1:8188` — konfigurierbar über `.env`), ebenso **FFmpeg**.

---

## 🎬 Demo-Video (Unbearbeitetes Ergebnis nach einem Durchlauf)

[![Demo Video](https://img.youtube.com/vi/ppiYHcLp-mY/maxresdefault.jpg)](https://youtu.be/ppiYHcLp-mY)

- **Auf YouTube ansehen:** https://youtu.be/ppiYHcLp-mY
- **Keine manuelle Nachbearbeitung:** Dieses Video wurde **nachträglich nicht manuell korrigiert oder geschnitten** — es zeigt das direkte Ergebnis nach **einem einzigen automatischen Durchlauf** des Programms.

---

## 🤖 Mindestanforderungen an den KI-Agenten (Cloud & Lokale LLMs)

- **Getestete Modelle:** Vollständig getestet mit **Gemini 4 Carbon (Medium)** und **GPT 6.2 Sol (High)**.
- **Minimale lokale Modell-Intelligenz:** Da alle Skripte in `tools/` fertig vorliegen, genügt ein **lokales multimodales Modell (Vision + Tool-Calling) der 24B–32B-Klasse** — z. B. **Qwen3-VL-30B / Qwen3.8-27B (Q4_K_M+)**, **Gemma 3 27B IT** oder **Mistral Small 3.1 24B+**.

---

## Getestete Hardware- und Software-Umgebung

| Komponente | Getestete Version / Spezifikation |
| :--- | :--- |
| **Grafikkarte (GPU)** | **AMD Radeon AI PRO R9700 (32 GB VRAM)** + 64 GB RAM *(unterstützt NVIDIA CUDA & AMD ROCm GPUs ab 8 GB VRAM)* |
| **Betriebssystem** | Ubuntu `26.04.1 LTS` (Linux Kernel `7.0.0-44-generic`, x86_64) |
| **ComfyUI (Erforderlich)** | **ComfyUI `v0.46.0`** (`comfyui-frontend-package 1.59.6`, Headless-API-Modus) |
| **Python (CLI-Orchestrierung)** | Getestet mit **`Python 3.14.4`** *(100 % Standardbibliothek — kompatibel mit **`Python >= 3.10`**)* |
| **Python + PyTorch (in ComfyUI)** | **`Python 3.12.3`**, **`PyTorch 2.15.0+rocm10.2.0`** (HIP/ROCm `7.17`; kompatibel mit CUDA 12.x) |
| **Video & Upscaling** | **`FFmpeg 8.0.1`** + optional `realesrgan-ncnn-vulkan` (`realesr-animevideov3`) |

---

## Hauptfunktionen

1. **Kein Stil- oder Charakter-Drift (`Master Reference Pack` + `Bible Lock`):** Erstellt und sperrt Charakterbögen (inkl. RGBA-PNG-Layern), leere Hintergründe und Requisiten vor der Animation.
2. **Präzise Stimme-zu-Schauspieler-Zuordnung VOR dem Rendering (`AudioVAE` + `F0 Pitch` + `MFCC`):** Verhindert falsche Mundbewegungen durch Umgebungsgeräusche, laufende Fernseher, Telefonstimmen am anderen Ende der Leitung oder Off-Sprecher.
3. **Zweistufige Endkontrolle & Auto-Reparatur vor der Ausgabe (`tools/final_pre_delivery_qc_and_repair.py`):** Schritt 1 behebt doppelte Figuren/Objekte und Referenzabweichungen; Schritt 2 korrigiert das Schauspieler-Lip-Sync per `AudioVAE`.
4. **Automatische GPU-Erkennung (`8 GB / 16 GB / 20 GB / 32 GB VRAM`):** Wählt das passende Workflow-Profil ohne erzwungene Modell-Downloads.
5. **Token-Ersparnis für KI-Agenten (`tools/run_quiet_and_wakeup.py`):** Verbraucht **0 Tokens** während laufender ComfyUI-Warteschlangen und weckt den Agenten per `[WAKEUP_SUMMARY]`.

---

## 📦 Erforderliche Modelle von Hugging Face

Laden Sie nur die zu Ihrer GPU passenden Gewichte herunter und legen Sie diese unter `ComfyUI/models/` ab ([`install/MODELS_MANIFEST.md`](../../install/MODELS_MANIFEST.md)):

| Modelldatei | Hugging Face Quelle | Zielordner in `ComfyUI/models/` | Profil |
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

## Schnellstart

```bash
cp .env.example .env
bash install/check_environment.sh
cp /pfad/zum/film.mp4 Input/
```
Starten Sie die Pipeline mit einem KI-Agenten über [`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md) oder per CLI.

## Lizenz

Veröffentlicht unter der **MIT-Lizenz** — siehe [LICENSE](../../LICENSE).
