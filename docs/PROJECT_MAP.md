# Project map

Where every part of the Mahabharat project lives, and what each place is for. Last checked 5 December 2026.

The work is spread over five places:

1. **This GitHub repo** (`Sai1234567890123/mahabharat`): plans, scripts, small data, docs. It is public, so nothing secret goes in it.
2. **sai's PC**: the Unreal projects, Blender build outputs, the asset-install scratch area, and local secrets.
3. **OneDrive** (`Desktop\claude projects\mahabharat-preproduction`): the original preproduction folder and the 150-concept world art.
4. **The cloud bucket** `gs://mahabharat-ue-render-07zg`: the asset catalogue (about 100 GB) and cloud renders.
5. **GitHub PRs and agent threads**: work in flight, coordinated through [AGENT_COMMUNICATION.md](../AGENT_COMMUNICATION.md).

## 1. The repo

### `studio/`: the production studio

| Path | What it is |
|---|---|
| `README.md`, `bible.md` | Start here. The folder laws, world, tone, palette, style prompt and never-list. |
| `series_plan.md` | All 24 episodes in story order, with key scenes and source chapters. |
| `pipeline.md` | The 12 steps every episode goes through, shot grades (S/A/B/C) and where each episode stands. |
| `research/epic_film_pipelines.md` | Research behind the pipeline (how epic and animated films are made). |
| `cast/<name>/` | One locked character passport per hero, plus sheets, rigs and textures (about 1.5 GB, the biggest folder). |
| `episodes/ep01_arjuna_vs_karna/` | The teaser duel "The Anjalika" (returns in episode 21): shots, canon check, prompts, animatic, layout cameras. |
| `episodes/s1e01_the_scribe/` | Season 1 episode 1: Vyasa, Ganesha, Shakuntala. Scenes `sc01`–`sc03`. |
| `tools/blender/` | Hero modelling, rigging, horses, chariots, bows, battlefield, moves library, shot builds. |
| `tools/unreal/` | Antigravity's MasterWorld build, demo sequence, hero import and Fab check. |
| `tools/trellis/` | TRELLIS.2 image-to-3D runners (cloud GPU and local). |
| `tools/*.py` | Concept, frame, sheet and video generators; animatic and sound builders. |
| `setup/` | Install scripts for the cloud container, the PC and a GPU workstation. |
| `refs/library/` | The reference library built from Instagram reels: references, analysis cards, concepts, the deep style matrix and the Master Style Bible. |
| `refs/asset-catalogue/` | The asset catalogue: per-parva research links and digests, picks lists per source, `CREDITS.md`, `INVENTORY.md`. |
| `refs/iconography/`, `refs/concept/` | Iconography notes and concept references. |
| `handoffs/` | Hand-over notes between agent sessions. |
| `log.md` | Every generation attempt, including free ones. |

### `world/`: set and city builds

See [world/README.md](../world/README.md) for the full list. Each world has its own Blender build script, an Unreal assembly script and check images.

### `mahabharat-research/`: the canon

The Ganguli text (`source/`), the database (`db/`: 18 books, 2,107 chapters, 3,508 scenes, 12,048 shots, as CSV and SQLite), per-parva annotations, the series `BIBLE.md`, and an offline reader (`reader/index.html`). Every shot's canon check points back here.

### `tools/asset_catalogue/`: asset scripts

| Script | Job |
|---|---|
| `install_megascans_batch.ps1` | Installs Megascans picks 50 at a time through Unreal's Fab toolset, uploads the result to the bucket and deletes it locally. Run on the PC. |
| `fetch_assets.py` | Copies ambientCG, Poly Haven, Smithsonian 3D and Quaternius picks to the bucket. |
| `fetch_sketchfab.py`, `fetch_freesound.py` | Copy CC0/CC-BY Sketchfab models and Freesound sounds, writing picks and credits CSVs. |
| `fetch_pages.py`, `digest.py` | Save the per-parva research pages politely and digest them. |
| `make_credits.py` | Rebuilds `studio/refs/asset-catalogue/CREDITS.md`. |
| `prune_ids.txt` | Every model removed as off-topic, with the reason. Fetchers never take these again. |
| `vm_job*.sh` | Wrappers for running the fetchers on a small cloud VM. |

### Older and supporting folders

- `preproduction/`: the October pilot "The First Conch" (Bhishma Parva). Its scripts (`blockout.py`, `compose.py`, `make_shots.py`) built the 18 concept shots. `krishna-rebuild-kit/` is a self-contained hand-off bundle; its `scripts/` are copies of the face/rig scripts in `preproduction/scripts/`, kept together on purpose.
- `trailer-analysis/`: shot analysis and production research on a reference teaser, plus our build plan.
- `archive/ai-trailer-2026-10/`: the old pilot-trailer dashboard (`index.html`, `motion_preview.html`, `shots_data.js`, `shots/`, `manga_sketches/`, `pipeline_progress.json`, `PROMPTS.md`, `quality_refs/`, the pilot trailer MP4). Moved out of the repo root on 5 Dec 2026; the archived pages link back to the live folders with relative paths.
- `archive/studio-cut-b/`: an alternate cut of the Arjuna–Karna short, superseded by `studio/episodes/ep01_arjuna_vs_karna/`.

