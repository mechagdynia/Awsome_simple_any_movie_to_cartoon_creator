<div align="right">

**🌐 Language:** [English](../../README.md) | [Polski](README.pl.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português](README.pt.md) | [বাংলা](README.bn.md) | [Русский](README.ru.md) | **日本語** | [Deutsch](README.de.md) | [Français](README.fr.md)

</div>

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)

`Input/` フォルダに配置した実写映画や予告編を、キャラクターや背景のブレ（ドリフト）なしに指定したアートスタイル（*サウスパーク風2D切り絵アニメ*、*90年代セルアニメ風*、*クレイアニメ*、*ノワールコミック* など）の 1080p アニメーションへ変換し、`Output/` に出力する汎用 AI 制作パイプライン（**ComfyUI Headless + FFmpeg + Whisper ASR + RealESRGAN**）です。

> **必須要件：** 本プロジェクトの実行には、**ComfyUI が事前にインストールされ起動していること**（HTTP API 有効、デフォルト `http://127.0.0.1:8188`、`.env` で設定可能）および **FFmpeg** が必要です。

---

## 🎬 デモ動画（1回の自動実行による未編集出力）

[![Demo Video](https://img.youtube.com/vi/ppiYHcLp-mY/maxresdefault.jpg)](https://youtu.be/ppiYHcLp-mY)

- **YouTube で視聴：** https://youtu.be/ppiYHcLp-mY
- **手動修正なし：** この動画は生成後に**一切の手動修正や再編集を行っていません**。本プログラムを**1回通しで自動実行（シングルパス）**したそのままの結果です。

---

## 🤖 AI エージェントの推奨知能レベル（クラウド＆ローカル LLM）

- **テスト済みモデル：** **Gemini 4 Carbon (Medium)** および **GPT 6.2 Sol (High)** にて全工程を検証済み。
- **ローカル AI エージェントの最小要件：** 実行スクリプトはすべて `tools/` に用意されているため、**24B〜32B クラスのマルチモーダル（Vision + Tool-Calling 対応）ローカルモデル**（例：**Qwen3-VL-30B / Qwen3.8-27B Q4_K_M+**、**Gemma 3 27B IT**、**Mistral Small 3.1 24B+**）で十分に自動実行可能です。

---

## 動作確認済みハードウェア・ソフトウェア環境

| 項目 | テスト済みバージョン / 仕様 |
| :--- | :--- |
| **GPU（グラフィックカード）** | **AMD Radeon AI PRO R9700 (32 GB VRAM)** + 64 GB RAM *(8 GB VRAM 以上の NVIDIA CUDA / AMD ROCm GPU に対応)* |
| **OS** | Ubuntu `26.04.1 LTS` (Linux Kernel `7.0.0-44-generic`, x86_64) |
| **ComfyUI（必須）** | **ComfyUI `v0.46.0`** (`comfyui-frontend-package 1.59.6`, Headless API モード) |
| **Python（CLI オーケストレーター）** | **`Python 3.14.4`** でテスト済み *(標準ライブラリのみ使用 — **`Python >= 3.10`** 互換)* |
| **Python + PyTorch（ComfyUI 内部）** | **`Python 3.12.3`**, **`PyTorch 2.15.0+rocm10.2.0`** (HIP/ROCm `7.17` / CUDA 12.x 互換) |
| **動画処理・アップスケール** | **`FFmpeg 8.0.1`** + 任意で `realesrgan-ncnn-vulkan` (`realesr-animevideov3`) |

---

## 主な特徴

1. **ゼロ・ドリフト設計（`Master Reference Pack` + `Bible Lock`）：** アニメーション生成前にキャラクター設定画（RGBA レイヤー付き）、無人背景プレート、小道具を生成・固定します。
2. **レンダリング前の高精度「声×俳優」リップシンク紐付け（`AudioVAE` + `F0 基本周波数` + `MFCC`）：** 環境音、背景のテレビ音声、電話越しの相手の声、ナレーションによる誤った口パクを防止し、正しい話者のみ口を動かします。
3. **納品前の2段階自動 QC・修復（`tools/final_pre_delivery_qc_and_repair.py`）：** ステップ1でキャラクターや小道具の重複・参照ズレを修復し、ステップ2で `AudioVAE` により話者リップシンクをインプレース修復します。
4. **GPU VRAM 自動判定（`8 GB / 16 GB / 20 GB / 32 GB VRAM`）：** 不要なモデルの強制ダウンロードを行わずに最適なワークフローを選択します。
5. **AI エージェントのトークン節約（`tools/run_quiet_and_wakeup.py`）：** ComfyUI キュー待機中のトークン消費は **0** で、完了時に `[WAKEUP_SUMMARY]` でエージェントを再開させます。

---

## 📦 Hugging Face からダウンロードが必要なモデル

お使いの GPU VRAM に対応するモデルのみをダウンロードし、`ComfyUI/models/` 配下に配置してください（CLI コマンドは [`install/MODELS_MANIFEST.md`](../../install/MODELS_MANIFEST.md) 参照）：

| モデルファイル | Hugging Face 取得元 | `ComfyUI/models/` 配置先 | 対応プロファイル |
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

## クイックスタート

```bash
cp .env.example .env
bash install/check_environment.sh
cp /path/to/movie.mp4 Input/
```
[`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md) を使って AI エージェントから実行するか、メイン README の CLI 手順で実行してください。

## ライセンス

**MIT ライセンス** の下で公開されています — 詳細は [LICENSE](../../LICENSE) をご覧ください。
