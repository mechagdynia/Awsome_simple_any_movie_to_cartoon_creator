<div align="right">

**🌐 Language:** [English](../../README.md) | [Polski](README.pl.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português](README.pt.md) | **বাংলা** | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md)

</div>

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)

যেকোনো লাইভ-অ্যাকশন সিনেমা বা ট্রেলারকে (`Input/` ফোল্ডার থেকে) আপনার পছন্দের কার্টুন বা অ্যানিমেশন শৈলীতে (যেমন *South Park 2D পেপার কাটআউট*, *অ্যানিমে*, *ক্লেমেশন*) সম্পূর্ণ চরিত্র ও দৃশ্যের সামঞ্জস্য রেখে (Zero-Drift) 1080p অ্যানিমেশনে (`Output/`) রূপান্তর করার ইউনিভার্সাল AI পাইপলাইন (**ComfyUI Headless + FFmpeg + Whisper ASR + RealESRGAN**)।

> **আবশ্যিক পূর্বশর্ত:** এই প্রজেক্টটি চালানোর জন্য আপনার সিস্টেমে **ComfyUI আগে থেকেই ইনস্টল ও চালু থাকতে হবে** (HTTP API সক্রিয়, ডিফল্ট `http://127.0.0.1:8188`) এবং **FFmpeg** ইনস্টল থাকতে হবে।

---

## 🎬 ডেমো ভিডিও (একবার চালানোয় প্রাপ্ত সরাসরি ফলাফল)

[![Demo Video](https://img.youtube.com/vi/ppiYHcLp-mY/maxresdefault.jpg)](https://youtu.be/ppiYHcLp-mY)

- **YouTube-এ দেখুন:** https://youtu.be/ppiYHcLp-mY
- **কোনো ম্যানুয়াল সম্পাদনা নেই:** এই ভিডিওটি পরে **ম্যানুয়ালি সংশোধন বা সম্পাদনা করা হয়নি** — এটি প্রোগ্রামের **একবার স্বয়ংক্রিয় চালনার (Single-Pass)** সরাসরি ফলাফল।

---

## 🤖 AI এজেন্টের ন্যূনতম বুদ্ধিমত্তা (ক্লাউড ও লোকাল মডেল)

- **পরীক্ষিত মডেল:** **Gemini 4 Carbon (Medium)** এবং **GPT 6.2 Sol (High)**-এ সম্পূর্ণ পরীক্ষিত।
- **ন্যূনতম লোকাল AI মডেল:** অটোমেশন চালানোর জন্য **24B–32B মানের মাল্টিমোডাল (Vision + Tool-Calling) লোকাল মডেলই** যথেষ্ট — যেমন **Qwen3-VL-30B / Qwen3.8-27B (Q4_K_M+)**, **Gemma 3 27B IT** বা **Mistral Small 3.1 24B+**।

---

## পরীক্ষিত হার্ডওয়্যার ও সফটওয়্যার পরিবেশ

| উপাদান | পরীক্ষিত সংস্করণ / বিবরণ |
| :--- | :--- |
| **গ্রাফিক্স কার্ড (GPU)** | **AMD Radeon AI PRO R9700 (32 GB VRAM)** + 64 GB RAM *(8 GB+ VRAM সহ NVIDIA CUDA ও AMD ROCm সমর্থিত)* |
| **অপারেটিং সিস্টেম** | Ubuntu `26.04.1 LTS` (Linux Kernel `7.0.0-44-generic`, x86_64) |
| **ComfyUI (আবশ্যক)** | **ComfyUI `v0.46.0`** (`comfyui-frontend-package 1.59.6`, Headless API) |
| **Python (CLI স্ক্রিপ্ট)** | **`Python 3.14.4`**-এ পরীক্ষিত *(১০০% স্ট্যান্ডার্ড লাইব্রেরি — **`Python >= 3.10`** সমর্থিত)* |
| **Python + PyTorch (ComfyUI-এর ভেতরে)** | **`Python 3.12.3`**, **`PyTorch 2.15.0+rocm10.2.0`** (HIP/ROCm `7.17` / CUDA 12.x সমর্থিত) |
| **ভিডিও ও আপস্কেলিং** | **`FFmpeg 8.0.1`** + ঐচ্ছিক `realesrgan-ncnn-vulkan` (`realesr-animevideov3`) |

---

## প্রধান বৈশিষ্ট্যসমূহ

1. **জিরো ড্রিফট (`Master Reference Pack` + `Bible Lock`):** অ্যানিমেশন তৈরির আগেই চরিত্রের রেফারেন্স শিট, খালি ব্যাকগ্রাউন্ড এবং প্রপস লক করে।
2. **রেন্ডারের আগে সঠিক কণ্ঠ-চরিত্র লিপ-সিঙ্ক ম্যাপিং (`AudioVAE` + `F0 Pitch` + `MFCC`):** ব্যাকগ্রাউন্ড শব্দ, টিভি, ফোনের অপর প্রান্তের কণ্ঠ বা ভয়েসওভারে ভুল ঠোঁট নড়াচড়া বন্ধ করে।
3. **চূড়ান্ত রেন্ডারের আগে ২-ধাপের QC ও স্বয়ংক্রিয় মেরামত (`tools/final_pre_delivery_qc_and_repair.py`):** ডুপ্লিকেট চরিত্র/প্রপস (ধাপ ১) এবং ভুল লিপ-সিঙ্ক (ধাপ ২) স্বয়ংক্রিয়ভাবে ঠিক করে।
4. **স্বয়ংক্রিয় GPU সনাক্তকরণ (`8 GB / 16 GB / 20 GB / 32 GB VRAM`):** জোরপূর্বক মডেল ডাউনলোড ছাড়াই সঠিক ওয়ার্কফ্লো নির্বাচন করে।
5. **টোকেন সাশ্রয় (`tools/run_quiet_and_wakeup.py`):** ComfyUI কিউ চলাকালীন **0 LLM টোকেন** খরচ করে এবং কাজ শেষে `[WAKEUP_SUMMARY]` দিয়ে এজেন্টকে জাগিয়ে তোলে।

---

## 📦 Hugging Face থেকে প্রয়োজনীয় মডেলসমূহ

আপনার GPU অনুযায়ী শুধুমাত্র প্রয়োজনীয় মডেলগুলো ডাউনলোড করে `ComfyUI/models/`-এ রাখুন ([`install/MODELS_MANIFEST.md`](../../install/MODELS_MANIFEST.md)):

| মডেল ফাইল | Hugging Face উৎস | `ComfyUI/models/` ফোল্ডার | প্রোফাইল |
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

## দ্রুত শুরু

```bash
cp .env.example .env
bash install/check_environment.sh
cp /path/to/movie.mp4 Input/
```
এরপর [`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md) ব্যবহার করে AI এজেন্টের মাধ্যমে চালান।

## লাইসেন্স

এই প্রজেক্টটি **MIT লাইসেন্সের** অধীনে প্রকাশিত — বিস্তারিত জানতে [LICENSE](../../LICENSE) দেখুন।
