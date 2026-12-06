<div align="right">

**🌐 Language:** **English** | [Polski](docs/i18n/FAQ.pl.md)

</div>

# FAQ — Frequently Asked Questions

### 1. Why do AI animated characters move their mouths to background noise, TVs, or telephone voices, and how does this repo fix it?
Joint video-audio diffusion models (like `MiniMax-H3 Ref2VA`) tend to hallucinate lip movements whenever a face is visible or off-screen sound occurs — such as a caller on the other end of a phone line, a television playing in the background, song vocals, or narrator voiceover.

This pipeline solves it in two places:
1. **Before rendering (`tools/transcribe_and_build_lipsync_map.py`):** Runs word-level Whisper ASR + fundamental frequency `F0` pitch gender detection + solo actor voice-print MFCC matching, classifying every shot into `on_screen_speech` (exact speaker bound via `AudioVAE` + `MiniMaxH3AddGuide`), `off_screen_voice` (mouth locked closed), or `no_speech_ambient` (silent audio anchor).
2. **Before final delivery (`tools/final_pre_delivery_qc_and_repair.py`):** Runs a two-step audit and automated ComfyUI repair pass fixing both duplicate/reference anomalies (Step 1) and any remaining wrong-actor lip-sync (Step 2).

---

### 2. Does the repository force-download models for all 4 GPU tiers (8/16/20/32 GB)?
**No.** `tools/detect_gpu_and_select_workflow.py` detects your GPU VRAM, assigns the single matching profile (`8gb`, `16gb`, `20gb`, or `32gb`), and only checks whether the weights required for **your** tier exist locally.

---

### 3. Is 8 GB or 16 GB VRAM enough to produce 1080p output?
**Yes.** On 8 GB and 16 GB cards, diffusion runs at a memory-safe base resolution (`480×272` or `512×288`) in shorter frame windows (`22` or `39` frames), and every frame is upscaled via `realesrgan-ncnn-vulkan` (`realesr-animevideov3`) + FFmpeg `lanczos` to crisp `1920×1080`.

---

### 4. How do I prevent OOM errors when switching between the text encoder and video UNET?
1. Start ComfyUI with `--cache-none` (and on AMD ROCm add `--disable-dynamic-vram --reserve-vram 2` plus `PYTORCH_ALLOC_CONF=garbage_collection_threshold:0.8,max_split_size_mb:512` — see `install/comfyui_compose.example.yaml`).
2. On 32 GB GPUs, `workflow_32gb_vram.json` uses the quantized `NVFP4-AWQ` encoder (~15 GB instead of 26 GB) and `CreateList` → `GetItemFromList` stage barriers so 15 shots encode, sample, and decode in one model load.

---

### 5. Do I need ComfyUI installed beforehand?
**Yes.** ComfyUI (`>= v0.40`, tested on `v0.46.0`) must be installed and running locally or in Docker with its HTTP API accessible.
