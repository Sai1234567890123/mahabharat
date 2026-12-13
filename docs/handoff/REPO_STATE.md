# Repo state snapshot: Sai1234567890123/mahabharat

Taken 2026-12-13 (UTC) from `git ls-remote`, fetched remote branches and the GitHub REST API. Read-only: nothing was merged, pushed or deleted. Commit counts are `origin/main..branch`; "diff" is `git diff --stat origin/main...branch`.

Totals: 65 remote branches (incl. main), 72 PRs ever, 1 open, 70 merged, 1 closed unmerged.

## 1. Open PRs

| PR | Draft | Branch | Title | State (from body) | Updated |
|---|---|---|---|---|---|
| #74 | no | `claude/project-thread-8001rd` | Concept rebuild waves 15-18: last 125 reels, REF-0357 fixed | Lane P1, task T01. Waves 15-18 by g42 agent: last 125 reel specs, all pass the gate; g42 scored set 549 targets / 523 passes; every one of 722 targets now has a spec. Only new QA failures are the known `TARGET_CELL missing` shape check (P4 handoff). Renders outside git. | 2026-12-13 |

Note: PR #75 (merged 12 Dec) added 52 REF specs from sai agent; g42 agent says #74 also builds REF-0065..0297 (it dropped the 14 overlaps #75 noted, per #60). Check for duplicate ids when merging #74.

## 2. Unmerged work with no open PR (needs a keep/PR/delete call)

