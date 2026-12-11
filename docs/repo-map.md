# Repo map

Every folder on `main`, what is in it, and whether anything still depends on it. Sizes are tracked-file sizes (the whole repo is about 3 GB, about 3,160 files). Snapshot: 5 Dec 2026, updated 11 Dec 2026 for the work of PRs #34 to #46. For a one-read summary of the whole project see [`OVERVIEW.md`](OVERVIEW.md).

Status words: **live** (worked on now), **reference** (read by the crew, not changed), **archived** (history only, moved to `archive/`), **generated** (rebuilt by a script; do not hand-edit).

## Top level

| Path | Status | Size | Purpose |
|---|---|---|---|
| `README.md` | live | | What the project is and where to start. |
| `studio/` | live | 1.7 GB | The production. See below. |
| `world/` | live | 59 MB | Environments built in code. See below. |
| `mahabharat-research/` | live | 48 MB | Canon text and database. See below. |
| `tools/` | live | 3.3 MB | Repo-wide scripts: `studio_hub/` (QA and dashboard), `asset_catalogue/`, `asset_register/` and `rea_qa.py`. |
| `.claude/agents/` | live | | The seven crew roles. They read `studio/bible.md`, `preproduction/02-style-bible.md`, `preproduction/03-characters.md` and `mahabharat-research/source/`. |
| `.mcp.json` | live | | Registers the REA reverse-engineering MCP server used by `tools/rea_qa.py`. |
| `preproduction/` | reference | 0.9 GB | The October 2026 pilot package. See below. |
| `trailer-analysis/` | reference | 60 KB | Four documents: shot analysis, production research, build plan. Timing study only. |
| `docs/` | live | | Overview, this map, status, next tasks, workflow, history, conventions, asset guide, clean-up notes, REA setup, the 5090 runbook, and the generated master progress sheet and QA report. |
| `archive/` | archived | 0.4 GB | See [`archive/README.md`](../archive/README.md). |
| `AGENT_COMMUNICATION.md` | historic | 12 KB | The October 2026 blackboard between two agents. Kept at the root because those agents still look for it there. |

## `studio/` (the production)

