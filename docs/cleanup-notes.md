# Clean-up notes

Findings from the 5 Dec 2026 review of every folder. Each item says what was found, what was done in this pass, and what is left for a decision. Nothing here was deleted: the only moves were into `archive/`, and every file kept its git history.

## Done in this pass

- Moved the October trailer experiment (`index.html`, `motion_preview.html`, `shots_data.js`, `pipeline_progress.json`, `PROMPTS.md`, `shots/`, `manga_sketches/`, `quality_refs/`, the 66 MB pilot MP4) to `archive/ai-trailer-2026-10/`, and `studio-cut-b/` to `archive/studio-cut-b/`. 380 files in all; 13 of them also needed path fixes.
- Fixed every path that pointed at them: the archived pages' links, `studio/bible.md`, the `studio-cut-b` docs, tools and agent files, `tools/rea_qa.py` and `docs/rea-setup.md`. `studio-cut-b/tools/build_docs.py` was re-run from the new location and rebuilds the same output.
- Added the root `README.md`, this `docs/` set and `archive/README.md`. Added a status banner to `AGENT_COMMUNICATION.md`.
- Replaced one third party's email address in `studio/refs/asset-catalogue/digests/P13_digest.md` with `[email removed]`. It came from a scraped web page.

## Decisions for sai

### 1. The repository is public and holds film and TV frames

**Decided 5 Dec 2026 (sai): keep the frames for now; consider making the repository private later.** The text below is the original analysis.

`archive/ai-trailer-2026-10/shots/` has 170 frames from existing film and TV material, used only for side-by-side timing study in the old web studio. The `manga_sketches/` next to them are our own derivatives. Public hosting of third-party frames is a copyright risk. Options:

- Delete `shots/` from the repo (and, if wanted, from history with `git filter-repo`), or
- Make the repository private, or
- Keep as is.

The studio rules already ban these frames as model input. Recommendation: remove them from the working tree now, and decide separately on history. Not done here because it is outward-facing and irreversible once history is rewritten.

### 2. Stale branches

There are 21 remote branches besides `main`. All 25 pull requests are merged. By unique content:

| Group | Branches | Action |
|---|---|---|
| Fully merged, nothing unique | `claude/hst-white-horse`, `claude/project-thread-5yca0e`, `-chx20j`, `-e3zth3`, `-eyrtqa`, `-wt9itv`, `feat/ep01-step2-s1e01-sc01`, `feat/ig-refs-all-189`, `feat/ig-refs-batch-001`, `feat/ig-refs-stage2-wave1`, `feat/ig-refs-triage-229`, `feat/reference-library-batch1-partial`, `feat/reference-library-files`, `feat/reference-library-starter`, `feat/s1e01-sc01-hermitage-set` | Safe to delete. |
| Unique files not on `main` | `claude/project-thread-0l2fba` (24 files: the October vertical-Shorts tasks, captions and script changes), `hastinapur-asset-images` (16 files: 10 Hastinapur asset reference images with scores, and a GCP GPU guide), `krishna-design-lock` (2 files: the same GCP GPU guide and a small edit) | Merge what is wanted, then delete. |
| Superseded | `claude/project-thread-uivxze`, `claude/project-thread-dfbyqd` (3 files: model-sheet prompt change and `run_arjuna.sh` for the old gold-armour Arjuna; the series-look Arjuna replaced it) | Delete. |
| Active | `claude/project-thread-cp8fvx` (this reorganisation and the asset-catalogue work) | Keep until merged. |

Branch deletion was not done: it is outward-facing, and the three "unique" branches need a keep-or-drop decision first.

### 3. Earlier versions of rigs

`studio/cast/` keeps every version of the rig files; 36 `.blend` files total about 930 MB, and the `.glb` meshes about 380 MB. Current rigs are `arjuna_hero_v4`, `arjuna_bare_hero_v1`, `karna_hero_v4`, `krishna_hero_v3` and `shalya_hero_v1` (see the status table in `studio/pipeline.md`). Earlier versions come to about 0.5 GB:

- Arjuna `v1` to `v3` (145 MB), Karna `hero_v1` to `v3` (134 MB), Krishna `v1` and `v2` (54 MB)
- Karna `fulldraw` and `rigged` series `v1` to `v6` (about 190 MB) and the `work/` and `work_t3/` scratch files (36 MB)

Proposal: after sai confirms the current versions, copy these to the bucket and replace them in git with a short `VERSIONS.md` per character. Not done here because Blender scripts and the `.glb` build chain may reference specific versions.

### 4. Large render outputs in git

`preproduction/art/shorts/*.mp4` (about 160 MB, two versions of the vertical Short) and `preproduction/art/motion/animatic_v01.mp4` (67 MB) are render outputs. `preproduction/video_handoff_pilot.zip` (30 MB) is a zip of `video_handoff/` kept so `tools/rea_qa.py handoff` can compare them. Candidates for the bucket if the repo size matters.

### 5. Things the crew still reads from `preproduction/`

`.claude/agents/designer.md`, `showrunner.md` and `publisher.md` read `preproduction/02-style-bible.md`, `03-characters.md` and `art/shorts/upload_checklist.md`. Moving those means editing the agent files. Suggested follow-up: copy the two live documents into `studio/` (or `docs/`), point the agents there, and archive the rest of `preproduction/`.

### 6. Retired and duplicate scripts

- `studio/tools/gen_video.py` is retired (AI video was dropped on 16 Nov); `gen_talk_test.py` and `gen_talk_test_heroes.py` still import from it. Move all three to `archive/` together.
- `tools/asset_catalogue/vm_job4.sh` and `vm_job5.sh` have the same header and purpose; keep the later one.
- Personal absolute paths (`C:\Users\...`) appear in about ten scripts and plans. They work on sai's PC and do no harm in a public repo, but they should become arguments or environment variables if the repo is shared.

### 7. Documents that no longer match reality

- `AGENT_COMMUNICATION.md` mentions `manga_reader.html` and `manga_studio_server.py`, which are not in the repo, and a cloud project whose billing is off. It now carries a banner; the body is left as the historic record.
- `preproduction/README.md` and the pilot documents describe the AI-paint-over route. They stay as the record of the pilot.
- `archive/studio-cut-b/README.md` still says the main studio "lives on its own branch"; it has long been merged.

### 8. Local-only material

Some work is not in git: the Unreal project (`MahabharataWorld59`, about 15.5 GB), the bucket (about 94 GB) and the PC state folders. [`asset-catalogue.md`](asset-catalogue.md) and `INVENTORY.md` describe them. Back-ups of the Unreal project live on sai's PC.
