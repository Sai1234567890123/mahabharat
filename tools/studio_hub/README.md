# Studio hub: Master Production Control Dashboard

`dashboard.html` is one self-contained page (inline CSS and vanilla JS, data embedded as JSON, no CDN, no fetch). It opens offline from `file://` and follows the system light or dark theme.

## Regenerate

```
python3 tools/studio_hub/build_hub.py                  # writes tools/studio_hub/dashboard.html
python3 tools/studio_hub/build_hub.py --check          # exit 1 if the committed page is stale
python3 tools/studio_hub/build_hub.py --repo PATH --out PATH [--no-git]
python3 -m pytest tools/studio_hub/tests/test_build_hub.py -q
```

The build is read-only on the repo and deterministic: the same inputs give the same bytes. The only text that depends on the commit is the git stamp in the header (`git log -1`, between the `<!--git-->` markers). `--check` ignores that stamp, so committing the page does not make it stale by itself. The header also shows `data <hash>`, a sha256 of the embedded data.

Rebuild after any change to the files listed below, and after the QA suites write `qa_results.json`.

## Files

| File | What it does |
|---|---|
| `hub_data.py` | `collect(repo) -> dict`. Reads the repo files below; never imports or runs Blender specs, never uses the network. |
| `build_hub.py` | Renders the dict into `dashboard.html`; CLI above. |
| `data/pr_snapshot.json` | PR #35, #36 and #37 facts, taken once with `gh api` (GET). Refresh by hand. |
| `data/progress_snapshot.json` | Progress figures that are not in any repo file yet (the Megascans done count, concept-rebuild wave scores), each with its source. The page labels them *reported*. |
| `tests/test_build_hub.py` | collect() on the real repo, determinism, `--check`, HTML sanity. |

## What each section reads

| Section | Shows | Reads |
|---|---|---|
| Overview | KPI tiles, series strip (one box per episode, coloured by state), gates waiting on sai, lane counts, PR snapshot | everything below |
| Story & episodes | 7 seasons, the 24 planned episodes plus Pilot "The First Conch" and Teaser "The Anjalika": folder, shot count, 3D / AI / no-route counts, S/A/B/C grades, canon check, frame prompts, animatic, pipeline steps, open NEXT_TASKS, state. Parva table with the episodes each parva feeds and the share of its chapters used. | `studio/series_plan.md`, `studio/episodes/*/` (`shots.json`, `canon_check*`, `frame_prompts*`, `animatic*`), `preproduction/` (pilot), `docs/STATUS.md` (Episodes table), `studio/pipeline.md` (live step table), `docs/NEXT_TASKS.md`, `mahabharat-research/db/books.csv`, `chapters.csv`, `annotations/`, `studio/refs/asset-catalogue/digests/` |
| Concept rebuild | X/722 progress, CON vs REF, per-agent split (same formula as `targets.py`), wave scores (reported), visual verdicts from each spec's `VISUAL`, filterable table of all 722 targets | `studio/tools/blender/concept_rebuild/targets.py` (parsed with `ast`, not run), `studio/refs/library/03_concepts.csv`, `07_deep_style_matrix.csv`, `08_…`, `09_…`, `concept_rebuild/specs/*.py` (parsed with `ast`) |
| Cloud assets | Per-source rows, assets, CC-BY rows and whether each is in `CREDITS.md`; pick lists against the store figures in STATUS.md; Megascans documented vs reported; every register row (filter by source, kind, licence, status, credit); bucket inventory | `studio/refs/asset-catalogue/master_register/master_register.csv`, `*_picks.csv`, `CREDITS.md`, `INVENTORY.md`, `docs/STATUS.md` |
| Blockers & hardware | Three lanes (Sai Laptop, Naveen RTX 5090, Claude Cloud CPU) with ready / blocked / done cards, "blocked by" links, gates and the 9 Dec decisions | `docs/NEXT_TASKS.md` tables with Who / Blocked by columns, its gate checklist and background list; concept-rebuild specs per agent; QA results |
| QA | Pass / fail / warn per suite and a filterable check table (opens on failures). Shows a notice when no results exist. | `tools/studio_hub/qa_results.json` (list of `qa_common.Check` dicts) |
| Sources | The files behind every section | — |

## How lanes are assigned

A NEXT_TASKS row goes to **Naveen RTX 5090** when Naveen is in "Who", or the task or its blocker needs the 5090; to **Sai Laptop** when "Who" starts with sai; otherwise to **Claude Cloud CPU**. Filming the 10 moves and the Megascans batches are Sai Laptop cards; the five concept-rebuild agents and QA are Claude Cloud CPU cards. A card is *blocked* while any task it names in "Blocked by" is not done, or while it waits on something outside the board (for example "Naveen's time").

## Known limits

- The Megascans done count in the repo is the 5 Dec figure in `docs/STATUS.md`. The newer count is only in `data/progress_snapshot.json` until someone writes it into the repo (the live record is `megascans_state/batches_done.txt` on sai's PC).
- Per-target concept-rebuild scores are not committed (they sit next to the renders), so the page shows the wave median from the snapshot and each spec's own `VISUAL` verdicts.
- Shots without a `route` field (all of S1E01 for now) count as "No route".
