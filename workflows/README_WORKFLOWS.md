# Profile Workflowów ComfyUI (`workflows/profiles/`)

Skrypt `tools/detect_gpu_and_select_workflow.py` automatycznie wybiera jeden z 4 profili na podstawie wykrytego VRAM-u karty graficznej:

- `workflow_8gb_vram.json` — karty 8–14 GB VRAM (`480x272`, max `22` klatki/chunk, `batch_size=1`, GGUF Q4 + CPU CLIP).
- `workflow_16gb_vram.json` — karty 15–19 GB VRAM (`512x288`, max `39` klatek/chunk, `batch_size=2`, Stage-Barrier).
- `workflow_20gb_vram.json` — karty 20–29 GB VRAM (`576x320`, max `56` klatek/chunk, `batch_size=6`, Stage-Barrier).
- `workflow_32gb_vram.json` — karty 30 GB+ VRAM (`640x352`, max `90` klatek/chunk, `batch_size=15`, Stage-Barrier Full-VRAM).
