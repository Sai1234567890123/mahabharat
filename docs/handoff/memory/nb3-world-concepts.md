---
name: nb3-world-concepts
description: Nano Banana 3 world concept prompt pack (22 worlds) and master asset register, Dec 2026
---

2026-12-10: sai (Gemini app) asked for detailed Nano Banana 3 prompts to make concept art for every world, then world build via TRELLIS.2, Blender, Unreal, plus a sheet of all assets (~9,000) with where each is used and pictures.

- Prompt pack: `world/concepts_nb3/NB3_WORLD_CONCEPT_PROMPTS.md` (draft PR #35, branch claude/project-thread-6eo2b5), copy in /mnt/project-files/world-concepts-nb3/. 22 worlds with ids (VYC, KNV, HST, GNG, KSH, ARN, VNV, PNC, KHD, IND, MYS, DWK, KMY, HIM, NSD, SAV, MTS, KRK, CMP, DVL, CSM, VRN), 8 prompts each (W1 wide ... W8 matte layers), style lock, NB3 feature use, concept-to-Unreal steps, asset-sheet prompts. VYC follows the already built riverbank set in world/hermitage (not a cave).
- Master register: `tools/asset_register/build_register.py` -> studio/refs/asset-catalogue/master_register/ (4,892 rows, 11,393 counting Unreal pack .uasset files). Page: https://claude.ai/artifact/MgfmDLL2XyVze8fhbFrygL. World tags are keyword guesses.
- Pictures: real thumbnails for library assets need a Blender batch render from the bucket (PC or 5090); NB3 sheets only for planned assets (~64 sheets of 12). Not started.
