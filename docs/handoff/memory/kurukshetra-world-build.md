---
name: kurukshetra-world-build
description: Kurukshetra world build state; since 2026-11-13 hero battle models are scripted in Blender (no cloud) in world/kurukshetra/hero, Unreal import pending
metadata:
  type: project
  modified: 2026-11-13T20:28:07.681Z
---

On 2026-11-01 sai said Hastinapur is done and asked to build the next world with the same method (world/ASSEMBLY_METHOD.md). Kurukshetra is bible priority 1. Plan and K01–K08 prompts: /mnt/project-files/kurukshetra. Unreal level L_Kurukshetra, labels KRKP_/KRK3D_, /Game/Kurukshetra/. Wide view scored 27, 35–37, 40 against a 60 target (flat ground, rigid troop strips, no hero chariots).

On 2026-11-13 sai asked to "generate 3d assets for C:\Users\dharm\Downloads\conceptartmahabharat using blender and unreal engine", target a Baahubali Eternal War style battle. With the cloud allowance used up at that time ([[azure-credits-switch]]) the route is now scripted Blender models, free:
- Repo branch `claude/project-thread-5yca0e`, PR #5, folder `world/kurukshetra/hero` (`python build_hero.py <out>` with pip `bpy`). 14 models: krk_arjuna_chariot, krk_bhishma_chariot, krk_duryodhana_chariot, krk_rank_chariot(_red), krk_ape_banner, krk_pandava_archer(_b), krk_kaurava_soldier(_b), krk_war_tent(_red), krk_war_drum_cart, krk_chariot_wreck.
- Batch 2 (same day, after sai said "build next concept art"): krk_war_elephant(_red), krk_horse_white, krk_horse_team(_dark), krk_kaurava_cavalry, krk_pandava_cavalry, krk_conch, krk_gada, krk_great_bow, krk_arrow_cluster; rank chariots got crews. 25 models total; the layout no longer needs any TRELLIS mesh. New check camera KRK_CAM_Battle.
- FBX, .blend, check renders, contact sheets (v1, v2_batch2), previews and kurukshetra_hero_models_v2.zip for the PC: /mnt/project-files/kurukshetra/hero.
- Battle concept paintings covered so far: 6, 24, 33, 34, 35, 40, 42, 46. Not yet built from sai's 53 paintings: hero characters (5, 13, 28, 37, 46), burning city 25, Dwarka 8/41/55, Indraprastha gardens 30/49, Vrindavan night 17/19/20, palace interiors 31/32/38/50/53, forest 7/47/48, mountains 29, Vishvarupa 22/23/39.
- 2026-11-14: imported into Unreal on the PC (Blender 5.2.2 there, hero_out and kit rebuilt in C:\Users\dharm\krk_build). L_Kurukshetra rebuilt with all 49,551 instances, no script fixes needed; editor had almost no free RAM. Screenshots ue_v6_* in the PC checks folder, repo `world/kurukshetra/checks`, and /mnt/project-files/kurukshetra/hero/unreal_v6. My scores for v6: Battle 50, HeroChariot 52, Bhishma 50, Wide 38 (target 60).
- Ground: the kit terrain sits 1 to 3 m above Z=0; `layout.py` follows `terrain_heights.json` (written by `build_kit.py`), verified in Unreal within 1 cm against mesh vertices. Line traces on the Nanite terrain hit a coarse fallback and read up to 2 m wrong, so do not use them to check ground contact.
- Lighting v5/v6: sun pitch -27, yaw 18, skylight 2.2, hero metals capped at metallic 0.7 (sun straight behind the Kaurava host made everything a black silhouette).
- Models have flat colour slots only, no textures or UVs. My own scores: chariots 55–62, props about 50, soldiers 38 (crowd distance only). Scores are self-scored, not Gemini.

Still owed to sai: a texture and material detail pass, a better wide camera, the hero camera pulled back; the concept-art approval step from 1 Nov was never delivered; other worlds from the remaining concept images.

**Why:** pilot "The First Conch" ([[pilot-first-conch-preproduction]]) is set on this field.
**How to apply:** No billed step without sai's go and a cost estimate (10-cost-and-safety-rules.md). PC has 7.5 GB RAM and a 4 GB GTX 1650: if 40,000 hero soldiers are too heavy, use `layout.py --soldiers proxy`. Don't close Antigravity on the PC.
