# Pipelines

How each kind of work is done, end to end. Each section names the scripts and the doc that has the detail.

## 1. From the text to an episode

1. **Canon.** Find the chapters in `mahabharat-research/db/chapters.csv` (ids like `B01C100`). Each id gives a line range in `mahabharat-research/source/`. The offline reader is `mahabharat-research/reader/index.html`.
2. **Series slot.** `studio/series_plan.md` says which episode the scene belongs to and its key scenes.
3. **Twelve steps.** Every episode goes through the twelve steps in [`studio/pipeline.md`](../studio/pipeline.md): canon lock, animatic lock, style bible and colour script, shot grading, asset repair, environments, voice, animation, FX, render, photography and grade, then sound and release. The table at the bottom of that file says where each episode stands; update it when a step changes.
4. **Episode folder.** `studio/episodes/<ep>/` holds `shots.json` (the source of truth), `shots.md`, `canon_check.md`, `frame_prompts.md`, `motion_prompts.md` and the animatic. Long episodes are split into scenes (`sc01`, `sc02`, …).
5. **Characters.** Every character has one locked passport in `studio/cast/<name>/passport.md`. It is pasted word for word into every prompt, and a locked look is never regenerated.
6. **Release.** Each finished scene goes out as a Short or Reel. The full 20-minute episode follows when all its scenes are done.

The crew roles that do these steps are in `.claude/agents/`: showrunner, designer, storyboarder, reviewer, renderer, editor and publisher.

## 2. Characters and hero models

- **Design.** Concept sheets come from `studio/tools/gen_model_sheets.py` and `gen_sheets.py`, following the bible palette and the passport.
- **Model.** There are two routes. Organic shapes go through TRELLIS.2 image-to-3D (`studio/tools/trellis/`: `trellis_one.py`, `run_batch.sh` on a rented L4 GPU, or `run_local.sh` on a workstation). Everything else is built procedurally in Blender (`studio/tools/blender/hero_*.py`).
- **Clean-up and rig.** `hero_rig.py`, `face_rig.py`, `hero_hands.py`, `hero_crown.py` and `hero_sandals.py` clean up and rig the heroes. The horses, chariots, bows and reins have their own scripts (`horse_rig.py`, `horse_gaits.py`, `karna_chariot.py`, `bows.py`, `reins.py`). The Krishna face and rig steps are in `preproduction/krishna-rebuild-kit/`.
- **Export to Unreal.** `export_heroes_glb.py`, then `studio/tools/unreal/import_heroes_and_check_fab.py`.
- **Animation.** `anim_lib.py` and `moves.py` hold the move library. `moves_ep01.py` builds the EP01 moves demo.

## 3. Worlds and sets

The shared rules are in [`world/ASSEMBLY_METHOD.md`](../world/ASSEMBLY_METHOD.md): real metres, Z up, one asset per FBX, a fixed list of material slots, Nanite on import, and labelled actors so a re-run replaces only its own actors.

