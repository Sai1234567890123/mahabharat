# Studio hub: Master Production Control Dashboard

`dashboard.html` is one self-contained page (inline CSS and vanilla JS, data embedded as JSON, no CDN, no fetch). It opens offline from `file://` and follows the system light or dark theme.

## Regenerate

Run from the repo root, in this order (the dashboard and the progress sheet read `qa_results.json`):

```
python3 tools/studio_hub/run_qa.py                     # writes tools/studio_hub/qa_results.json and docs/QA_AUDIT_REPORT.md
python3 tools/studio_hub/build_hub.py                  # writes tools/studio_hub/dashboard.html
python3 tools/studio_hub/build_progress_sheet.py       # writes docs/MASTER_PROGRESS_SHEET.md
```

Checks and options:

```
python3 tools/studio_hub/run_qa.py --check             # exit 1 if qa_results.json or QA_AUDIT_REPORT.md would change
python3 tools/studio_hub/run_qa.py --strict            # also exit 1 when any check fails
python3 tools/studio_hub/build_hub.py --check          # exit 1 if the committed page is stale
python3 tools/studio_hub/build_hub.py [--repo PATH] [--out PATH] [--no-git]
python3 tools/studio_hub/build_progress_sheet.py --check      # exit 1 if the sheet would change; writes nothing
python3 tools/studio_hub/build_progress_sheet.py --stdout     # print the sheet; writes nothing
python3 tools/studio_hub/build_progress_sheet.py --refresh-prs   # re-read PRs and branches with `gh api` (GET only)
python3 tools/studio_hub/qa_gate.py                    # before a PR: fails only on NEW QA failures (see QA_GATE.md)
python3 tools/studio_hub/verify_patches.py             # do the suggested patches really fix their checks? (scratch copy)
python3 -m pytest tools/studio_hub/tests -q
```

The build is read-only on the repo and deterministic: the same inputs give the same bytes. The only text that depends on the commit is the git stamp in the header (`git log -1`, between the `<!--git-->` markers). `--check` ignores that stamp, so committing the page does not make it stale by itself. The header also shows `data <hash>`, a sha256 of the embedded data.

Rebuild after any change to the files listed below, and after `run_qa.py` writes `qa_results.json`.

## Files

