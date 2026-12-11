# Project overview

One read that explains the whole repository: what we are making, how it is made, where each part lives, what state
it is in on 11 December 2026, and what is waiting. Every number below names the file it comes from, so it can be
re-checked. For the folder-by-folder list see [`repo-map.md`](repo-map.md); for the live numbers open
`tools/studio_hub/dashboard.html` or read [`MASTER_PROGRESS_SHEET.md`](MASTER_PROGRESS_SHEET.md).

## 1. What the project is

An animated series retelling the Mahabharata in story order, from Vyasa dictating the epic to Ganesha through
Gandhari's curse on Krishna. The only canon source is Kisari Mohan Ganguli's public-domain English translation.

- **Format.** 24 episodes of about 20 minutes in 7 seasons ([`studio/series_plan.md`](../studio/series_plan.md), still a draft for sai's review). Each scene is released as a Short or Reel as soon as it is done; the full episode follows.
- **First release.** The teaser "The Anjalika", a 90-second Arjuna vs Karna duel (22 shots). It returns inside S6E21. The first episode proper is S1E01 "The Scribe".
- **Look.** Painted, oil-textured surfaces on stylised 3D characters, with hand-drawn 2D energy FX and graphic impact frames. Characters follow sai's own concept paintings in `studio/refs/concept/`. Rules, palette and never-list: [`studio/bible.md`](../studio/bible.md).
- **How it is made.** Hand-animated 3D in Blender 5.3, environments in Blender and Unreal Engine 5.8, finals rendered in EEVEE. Open-source image-to-video is used only for wides, crowds, sky and water (decision A, 9 Dec 2026).
- **Money.** The series may be monetised, so every outside asset must allow commercial use, and nothing paid happens without sai's own go naming the command, the folder and the cost.

## 2. How the project got here

| When | Era | What it left in the repo |
|---|---|---|
| Oct 2026 | AI-video trailer pilot "The First Conch" (Claude + Antigravity) | `preproduction/`, `trailer-analysis/`, `archive/ai-trailer-2026-10/`, `AGENT_COMMUNICATION.md` |
| Early Nov | Kurukshetra world and first TRELLIS.2 3D models | `world/kurukshetra/` |
| 16 Nov | AI video dropped (Veo could not be directed); switch to hand-animated 3D | `studio/` (bible, passports, rigs, moves library, 12-step pipeline) |
| Late Nov to early Dec | Free, licence-checked asset library in a cloud bucket; Instagram reference library | `tools/asset_catalogue/`, `studio/refs/` |
| 5 Dec | Repo reorganised; docs set written | `docs/`, `archive/` |
| 9 Dec | Decisions A to E; FX library; key-frame loop for the teaser | `studio/fx/`, `docs/NEXT_TASKS.md` |
| 10 to 11 Dec | Four parallel work streams (T1 to T4) plus props and world concepts, PRs #34 to #46 | see section 5 |

Full story: [`history.md`](history.md).

## 3. The decisions that govern everything

From [`NEXT_TASKS.md`](NEXT_TASKS.md) and [`RULES.md`](RULES.md):

| | Decision or rule |
|---|---|
| A | AI video only for `establishing_wide`, `crowd`, `sky`, `water` shots (`route: ai` in `shots.json`, needs a `route_note`), always driven by our own render. Everything else is `route: 3d`. |
| B | Finals render on Naveen's RTX 5090. Nobody touches his PC without his go. Rented GPU only as a fallback, with sai's go each time. |
| C | Keep the pace: Scene 01 "Suryaputra" is Short 1, the teaser is Short 2. Decide scope cuts after the teaser ships. |
| D | No paid tools. Motion capture is two phones plus free FreeMoCap, cleaned by hand in Blender. |
| E | Season 1 is locked to Blender 5.3 and Unreal 5.8. Unreal 5.9 is for experiments only. |
| Rules | Never give film or TV frames or other artists' work to a model. No real-actor likeness, no gore. Locked looks (Karna, Arjuna, Krishna, crownless Arjuna) are never regenerated. Every generation is logged in `studio/log.md`. Every CC-BY asset is credited in `studio/refs/asset-catalogue/CREDITS.md`. |

## 4. How an episode is made

The twelve steps are in [`studio/pipeline.md`](../studio/pipeline.md); the repeatable loop with gates and machines is
in [`WORKFLOW.md`](WORKFLOW.md). In short:

1. **Canon lock** against Ganguli (`canon_check.md`, a `canon` verdict on each shot: canon, dramatised, added, changed). Popular myths that are not in Ganguli are listed in [`studio/episodes/CANON_WARNINGS.md`](../studio/episodes/CANON_WARNINGS.md).
2. **Animatic lock** (HTML and Blender layout animatics with code-made temp sound).
3. **Style bible and colour script.**
4. **Shot grading** S, A, B, C: only S and A get hand polish and bespoke FX.
5. **Asset repair** of rigs and textures.
6. **Environments** (painted mattes, Geometry Nodes crowds, Unreal plates where parallax is needed).
7. **Voice** (sai records; Rhubarb drives mouth shapes).
8. **Animation** (blocked with `anim_lib.py` and `moves.py`, motion from phone capture).
9. **FX** from the library in `studio/fx/`.
10. **Render** in EEVEE passes.
11. **Photography and grade.**
12. **Sound, mix and release.**

The source of truth for every episode is its `shots.json`. `shots.md`, `frame_prompts.md`, `motion_prompts.md` and
`animatic.html` are generated from it and must not be edited by hand.

### Who does the work

- **sai** paints, approves, records voice, films the moves and gives every paid go.
- **Naveen** runs the RTX 5090 workstation ([`NAVEEN_5090_RUNBOOK.md`](NAVEEN_5090_RUNBOOK.md)).
- **Claude** works through seven crew roles in [`.claude/agents/`](../.claude/agents/): showrunner (bible and scripts), designer (passports), storyboarder (shot cards and animatics), reviewer (read-only checks), renderer, editor and publisher (never posts without sai's go).
- **Antigravity** (another agent) runs Megascans install batches on sai's PC.

### Where things live outside git

[`PROJECT_MAP.md`](PROJECT_MAP.md) covers sai's PC (`C:\Users\dharm\MahabharatBuild\`), OneDrive, the cloud bucket
(raw scans, sounds, renders) and the Unreal projects. Large new assets go to the bucket, not to git.

## 5. The repository, folder by folder

The repo has about 3,160 tracked files and is about 3 GB, mostly `.blend` rigs, `.glb` models and pilot renders.

| Folder | Status | What it is |
|---|---|---|
| `studio/` | live | The production. Bible, pipeline, series plan, log, cast, episodes, FX, assets, tools. |
| `studio/episodes/` | live | The teaser `ep01_arjuna_vs_karna/` plus a folder for each of the 24 episodes (`s1e01_the_scribe/` to `s7e24_gandharis_curse/`). `_series_spec/` holds the generators; `SERIES_PROGRESS_SHEET.md` and `CANON_WARNINGS.md` sit at the top. |
| `studio/cast/` | live | 162 character folders, each with a `passport.md` (the locked descriptor). Heroes with rigs: Arjuna (crowned and bare), Karna, Krishna, Shalya. |
| `studio/assets/india_pack/` | live | 282 procedural period-accurate assets built in Blender on 11 Dec: architecture (80), weapons and conches (73), vehicles and regalia (35), vessels and ritual (94). GLBs, previews and a `PROGRESS_SHEET.md`. |
| `studio/fx/` | live | The 2D FX library (arrow streak, sun-fire, lightning, shockwave, dust, sacred ring, impact cards) and `dwaraka_water/` for the sinking of Dwaraka. |
| `studio/tools/` | live | Production scripts. `blender/` (rigs, moves, shots, horses, chariots), `blender/concept_rebuild/` (T1), `blender/game_props/` (game-ready chariot, Gandiva, gada), `moves_automation/` (phone capture to rig, shot assembly, 5090 render queue), `trellis/`, `unreal/`. |
| `studio/refs/` | live | sai's concept paintings (the look guide), public-domain iconography, the reel reference library CSVs, and the asset catalogue with `CREDITS.md`. |
| `world/` | live | Environments built in code: `kurukshetra/`, `hermitage/`, `cities/` (Dwaraka, Indraprastha, Vrindavan), `forest/`, `showcase/`, `unbuilt_worlds/` (first builds of Hastinapur, Mathura, Panchala, hill kingdoms, exile camps, Vishvarupa) and `concepts_nb3/` (22 world concept prompts). Method: [`world/ASSEMBLY_METHOD.md`](../world/ASSEMBLY_METHOD.md). |
| `mahabharat-research/` | live, canon | The 18 parvas as text, a database (2,107 chapters, 3,508 scenes, 12,048 shots), annotations and an offline reader. Ids look like `B01C001S01H01`. |
| `tools/` | live | Repo-wide tools: `studio_hub/` (QA suites, dashboard, progress sheet), `asset_catalogue/` (asset fetchers and Megascans installer), `asset_register/` (master asset register), `rea_qa.py`. |
| `docs/` | live | This file and the rest of the documentation. Index: [`README.md`](README.md). |
| `preproduction/` | reference | The October pilot. The crew still reads `02-style-bible.md` and `03-characters.md`. |
| `trailer-analysis/` | reference | Timing study of a trailer. |
| `archive/` | archived | The AI-video trailer and a second studio cut. Nothing depends on it. |

### The four work streams of 10 to 11 December

Each stream was held to its own folders by `tools/studio_hub/stream_check.py` ([`STREAMS.md`](../tools/studio_hub/STREAMS.md)).

| Stream | Folders | Result on 11 Dec |
|---|---|---|
| T1 Concept rebuild | `studio/tools/blender/concept_rebuild/` | Rebuild each of 722 style-research targets (392 concepts, 330 reels) in cloud Blender and score it. 145 built, 119 pass the gate ([`PROGRESS_SHEET.md`](../studio/tools/blender/concept_rebuild/PROGRESS_SHEET.md)). Closeness scores need the originals on sai's PC. |
| T2 Worlds and India assets | `studio/assets/india_pack/`, `studio/fx/dwaraka_water/`, `world/unbuilt_worlds/` | 282 kit assets, first builds of six unbuilt worlds with check renders, Dwaraka water simulation. |
| T3 Series episodes and cast | `studio/episodes/`, `studio/cast/` | All 24 episodes specced: 360 scenes, 1,816 anchor shots, about 466 minutes, 162 passports, canon warnings register ([`SERIES_PROGRESS_SHEET.md`](../studio/episodes/SERIES_PROGRESS_SHEET.md)). All still drafts for sai. |
| T4 Production hub and QA | `tools/studio_hub/`, `studio/tools/moves_automation/` | Seven QA suites, offline dashboard, master progress sheet, QA ratchet gate, FreeMoCap retargeting, shot assembly and the overnight 5090 render queue. |

## 6. Where things stand (11 December 2026)

| Area | State | Source |
|---|---|---|
| Teaser "The Anjalika" | Canon locked, layout animatic with temp sound built, moves library and A06 FX proof done, FX layout pass of all 22 shots. Waiting on timing freeze, grades, voice and the 10 filmed moves. | `studio/pipeline.md`, `docs/NEXT_TASKS.md` |
| S1E01 "The Scribe" | Canon locked; sc01 animatic locked (12 shots); sc02 and sc03 drafted; hermitage set built. | `studio/pipeline.md` |
| S1E02 to S7E24 | Specced (shots, dialogue, routes, canon verdicts), not reviewed. | `SERIES_PROGRESS_SHEET.md` |
| Cast | 162 passports; 4 locked; 5 rigged. | `MASTER_PROGRESS_SHEET.md` |
| Worlds | Kurukshetra, hermitage, three cities, forest and showcase built; six more have first builds. | `world/README.md`, `india_pack/PROGRESS_SHEET.md` |
| Asset library | Megascans 1,206 of 2,114 picks (reported by sai, 11 Dec); other sources complete. | `MASTER_PROGRESS_SHEET.md` |
| QA | A fresh run of `run_qa.py` on 11 Dec gave 12,556 checks: 9,445 pass, 261 fail, 2,783 warn. Most failures are missing `route` fields in S1E01, missing `acts` in new episode files, and concept-rebuild spec checks. The committed `QA_AUDIT_REPORT.md`, `dashboard.html` and `MASTER_PROGRESS_SHEET.md` predate the merge of PRs #42 to #46; re-run the commands in section 8 to refresh them. | `run_qa.py` |

## 7. What is waiting

**On sai** (from [`NEXT_TASKS.md`](NEXT_TASKS.md)):

1. Freeze the teaser animatic timing and approve the S/A/B/C grades (about 30 minutes).
2. Film the 10 battle moves with two phones (checklist: [`CHARUCO_CHECKLIST.md`](../studio/tools/moves_automation/CHARUCO_CHECKLIST.md)).
3. Record the Scene 01 and teaser lines.
4. Review the series plan, the 24 episode specs, the S1E01 grades and the canon warnings register.

**On Naveen:** run the workstation install, then the TRELLIS.2, EEVEE and image-to-video tests ([`NAVEEN_5090_RUNBOOK.md`](NAVEEN_5090_RUNBOOK.md)).

**On Claude:** retarget the filmed moves and assemble the 22 teaser shots (task 6b); fix the QA failures the hub lists; keep `STATUS.md`, `repo-map.md` and `studio/pipeline.md` in step with the work.

## 8. Everyday commands

Run from the repo root.

```
python3 tools/studio_hub/run_qa.py              # all QA suites -> qa_results.json, docs/QA_AUDIT_REPORT.md
python3 tools/studio_hub/build_hub.py           # tools/studio_hub/dashboard.html (opens offline)
python3 tools/studio_hub/build_progress_sheet.py  # docs/MASTER_PROGRESS_SHEET.md
python3 tools/studio_hub/qa_gate.py             # before a PR: fails only on new QA failures
python3 studio/episodes/_series_spec/build_progress_sheet.py  # studio/episodes/SERIES_PROGRESS_SHEET.md
python3 tools/asset_register/build_register.py  # master asset register
```

Machine setup: [`studio/setup/README.md`](../studio/setup/README.md). Rebuilding a teaser's generated files:
[`studio/README.md`](../studio/README.md).
