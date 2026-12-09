# Third-party components

This repository contains **no model weights**. You download models from their official sources and they stay under their own licenses. The licenses below are as printed on the model/repo pages when checked (2026-12-09); they have **not** been legally reviewed. Read each license before use or redistribution.

| Component | Used for | Source | License as stated |
|---|---|---|---|
| ComfyUI | Runtime | https://github.com/comfyanonymous/ComfyUI | GPL-3.0 |
| FLUX.3 Image Klein (INT8, Qwen3-VL-4B encoder, VAE) | Santa portrait | https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy | FLUX Kommunity License v1.0; **gated**. Non-commercial use free; commercial use needs a license from Black Forest Labs, except for Qualifying Users (under US$5M annual revenue incl. affiliates) who meet the license conditions |
| VoxCPM2 | Voice (text-described voice design) | https://huggingface.co/openbmb/VoxCPM2 | Apache-2.0 |
| ComfyUI-VoxCPM (node) | Voice node | https://github.com/wildminder/ComfyUI-VoxCPM | Apache-2.0 |
| LongCat-Video-Avatar 1.6 (W6A8 build) | Lip-synced video | https://huggingface.co/PedroMarinhoDev/LongCat-Video-Avatar-1.6-ComfyUI (from Meituan LongCat) | MIT (weights) |
| ComfyUI-LongCat-Avatar (node) | Video node | https://github.com/PedroMarinhoDev/ComfyUI-LongCat-Avatar | GPL-3.0 |
| UMT5-XXL, Wan 2.1 VAE, Whisper encoder (repackaged) | Video support models | https://huggingface.co/Comfy-Org | see each repo |
| FFmpeg | Video container/codec | https://ffmpeg.org | LGPL/GPL |

The demo video and portrait in `docs/assets/` were generated with the models above and are subject to their licenses (notably FLUX.3 Klein's).
