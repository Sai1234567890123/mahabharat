---
name: trellis-vm-setup-gotchas
description: Fixes needed when setting up TRELLIS.2 on a fresh GCP L4 VM (compiler, gated DINOv3, einops, transformers 4.57, chunked copy); learned 2026-11-14/15
metadata:
  type: project
  modified: 2026-11-15T10:54:58.230Z
---

On 2026-11-14/15 the first TRELLIS.2 run on the new project (cs-project-07zg2j2c, us-central1-a) needed these fixes. The earlier Hastinapur VM had them already, so they were lost with the old project.

- The Deep Learning VM image has no C++ compiler. Install build-essential before building the GPU extensions (nvdiffrast, nvdiffrec, cumesh, o_voxel, flexgemm), one at a time with logs.
- facebook/dinov3-vitl16-pretrain-lvd1689m is gated. The account must accept the licence, then log in with `hf auth login` on the VM. Sai did this in his own terminal; never paste credentials in chat.
- Missing package: einops (BiRefNet background remover). Install it.
- Setup pulls transformers 5.x, which breaks TRELLIS.2. Pin transformers 4.57.x.
- BiRefNet loaded in half precision crashes against float32 images unless it is loaded in float32.
- The PC to VM link drops long transfers. Copy GLBs in 4 MB pieces with SHA-256 checks.
- Spot VMs can be reclaimed about a minute after creation, and us-central1 L4 stockouts happened on the same day.

Working run: 8 main models at 1024 cascade, remesh off, about 5 to 8 min each on an L4. Peak VRAM 3 to 12 GB.

Results: 8 GLBs on the PC in `C:\Users\dharm\krk_build\trellis_compare\`, previews in the repo at `world/kurukshetra/hero/checks/trellis2/`. Sai merged PR #5 (Kurukshetra world, hero models, these previews, `studio-cut-b/`) into main on 2026-11-15, so new work on branch claude/project-thread-5yca0e must restart from main. VM `krk-trellis-l4` is stopped, not deleted; sai has not yet said keep or delete.

- 2026-11-20 overrun: an on-demand run approved for 45 min ran 3h25m ([cost details removed]) because the stop timer lived on sai's PC, which went to sleep. Every GPU run must set a VM-side deadline first (instance max run duration / termination time, or `sudo shutdown -h +N` inside the VM), never rely only on a PC timer.

**Why:** a fresh project loses the install, so each run repeats these steps.
**How to apply:** Check the list above before the first start. Keep the 45-minute setup limit. The VM disk (kept while the install is useful) has an ongoing daily cost ([cost details removed]).