## 2. sai's PC

| Path | What it is | Notes |
|---|---|---|
| `Documents\Unreal Projects\MahabharataWorld` | Main Unreal 5.8 project: `/Game/Cities`, `/Game/Hastinapur`, `/Game/Kurukshetra` | Never edited by scripts without sai's go. Backup: `MahabharatBuild\backups\MahabharataWorld_UE58_2026-11-27`. |
| `Documents\Unreal Projects\MahabharataWorld59` | Unreal 5.9 copy with Unreal MCP and the Fab toolset: forest ruins, showcase, MasterUniverse, demo style bible, installed Fab packs | The active Unreal project. Treat as read-only unless sai says otherwise. |
| `MahabharatBuild\asset_pages\repo` | A working clone of this repo (sparse: only `studio/refs/asset-catalogue`, `tools/asset_catalogue`, `mahabharat-research/db`) | The Megascans script reads `megascans_picks.csv` from here, so don't move it. |
| `MahabharatBuild\scratch\MegascansSample` | The scratch Unreal project the Megascans script installs into, plus the live copy of the script | Run batches from here. |
| `MahabharatBuild\megascans_state` | `batches_done.txt`, `sizes.csv`, `run.log` for the Megascans batches | The record of which picks are done. Don't edit by hand. |
| `MahabharatBuild\scratch\{mixamo,quaternius,gasp,skfill,...}` | Working folders for each asset source | Safe to empty once the bucket copy is verified. |
| `MahabharatBuild\{dwaraka,indraprastha,vrindavan}` | City build outputs: `.blend`, kit FBX, `manifest.json`, `layout.json`, `scene.json` | Written by `world/cities/build_city.py`. |
| `MahabharatBuild\{forest,showcase,ep01,trellis_*,city_in,refs}` | Forest render staging, showcase frames, EP01 set props, TRELLIS inputs and outputs, city reference photos | |
| `MahabharatBuild\T_CarvedStone.png` | Carved-stone texture used by `world/cities/ue_carved_materials.py` | Keep at this path. |
| `MahabharatBuild\coverage\coverage_rows.csv` | Data behind the asset-coverage dashboard | |
| `MahabharatBuild\_archive\` | Old one-off test scripts and check images | See its README. |
| `MahabharatBuild\secrets\` | API keys and old passwords, one per file | Never commit, print or paste. |

## 3. OneDrive

`OneDrive\Desktop\claude projects\mahabharat-preproduction` is the original folder this repo grew from. Its documents, `preproduction/`, `world/kurukshetra` and `world/cities` code are now in the repo, and the repo copy is the one to edit. What stays only on OneDrive:

- `world/concepts/concepts_150` (1.7 GB): 150 world concepts across about 6 rounds, with `scores.json`. Top picks: Dwaraka 31, Indraprastha 68, Vrindavan 57, Hastinapur 10/13/14, Kurukshetra 17.
- Render videos and stills of the forest ruins and the showcase.
- Planning notes about costs, kept out of the public repo on purpose.

## 4. The cloud bucket `gs://mahabharat-ue-render-07zg`

| Prefix | What it holds |
|---|---|
| `asset-catalogue/megascans/{scan,plant}/<id>/` | Installed Megascans assets (Unreal `.uasset` plus the raw download), from the batch script |
| `asset-catalogue/{ambientcg,polyhaven,smithsonian,quaternius}/` | Open-licence materials, models and HDRIs |
| `asset-catalogue/sketchfab/{scan,furniture,animal}/<id>/` | CC0/CC-BY Sketchfab models |
| `asset-catalogue/freesound/` | CC0/CC-BY sound previews |
| `asset-catalogue/mixamo/`, `asset-catalogue/gasp/` | Mixamo clips and the retargeted Epic Game Animation Sample |
| `asset-catalogue/pages/`, `asset-catalogue/digests/`, `asset-catalogue/picks/` | Saved research pages, digests and pick lists |
| `renders/`, `render_out*/` | Cloud render frames (forest ruins, showcase) |
| `*.zip` at the root | Project snapshots uploaded for cloud renders |

The bucket is Nearline storage: cheap to keep, with a small charge each time a file is read back.

## 5. Cloud machines

No render VMs are kept running. The Japan L4 render VM and its disk were deleted on 4 Dec 2026, after its frames were copied to `renders/mahabharat-ue-l4b/`. One stopped GPU VM, `krk-trellis-l4` (US), still has a 100 GB disk. Ask sai before starting or deleting it.
