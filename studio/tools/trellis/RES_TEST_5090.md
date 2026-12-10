# Higher-resolution image-to-3D on the RTX 5090 (research and test plan, 9 Dec 2026)

sai asked: we failed at 1536, can TRELLIS.2 or another model make "2K" models, which model is best for Naveen's
workstation, and test it on the concept-art images that failed. Nothing here has run on the 5090 yet. Every step is free
(no cloud GPU) and Naveen runs it himself when he is ready.

## What actually failed on the L4 (22 Nov 2026)

From `studio/cast/karna/model/trellis_out/batch_web.log`:

| image | 1536 result | where it broke |
|---|---|---|
| `karna_web_head` | out of memory | generation was fine (peak 12.65 GB), then remesh made about 41.8 M faces and CuMesh simplify ran out of memory on the 24 GB L4 |
| `krishna_web_head` | out of memory | same: generation peak 12.79 GB, remesh about 42.4 M faces, CuMesh simplify out of memory |
| `karna_chariot` | never ran | spot VM preempted, then no L4 capacity in us-central1-a (27 Nov) |
| `arjuna_chariot` | never ran | sheet painted 28 Nov, no cut-out until now (`trellis_in/arjuna_chariot.png` made 9 Dec, free) |

So the 1536 failure was the clean-up step after generation, not the generator. The bodies at 1536 worked (6 to 17 M faces
after remesh). Heads and crowns are dense in fine detail, so they make far more surface. Both heads were redone at 1024.

## Can anything make "2K" models?

- **TRELLIS.2 tops out at 1536.** Its pipeline offers `512`, `1024`, `1024_cascade` and `1536_cascade` only, and the model
  card lists 512 to 1536 voxel grids. There is no official 2048 setting. Its textures already go to 4096 x 4096 (we use 4K).
- With the stock token cap (49,152), `1536_cascade` also quietly steps down (1408, 1280...) on very detailed objects,
  so some of our "1536" runs may not have been full 1536. The new test logs the grid that really ran.
- The code lets the cascade be pointed at 2048 (`2048x` tier in the test). Microsoft does not support it and the models
  were trained up to 1536, so it may add nothing, add artefacts, or run out of memory. It is in the test only to settle the
  question on real hardware.
- No open model I could find generates textured meshes above 1536 today. Hi3D 1.0 (open since 23 Oct 2026) refines
  geometry up to 1536 too, has no textures, and was only validated on a 96 GB GPU with CUDA 12.0 to 12.5 and torch 2.5,
  which has no RTX 5090 support. UltraShape 1.0 and Direct3D-S2 are geometry-only research releases. Tencent's newest
  Hy3D 3.x (3.6 announced 30 Nov 2026) is offered through Tencent Cloud; I could not confirm open weights.

## Recommendation for the 5090: stay on TRELLIS.2-4B

| model | max grid | textures | VRAM (official) | licence | fit for us |
|---|---|---|---|---|---|
| **TRELLIS.2-4B** (Microsoft) | 1536 | yes, up to 4K | 24 GB+ | MIT, commercial use fine | **best**: highest grid with textures, already in our pipeline, 32 GB gives room for the step that failed |
| Hunyuan3D 2.1 (Tencent) | lower than TRELLIS.2 1536 (not stated as a grid) | yes, PBR | 10 GB shape, 21 GB texture, 29 GB both | Tencent community licence; excludes EU, UK, South Korea (India is fine); conditions above large user counts | second choice, only if TRELLIS.2 heads still disappoint |
| Hi3D 1.0 | 1536 refine | no | validated on 96 GB only | Hi3D licence, commercial allowed under 200k MAU / $1M monthly revenue, "Powered by Hi3D" credit | not now: no textures, no 5090 build |

Why TRELLIS.2: it is the only open model with textures at 1536, MIT licence, and our failures came from the 24 GB card in
post-processing, which the 32 GB card plus a remesh-off fallback should fix. Whether 32 GB is enough for the 42 M-face
remesh is **not verified**; the test measures it.

## The test (`run_res_test.sh`)

Four images x four tiers, each job in a fresh process, 40-minute limit per job, never shuts the PC down:

