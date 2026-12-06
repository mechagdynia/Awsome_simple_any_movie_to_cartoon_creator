<div align="right">

**🌐 Language:** [English](../../README.md) | **Polski** | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português](README.pt.md) | [বাংলা](README.bn.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md)

</div>

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)

Uniwersalny, bezdryfowy pipeline produkcyjny (**ComfyUI Headless + FFmpeg + Whisper ASR + RealESRGAN**) do przerabiania dowolnego filmu lub zwiastuna z katalogu `Input/` na spójną animację 1080p w wybranym stylu plastycznym (np. *South Park 2D Cutout*, *Anime Cel-Shading*, *Claymation*, *Comic Noir*) z gotowym eksportem w `Output/`.

> **Wymaganie podstawowe:** Do działania projektu **wymagane jest zainstalowane i uruchomione ComfyUI** (lokalnie lub w Dockerze, z aktywnym API HTTP, domyślnie `http://127.0.0.1:8188` — konfigurowalne w `.env` na wzór [`.env.example`](../../.env.example)) oraz zainstalowany **FFmpeg**.

---

## 🎬 Przykładowy film Demo (surowy efekt po jednym przejściu)

[![Film Demo - pojedyncze przejście programu](https://img.youtube.com/vi/ppiYHcLp-mY/maxresdefault.jpg)](https://youtu.be/ppiYHcLp-mY)

- **Zobacz na YouTube:** https://youtu.be/ppiYHcLp-mY
- **Zero ręcznych poprawek:** Powyższy film **nie był ręcznie poprawiany ani przemontowywany** — to bezpośredni efekt uzyskany **po jednym automatycznym przejściu programu**.

---

## 🤖 Wymagana inteligencja Agenta AI (Chmura i Modele Lokalne)

Ponieważ cała logika wykonawcza (detekcja scen, dobór profilu GPU, ciche pilnowanie kolejki ComfyUI, mapowanie głosu `F0`/`MFCC` i montaż FFmpeg) jest już gotowa w skryptach `tools/`, agent AI nie musi pisać kodu od zera.

- **Przetestowane modele chmurowe:** Pełna automatyzacja przetestowana na **Gemini 4 Carbon (Medium)** oraz **GPT 6.2 Sol (Wysoki / High)**.
- **Minimalna inteligencja lokalnego modelu Agenta AI:** Do samodzielnego przeprowadzenia całej automatyzacji lokalnie (wywoływanie komend z `SYSTEM_PROMPT.md`, budowa `bible.json` / `shot_list.json` oraz wizualna ocena arkuszy `preview_grid.png` i QC) wystarczy **lokalny model multimodalny (Vision + Tool-Calling) klasy 24B–32B parametrów**, np. **Qwen3-VL-30B / Qwen3.8-27B (Q4_K_M+)**, **Gemma 3 27B IT** lub **Mistral Small 3.1 24B+** (lub model tekstowy `14B–27B` ze stabilnym tool-callingiem, jeśli siatki QC zatwierdza człowiek).

---

## Środowisko referencyjne (przetestowana konfiguracja)

| Element | Przetestowana wersja / specyfikacja |
| :--- | :--- |
| **Karta graficzna (GPU)** | **AMD Radeon AI PRO R9700 (32 GB VRAM)** + 64 GB pamięci RAM *(wspierane karty NVIDIA CUDA i AMD ROCm od 8 GB VRAM)* |
| **System operacyjny** | Ubuntu `26.04.1 LTS` (Linux Kernel `7.0.0-44-generic`, x86_64) |
| **ComfyUI (wymagane)** | **ComfyUI `v0.46.0`** (`comfyui-frontend-package 1.59.6`, `comfyui-workflow-templates 0.11.111`, tryb headless API) |
| **Python (orkiestrator CLI)** | Testowane na **`Python 3.14.4`** *(100% biblioteka standardowa — kompatybilne z **`Python >= 3.10`**)* |
| **Python + PyTorch (w ComfyUI)** | **`Python 3.12.3`**, **`PyTorch 2.15.0+rocm10.2.0`** (HIP/ROCm `7.17`; kompatybilne z PyTorch `>= 2.4` dla CUDA 12.x) |
| **Wideo i upscaling** | **`FFmpeg 8.0.1`** + opcjonalnie `realesrgan-ncnn-vulkan` (`realesr-animevideov3`) |

---

## Kluczowe możliwości

1. **Zero Driftu (`Master Reference Pack` + `Bible Lock`):** Przed wyrenderowaniem jakiejkolwiek klatki animacji pipeline buduje i weryfikuje karty postaci (z warstwami PNG RGBA), puste tła lokacji oraz rekwizyty.
2. **Mapowanie Głosu z Aktorem PRZED renderem (`AudioVAE` + `F0 Pitch` + `MFCC`):**
   - `tools/transcribe_and_build_lipsync_map.py` działa przed generacją ujęć (zero podwójnej pracy): wyciąga znaczniki czasu słów (Whisper), częstotliwość krtaniową `F0` (płeć głosu: męski / kobiecy / dziecięcy), próbki głosów aktorów (`references/voices/voice_*.wav`) i dopasowuje barwę MFCC.
   - Eliminuje fałszywy ruch ust wywołany hałasem otoczenia, telewizorem w tle, głosem rozmówcy po drugiej stronie telefonu, śpiewem piosenki lub lektorem zza kadru.
3. **Dwukrokowa kontrola i naprawa przed oddaniem filmu (`tools/final_pre_delivery_qc_and_repair.py`):**
   - **Krok 1 (`repair_step1_structure_and_refs.json`):** wykrywa i naprawia podwójne postacie, podwójne przedmioty oraz rażące niezgodności z referencją.
   - **Krok 2 (`repair_step2_speaker_lipsync.json`):** wykrywa i naprawia błędne mapowanie mówiącego aktora oraz ruch ust słuchaczy przez `AudioVAE` + próbki głosu.
4. **Automatyczny dobór workflowu pod GPU (`8 GB / 16 GB / 20 GB / 32 GB VRAM`):** bez doinstalowywania modeli na siłę.
5. **Oszczędzanie tokenów (`tools/run_quiet_and_wakeup.py`):** czeka lokalnie za **0 tokenów** do końca kolejki ComfyUI i wybudza agenta 3-linijkowym `[WAKEUP_SUMMARY]`.

---

## Jaka karta graficzna wystarczy?

| Profil workflowu | Min. VRAM | Przykładowe karty | Parametry potoku | Czas / ujęcie |
| :--- | :--- | :--- | :--- | :--- |
| **`workflow_8gb_vram.json`** | **8 GB VRAM** (+ 32 GB RAM) | RTX 3060 Ti / 3070, RTX 4060, RX 6600 XT / 7600 | GGUF Q4 + CPU CLIP, `480×272`, chunki `22` kl. + upscale do 1080p | ~180–260 s |
| **`workflow_16gb_vram.json`** | **16 GB VRAM** (+ 32 GB RAM) | RTX 4060 Ti 16GB, RTX 4070 Ti Super, RX 7800 XT / 9070 XT | `MiniMax-H3 Q4_K` / `INT8 --lowvram` + `NVFP4`, `512×288`, `39` kl. | ~110–150 s |
| **`workflow_20gb_vram.json`** | **20–24 GB VRAM** (+ 32–64 GB RAM) | RTX 3090, RTX 4090, RX 7900 XT / 7900 XTX | `MiniMax-H3 INT8` + `Qwen3VL NVFP4` (`--cache-none`), `576×320`, `56` kl. | ~75–95 s |
| **`workflow_32gb_vram.json`** | **32 GB+ VRAM** (+ 64 GB RAM) | **AMD Radeon AI PRO R9700 (32 GB)**, RTX 5090, RTX 6000 Ada | Pełny VRAM + **Stage-Barrier** (`batch_size=15`), `640×352`, `90` kl. | **~45–55 s** |

---

## 📦 Modele wymagane do pobrania z Hugging Face

Pobierz wyłącznie wagi odpowiadające Twojej karcie graficznej i umieść je w `ComfyUI/models/` (gotowe komendy `hf download` znajdziesz w [`install/MODELS_MANIFEST.md`](../../install/MODELS_MANIFEST.md)):

| Plik modelu | Repozytorium Hugging Face | Podkatalog w `ComfyUI/models/` | Dla jakiego profilu |
| :--- | :--- | :--- | :--- |
| `minimax_h3_ref2va_pruned_int8_convrot.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors) | `unet/` | **20 GB i 32 GB+ VRAM** |
| `minimax_h3_ref2va_pruned-Q4_K.gguf` *(lub `fl2va-Q4_K`)* | [`unsloth/MiniMax-H3-GGUF`](https://huggingface.co/unsloth/MiniMax-H3-GGUF) | `unet/` | **8 GB i 16 GB VRAM** (GGUF) |
| `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors) | `text_encoders/` | **16 / 20 / 32 GB VRAM** *(dla 8 GB wersja GGUF Q2/Q4 z `unsloth/MiniMax-H3-GGUF`)* |
| `minimax_h3_video_vae_fp16.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/vae/minimax_h3_video_vae_fp16.safetensors) | `vae/` | Wszystkie profile (Video VAE) |
| `minimax_h3_audio_vae_fp32.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/vae/minimax_h3_audio_vae_fp32.safetensors) | `vae/` | Wszystkie profile (AudioVAE do lip-syncu aktora) |
| `minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors` | [`Comfy-Org/MiniMax-H3`](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/loras/minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors) | `loras/` | Przyspieszenie Turbo 4–8 kroków |
| `minimax_h3_style_transfer_v1.0_r64.safetensors` | [`Alissonerdx/Minimax-H3-ComfyUI`](https://huggingface.co/Alissonerdx/Minimax-H3-ComfyUI/blob/main/loras/minimax_h3_style_transfer_v1.0_r64.safetensors) | `loras/` | Utrzymanie stylu wycinanki / kreskówki 2D |
| `openai/whisper-large-v3-turbo` | [`openai/whisper-large-v3-turbo`](https://huggingface.co/openai/whisper-large-v3-turbo) | `audio_encoders/openai_whisper-large-v3-turbo/` | Transkrypcja ASR i blokada fałszywego lip-syncu |

---

## Szybki start

```bash
cp .env.example .env
bash install/check_environment.sh
cp /sciezka/do/filmu.mp4 Input/
```
Następnie uruchom produkcję z agentem AI według [`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md) lub z linii poleceń (zobacz też [polskie FAQ](FAQ.pl.md) oraz [manifest modeli](../../install/MODELS_MANIFEST.md)).

---

## Licencja

Projekt udostępniany jest na licencji **MIT** — szczegóły w pliku [LICENSE](../../LICENSE).
