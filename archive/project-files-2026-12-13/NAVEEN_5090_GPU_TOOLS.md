# GPU tools for Naveen's RTX 5090 PC

These need 24 to 32 GB of VRAM, so they run on Naveen's 5090, not on sai's laptop.
Nothing here has been installed yet. Naveen installs them himself.

## 1. ComfyUI (base for Wan and LTX)

- Get the ComfyUI Desktop installer for Windows (NVIDIA), or the portable zip, from
  https://www.comfy.org/download or https://github.com/comfyanonymous/ComfyUI/releases
- Use a recent NVIDIA driver with CUDA 12.8+ support (needed for RTX 50-series).
- Keep models on a big non-OneDrive drive (each model is 10 to 40 GB).
- Install ComfyUI-Manager (built into Desktop) to fetch custom nodes.

## 2. Wan 2.2 + VACE (Apache 2.0, free for commercial use)

- Follow the official ComfyUI tutorial:
  https://docs.comfy.org/tutorials/video/wan/wan2-2-animate
- Load the Wan 2.2 workflow templates from ComfyUI's Template browser; it lists the
  exact model files (diffusion model, text encoder, VAE) and folders.
- Use VACE / Animate so our Blender depth or pose renders drive each shot.

## 3. LTX-2.5 (Lightricks, open weights, free under $10M revenue)

- Model card: https://huggingface.co/Lightricks/LTX-2.5 (lists 32 GB VRAM as minimum,
  so close other GPU apps first).
- Use the LTX ComfyUI nodes/templates linked from that card. Good for long sky and
  water shots with several key frames.

## 4. TRELLIS.2-4B (Microsoft, MIT licence)

- https://huggingface.co/microsoft/trellis.2-4b (needs 24 GB+ VRAM; tested on Linux, CUDA 12.4).
- On Windows use WSL2 (Ubuntu) with the NVIDIA CUDA-on-WSL driver, or a community
  Windows fork. Output is PBR GLB, which imports straight into Blender 5.3.

## First test (NEXT_TASKS task 10)

Render shots A03, A09 and A22 from our own Blender renders through Wan 2.2 + VACE,
and one sky/water shot through LTX-2.5.

## Do not install (licence)

GVHMR, WHAM, 4D-Humans and TRAM use SMPL body models, which forbid commercial use.