| File | What it does |
|---|---|
| `hub_data.py` | `collect(repo) -> dict`. Reads the repo files below; never imports or runs Blender specs, never uses the network. |
| `build_hub.py` | Renders the dict into `dashboard.html`; CLI above. |
| `run_qa.py` | Runs the seven QA suites below and writes `qa_results.json` and `docs/QA_AUDIT_REPORT.md`; CLI above. |
| `qa_shots.py`, `qa_passports.py`, `qa_credits.py`, `qa_assets.py`, `qa_library.py`, `qa_prompts.py`, `qa_concept_rebuild.py` | The QA suites (`a_shots`, `b_passports`, `c_credits`, `d_assets`, `e_library`, `f_prompts`, `g_concept_rebuild`); shared helpers in `qa_common.py`. `qa_shots.py`, `qa_credits.py` and `qa_assets.py --write-patches` write the bulk patches in `patches/`. |
| `patches/` | Suggested bulk fixes: `shot_routes.json`, `credits_missing.md`, `asset_id_fixes.csv`. Nothing applies them by itself. |
| `verify_patches.py` | Applies each suggested patch in a scratch copy of the repo (never the repo itself), re-runs the suites and writes `patch_verification.json` (`--stdout` prints it instead). |
| `qa_gate.py`, `qa_baseline.json` | The ratchet gate: fails only on a check that is newly failing against the baseline. See [`QA_GATE.md`](QA_GATE.md). |
| `build_progress_sheet.py` | Writes [`docs/MASTER_PROGRESS_SHEET.md`](../../docs/MASTER_PROGRESS_SHEET.md); its PR tables read `data/prs_progress_snapshot.json`. CLI above. |
| `stream_check.py`, `data/streams_snapshot.json` | The parallel-stream folder guard. See [`STREAMS.md`](STREAMS.md). |
| `data/pr_snapshot.json` | PR #35, #36 and #37 facts, taken once with `gh api` (GET). Refresh by hand. |
| `data/progress_snapshot.json` | Progress figures that are not in any repo file yet (the Megascans done count, concept-rebuild wave scores), each with its source. The page labels them *reported*. |
| `tests/` | One test file per tool (`test_build_hub.py`, `test_progress_sheet.py`, `test_qa_*.py`, `test_stream_check.py`, `test_verify_patches.py`; `test_qa_*.py` includes the gate). |
| `tests/test_build_hub.py` | collect() on the real repo, determinism, `--check`, HTML sanity (no external `src`/`href`, nothing fetched), the round-2 panels, missing-input fallbacks, `node --check` on the page script, and a jsdom smoke test that clicks every tab, arrows through the tablist, opens a patch and follows a deep link (skipped when node or jsdom is missing; point `HUB_JSDOM` at jsdom's module path if node cannot resolve it). |

## What each section reads

| Section | Shows | Reads |
|---|---|---|
| Overview | KPI tiles, series strip (one box per episode, coloured by state), gates waiting on sai, lane counts, PR snapshot | everything below |
| Story & episodes | 7 seasons, the 24 planned episodes plus Pilot "The First Conch" and Teaser "The Anjalika": folder, shot count, 3D / AI / no-route counts, S/A/B/C grades, canon check, frame prompts, animatic, pipeline steps, open NEXT_TASKS, state. Parva table with the episodes each parva feeds and the share of its chapters used. | `studio/series_plan.md`, `studio/episodes/*/` (`shots.json`, `canon_check*`, `frame_prompts*`, `animatic*`), `preproduction/` (pilot), `docs/STATUS.md` (Episodes table), `studio/pipeline.md` (live step table), `docs/NEXT_TASKS.md`, `mahabharat-research/db/books.csv`, `chapters.csv`, `annotations/`, `studio/refs/asset-catalogue/digests/` |
| Concept rebuild | X/722 progress, CON vs REF, per-agent split (same formula as `targets.py`), wave scores (reported), visual verdicts from each spec's `VISUAL`, filterable table of all 722 targets | `studio/tools/blender/concept_rebuild/targets.py` (parsed with `ast`, not run), `studio/refs/library/03_concepts.csv`, `07_deep_style_matrix.csv`, `08_…`, `09_…`, `concept_rebuild/specs/*.py` (parsed with `ast`) |
| Cloud assets | Per-source rows, assets, CC-BY rows and whether each is in `CREDITS.md`; pick lists against the store figures in STATUS.md; Megascans documented vs reported; every register row (filter by source, kind, licence, status, credit); bucket inventory | `studio/refs/asset-catalogue/master_register/master_register.csv`, `*_picks.csv`, `CREDITS.md`, `INVENTORY.md`, `docs/STATUS.md` |
| Blockers & hardware | Three lanes (Sai Laptop, Naveen RTX 5090, Claude Cloud CPU) with ready / blocked / done cards, "blocked by" links, gates and the 9 Dec decisions | `docs/NEXT_TASKS.md` tables with Who / Blocked by columns, its gate checklist and background list; concept-rebuild specs per agent; QA results |
| Teaser shots | One card per shot of the teaser (22): act, duration, grade, route 3D/AI, characters, the captured move it needs and whether that move is filmed, its render-queue job and state, the QA checks that name it, and a plain list of what blocks it. Filters by state and route, plus a sortable table and the render-queue job list. A shot is *blocked* while its render job is blocked (the job's `blocked_reason` is shown), it has no job, or a QA check on it fails; a missing move on a shot whose job already renders (A06's hand-keyed proof) is shown as a later replacement, not a blocker. | `studio/episodes/ep01_arjuna_vs_karna/shots.json`, `studio/tools/moves_automation/moves_map.py` (`MOVES`, parsed with `ast`, never imported), `render_queue.json` (`jobs`: `state`/`status` if present, else blocked when `blocked_reason` is set, else ready), `qa_results.json` (checks whose id or target names the shot, outside `archive/` and other episodes) |
| Move capture | The 10 moves: id, folder, description, heroes, teaser shots served (coloured by shot state), expected length, acceptance-check count, capture status, the open/done gate from NEXT_TASKS, and a link to the ChArUco checklist with its ticked/total boxes and sections. A move is *not filmed* until a folder starting `moveNN` or a `reports/` or `captured/<folder>.json` exists in the repo (the footage itself lives on sai's PC). | `moves_map.py` (ast), the repo tree, `CHARUCO_CHECKLIST.md`, `docs/NEXT_TASKS.md` |
| QA | One stacked pass/warn/fail/skip bar per suite with the suite's `TITLE`; status toggles (opens on fail), suite filter, search, and a patch viewer: select a row (click or Enter) to see its detail and suggested patch in a `<pre>`. Suites are discovered from the results file, so new ones (`e_library`, `f_prompts`, `g_concept_rebuild`) appear on the next build with no code change. Patches are embedded only for checks that do not pass, each cut at 6,000 characters. Shows a notice when no results exist. | `tools/studio_hub/qa_results.json`; `SUITE`/`TITLE` from each `tools/studio_hub/qa_*.py` (ast) |
| Parva timeline | (Overview and Story tabs) An inline SVG: 18 equal-width parva bands, and below them one bar per episode, Pilot and Teaser from the first to the last chapter it adapts, one block of rows per season, coloured by production state. Each bar is focusable; click or Enter opens the episode. | the Story data above |
| Sources | The files behind every section | — |

## Keyboard and deep links

The section list is a WAI-ARIA tablist: Tab reaches the selected tab, the arrow keys, Home and End move between tabs, and each panel is labelled by its tab. Every table's first column is a row header (`th scope="row"`), column headers have `scope="col"`, focus is always visible, and a "Skip to content" link comes first. The address keeps the open tab (`dashboard.html#qa`); `#teaser:A06` and `#moves:move02` open a tab and highlight one shot or move.

## How lanes are assigned

A NEXT_TASKS row goes to **Naveen RTX 5090** when Naveen is in "Who", or the task or its blocker needs the 5090; to **Sai Laptop** when "Who" starts with sai; otherwise to **Claude Cloud CPU**. Filming the 10 moves and the Megascans batches are Sai Laptop cards; the five concept-rebuild agents and QA are Claude Cloud CPU cards. A card is *blocked* while any task it names in "Blocked by" is not done, or while it waits on something outside the board (for example "Naveen's time").

## Known limits

- The Megascans done count in the repo is the 5 Dec figure in `docs/STATUS.md`. The newer count is only in `data/progress_snapshot.json` until someone writes it into the repo (the live record is `megascans_state/batches_done.txt` on sai's PC).
- Per-target concept-rebuild scores are not committed (they sit next to the renders), so the page shows the wave median from the snapshot and each spec's own `VISUAL` verdicts.
- Shots without a `route` field (all of S1E01 for now) count as "No route".
- The render queue has no per-job result in git (the dispatcher writes those on the render PC), so a teaser shot reads *done* only if a later `render_queue.json` carries `state: done`.
- Capture status only sees what is committed; filmed clips on sai's PC count once their folder or report is in the repo.
