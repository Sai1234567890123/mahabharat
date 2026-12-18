# Compositor's order of work (study 046) mapped to our steps 10-11

| # | Video step | Ours |
|---|---|---|
| 1 | Reference for the key shot; later shots match it | Key frames from step 3 (sai's Krita paintovers) are the look reference for each scene |
| 2 | Gather elements: plate, roto, clean plate, CG passes, stock elements | PLATE / CHAR / FX layers from `aov_photo_stack.py`; 2D FX from `studio/fx/` |
| 3 | Technical prep: reformat, retime, denoise | Cycles denoise or EEVEE; same resolution and fps for every layer (24 fps) |
| 4 | Block in fast, then refine | First comp at 960x540 on 24 frames |
| 5 | AOVs and Cryptomatte for control | Relight from passes (studies 038, 040); Cryptomatte for per-object grades |
| 6 | Project mattes on cards / geometry | Step 6 painted mattes projected on blockout |
| 7 | Magic sauce: bloom, halation, aberration, lens dirt, grain, DOF | Step 11 list; glow only on energy, sun and fire (bible) |
| 8 | Dailies, notes, iterate | sai reviews `selects/`; notes go in the PR, not in chat |
| 9 | AI tools only for first-pass mattes | Allowed for roto masks on our own renders; never feed film frames to a model |