| Path | Purpose |
|---|---|
| `bible.md` | The two folder laws, world, tone, palette, style prompt and never-list. Read first. |
| `pipeline.md` | The twelve steps every episode goes through, the shot grades, and a status table per episode. |
| `series_plan.md` | The whole series in story order: 24 episodes of about 20 minutes in 7 seasons, with Ganguli source chapters. |
| `log.md` | One line for every generation, free ones included. |
| `README.md` | Folder guide and the rebuild commands for `shots.json` outputs. |
| `research/epic_film_pipelines.md` | The research behind the pipeline (how epic films and series are made). |
| `setup/` | Tech stack and install scripts: `install_cloud.sh`, `install_pc.ps1`, `install_workstation.ps1`, `check_stack.sh`. |
| `cast/` | One folder per character (162 on 11 Dec 2026): `passport.md` (the locked descriptor), and for the heroes model sheets, `model/trellis_out/` (TRELLIS.2 `.glb` meshes) and `model/rig/` (Blender rigs). Rigged: arjuna, arjuna_bare, karna, krishna, shalya. Most passports added on 11 Dec are drafts for sai's review. `kit/` holds shared model parts, `checks/` preview renders, `canon_notes_2026-11-20.md` the canon notes. |
| `episodes/ep01_arjuna_vs_karna/` | The teaser duel, 22 shots. `shots.json` is the source of truth; `shots.md`, `frame_prompts.md`, `motion_prompts.md`, `animatic.html` are generated from it. Also `canon_check.md`, `layout/` (Blender layouts), `keyframes/`, `renders/`. |
| `episodes/s1e01_the_scribe/` | Season 1 episode 1: `canon_check.md`, `shakuntala_lines.md` and scene folders `sc01` to `sc03`. |
| `episodes/s1e02_*` to `episodes/s7e24_*` | One folder per episode of the series plan (23 folders), specced on 11 Dec 2026: `shots.json`, `canon_check.md`, `sound_cues.md` and generated prompt files. Drafts for sai's review. `s6e21_the_anjalika/` is the episode the teaser returns in. |
| `episodes/_series_spec/`, `SERIES_PROGRESS_SHEET.md`, `CANON_WARNINGS.md` | The generators for the episode specs, the generated series progress sheet (do not hand-edit), and the register of popular myths that are not in Ganguli. |
| `refs/` | Reference material. `concept/` is sai's own paintings (the look guide). `iconography/` is public-domain Indian paintings. `library/` is the Instagram-reel reference database (CSV files `01` to `09`). `asset-catalogue/` is the free-asset catalogue (see [`asset-catalogue.md`](asset-catalogue.md)). Two study notes from 21 Nov 2026. |
| `concepts/directions/` | The M-direction concept takes (`M_*_v1/v2.png`), the look decided on 17 Nov 2026. |
| `tools/` | The production scripts. `blender/` (rigging, moves library, shots, props; `concept_rebuild/` rebuilds the 722 style-research targets in cloud Blender; `game_props/` the game-ready chariot, Gandiva and gada), `moves_automation/` (FreeMoCap phone capture to Rigify actions, shot assembly, the 5090 render queue), `trellis/` (TRELLIS.2 runs on a GPU), `unreal/` (world and sequence builders), plus top-level scripts for sheets, concepts, animatics, sound and FX. |
| `assets/hastinapur/` | A rigged white horse from the Hastinapur TRELLIS set. |
| `assets/india_pack/` | 282 procedural period assets (architecture, weapons and conches, vehicles and regalia, vessels and ritual) as GLB with check renders; `lib/` is the shared kit library; `PROGRESS_SHEET.md` and `BUILD_MANIFEST.md`. |
| `fx/` | The 2D FX library and `dwaraka_water/` (ocean, surge and flood node groups). |
| `handoffs/` | Notes from other agents, for example `2026-11-27_gemini_1.md`. |
| `frames/`, `renders/`, `selects/` | Empty placeholders for the pipeline's later steps. |

## `world/` (environments)

| Path | Purpose |
|---|---|
| `kurukshetra/` | The battlefield: `layout.py` and `layout.json` (army and terrain layout), `build_kit.py` (kit pieces), `ue_assemble_kurukshetra.py` (Unreal assembly), `hero/` (scripted hero battle models), `KURUKSHETRA_WORLD_PLAN.md`, `kurukshetra_asset_prompts.md`. |
| `hermitage/` | The Vedic hermitage set for S1E01 scene 1: `hermitage_set.blend` and EEVEE check renders. |
| `cities/` | Dwaraka, Indraprastha and Vrindavan: `worldlib.py`, `build_city.py` (Blender) and the Unreal assembly, hero placement, carved materials and capture scripts. |
| `forest/` | Forest ruins level for Unreal 5.9 and its Fab licences. |
| `showcase/` | Unreal turntable showcase of installed assets. |
| `unbuilt_worlds/` | First builds (11 Dec 2026) of Hastinapur, Mathura, Panchala, the hill kingdoms, the exile camps and the Vishvarupa, each with a kit and check renders. |
| `concepts_nb3/` | Concept prompts for 22 worlds. |
| `ASSEMBLY_METHOD.md` | The shared concept-to-Unreal model and assembly rules. |

## `mahabharat-research/` (canon)

`source/B01-adi.txt` to `B18-svargarohana.txt` (Ganguli, one file per parva), `BIBLE.md` (the series bible: characters, places, timeline), `db/` (CSV and SQLite: 18 books, 2,107 chapters, 3,508 scenes, 12,048 shots), `annotations/Bxx.json` (summaries and notes), `reader/` (offline HTML reader). IDs look like `B01C001S01H01` (book, chapter, scene, shot). Everything in `studio/episodes/` cites this folder for its canon lines.

