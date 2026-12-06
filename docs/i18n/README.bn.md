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

## দ্রুত শুরু

```bash
cp .env.example .env
bash install/check_environment.sh
cp /path/to/movie.mp4 Input/
```
এরপর [`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md) ব্যবহার করে AI এজেন্টের মাধ্যমে চালান।

## লাইসেন্স

এই প্রজেক্টটি **MIT লাইসেন্সের** অধীনে প্রকাশিত — বিস্তারিত জানতে [LICENSE](../../LICENSE) দেখুন।