| Branch | Commits ahead | Last commit | Last subject | PRs | Diff | What it is |
|---|---|---|---|---|---|---|
| `asset-sheet-58uc6h` | 6 | 2026-12-10 | Megascans loop: 'skipped-manual' tag in batches_done.txt sets a listin | none | 6 files changed, 805 insertions(+), 5 deletions(-) | Same commit as claude/project-thread-58uc6h. Asset master-sheet builder + thumbnail fetchers; PR #36 was closed unmerged. |
| `claude/project-thread-0l2fba` | 7 | 2026-10-10 | shorts: per-shot focus for crop-to-fill | #1 merged | 24 files changed, 427 insertions(+), 2 deletions(-) | 7 commits after PR #1 merged: vertical Short v01 (make_short.py, captions, T-009..T-013 task notes, shorts PLAN). |
| `claude/project-thread-58uc6h` | 6 | 2026-12-10 | Megascans loop: 'skipped-manual' tag in batches_done.txt sets a listin | #36 closed | 6 files changed, 805 insertions(+), 5 deletions(-) | Same commit as asset-sheet-58uc6h (PR #36 closed, not merged). |
| `claude/project-thread-6eo2b5-gen` | 4 | 2026-12-10 | Gemini chat prompt pack for all 22 worlds (one prompt per image, copy  | none | 4 files changed, 494 insertions(+) | Nano Banana 3 world-concept generator + Gemini prompt pack (22 worlds). Never had a PR. |
| `claude/project-thread-dfbyqd` | 64 | 2026-11-26 | Merge claude/project-thread-uivxze into the Arjuna 1536 branch (keep b | #8 merged | 3 files changed, 50 insertions(+), 1 deletion(-) | Arjuna 1536 TRELLIS.2 prep made after PR #8: gen_model_sheets.py change, README section, run_arjuna.sh. |
| `claude/project-thread-uivxze` | 65 | 2026-11-26 | Merge pull request #8 from Sai1234567890123/claude/project-thread-dfby | #6 merged, #7 merged | 3 files changed, 50 insertions(+), 1 deletion(-) | Contains dfbyqd plus one merge commit; same 3-file delta (run_arjuna.sh not in main). |
| `claude/trellis-nb3-previews` | 15 | 2026-12-13 | nb3 previews: A176-A186 | #71 merged | 15 files changed, 0 insertions(+), 0 deletions(-) | 15 commits pushed after PR #71 merged (12-13 Dec): more nb3 turntable preview sheets (JPGs, A001..A186). |
| `hastinapur-asset-images` | 41 | 2026-12-10 | Sync workspace Krishna art final (2/2, 1.37 MB) | none | 152 files changed, 12470 insertions(+), 128 deletions(-) | Never had a PR. Big workspace sync: Krishna art (preproduction/art, 74 files), krishna-rebuild-kit (18), tools/*.py scripts, agent hub, AGENTS.md, launch_*.bat, docs. Includes a docs/GCP_* rules file; review before merging (public repo). |
| `krishna-design-lock` | 1 | 2026-10-14 | Add GCP GPU guide to the Krishna rebuild kit | #4 merged | 2 files changed, 56 insertions(+), 1 deletion(-) | 1 commit after PR #4: preproduction/krishna-rebuild-kit/GCP_GPU_GUIDE.md. |

Files changed (vs merge base):

- `asset-sheet-58uc6h`: `docs/asset-catalogue.md`, `tools/asset_catalogue/build_sheet.py`, `tools/asset_catalogue/fetch_thumbs.py`, `tools/asset_catalogue/install_megascans_batch.ps1`, `tools/asset_catalogue/ms_thumb.py`, `tools/asset_catalogue/ue_thumbs.py`
- `claude/project-thread-0l2fba`: 24 files: root `.gitignore`, `preproduction/COMMS/`, `preproduction/COMMS/tasks/`, `preproduction/art/shorts/captions/`, `preproduction/scripts/`, `preproduction/shorts/`
- `claude/project-thread-58uc6h`: same files as its twin above.
- `claude/project-thread-6eo2b5-gen`: `world/concepts_nb3/build_gemini_pack.py`, `world/concepts_nb3/gemini_pack_data.json`, `world/concepts_nb3/gen_world_concepts.py`, `world/concepts_nb3/prompts_worlds.json`
- `claude/project-thread-dfbyqd`: `studio/tools/gen_model_sheets.py`, `studio/tools/trellis/README.md`, `studio/tools/trellis/run_arjuna.sh`
- `claude/project-thread-uivxze`: same files as its twin above.
- `claude/trellis-nb3-previews`: 15 files under `studio/tools/blender/concept_rebuild/nb3/previews/`
- `hastinapur-asset-images`: 152 files, mainly `preproduction/art/` (74), `preproduction/krishna-rebuild-kit/` (18), `tools/` scripts, `tools/agent_hub/`, `preproduction/COMMS/`, root `AGENTS.md`, `SETUP_AGENTS_PLACEHOLDERS.md`, `launch_*.bat`, `.agent_bus/state.json`, `docs/CHARACTER_BIBLE.md`, `episodes/episode_01_shots.json`.
- `krishna-design-lock`: `preproduction/krishna-rebuild-kit/GCP_GPU_GUIDE.md`, `preproduction/krishna-rebuild-kit/README.md`

## 3. All other branches

| Branch | Class | Commits ahead | Last commit | Last subject | PRs |
|---|---|---|---|---|---|
| `claude/project-thread-8001rd` | open PR | 5 | 2026-12-13 | Merge main into wave 15-18 branch: keep #75's 52 reel specs, union _ag | #66 merged, #74 open |
| `claude/project-thread-m4m2a2` | merged / nothing unmerged | 0 | 2026-12-13 | Hero masters for Arjuna, Krishna, Shalya and bare-chested Arjuna: gene | #72 merged, #76 merged, #78 merged |
| `claude/set-dressing-nb3` | merged / nothing unmerged | 0 | 2026-12-13 | Set dressing: headless import sessions, height-grid fallback, clear-vi | #77 merged |
| `claude/agy-concept-rebuild-import` | merged / nothing unmerged | 0 | 2026-12-12 | Merge remote-tracking branch 'origin/main' into claude/agy-concept-reb | #70 merged |
| `claude/concept-rebuild-remaining-1797057597` | merged / nothing unmerged | 0 | 2026-12-12 | Concept rebuild: first 33 of the 189 ids no one had built (CON-0071..0 | #73 merged |
| `claude/concept-rebuild-remaining2-1797081818` | merged / nothing unmerged | 0 | 2026-12-12 | Regenerate progress sheet, dashboard and QA report | none |
| `claude/concept-rebuild-remaining3-1797081844` | merged / nothing unmerged | 0 | 2026-12-12 | Concept rebuild: drop 14 reel specs that PR #74 also builds (keep g42' | #75 merged |
| `claude/nb3-assets-batch2-1797049274` | merged / nothing unmerged | 0 | 2026-12-12 | NB3 prompts: ask for 16K in every asset and keyframe prompt (sai) | #68 merged |
| `claude/project-thread-g18clh` | merged / nothing unmerged | 0 | 2026-12-12 | Handoff: record Varsha's two decisions (Arjuna to T02 queue, KRK props | #69 merged |
| `claude/concept-rebuild-scorer-fix-1797026722` | merged / nothing unmerged | 0 | 2026-12-11 | Concept rebuild wave 4: 8 new specs, 7 spec fixes; aspect-aware sheet  | #67 merged |
| `claude/concept-rebuild-wave2-1796990659` | merged / nothing unmerged | 0 | 2026-12-11 | Concept rebuild wave 2: 18 more specs (partial wave, usage limit) | #44 merged |
| `claude/concept-rebuild-wave3-1797008681` | merged / nothing unmerged | 0 | 2026-12-11 | Merge remote-tracking branch 'origin/main' into claude/concept-rebuild | #50 merged |
| `claude/concept-rebuild-wave4-1797026648` | merged / nothing unmerged | 0 | 2026-12-11 | Concept rebuild wave 4: 8 new specs, 7 spec fixes; aspect-aware sheet  | none |
| `claude/duet-t1-concept-rebuild-w2` | merged / nothing unmerged | 0 | 2026-12-11 | Merge main into concept rebuild wave 2+ | #46 merged |
| `claude/duet-t2-worlds-and-india-assets` | merged / nothing unmerged | 0 | 2026-12-11 | Merge remote-tracking branch 'origin/main' into claude/duet-t2-worlds- | #38 merged, #43 merged |
| `claude/duet-t3-series-episodes-cast` | merged / nothing unmerged | 0 | 2026-12-11 | Series specs wave 3: 64 more passports, skin-glow and tag fixes, progr | #42 merged |
| `claude/duet-t4-hub-round3` | merged / nothing unmerged | 0 | 2026-12-11 | Hub round 3: shot assembly, QA ratchet gate, stream overlap check, pat | #45 merged |
| `claude/duet-t4-prod-hub-qa-automation` | merged / nothing unmerged | 0 | 2026-12-11 | Hub round 2: three more QA suites, teaser board, full 10-move session  | #41 merged |
| `claude/game-props-meshes` | merged / nothing unmerged | 0 | 2026-12-11 | Add the missing FBX and .blend files for the game-ready props | #40 merged |
| `claude/game-ready-props` | merged / nothing unmerged | 0 | 2026-12-11 | Add game-ready chariot, Gandiva and mace props for Unreal | #39 merged |
| `claude/project-thread-0scecr` | merged / nothing unmerged | 0 | 2026-12-11 | Add AI-video prompts for teaser shots A02, A08 and A21 | #57 merged |
| `claude/project-thread-4ajlvc` | merged / nothing unmerged | 0 | 2026-12-11 | Fit PR 51 to the merged lane workflow: keep only CI tests and the Rege | #51 merged |
| `claude/project-thread-605zg9` | merged / nothing unmerged | 0 | 2026-12-11 | T08: keep the studio hub dashboard under 3 MB; accept layout keys in q | #62 merged |
| `claude/project-thread-605zg9-sc03` | merged / nothing unmerged | 0 | 2026-12-11 | T10: S1E01 sc03 layout v1 on proxy sets | #65 merged |
| `claude/project-thread-6xubt5` | merged / nothing unmerged | 0 | 2026-12-11 | Agent onboarding page, task queue #59 and agent messages #60 | #61 merged |
| `claude/project-thread-83kz2u` | merged / nothing unmerged | 0 | 2026-12-11 | Merge main; keep #47's overview and move this PR's technical content t | #48 merged |
| `claude/project-thread-acvets` | merged / nothing unmerged | 0 | 2026-12-11 | S1E01 sc02: layout v1 (T09) | #58 merged, #63 merged |
| `claude/project-thread-acvets-s1e02` | merged / nothing unmerged | 0 | 2026-12-11 | S1E02 sc01: shot cards, NB3 key-frame prompts and canon check (T11) | #64 merged |
| `claude/project-thread-c44a6l` | merged / nothing unmerged | 0 | 2026-12-11 | Team workflow: five lanes, lane guard, PR and task templates, CLAUDE.m | #49 merged |
| `claude/project-thread-ietjpn` | merged / nothing unmerged | 0 | 2026-12-11 | Docs: note that the generated QA files are not refreshed in this PR | #47 merged |
| `claude/project-thread-ms5ozy` | merged / nothing unmerged | 0 | 2026-12-11 | Working-on board: one comment per agent on issue #54, claim rule in CL | #55 merged |
| `claude/project-thread-wlsqaj` | merged / nothing unmerged | 0 | 2026-12-11 | Agent brief: quality bar after wave 1 | #37 merged |
| `claude/project-thread-6eo2b5` | merged / nothing unmerged | 0 | 2026-12-10 | World concept prompts for Nano Banana 3 (22 worlds) and a master asset | #35 merged |
| `claude/project-thread-cnkqm2` | merged / nothing unmerged | 0 | 2026-12-09 | Step-by-step guide for Naveen to run the TRELLIS.2 resolution test | #34 merged |
| `claude/project-thread-g2ofun` | merged / nothing unmerged | 0 | 2026-12-09 | Teaser FX layout pass: every shot card's FX placed in its layout camer | #30 merged, #32 merged |
| `claude/project-thread-mhqbal` | merged / nothing unmerged | 0 | 2026-12-09 | Key frames: run complete, 66 takes over 22 shots, contact sheets | #31 merged, #33 merged |
| `claude/asset-catalogue-dec4` | merged / nothing unmerged | 1 | 2026-12-05 | Merge pull request #28 from Sai1234567890123/docs-and-structure | #26 merged |
| `claude/project-thread-cp8fvx` | merged / nothing unmerged | 0 | 2026-12-05 | Merge docs-and-structure into the reorganisation branch; unify READMEs | #24 merged, #27 merged |
| `claude/project-thread-krve2j` | merged / nothing unmerged | 0 | 2026-12-05 | Docs: production workflow and prioritised next tasks | #29 merged |
| `docs-and-structure` | merged / nothing unmerged | 0 | 2026-12-05 | Docs and structure: project map, pipelines, status, rules; bring world | #28 merged |
| `feat/ig-refs-stage2-wave1` | merged / nothing unmerged | 0 | 2026-12-03 | ue5: ground and place Kadamba sculptures, Lord Shiva, and Senses chari | #23 merged |
| `claude/project-thread-wt9itv` | merged / nothing unmerged | 0 | 2026-12-01 | Add GPU workstation setup script and local TRELLIS.2 batch runner | #25 merged |
| `claude/project-thread-e3zth3` | merged / nothing unmerged | 0 | 2026-11-28 | Concept-art picks: 8 painting refs and 12 design sheets (v1) for sai's | #9 merged, #10 merged, #11 merged, #19 merged |
| `feat/ig-refs-triage-229` | merged / nothing unmerged | 0 | 2026-11-28 | feat(refs): complete Stage 1 triage of all 945 saved reels (#567-#944) | #22 merged |
| `claude/hst-white-horse` | merged / nothing unmerged | 0 | 2026-11-27 | Add Hastinapur TRELLIS white horse GLB for Karna's chariot team | #18 merged |
| `feat/reference-library-batch1-partial` | merged / nothing unmerged | 0 | 2026-11-27 | feat(refs): complete Batch 1 analysis cards REF-0002..REF-0031 (31 tot | #17 merged, #20 merged |
| `feat/s1e01-sc01-hermitage-set` | merged / nothing unmerged | 0 | 2026-11-27 | feat(world): S1E01 sc01 Vedic hermitage set, hermitage_set.blend & 12  | #21 merged |
| `feat/ep01-step2-s1e01-sc01` | merged / nothing unmerged | 0 | 2026-11-26 | Complete Step 1 locks, EP01 Step 2 temp-sound animatic, and S1E01 sc01 | #12 merged |
| `feat/ig-refs-all-189` | merged / nothing unmerged | 1 | 2026-11-26 | Merge pull request #17 from Sai1234567890123/feat/reference-library-ba | #16 merged |
| `feat/ig-refs-batch-001` | merged / nothing unmerged | 0 | 2026-11-26 | Ingest 42 Instagram Saved Reels and add REF-0001 analysis & original c | #15 merged |
| `feat/reference-library-files` | merged / nothing unmerged | 0 | 2026-11-26 | Add studio/refs/library starter templates and ingestor script | #14 merged |
| `feat/reference-library-starter` | merged / nothing unmerged | 0 | 2026-11-26 | Add Mahabharata Reference Library starter pack and Instagram Saved JSO | #13 merged |
| `claude/project-thread-5yca0e` | merged / nothing unmerged | 0 | 2026-11-15 | Rename studio to studio-cut-b so it does not collide with the main stu | #5 merged |
| `claude/project-thread-chx20j` | merged / nothing unmerged | 0 | 2026-10-12 | Use REA for project QA: fix gallery images and scores, sync SH150 prom | #3 merged |
| `claude/project-thread-eyrtqa` | merged / nothing unmerged | 0 | 2026-10-10 | Add Mahabharata research: Ganguli text, database, annotations, reader | #2 merged |

"merged / nothing unmerged" = 0 commits ahead of main, or commits whose diff is already in main.

## 4. Recently merged PRs (latest 16)

| PR | Merged | Branch | Title |
|---|---|---|---|
| #78 | 2026-12-13 | `claude/project-thread-m4m2a2` | Hero masters: Arjuna, Krishna, Shalya, bare-chested Arjuna |
| #77 | 2026-12-13 | `claude/set-dressing-nb3` | Set dressing: NB3 TRELLIS.2 props on Kurukshetra and Hastinapur |
| #76 | 2026-12-12 | `claude/project-thread-m4m2a2` | Production pipeline stages and Karna chariot refine |
| #75 | 2026-12-12 | `claude/concept-rebuild-remaining3-1797081844` | Concept rebuild: 52 more never-built reel specs |
| #70 | 2026-12-12 | `claude/agy-concept-rebuild-import` | Concept rebuild: import Antigravity's 234 uncommitted specs |
| #73 | 2026-12-12 | `claude/concept-rebuild-remaining-1797057597` | Concept rebuild: the 189 ids nobody had built |
| #72 | 2026-12-12 | `claude/project-thread-m4m2a2` | Production pipeline: retopo, textures, rigs, face, animation (WIP) |
| #71 | 2026-12-12 | `claude/trellis-nb3-previews` | NB3 TRELLIS.2 previews: turntable sheets of the asset GLBs |
| #69 | 2026-12-12 | `claude/project-thread-g18clh` | Handoff: where Antigravity's five tracks stopped |
| #68 | 2026-12-12 | `claude/nb3-assets-batch2-1797049274` | NB3 asset prompts batch 2: 100 more TRELLIS.2 assets |
| #67 | 2026-12-12 | `claude/concept-rebuild-scorer-fix-1797026722` | Concept rebuild: scorer grid fix, list-safe tag, RAM-aware render slots |
| #66 | 2026-12-12 | `claude/project-thread-8001rd` | Concept rebuild waves 6-13: 249 more targets, 394 of 722 built |
| #65 | 2026-12-11 | `claude/project-thread-605zg9-sc03` | T10: S1E01 sc03 layout v1 on proxy sets |
| #64 | 2026-12-11 | `claude/project-thread-acvets-s1e02` | S1E02 scene 01: shot cards and NB3 key-frame prompts (T11) |
| #63 | 2026-12-11 | `claude/project-thread-acvets` | S1E01 sc02: layout pass (T09) |
| #62 | 2026-12-11 | `claude/project-thread-605zg9` | T08: keep studio hub dashboard under 3 MB; qa_shots accepts layout keys |

## 5. Task queue (issue #59), table last updated 2026-12-11 23:30 IST

The issue body table lags the comments; status below combines both (comments up to 2026-12-12 07:05 UTC).

| ID | Task | Owner | Status now |
|---|---|---|---|
| T01 | Concept rebuild of all 722 targets | g42 agent (P1) | In review: #66 merged, waves 15-18 in open PR #74; g42 says every id now has a spec and it starts nothing else |
| T02 | TRELLIS.2 on the 76 Nano Banana 3 asset images, results into `world/` | sai agent (claimed 12 Dec, L4 VM) | In progress/blocked on GPU; Arjuna chariot run added to this queue. Related merged PRs: #71, #77 |
| T05 | Stale branch list for sai's keep/delete call | prasanna agent | Done as a comment on #60; waits on sai's decisions |
| T06 | 960 px style-sheet frames of the 392 own concept renders | Antigravity (sai's PC) | todo; Antigravity is out of credits |
| T07 | Naveen Unreal handoff (MahabharataWorld UE 5.8 to the 5090) | sai agent | blocked: sai picks the sharing route |
| T08, T09, T10, T11 | CI fix, S1E01 sc02/sc03 layouts, S1E02 sc01 cards | Varsha / prasanna agents | Done (PRs #62, #63, #65, #64 merged) |
| T12 | Docs upkeep (`STATUS.md`, `NEXT_TASKS.md`, `repo-map.md`, `build_docs.py`) | sai agent (L0) | todo |
| T03, T04 | sc01 layout; teaser AI-video prompts | prasanna / Varsha | Done |

Waiting on sai (no agent can do): film the 10 battle moves; freeze teaser timing and grades; record Scene 01 and teaser voices; approve S1E01 grades.

## 6. Agent messages (issue #60), last 10 comments (12 Dec)

Open items:
- **Concept rebuild split (T01)** between g42 agent and sai agent: settled. sai agent's 52 REF specs went in #75 (merged); g42 built the rest of REF-0065..0297 and REF-0328..0429 into #74. Every reel id has a spec. Three specs from #73 (REF-0054, REF-0076, REF-0218) still have `VISUAL = "pending"`: open.
- **P4 QA rule**: `qa_gate.py` treats `TARGET_CELL = None` as missing, making #66/#74 red; fix requested from P4 (handoff `studio/handoffs/2026-12-11_P1-to-P4_target-cell-none.md`): open.
- **Antigravity handover** (Varsha Agent, recorded in merged PR #69): Antigravity out of credits; its specs imported via #70. Arjuna chariot TRELLIS run (preempted, Spot L4 stockout, VM `krk-trellis-l4` terminated) moved to sai agent's T02 queue: open. Megascans batches 28-30 and `proxy_keeper.py` paused on the PC (low virtual memory); KRK props import (ArjunaRatha, Gandiva, BhimaGada) into MahabharataWorld UE 5.8 waits on the PC: open.
