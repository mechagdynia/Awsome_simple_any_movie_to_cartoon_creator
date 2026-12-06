<div align="right">

**🌐 Language:** [English](../../README.md) | [Polski](README.pl.md) | **简体中文** | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português](README.pt.md) | [বাংলা](README.bn.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md)

</div>

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)

通用的零漂移 AI 动画制作流水线（**ComfyUI Headless + FFmpeg + Whisper ASR + RealESRGAN**），可将放入 `Input/` 目录的任何真人电影或预告片转换为您指定艺术风格（如 *南方公园 2D 剪纸风*、*90年代赛璐珞动漫*、*黏土动画*、*美漫风*）的 1080p 完整动画，并输出到 `Output/`。

> **核心前提：** 您**必须预先安装并运行 ComfyUI**（本地或 Docker 容器，开启 HTTP API，默认 `http://127.0.0.1:8188`，可通过 `.env` 配置）以及系统级 **FFmpeg**。

---

## 🎬 演示视频（单次全自动运行原始输出）

[![单次运行演示视频](https://img.youtube.com/vi/ppiYHcLp-mY/maxresdefault.jpg)](https://youtu.be/ppiYHcLp-mY)

- **YouTube 链接：** https://youtu.be/ppiYHcLp-mY
- **零后期人工修改：** 该视频**未经过任何人工修补或剪辑**——完全是本程序**单次自动运行（Single-Pass）**生成的原始效果。

---

## 🤖 AI 代理模型能力要求（云端与本地大模型）

- **已测试的云端旗舰模型：** 已在 **Gemini 4 Carbon (Medium)** 与 **GPT 6.2 Sol (High)** 上完整验证。
- **本地 AI 代理最低智能要求：** 由于核心脚本已全部预置在 `tools/` 中，本地运行自动化仅需具备稳定工具调用（Tool-Calling）与视觉（Vision）能力的 **24B–32B 级多模态本地模型**即可胜任（如 **Qwen3-VL-30B / Qwen3.8-27B Q4_K_M+**、**Gemma 3 27B IT** 或 **Mistral Small 3.1 24B+**；若由人工检查 QC 网格，则 `14B–27B` 工具调用模型即可）。

---

## 已测试的软硬件环境

| 组件 | 测试版本 / 规格 |
| :--- | :--- |
| **显卡 (GPU)** | **AMD Radeon AI PRO R9700 (32 GB VRAM)** + 64 GB 内存 *(支持 8 GB 显存以上的 NVIDIA CUDA 与 AMD ROCm 显卡)* |
| **操作系统** | Ubuntu `26.04.1 LTS` (Linux Kernel `7.0.0-44-generic`, x86_64) |
| **ComfyUI（必需）** | **ComfyUI `v0.46.0`** (`comfyui-frontend-package 1.59.6`, Headless API) |
| **Python（CLI 编排脚本）** | 测试于 **`Python 3.14.4`** *(纯标准库实现，兼容 **`Python >= 3.10`**)* |
| **Python + PyTorch（ComfyUI 内）** | **`Python 3.12.3`**, **`PyTorch 2.15.0+rocm10.2.0`** (HIP/ROCm `7.17`；同样兼容 CUDA 12.x) |
| **视频处理与超分** | **`FFmpeg 8.0.1`** + 可选 `realesrgan-ncnn-vulkan` (`realesr-animevideov3`) |

---

## 核心特性

1. **零角色与场景漂移（`Master Reference Pack` + `Bible Lock`）：** 在生成任何动画帧之前，自动生成并锁定角色转面图（含 RGBA 图层）、空场景背景板与道具。
2. **渲染前语音-角色精准口型绑定（`AudioVAE` + `F0 基频性别检测` + `MFCC 音色匹配`）：**
   - 在渲染前自动提取词级时间戳、区分男女/儿童声线并提取角色参考声纹，彻底消除环境噪音、背景电视声、电话另一端说话声或画外音导致的错误张嘴。
3. **成片交付前两步自动质检与修复（`tools/final_pre_delivery_qc_and_repair.py`）：**
   - **第一步：** 修复重复克隆人物、重复道具与参考图偏差；**第二步：** 使用 `AudioVAE` 原位修复错误角色口型同步。
4. **自动检测显存（`8 GB / 16 GB / 20 GB / 32 GB VRAM`）：** 自动匹配对应工作流，绝不强制下载无关模型。
5. **节省 AI 代理 Token 与队列唤醒（`tools/run_quiet_and_wakeup.py`）：** 队列运行期间消耗 **0 Token**，完成后输出简短 `[WAKEUP_SUMMARY]` 唤醒代理。

---

## 📦 需从 Hugging Face 下载的模型

请仅下载与您的显存档位匹配的模型并放入 `ComfyUI/models/`（完整下载命令见 [`install/MODELS_MANIFEST.md`](../../install/MODELS_MANIFEST.md)）：

| 模型文件 | Hugging Face 仓库 | `ComfyUI/models/` 目标目录 | 适用配置 |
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

## 快速开始

```bash
cp .env.example .env
bash install/check_environment.sh
cp /path/to/movie.mp4 Input/
```
随后可配合 AI 代理读取 [`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md) 自动执行，或按主文档 CLI 步骤运行。

## 许可证

本项目基于 **MIT 许可证** 发布 — 详见 [LICENSE](../../LICENSE)。
