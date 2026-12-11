# Status

A snapshot as of 5 December 2026, with the 11 December update below. The live per-episode table is in [`studio/pipeline.md`](../studio/pipeline.md); keep both in step. The generated numbers for every stream are in [`MASTER_PROGRESS_SHEET.md`](MASTER_PROGRESS_SHEET.md).

## Update, 11 December 2026

- **Episodes.** All 24 episodes of the series plan are specced (`studio/episodes/s1e01_*` to `s7e24_*`): 360 scenes, 1,816 anchor shots, about 466 minutes. Drafts for sai's review. See `studio/episodes/SERIES_PROGRESS_SHEET.md` and the myth register `studio/episodes/CANON_WARNINGS.md`.
- **Cast.** 162 passports (most are new drafts); 4 locked; 5 rigged.
- **Worlds.** First builds of Hastinapur, Mathura, Panchala, the hill kingdoms, the exile camps and the Vishvarupa in `world/unbuilt_worlds/`, plus the Dwaraka water FX in `studio/fx/dwaraka_water/`. The "Not built" list below is now "first build done, not yet in Unreal".
- **Assets.** The India pack: 282 procedural period assets in `studio/assets/india_pack/`. Game-ready chariot, Gandiva and gada in `studio/tools/blender/game_props/`. Megascans: 1,206 of 2,114 picks (reported by sai on 11 Dec).
- **Concept rebuild.** 145 of 722 style-research targets rebuilt in cloud Blender, 119 pass the gate (`studio/tools/blender/concept_rebuild/PROGRESS_SHEET.md`).
- **Production hub.** Seven QA suites, an offline dashboard and the master progress sheet in `tools/studio_hub/`; FreeMoCap retargeting, shot assembly and the 5090 render queue in `studio/tools/moves_automation/`. A fresh QA run on 11 Dec gave 12,556 checks, 261 fail; the committed [`QA_AUDIT_REPORT.md`](QA_AUDIT_REPORT.md) is older until it is regenerated.

## Story and canon

- **Done.** The full Ganguli text and database (`mahabharat-research/`), all 18 parvas annotated.
- **Done.** The series plan: 24 episodes in story order, 7 seasons, about 20 minutes each (`studio/series_plan.md`). It is a draft waiting for sai's review.

## Episodes

| Episode | State |
|---|---|
| Teaser "The Anjalika" (Arjuna vs Karna, returns in ep 21) | Canon locked. A layout animatic with temp sound is built; the timing freeze waits for sai. Heroes built: Arjuna, Karna, Krishna, Shalya. Moves library and A06 volley FX proof done. Voice, final animation and grade not started. |
| S1E01 "The Scribe" | Canon locked. sc01 animatic locked (12 shots); sc02 and sc03 drafted. Hermitage set built for sc01. Draft passports for Vyasa, Ganesha, Brahma, Dushmanta, Shakuntala, Kanwa and the boy Bharata. |
| Pilot "The First Conch" (Oct 2026) | Finished as a concept pilot: 18 concept shots, storyboards, prompt pack, pilot trailer. Kept for reference. |

## Worlds

- **Built.** Kurukshetra battlefield (Blender and Unreal 5.8), Vedic hermitage (Blender), Dwaraka, Indraprastha and Vrindavan (Blender and Unreal 5.8), forest ruins and the asset showcase (Unreal 5.9), and Antigravity's MasterWorld (Unreal 5.9).
- **Not built.** Hastinapur as a full city, Mathura, Panchala, the hill kingdoms, the exile camps, the Vishvarupa.

## Asset catalogue (cloud bucket)

| Source | Stored |
|---|---|
| Megascans | 400 assets in 8 batches of 50; batch 9 was running on 5 Dec (Antigravity). 3 listings are no longer on Fab. |
| Sketchfab | 143 models: 69 heritage scans, 30 furniture, 44 animals |
| Freesound | 1,639 sounds (1,022 CC0, 617 CC-BY) |
| ambientCG | 235 materials |
| Poly Haven | 177 models and HDRIs |
| Smithsonian 3D | 4 |
| Quaternius | 12 animated animals |
| Mixamo | 434 clips |
| Epic Game Animation Sample | 1,879 retargeted animations |

The credits for everything that needs one are in `studio/refs/asset-catalogue/CREDITS.md`: 114 Sketchfab models and 617 sounds.

**Known gaps.**

- No usable jackal, parrot or palanquin on Sketchfab.
- Brass kalash and matka pots are thin.
- 11 more heritage scans are wanted.
- Water FX for Dwaraka sinking is missing.
- About 770 assets are marked "our build" in the catalogue: they have to be modelled by us.

## Open PRs to review

- [#26](https://github.com/Sai1234567890123/mahabharat/pull/26): asset-catalogue work from 4 Dec (Sketchfab picks, credits, Megascans script v2.5).
- The docs and structure PR that adds this file.

## Waiting on sai

- Review the series plan and the shot grades.
- Freeze the teaser animatic timing.
- Record the voices.
- Decide whether to keep the stopped `krk-trellis-l4` GPU disk.
