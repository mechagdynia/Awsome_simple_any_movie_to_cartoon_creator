<div align="right">

**🌐 Language:** [English](../../README.md) | [Polski](README.pl.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | **हिन्दी** | [العربية](README.ar.md) | [Português](README.pt.md) | [বাংলা](README.bn.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md)

</div>

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)

किसी भी लाइव-एक्शन फ़िल्म या ट्रेलर (`Input/` फ़ोल्डर से) को आपकी चुनी हुई कार्टून/एनीमेशन शैली (जैसे *South Park 2D पेपर कटआउट*, *एनीमे*, *क्लेमेशन*) में बिना किसी कैरेक्टर बदलाव (Zero-Drift) के 1080p एनीमेशन (`Output/`) में बदलने वाली संपूर्ण AI प्रोडक्शन पाइपलाइन (**ComfyUI Headless + FFmpeg + Whisper ASR + RealESRGAN**)।

> **अनिवार्य आवश्यकता:** इस प्रोजेक्ट को चलाने के लिए आपके सिस्टम पर **ComfyUI पहले से इंस्टॉल और चालू होना चाहिए** (HTTP API सक्रिय, डिफ़ॉल्ट `http://127.0.0.1:8188`) तथा **FFmpeg** इंस्टॉल होना आवश्यक है।

---

## 🎬 डेमो वीडियो (एक ही बार चलाने पर प्राप्त कच्चा परिणाम)

[![Demo Video](https://img.youtube.com/vi/ppiYHcLp-mY/maxresdefault.jpg)](https://youtu.be/ppiYHcLp-mY)

- **YouTube पर देखें:** https://youtu.be/ppiYHcLp-mY
- **कोई मैनुअल सुधार नहीं:** इस वीडियो में बाद में **कोई मैनुअल एडिटिंग या सुधार नहीं किया गया है** — यह प्रोग्राम के **एक ही स्वचालित रन (Single-Pass)** का सीधा परिणाम है।

---

## 🤖 AI एजेंट मॉडल आवश्यकताएँ (क्लाउड और लोकल LLM)

- **परीक्षित क्लाउड मॉडल:** **Gemini 4 Carbon (Medium)** और **GPT 6.2 Sol (High)** पर पूर्णतः परीक्षित।
- **न्यूनतम लोकल AI एजेंट बुद्धिमत्ता:** पूर्ण ऑटोमेशन चलाने के लिए **24B–32B श्रेणी का मल्टीमॉडल (Vision + Tool-Calling) लोकल मॉडल** पर्याप्त है — जैसे **Qwen3-VL-30B / Qwen3.8-27B (Q4_K_M+)**, **Gemma 3 27B IT**, या **Mistral Small 3.1 24B+**।

---

## परीक्षित हार्डवेयर और सॉफ़्टवेयर वातावरण

| घटक | परीक्षित संस्करण / विवरण |
| :--- | :--- |
| **ग्राफ़िक्स कार्ड (GPU)** | **AMD Radeon AI PRO R9700 (32 GB VRAM)** + 64 GB RAM *(8 GB+ VRAM वाले NVIDIA CUDA और AMD ROCm कार्ड समर्थित)* |
| **ऑपरेटिंग सिस्टम** | Ubuntu `26.04.1 LTS` (Linux Kernel `7.0.0-44-generic`, x86_64) |
| **ComfyUI (आवश्यक)** | **ComfyUI `v0.46.0`** (`comfyui-frontend-package 1.59.6`, Headless API) |
| **Python (CLI स्क्रिप्ट)** | **`Python 3.14.4`** पर परीक्षित *(100% स्टैंडर्ड लाइब्रेरी — **`Python >= 3.10`** के साथ संगत)* |
| **Python + PyTorch (ComfyUI के भीतर)** | **`Python 3.12.3`**, **`PyTorch 2.15.0+rocm10.2.0`** (HIP/ROCm `7.17` / CUDA 12.x संगत) |
| **वीडियो और अपस्केलिंग** | **`FFmpeg 8.0.1`** + वैकल्पिक `realesrgan-ncnn-vulkan` (`realesr-animevideov3`) |

---

## मुख्य विशेषताएँ

1. **ज़ीरो ड्रिफ़्ट (`Master Reference Pack` + `Bible Lock`):** एनीमेशन से पहले सभी किरदारों (RGBA लेयर्स सहित), खाली बैकग्राउंड और प्रॉप्स को लॉक करता है।
2. **रेंडर से पहले सटीक आवाज़-से-किरदार लिप-सिंक मैपिंग (`AudioVAE` + `F0 Pitch` + `MFCC`):** बैकग्राउंड शोर, टीवी, फ़ोन के दूसरी तरफ़ की आवाज़ या वॉयसओवर पर होंठ हिलने की समस्या को समाप्त करता है और सही अभिनेता को पहचानता है।
3. **फ़ाइनल डिलीवरी से पहले 2-चरणीय QC और ऑटो-रिपेयर (`tools/final_pre_delivery_qc_and_repair.py`):** डुप्लिकेट किरदारों/प्रॉप्स (Step 1) और गलत लिप-सिंक (Step 2) को स्वतः सुधारता है।
4. **स्वचालित GPU पहचान (`8 GB / 16 GB / 20 GB / 32 GB VRAM`):** बिना जबरन मॉडल डाउनलोड किए सही वर्कफ़्लो चुनता है।
5. **टोकन बचत (`tools/run_quiet_and_wakeup.py`):** ComfyUI कतार के दौरान **0 LLM टोकन** खर्च करता है और काम पूरा होने पर `[WAKEUP_SUMMARY]` से एजेंट को जगाता है।

---

## 📦 Hugging Face से डाउनलोड किए जाने वाले मॉडल

अपने GPU VRAM के अनुसार केवल आवश्यक मॉडल डाउनलोड करें और `ComfyUI/models/` में रखें ([`install/MODELS_MANIFEST.md`](../../install/MODELS_MANIFEST.md)):

| मॉडल फ़ाइल | Hugging Face स्रोत | `ComfyUI/models/` फ़ोल्डर | प्रोफ़ाइल |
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

## त्वरित शुरुआत

```bash
cp .env.example .env
bash install/check_environment.sh
cp /path/to/movie.mp4 Input/
```
इसके बाद [`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md) के साथ AI एजेंट का उपयोग करें।

## लाइसेंस

यह प्रोजेक्ट **MIT लाइसेंस** के अंतर्गत जारी किया गया है — विवरण के लिए [LICENSE](../../LICENSE) देखें।