1. **Concept.** Generate one image per object and score it. The 150 world concepts and their scores are in the OneDrive folder `world/concepts/concepts_150`.
2. **Build in Blender.** `world/cities/build_city.py -- <world> <outdir>`, `world/kurukshetra/build_kit.py` + `layout.py`, or `world/hermitage/build_hermitage.py`. Outputs go to `C:\Users\dharm\MahabharatBuild\<world>\`.
3. **Assemble in Unreal.** Run the matching `ue_assemble_*.py` inside the editor. It imports the kit, places instances, and adds sun, sky, fog and check cameras.
4. **Dress.** `world/cities/ue_place_heroes.py` places the TRELLIS hero meshes. Megascans and other catalogue assets are added from the 5.9 project's `/Game/Fab`.
5. **Check.** `ue_capture.py` writes a still from each check camera. `HighResShot` does not work while the editor is in the background, so use the SceneCapture route.

The Unreal 5.9 project also holds Antigravity's **MasterWorld**, built by `studio/tools/unreal/build_ue5_master_world.py` and `build_ue5_demo_sequence.py`. It gathers the demo style bible, the hero cast and the placed sculptures into one world with sublevels.

## 4. The asset catalogue

**Goal.** Have every asset a scene needs in the cloud bucket before the scene is built. The need list is `studio/refs/asset-catalogue/catalogue.json` (106 rows across all 18 parvas). The coverage dashboard counts what is stored against that list.

| Source | How it is fetched | Licence | Credit needed |
|---|---|---|---|
| Quixel Megascans (Fab) | `tools/asset_catalogue/install_megascans_batch.ps1` on the PC, 50 picks a batch from `megascans_picks.csv`. Each pick is installed into the scratch Unreal project, uploaded to the bucket and deleted locally. | Fab Standard, free for Unreal projects | No |
| ambientCG, Poly Haven, Smithsonian 3D, Quaternius | `fetch_assets.py` on a small cloud VM (`vm_job*.sh`) | CC0 | No |
| Sketchfab | `fetch_sketchfab.py --row N --folder F --category C --terms … --name-words … --exclude …`, then each pick is checked by hand and misses go to `prune_ids.txt` | CC0 or CC-BY only | CC-BY: yes |
| Freesound | `fetch_freesound.py` (previews) | CC0 or CC-BY only | CC-BY: yes |
| Adobe Mixamo | Downloaded through the browser while signed in; listed in `mixamo_clips.csv` | Mixamo terms (free, commercial use allowed, no resale of raw files) | No |
| Epic Game Animation Sample | Retargeted in Unreal and copied to the bucket | Epic Content License | No |

After any new picks, run `python tools/asset_catalogue/make_credits.py` to rebuild `CREDITS.md`, and update the coverage data.

**Megascans batch run (sai or Antigravity).** Run it once, then wait 1–2 minutes for the editor to start:

```
powershell -ExecutionPolicy Bypass -File C:\Users\dharm\MahabharatBuild\scratch\MegascansSample\install_megascans_batch.ps1
```

- **Where it starts.** It picks the first batch that still has items not done. Progress is in `MahabharatBuild\megascans_state\run.log`.
- **Failures.** An item that times out is retried on the next run. A listing that Fab reports "Not found" twice is skipped for good.
- **Rules.** Don't start a second copy while one is running, and keep the PC awake.

## 5. Rendering

- **Drafts.** EEVEE on the PC's GTX 1650, or on cloud CPU at 960x540.
- **Unreal finals.** Movie Render Queue. Use the Lumen deferred setup rather than the path tracer, because the path tracer drops height fog and light shafts. Ray tracing needs `+D3D12TargetedShaderFormats=PCD3D_SM6` in the config.
- **Cloud render.** `world/forest/cloud/vm_startup.ps1` and `world/showcase/vm_startup_showcase.ps1` run on a Windows GPU VM. Each pulls the project zip from the bucket, renders headless, uploads the frames to `renders/`, then shuts the VM down. Any paid VM needs sai's go first.

## 6. Reference library (Antigravity)

Instagram reels are recorded in `studio/refs/library/01_references.csv`, analysed into cards (`02_analysis_cards.csv`), and turned into concepts (`03_concepts.csv`). From there they feed shots, assets, the deep style matrix and `MASTER_STYLE_BIBLE_AND_DEMO_PLAN.md`. Start at `studio/refs/library/README_START_HERE.md`.

## 7. Working with git and agents

- **Branches.** Each agent works on its own branch and opens a draft PR. sai merges.
- **Coordination.** Claude and Antigravity coordinate through `AGENT_COMMUNICATION.md` and `studio/handoffs/`. Pull `main` before starting.
- **What stays out of git.** Large binaries (Unreal content, catalogue assets, renders) stay out of git and go to the bucket or the PC folders listed in [PROJECT_MAP.md](PROJECT_MAP.md).
