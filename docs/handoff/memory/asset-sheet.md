---
name: asset-sheet
description: master asset sheet page (all assets with images, filters, CSV); how to rebuild and what is pending
---

2026-12-10, asked by sai: one visual sheet of every asset (have, picked, planned), target 9,000+.
- Page: https://claude.ai/artifact/84Cn25hu98Ctn7pTTUduTh (slug 39227592-1e2f-41cb-a536-51d1bc5dcdec). sai made it PUBLIC on 2026-12-10: republish with shared_live=public + artifact_title. Files in /mnt/project-files/asset-sheet/ (index.html, data.json, atlas/, asset_sheet.csv, build_sheet.py).
- v2 (10 Dec): 10,143 assets in 8,644 tiles, 5,423 with pictures. Unreal items counted per mesh/FX/anim/map/pictured material from ue_inventory.csv (textures not counted; Fab/Megascans in UE skipped as duplicates).
- Thumbnails: on sai's PC, "claude projects\asset-thumbs" + asset-thumbs.zip, made by tools/asset_catalogue/fetch_thumbs.py (clone in "claude projects\asset-sheet-repo", branch claude/project-thread-58uc6h). Rebuild: stage the zip, unzip, `build_sheet.py OUT --thumbs DIR`, republish. device_stage_files works once "claude projects" folder is granted and no RC session runs.
- Megascans: 1,023 bucket assets have colour swatches only (a real picture needs a paid re-download, [cost details removed], not approved). sai approved (10 Dec) the import loop saving thumb.jpg per asset from batch 25 on (backup of old script: install_megascans_batch.before-thumbs-2026-12-10.ps1). Retryable skip: line `<id>\t<batch>\tskipped-manual` in megascans_state\batches_done.txt.
- PR #36 (scripts) was closed unmerged by sai on 10 Dec; branch still holds the code. Don't reopen unless asked.
- Planned tiles carry Nano Banana 3 prompts for sai's Gemini app.
