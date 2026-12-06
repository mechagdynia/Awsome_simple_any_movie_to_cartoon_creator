<div align="right">

**🌐 Language:** [English](../../README.md) | [Polski](README.pl.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português](README.pt.md) | [বাংলা](README.bn.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | **Français**

</div>

# Awsome_simple_any_movie_to_cartoon_creator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)

Pipeline universel d'animation IA sans dérive visuelle (**ComfyUI Headless + FFmpeg + Whisper ASR + RealESRGAN**) convertissant tout film ou bande-annonce placé dans `Input/` en une animation 1080p cohérente dans le style artistique choisi (ex. : *papier découpé 2D façon South Park*, *Anime années 90*, *Claymation*, *BD Noir*), avec export final dans `Output/`.

> **Prérequis indispensable :** Vous devez avoir **ComfyUI installé et en cours d'exécution** (en local ou via Docker avec l'API HTTP activée, par défaut `http://127.0.0.1:8188` — configurable dans `.env`) ainsi que **FFmpeg**.

---

## Environnement matériel et logiciel testé

| Composant | Version / Spécification testée |
| :--- | :--- |
| **Carte graphique (GPU)** | **AMD Radeon AI PRO R9700 (32 Go VRAM)** + 64 Go RAM *(compatible NVIDIA CUDA et AMD ROCm dès 8 Go de VRAM)* |
| **Système d'exploitation** | Ubuntu `26.04.1 LTS` (Linux Kernel `7.0.0-44-generic`, x86_64) |
| **ComfyUI (Requis)** | **ComfyUI `v0.46.0`** (`comfyui-frontend-package 1.59.6`, mode API Headless) |
| **Python (Orchestrateur CLI)** | Testé sous **`Python 3.14.4`** *(100 % bibliothèque standard — compatible **`Python >= 3.10`**)* |
| **Python + PyTorch (dans ComfyUI)** | **`Python 3.12.3`**, **`PyTorch 2.15.0+rocm10.2.0`** (HIP/ROCm `7.17` ; compatible CUDA 12.x) |
| **Vidéo et Upscaling** | **`FFmpeg 8.0.1`** + en option `realesrgan-ncnn-vulkan` (`realesr-animevideov3`) |

---

## Fonctionnalités clés

1. **Zéro dérive visuelle (`Master Reference Pack` + `Bible Lock`) :** Génère et verrouille les planches de personnages (avec calques PNG RGBA), décors vides et accessoires avant toute animation.
2. **Association précise Voix-Acteur AVANT le rendu (`AudioVAE` + `F0 Pitch` + `MFCC`) :** Élimine les mouvements de lèvres parasites causés par les bruits ambiants, la télévision en arrière-plan, la voix d'un interlocuteur au téléphone ou une voix off, et associe chaque réplique au bon acteur dès le premier rendu.
3. **Contrôle qualité et réparation automatique en 2 étapes avant livraison (`tools/final_pre_delivery_qc_and_repair.py`) :** Étape 1 corrige les personnages/objets dupliqués ; Étape 2 corrige le lip-sync de l'acteur via `AudioVAE`.
4. **Détection automatique du GPU (`8 Go / 16 Go / 20 Go / 32 Go VRAM`) :** Sélectionne le workflow adapté sans téléchargement forcé de modèles.
5. **Économie de tokens IA (`tools/run_quiet_and_wakeup.py`) :** Consomme **0 token** pendant la file d'attente ComfyUI et réveille l'agent via `[WAKEUP_SUMMARY]`.

---

## Démarrage rapide

```bash
cp .env.example .env
bash install/check_environment.sh
cp /chemin/vers/film.mp4 Input/
```
Lancez ensuite le pipeline avec un agent IA via [`SYSTEM_PROMPT.md`](../../SYSTEM_PROMPT.md) ou en ligne de commande.

## Licence

Publié sous **licence MIT** — voir le fichier [LICENSE](../../LICENSE).