| tier | setting | question it answers |
|---|---|---|
| `1024` | `1024_cascade` | baseline, known to work |
| `1536` | `1536_cascade`, stock token cap | does the exact L4 failure pass on 32 GB? |
| `1536full` | `1536_cascade`, token cap lifted | real 1536 on every object: how much more detail and memory? |
| `2048x` | cascade aimed at 2048 (unsupported) | is "2K" possible at all, and does it look better? |

Post-processing runs with remesh on (as before); if CuMesh runs out of memory, the same mesh is retried with remesh off.
Each job logs: grid that really ran, tokens, generate seconds, torch peak GB, whole-card peak GB (nvidia-smi), remesh on/off,
GLB size. Output: `~/trellis_out/res_test/` (GLBs, `results.jsonl`, `summary.md`, `run.log`). Rough time: 2 to 3 hours for
all 16 jobs (the L4 needed about 2 min per 1024 head and 5 to 6 min per 1536 head; the 5090 should be faster).

## Steps for Naveen (WSL2 on the 5090)

1. Windows: update the NVIDIA driver; in PowerShell `wsl --install -d Ubuntu-24.04` (or `wsl --update` if WSL is there).
2. In Ubuntu: clone the repo on the Linux side (faster than `/mnt/c`):
   `git clone https://github.com/Sai1234567890123/mahabharat ~/mahabharat && cd ~/mahabharat && git checkout claude/project-thread-cnkqm2`
3. `bash studio/tools/trellis/install_trellis2_wsl.sh` (about 30 to 60 min, mostly compiling; log `~/trellis_install.log`).
4. Accept the DINOv3 licence on huggingface.co with your own account, then `conda activate trellis2 && hf auth login`
   in your own terminal. Never paste the token into the chat.
5. First, a 5-minute smoke test: `TIERS=1024 IMAGES=karna_web_head bash studio/tools/trellis/run_res_test.sh`
6. Then the full test: `bash studio/tools/trellis/run_res_test.sh` (close games and other GPU apps first).
7. Send back `~/trellis_out/res_test/summary.md` and `run.log`, and copy the GLBs to Windows
   (`cp -r ~/trellis_out/res_test /mnt/c/dev/res_test`). Turntables and the side-by-side review get made from those.

If step 3 fails, stop and post the last 30 lines of `~/trellis_install.log`. Do not run `run_chariot.sh` or `run_web.sh`
locally: their first line is `sudo shutdown -h`.

## Not verified

- Nothing has run on an RTX 5090 yet: the install script and the VRAM headroom for the 42 M-face remesh are untested.
- That the `cu128` PyTorch index currently has an `xformers` wheel matching the newest torch (if not, the script stops at
  step 3 and we pin a matching pair).
- Whether `2048x` gives more real detail than `1536full`.
- Hunyuan3D 2.1's effective grid, and whether Hy3D 3.x weights are open.

## Sources

- TRELLIS.2 model card (resolutions 512 to 1536, 24 GB, MIT): https://huggingface.co/microsoft/TRELLIS.2-4B/blob/main/README.md
- TRELLIS.2 code (pipeline types, token cap, remesh/simplify path): https://github.com/microsoft/TRELLIS.2
- Hunyuan3D 2.1 vs TRELLIS.2 (licence territory, VRAM): https://image3d.io/compare/hunyuan3d-2-1-vs-trellis-2-2026/
- Overview of open image-to-3D models (Apr 2026): https://trellis2.app/blog/best-image-to-3d-models-huggingface
- Hi3D 1.0 (released 23 Oct 2026, licence, 96 GB validation): https://github.com/hi3d-official/Hi3Dv1.0
- UltraShape 1.0 paper: https://arxiv.org/html/2512.21185v1
- Direct3D-S2: https://nju-3dv.github.io/projects/Direct3D-S2/
- Hy3D 3.6 announcement (cloud): https://www.webull.com/news/16011773957972992
- RTX 5090 (sm_120) PyTorch and the xformers trap: https://dev.to/madcoolseed/rtx-5090-survival-guide-sm120-cuda-12-and-13-side-by-side-and-the-xformers-trap-25nh
- TRELLIS.2 VRAM tiers (community): https://book.st-hakky.com/en/data-science/trellis2-native-vs-legacy-vram-guide
