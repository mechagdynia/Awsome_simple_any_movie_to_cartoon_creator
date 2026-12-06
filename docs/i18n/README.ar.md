<div align="right">

**🌐 Language:** [English](../../README.md) | [Polski](README.pl.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | **العربية** | [Português](README.pt.md) | [বাংলা](README.bn.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md)

</div>

<div dir="rtl">

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)

خط إنتاج رسوم متحركة بالذكاء الاصطناعي بدون أي انحراف بصري (**ComfyUI Headless + FFmpeg + Whisper ASR + RealESRGAN**) يحوّل أي فيلم أو إعلان تشويقي داخل مجلد `Input/` إلى فيلم كرتوني متكامل بدقة 1080p بالأسلوب الفني الذي تختاره (مثل *قصاصات الورق ثنائية الأبعاد بأسلوب South Park*، *الأنمي*، *الصلصال*) ويحفظ النتيجة النهائية في `Output/`.

> **متطلب أساسي:** يجب أن يكون برنامج **ComfyUI مثبّتاً ويعمل مسبقاً** (محلياً أو عبر Docker مع تفعيل واجهة HTTP API على `http://127.0.0.1:8188` افتراضياً) بالإضافة إلى تثبيت **FFmpeg**.

---

## 🎬 فيديو تجريبي (نتيجة خام من تشغيل واحد فقط)

[![Demo Video](https://img.youtube.com/vi/ppiYHcLp-mY/maxresdefault.jpg)](https://youtu.be/ppiYHcLp-mY)

- **شاهد على يوتيوب:** https://youtu.be/ppiYHcLp-mY
- **بدون أي تعديل يدوي:** هذا الفيديو **لم يخضع لأي تعديل أو تصحيح يدوي** — إنه النتيجة المباشرة بعد **تمريرة تلقائية واحدة فقط** للبرنامج.

---

## 🤖 متطلبات ذكاء وكيل الذكاء الاصطناعي (السحابي والمحلي)

- **النماذج السحابية المختبرة:** تم الاختبار الكامل على **Gemini 4 Carbon (Medium)** و **GPT 6.2 Sol (High)**.
- **الحد الأدنى لذكاء النموذج المحلي:** لتشغيل الأتمتة محلياً يكفي **نموذج محلي متعدد الوسائط (رؤية + استدعاء أدوات) بحجم 24B–32B** مثل **Qwen3-VL-30B / Qwen3.8-27B (Q4_K_M+)** أو **Gemma 3 27B IT** أو **Mistral Small 3.1 24B+**.

---

## بيئة الأجهزة والبرمجيات التي تم الاختبار عليها

| المكوّن | الإصدار / المواصفات المختبرة |
| :--- | :--- |
| **بطاقة الرسوميات (GPU)** | **AMD Radeon AI PRO R9700 (32 GB VRAM)** + ذاكرة عشوائية 64 GB *(يدعم بطاقات NVIDIA CUDA و AMD ROCm بدءاً من 8 GB VRAM)* |
| **نظام التشغيل** | Ubuntu `26.04.1 LTS` (Linux Kernel `7.0.0-44-generic`, x86_64) |
| **ComfyUI (مطلوب)** | **ComfyUI `v0.46.0`** (`comfyui-frontend-package 1.59.6`، وضع Headless API) |
| **Python (أدوات التنسيق CLI)** | تم الاختبار على **`Python 3.14.4`** *(يعتمد كلياً على المكتبة القياسية — متوافق مع **`Python >= 3.10`**)* |
| **Python + PyTorch (داخل ComfyUI)** | **`Python 3.12.3`**، **`PyTorch 2.15.0+rocm10.2.0`** (HIP/ROCm `7.17` / متوافق مع CUDA 12.x) |
| **معالجة الفيديو ورفع الدقة** | **`FFmpeg 8.0.1`** + أداة `realesrgan-ncnn-vulkan` اختيارياً |

---

## المزايا الرئيسية

1. **ثبات كامل للهوية والمشاهد (`Master Reference Pack` + `Bible Lock`):** توليد واعتماد بطاقات الشخصيات والخلفيات الفارغة والعناصر قبل بدء التحريك.
2. **ربط دقيق للصوت بالممثل قبل التوليد (`AudioVAE` + `F0 Pitch` + `MFCC`):** يمنع تحرك الشفاه الخاطئ الناتج عن ضوضاء الخلفية أو التلفاز أو صوت الطرف الآخر في الهاتف أو التعليق الصوتي، ويربط كل صوت بالممثل الصحيح.
3. **فحص الجودة وإصلاح الأخطاء على مرحلتين قبل التسليم (`tools/final_pre_delivery_qc_and_repair.py`):** المرحلة 1 تصلح تكرار الشخصيات والعناصر؛ المرحلة 2 تصلح مزامنة الشفاه عبر `AudioVAE`.
4. **اكتشاف تلقائي لبطاقة GPU (`8 GB / 16 GB / 20 GB / 32 GB VRAM`):** دون تنزيل إجباري للنماذج.
5. **توفير التوكنات (`tools/run_quiet_and_wakeup.py`):** يستهلك **0 توكن** أثناء انتظار طابور ComfyUI ويوقظ الوكيل بملخص `[WAKEUP_SUMMARY]` عند الانتهاء.

---

## 📦 النماذج المطلوب تنزيلها من Hugging Face

قم بتنزيل الأوزان المطابقة لبطاقة GPU الخاصة بك فقط وضعها داخل `ComfyUI/models/` ([`install/MODELS_MANIFEST.md`](../../install/MODELS_MANIFEST.md)):

| ملف النموذج | مستودع Hugging Face | المجلد داخل `ComfyUI/models/` | الفئة |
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

## البدء السريع

```bash
cp .env.example .env
bash install/check_environment.sh
cp /path/to/movie.mp4 Input/
```
ثم شغّل الإنتاج عبر وكيل الذكاء الاصطناعي باستخدام [`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md).

## الترخيص

مُرخّص بموجب **رخصة MIT** — راجع ملف [LICENSE](../../LICENSE).

</div>
