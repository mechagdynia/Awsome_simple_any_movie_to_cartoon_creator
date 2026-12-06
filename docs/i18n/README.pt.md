<div align="right">

**🌐 Language:** [English](../../README.md) | [Polski](README.pl.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | **Português** | [বাংলা](README.bn.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md)

</div>

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)

Pipeline universal de animação por IA sem perda de consistência (**ComfyUI Headless + FFmpeg + Whisper ASR + RealESRGAN**) que converte qualquer filme ou trailer na pasta `Input/` em uma animação 1080p consistente no estilo visual escolhido (ex.: *recortes de papel 2D estilo South Park*, *Anime*, *Claymation*, *Quadrinhos Noir*), salvando o arquivo final em `Output/`.

> **Pré-requisito obrigatório:** É necessário ter o **ComfyUI instalado e em execução** (localmente ou via Docker com API HTTP ativa, padrão `http://127.0.0.1:8188`, configurável via `.env`) e o **FFmpeg** instalado.

---

## 🎬 Vídeo de Demonstração (Resultado bruto de passagem única)

[![Demo Video](https://img.youtube.com/vi/ppiYHcLp-mY/maxresdefault.jpg)](https://youtu.be/ppiYHcLp-mY)

- **Assista no YouTube:** https://youtu.be/ppiYHcLp-mY
- **Sem edição manual:** Este vídeo **não foi retocado nem editado manualmente** — é o resultado direto após **uma única execução automática** do programa.

---

## 🤖 Requisitos de Inteligência do Agente de IA (Nuvem e Modelos Locais)

- **Modelos testados:** Testado de ponta a ponta no **Gemini 4 Carbon (Medium)** e **GPT 6.2 Sol (High)**.
- **Inteligência mínima para Agente IA Local:** Um **modelo local multimodal (Visão + Tool-Calling) na faixa de 24B–32B parâmetros** é suficiente — ex.: **Qwen3-VL-30B / Qwen3.8-27B (Q4_K_M+)**, **Gemma 3 27B IT** ou **Mistral Small 3.1 24B+**.

---

## Ambiente de Hardware e Software Testado

| Componente | Versão / Especificação Testada |
| :--- | :--- |
| **Placa de Vídeo (GPU)** | **AMD Radeon AI PRO R9700 (32 GB VRAM)** + 64 GB RAM *(suporte a GPUs NVIDIA CUDA e AMD ROCm a partir de 8 GB VRAM)* |
| **Sistema Operacional** | Ubuntu `26.04.1 LTS` (Linux Kernel `7.0.0-44-generic`, x86_64) |
| **ComfyUI (Obrigatório)** | **ComfyUI `v0.46.0`** (`comfyui-frontend-package 1.59.6`, modo Headless API) |
| **Python (Orquestrador CLI)** | Testado em **`Python 3.14.4`** *(100% biblioteca padrão — compatível com **`Python >= 3.10`**)* |
| **Python + PyTorch (no ComfyUI)** | **`Python 3.12.3`**, **`PyTorch 2.15.0+rocm10.2.0`** (HIP/ROCm `7.17`; compatível com CUDA 12.x) |
| **Vídeo e Upscaling** | **`FFmpeg 8.0.1`** + opcional `realesrgan-ncnn-vulkan` (`realesr-animevideov3`) |

---

## Principais Recursos

1. **Zero Drift Visual (`Master Reference Pack` + `Bible Lock`):** Gera e trava folhas de personagens (com camadas PNG RGBA), cenários vazios e objetos antes de animar.
2. **Mapeamento Voz-Ator Pré-Renderização (`AudioVAE` + `F0 Pitch` + `MFCC`):** Elimina movimentos labiais falsos causados por ruído ambiente, TV ao fundo, voz ao telefone ou narração em off, vinculando o timbre correto a cada ator desde a primeira passagem.
3. **Controle de Qualidade e Reparo em 2 Etapas antes da Entrega (`tools/final_pre_delivery_qc_and_repair.py`):** Etapa 1 corrige personagens/objetos duplicados; Etapa 2 corrige o lip-sync do ator via `AudioVAE`.
4. **Detecção Automática de GPU (`8 GB / 16 GB / 20 GB / 32 GB VRAM`):** Escolhe o workflow ideal sem downloads forçados de modelos.
5. **Economia de Tokens (`tools/run_quiet_and_wakeup.py`):** Gasta **0 tokens** enquanto aguarda a fila do ComfyUI e acorda o agente com `[WAKEUP_SUMMARY]`.

---

## Início Rápido

```bash
cp .env.example .env
bash install/check_environment.sh
cp /caminho/do/filme.mp4 Input/
```
Execute com um agente de IA usando [`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md) ou via CLI.

## Licença

Distribuído sob a **Licença MIT** — veja [LICENSE](../../LICENSE).
