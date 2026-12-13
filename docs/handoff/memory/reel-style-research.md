---
name: reel-style-research
description: 330-reel style research (Antigravity agent) on main in studio/refs/library; where frames live; style reference sheet
---

Antigravity (Gemini) agent on sai's PC finished the reel study (commits 2355928, 2ae284c, on origin/main by 10 Dec 2026).
- Repo: studio/refs/library/ = 01_references (429 rows: 330 analysed, 93 pending, 6 skip), 02_analysis_cards (330), 03_concepts (392 CON-xxxx), 04_shots (62, EP01 teaser), 05_assets (24), 06_tag_dictionary, 07_deep_style_matrix (330: art cluster, animation cluster, demo usefulness 1-5, Blender/UE5 tasks), 08_concept_to_real_asset_map (392), 09_ue5_concept_frames_index (392), MASTER_STYLE_BIBLE_AND_DEMO_PLAN.md, REF-0001..0031 analyses, STAGE2 batches, triage csvs. Render script studio/tools/blender/render_all_392_concept_frames.py.
- Copy of the whole library: /mnt/project-files/style-reference/research/.
- Art clusters: 3D lookdev/UE5 115, 2D anime/cel 98, photoreal AI 38, painterly/Arcane 36, live-action 27, experimental 16. Demo usefulness: 96 at 5/5, 110 at 4/5.
- Images NOT in git: 392 concept frames (our own EEVEE renders, ~540 MB) in C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\work\concept_frames; 330 contact sheets + 32,010 reel frames in work/contact_sheets, work/ref_frames; 35 study_reels screenshots; 89 in MAHABHARATA_STUDIO\02_PERMITTED_SCREENSHOTS. PC checkout there is on hastinapur-asset-images, 233 commits behind main.
- Rule: third-party reel frames never committed (still holds). Viewing: sai said on 2026-12-11 that Claude MAY look at the original reel frames/contact sheets to compare rebuilds ("antigravity is seeing original"), research use only; keep them out of git and out of published pages.
- Concept rebuild thread (Dec 2026): cloud Blender (pip bpy 5.3.1, Cycles CPU) rebuilds of the 392 concepts; originals copied via RC to "claude projects\concept-rebuild-originals" (concept_frames 960px jpg, contact_sheets). Antigravity runs its own blender_factory (722 targets, GCS + L4 VM) in parallel.
- Style reference sheet: private artifact https://claude.ai/artifact/EAwgqJZmvPntKko6UC9WdF (slug 6aaa32cc-5ded-43f8-8f5d-72600527a35a), built 10 Dec 2026 from /mnt/project-files/style-reference/ (build_ref_sheet.py; site/). v1 has research only, 0 frames: PC bridge was down.
- PC-only copy: style-reference-local.zip (index + data.js + make_local_sheet.py) unzips to "claude projects\style-reference"; the script makes frames\CON-*.jpg (960px) and local_config.js (contact sheets + screenshots by file:// path). Once frames exist there, stage them and republish the artifact with frames/ (2 publish_files calls, <=256 files each).
