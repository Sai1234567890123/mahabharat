# Project overview and code guide

One document that explains the whole repository: what the project is, how the code is laid out, the tech stack, how to run each part, and how work flows from the source text to a released Short. Written 11 December 2026 from `main` at commit `5da5f37` (PR #46). The other documents in [`docs/`](README.md) go deeper on each topic; this one ties them together and covers the parts added after the 5 December snapshot.

## 1. What the project is

**Mahabharat** is an animated series that retells the Mahabharata in story order, from Vyasa dictating the epic to Ganesha through Gandhari's curse on Krishna. It is planned as 24 episodes of about 20 minutes in 7 seasons. Each episode is made scene by scene, and every finished scene (60 to 90 seconds) is released first as a YouTube Short or Instagram Reel.

- **Source text.** The public-domain Ganguli English translation (1883 to 1896). Every shot cites the lines it adapts.
- **Look.** Painted, stylised 3D with hand-drawn 2D effects. Characters are original designs based on sai's own concept paintings. No real-actor likeness, no gore.
- **How it is made.** Hand-animated in Blender 5.3, with environment plates from Unreal Engine 5.8. Open AI image-to-video is allowed only for wide, crowd, sky and water shots, and always driven by our own render (decision A, 9 Dec 2026).
- **First pieces.** A 90-second Arjuna vs Karna duel, "The Anjalika", is the teaser (and returns in episode 21). The first episode proper is S1E01 "The Scribe".
- **People.** sai is the director and the only person who approves, merges, spends money and posts. Naveen runs the RTX 5090 workstation for GPU work. Claude threads write, script, build and check in the cloud. Antigravity/Gemini agents work on sai's PC.

The repository holds the plans, the canon database, the scripts that build characters, worlds and shots, the character and shot data, and some binary assets (rigs, meshes, renders). It is not one application: it is a production studio kept in git, made of many small Python tools.

## 2. Repository at a glance

About 3.3 GB and 3,160 files. Roughly 430 Python scripts, 480 Markdown files, 1,200 images, 380 `.glb` meshes and 39 `.blend` files.

| Folder | Size | What it is |
|---|---|---|
| `studio/` | 1.8 GB | The live production: bible, pipeline, series plan, 166 character folders, 24 episode folders plus the teaser, FX library, India prop pack, references, setup scripts and all production tools. |
| `world/` | 176 MB | Environments built in code: Kurukshetra, the hermitage, three cities, forest ruins, showcase, and blockouts of the six unbuilt worlds. |
| `mahabharat-research/` | 48 MB | Canon: the 18 parvas as text, a CSV and SQLite database down to paragraph level, annotations, an offline reader. |
| `tools/` | small | Repo-wide tools: the studio hub (QA and dashboard), the master asset register, the asset-catalogue fetchers, the REA QA checker. |
| `.claude/agents/` | small | The seven crew roles used by Claude sessions. |
| `preproduction/` | 0.9 GB | The October 2026 pilot "The First Conch". Reference only, but two files are still read by the crew. |
| `trailer-analysis/` | small | Timing study of a reference trailer. Reference only. |
| `docs/` | small | Repo-level documentation (this file, the repo map, rules, workflow, status). |
| `archive/` | 475 MB | Finished experiments: the AI-video trailer and a second studio cut. Nothing depends on it. |

The full folder-by-folder list is in [`repo-map.md`](repo-map.md).

## 3. Tech stack

Everything is free software unless sai approves otherwise. Versions are locked for season 1 (decision E).

| Layer | Tool | Used for | Where it runs |
|---|---|---|---|
| Language | Python 3 (3.13 in the cloud and on the workstation) | Almost every tool: builders, QA, data generation, sound | Everywhere |
| 3D | Blender 5.3 (`bpy` as a Python module in the cloud) with EEVEE, Cycles, Grease Pencil, compositor, Rigify | Modelling, rigging, layout, animation, FX, renders | Cloud CPU, sai's PC, Naveen's 5090 |
| Game engine | Unreal Engine 5.8 (5.9 for experiments only), Python editor scripts, Movie Render Queue | World assembly, environment plates | sai's PC, cloud Windows GPU VM with sai's go |
| Image to 3D | TRELLIS.2 | Hero and prop meshes from concept sheets | Naveen's RTX 5090 in WSL2, rented L4 only as fallback |
| Motion capture | FreeMoCap (two phones, ChArUco board), numpy/scipy retargeting | The 10 teaser battle moves | sai films; cloud/5090 processes |
| AI video (narrow) | ComfyUI with Wan 2.2 + VACE or LTX | `route: ai` shots only | Naveen's 5090 |
| Image generation | Gemini image models (Nano Banana 3), Gemini judge chain | Concept and key frames, paid, each run approved | sai's PC (keys live there) |
| Audio | numpy, scipy, soundfile, sox, FFmpeg, Rhubarb Lip Sync | Code-made sound beds, mixing, lip sync | Cloud and PC |
| Edit | FFmpeg, OpenTimelineIO, Blender compositor | Cuts, grade, drift check | Cloud and PC |
| Web | Self-contained HTML + vanilla JS; Node for `record_animatic.js` | Animatics, the canon reader, the studio dashboard | Any browser, offline |
| Data | JSON (`shots.json`), CSV, SQLite | Shot cards, canon database, registers | Repo |
| QA | pytest, the studio hub suites, REA MCP (`rea-agents@6.4.0` via `.mcp.json`) | Checks on shots, passports, credits, assets, prompts | Cloud |
| Storage | Google Cloud bucket, sai's PC folders, OneDrive | Large binaries kept out of git | See [`PROJECT_MAP.md`](PROJECT_MAP.md) |

Install scripts are in `studio/setup/`: `install_cloud.sh` (cloud container), `install_pc.ps1` (sai's PC), `install_workstation.ps1` (the RTX 5090), `check_stack.sh` and `requirements.txt`. Details: [`../studio/setup/README.md`](../studio/setup/README.md).

## 4. How to run things

All commands run from the repo root. Nothing in this section spends money or uses the network unless noted.

### Set up a cloud session

```
bash studio/setup/install_cloud.sh     # the container is wiped between sessions
bash studio/setup/check_stack.sh
export EGL_PLATFORM=surfaceless        # before any EEVEE render without a GPU
```

### Read the canon

Open `mahabharat-research/reader/index.html` in a browser, or query `mahabharat-research/db/mahabharat.sqlite` (tables `books`, `chapters`, `scenes`, `shots`).

### Rebuild an episode's generated files after editing `shots.json`

```
python studio/tools/build_docs.py studio/episodes/ep01_arjuna_vs_karna
python studio/tools/build_animatic_data.py studio/episodes/ep01_arjuna_vs_karna
node studio/tools/record_animatic.js studio/episodes/ep01_arjuna_vs_karna/animatic.html studio/episodes/ep01_arjuna_vs_karna/animatic.mp4 30
```

### Check and summarise the 24 series specs

```
python3 studio/episodes/_series_spec/validate_specs.py
python3 studio/episodes/_series_spec/build_progress_sheet.py    # writes studio/episodes/SERIES_PROGRESS_SHEET.md
```

### Run QA and rebuild the studio dashboard

```
python3 tools/studio_hub/run_qa.py                 # 7 suites -> qa_results.json and docs/QA_AUDIT_REPORT.md
python3 tools/studio_hub/build_hub.py              # -> tools/studio_hub/dashboard.html (open offline)
python3 tools/studio_hub/build_progress_sheet.py   # -> docs/MASTER_PROGRESS_SHEET.md
python3 tools/studio_hub/qa_gate.py                # before a PR: fails only on new failures
python3 -m pytest tools/studio_hub/tests -q
```

Each builder has `--check` to report a stale file without writing. See [`../tools/studio_hub/README.md`](../tools/studio_hub/README.md) and [`../tools/studio_hub/QA_GATE.md`](../tools/studio_hub/QA_GATE.md).

### Other common runs

| Goal | Command |
|---|---|
| Rebuild the master asset register | `python tools/asset_register/build_register.py` |
| Rebuild asset credits | `python tools/asset_catalogue/make_credits.py` |
| Build a city in Blender | `blender -b --factory-startup -P world/cities/build_city.py -- <dwaraka|indraprastha|vrindavan> <outdir>` |
| Rebuild a concept target | `cd studio/tools/blender/concept_rebuild && python3 build.py CON-0007 --preview` |
| Retarget captured moves | `studio/tools/moves_automation/retarget_freemocap_10moves.py` (see its README) |
| Run one TRELLIS.2 mesh locally | `studio/tools/trellis/run_local.sh` (GPU only; see its README) |
| Install a Megascans batch (sai's PC) | `install_megascans_batch.ps1`, see [`PIPELINES.md`](PIPELINES.md) section 4 |
| REA QA checks | `python tools/rea_qa.py ...`, see [`rea-setup.md`](rea-setup.md) |

### Health of `main` on 11 December 2026

Checked while writing this document, without changing anything:

- `tools/studio_hub/tests`: 175 passed, 2 skipped, 1 failed. The failure is `test_real_sheet_up_to_date`: `docs/MASTER_PROGRESS_SHEET.md` is older than the repo it describes.
- `run_qa.py --check` and `build_hub.py --check` report that `qa_results.json`, `docs/QA_AUDIT_REPORT.md` and `dashboard.html` are stale.
- `qa_gate.py` reports 237 new failures against `qa_baseline.json`. Most come from the 23 episode specs and about 150 passports merged on 11 Dec after the baseline was taken (for example, newer `shots.json` files have no `acts` list), and from the concept-rebuild specs. They need a decision: fix the specs or accept them into the baseline.
- `validate_specs.py` passes.

Regenerating these files with the commands above, in a pull request, brings them back in step.

## 5. The data model

### Canon ids

`mahabharat-research/db/` splits the text mechanically: book `B01` to `B18`, chapter `B01C001`, scene `B01C001S01` (up to five paragraphs), shot `B01C001S01H01` (one paragraph, with `source_line`). Counts: 18 books, 2,107 chapters, 3,508 scenes, 12,048 paragraph shots. Episode files cite these ids and line ranges.

### `shots.json`, the source of truth for an episode

Each episode folder under `studio/episodes/` has a `shots.json`. The top level holds `episode`, `title`, `runtime_s`, `aspect`, `source`, `acts` and `shots`. Each shot has:

| Field | Meaning |
|---|---|
| `id`, `dur` | Shot id (for example `A01`) and length in seconds |
| `chars` | Character tags; each must match `studio/cast/<tag>/passport.md` |
| `beat`, `camera`, `action`, `frame`, `motion`, `sound` | The shot card: story beat, camera, what happens, the key frame, timed motion, sound |
| `dialogue` | Lines with speaker tags (series episodes) |
| `grade` | S, A, B or C: how much hand animation it gets (see `studio/pipeline.md`) |
| `canon` | `lines` cited and a `verdict`: canon, dramatised, added or changed |
| `route`, `route_note` | `3d` or `ai` (decision A) and why |

`shots.md`, `frame_prompts.md`, `motion_prompts.md` and the animatic are generated from it; do not edit them by hand.

### Passports

`studio/cast/<tag>/passport.md` is the locked text descriptor of one character, pasted word for word into every prompt. The folder may also hold model sheets, `model/trellis_out/` meshes and `model/rig/` Blender rigs. 166 folders exist, including variants (for example `arjuna_bare`), `kit/` (shared parts) and `checks/`.

## 6. The main flows

### Text to a released scene

```
mahabharat-research (canon)  ->  series_plan.md (which episode)  ->  episode spec (beats, canon_check.md)
  ->  shots.json (shot cards, grades, routes)  ->  animatic + temp sound  ->  sai freezes timing
  ->  passports and key frames  ->  assets (TRELLIS / Blender / catalogue)  ->  voice
  ->  animation (moves library, captured moves)  ->  FX  ->  render  ->  grade and edit  ->  sound  ->  sai posts
```

The 14 stages, who does each and the gates are in [`WORKFLOW.md`](WORKFLOW.md). The 12 craft steps and the live status table are in [`../studio/pipeline.md`](../studio/pipeline.md). The seven crew roles in `.claude/agents/` map onto these stages: showrunner (story and canon), storyboarder (shot cards and animatic), designer (passports and reference images), reviewer (read-only checks), renderer, editor and publisher (prepares uploads, never posts).

### Characters and props

Concept sheet (`gen_model_sheets.py`, `gen_sheets.py`) -> TRELLIS.2 mesh (`studio/tools/trellis/`) or procedural Blender build (`studio/tools/blender/hero_*.py`) -> clean-up and Rigify rig (`hero_rig.py`, `face_rig.py`, `hero_hands.py`, ...) -> `export_heroes_glb.py` -> Unreal import (`studio/tools/unreal/import_heroes_and_check_fab.py`). Horses, chariots, bows and reins have their own scripts. Game-ready chariot, Gandiva and mace props are built by `studio/tools/blender/game_props/build_game_props.py` and imported with `ue_import_krk_game_props.py`.

The **India pack** (`studio/assets/india_pack/`) adds period Indian pieces that no free library has: architecture kit, weapons, vehicles, and ritual vessels. `BUILD_MANIFEST.md` says why each exists; `PROGRESS_SHEET.md` says what was built.

### Worlds

Concept -> build in Blender (`world/*/build_*.py`) -> FBX with fixed material slots -> Unreal assembly (`ue_assemble_*.py`, run inside the editor) -> dress with hero meshes and Megascans -> check cameras (`ue_capture.py`). Rules: [`../world/ASSEMBLY_METHOD.md`](../world/ASSEMBLY_METHOD.md). The six unbuilt worlds (Hastinapur, Mathura, Panchala, hill kingdoms, exile camps, Vishvarupa) now have blockouts in `world/unbuilt_worlds/`. World concept prompts are in `world/concepts_nb3/`.

### Battle moves: phone capture to render queue

Two-phone video -> FreeMoCap 3D points -> `freemocap_io.py` (units, axes, clap sync) -> `retarget_core.py` (clean-up, smoothing, bone lengths, foot lock, Rigify FK) -> `retarget_freemocap_10moves.py` (bakes `MOV_<move>` actions and reports) -> `export_validator.py` (FBX/GLB for Unreal) -> `assemble_shot.py` (layout plus moves into one shot file) -> `render_queue.json` and `render_queue_dispatcher.py` on the 5090. The 10 moves and their acceptance checks are data in `moves_map.py`. All in `studio/tools/moves_automation/`.

### FX

`studio/fx/fxlib.py` is the FX library (arrow streak, sun-fire, lightning, shockwave, dust, sacred ring, impact cards). `teaser_fx.py` places every teaser shot's FX in its layout camera; `fx_reel.py` renders a reel; `dwaraka_water/` is the Dwaraka sinking water FX.

### Concept rebuild

`studio/tools/blender/concept_rebuild/` rebuilds each of 722 style-research targets (392 concepts `CON-xxxx`, 330 reels `REF-xxxx`) in cloud Blender and scores it. `targets.py` lists targets and owners, each target has a spec in `specs/<ID>.py` (a checklist plus a `build(k)` function using `kit.py`), `build.py` renders and runs `check.py` (auto checks and a frame-sanity gate) and `similarity.py` (closeness score). 150 specs exist. Rules for builder agents: `AGENT_BRIEF.md`.

### Asset catalogue and register

The free-asset library lives in a cloud bucket, not git. Pick lists and credits are in `studio/refs/asset-catalogue/`; the fetchers are in `tools/asset_catalogue/`; licences and process are in [`asset-catalogue.md`](asset-catalogue.md) and [`PIPELINES.md`](PIPELINES.md) section 4. `tools/asset_register/build_register.py` merges every source (pick lists, catalogue plan, Unreal inventory, built models, cast, FX) into one `master_register.csv` with kind, source, licence, parvas, episodes, worlds and status.

### Reference library

945 saved Instagram reels were triaged into the CSV tables `studio/refs/library/01_references.csv` to `09_ue5_concept_frames_index.csv` (analysis cards, concepts, shots, assets, tags, style matrix). These feed the concept rebuild and the style bible. Reel frames are third-party material: they may be looked at for comparison but never copied into the repo or given to a model.

### Studio hub

`tools/studio_hub/` is the control room. `hub_data.py` reads the repo (never runs Blender, never uses the network), the seven `qa_*.py` suites check shots, passports, credits, assets, the reference library, prompts and concept-rebuild specs, and `build_hub.py` renders one offline `dashboard.html` with tabs for story, concept rebuild, cloud assets, blockers by machine, teaser shots, move capture and QA. `qa_gate.py` is a ratchet: it fails only on checks that are newly failing against `qa_baseline.json`. `stream_check.py` guards the folders each parallel work stream may touch ([`STREAMS.md`](../tools/studio_hub/STREAMS.md)).

## 7. Where the project stands (11 December 2026)

- **Canon.** Complete: all 18 parvas ingested, annotated and in the database.
- **Series.** All 24 episodes are specced: 360 scenes, 1,816 shots, about 466 minutes, 85% routed to 3D and 15% to AI. 162 passports exist. Summary: [`../studio/episodes/SERIES_PROGRESS_SHEET.md`](../studio/episodes/SERIES_PROGRESS_SHEET.md); canon concerns: [`../studio/episodes/CANON_WARNINGS.md`](../studio/episodes/CANON_WARNINGS.md).
- **Teaser.** Canon locked, layout animatic with temp sound built, 66 key-frame takes over 22 shots, FX layout pass done, moves library built. Waiting on sai to freeze the timing, record voices and film the 10 moves.
- **S1E01.** Canon locked, sc01 animatic locked, hermitage set built, draft passports.
- **Worlds.** Kurukshetra, hermitage, three cities, forest ruins and showcase built; six worlds as blockouts.
- **Hardware.** The RTX 5090 workstation is being brought online for TRELLIS.2, AI video and final renders.

The prioritised list and the gates waiting on sai are in [`NEXT_TASKS.md`](NEXT_TASKS.md). [`STATUS.md`](STATUS.md) is the 5 December snapshot of asset counts. [`MASTER_PROGRESS_SHEET.md`](MASTER_PROGRESS_SHEET.md) is generated by the hub.

## 8. House rules that shape the code

The full list is in [`RULES.md`](RULES.md) and [`conventions.md`](conventions.md). The ones that explain why scripts look the way they do:

1. **No money without sai's go.** Scripts that call paid APIs or start VMs run only on sai's PC or with a named approval. Cloud tools are written to be free and offline.
2. **Only our own images go to models.** No film or TV frames, no other artists' work.
3. **Commercial licences only.** Every outside asset is CC0, CC-BY (credited in `CREDITS.md`) or free-use Fab, Mixamo and Epic terms.
4. **Locked looks stay locked.** Karna, Arjuna, Krishna and the crownless Arjuna are never regenerated.
5. **Generated files are rebuilt, not edited.** `shots.md`, prompts, animatics, progress sheets, the dashboard and QA reports all come from scripts.
6. **Big files stay out of git.** Renders, Unreal content and raw scans go to the bucket or sai's PC.
7. **Branches and draft PRs; sai merges.** Do not move `studio/cast/` folders or the files the crew roles read.