## `preproduction/` (the October 2026 pilot)

The 90-second pilot "The First Conch" (Bhishma Parva, the conches at Kurukshetra). It was the first proof of the pipeline and of the Krishna design. Most of it is finished history, but the crew still reads two documents from here, so it stays in place for now.

| Path | Purpose |
|---|---|
| `01-treatment.md` to `16-*.md` | Treatment, style bible (`02`), characters (`03`), locations, shot list, prompt pack, Krishna rebuild documents. |
| `art/` (770 MB) | Concept art, painted takes, approved frames, control passes, motion clips, the Shorts renders. |
| `krishna-rebuild-kit/` | Scripts and guides for the first TRELLIS Krishna, including `trellis_run_max.py` that `studio/tools/trellis/trellis_one.py` was based on. |
| `scripts/` | Blender, compositing and Veo scripts for the pilot (`blockout.py`, `compose.py`, `make_shots.py`, `paint_over.py`, `generate_pilot_video.py`). `studio/episodes/ep01_*/battle_trailer_plan.md` still points at `compose.py`. |
| `COMMS/` | The task, report and log bus between the two agents, and `VISION_PLAN.md`. |
| `video_handoff/`, `video_handoff_pilot.zip` | The Veo hand-off package and its zip. `tools/rea_qa.py handoff` checks they agree. |
| `data/`, `unreal/` | `shots.json` for the pilot and the Unreal import checklist. |

## `tools/`

- `asset_catalogue/`: fetchers for Sketchfab, Freesound and the research pages; `install_megascans_batch.ps1` (the Megascans install loop that runs on sai's PC); `fetch_pages.py` and the `vm_job*.sh` cloud jobs; `make_credits.py`. Guide: [`asset-catalogue.md`](asset-catalogue.md).
- `studio_hub/`: seven QA suites over shots, passports, credits, asset ids, the reference library, prompts and the concept rebuild; the offline `dashboard.html`; the generator for `docs/MASTER_PROGRESS_SHEET.md`; `qa_gate.py` (fails only on new failures); `stream_check.py` (keeps parallel work streams in their folders). Guide: [`../tools/studio_hub/README.md`](../tools/studio_hub/README.md).
- `asset_register/build_register.py`: builds the master asset register in `studio/refs/asset-catalogue/master_register/`.
- `rea_qa.py`: local QA with the REA MCP (page check, pipeline drift check, hand-off zip check). Guide: [`rea-setup.md`](rea-setup.md).

## `archive/`

- `ai-trailer-2026-10/`: the AI-video trailer experiment. The web studio (`index.html`, `motion_preview.html`), 170 Veo prompts (`PROMPTS.md`), 170 manga sketches, 170 reference frames taken from existing film and TV material (`shots/`, used only for side-by-side timing study and never as model input), 5 quality references, the finished 66 MB pilot animatic (an exact copy of `preproduction/art/motion/animatic_v01.mp4`).
- `studio-cut-b/`: a second, parallel cut of the Arjuna vs Karna short (24 shots) made while `studio/` was on its own branch. Self-contained; its tools still run from the new location.

## What depends on what

- The crew roles in `.claude/agents/` need `studio/bible.md`, `studio/` and `mahabharat-research/source/`, plus two files in `preproduction/`. Do not move those without updating `.claude/agents/`.
- `studio/tools/blender/*.py` and the rig files use paths under `studio/cast/`. Do not rename cast folders.
- `tools/asset_catalogue/install_megascans_batch.ps1` runs on sai's PC and reads the pick lists in `studio/refs/asset-catalogue/`. Do not move either while batches are running.
- `studio/episodes/*/shots.json` and `studio/episodes/*/canon_check.md` cite `mahabharat-research/` line ranges.
- Nothing depends on `archive/`. The archived web pages use relative links back into `mahabharat-research/` and `preproduction/`.
