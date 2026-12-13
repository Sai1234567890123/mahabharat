# Next 10 days plan: 14 to 23 Dec 2026

Written 13 Dec 2026 for the ten days sai and friends work from three Claude Pro accounts. These accounts see only
this GitHub repo. They cannot see the old Claude project, its memory or its files. Everything they need is in
`docs/handoff/` and on issues #54, #59 and #60. If this plan disagrees with sai's own message, sai wins.

Read with: [`PICKUP_GUIDE.md`](PICKUP_GUIDE.md), [`HANDOFF_2026-12-13.md`](HANDOFF_2026-12-13.md),
[`REPO_STATE.md`](REPO_STATE.md), `PROJECT_HISTORY.md` (in this folder, if present), [`memory/`](memory/).

## 1. How to start

1. **Account A** takes **L0** (lead, integrator, acts as "sai agent", owns the teaser `ep01_arjuna_vs_karna`) and **P3** (S1E01 and S1E02 scenes, cast passports) in a separate session.
2. **Account B** takes **P2** (worlds, `world/set_dressing/` for Unreal, Megascans use lists, TRELLIS prep, FX library, India pack).
3. **Account C** takes **P4** (QA gate, Megascans script, FreeMoCap intake, Naveen 5090 runbook and render queue) and **P1** (concept rebuild loose ends) in a separate session.
4. One session runs one lane. Pro usage windows reset every few hours, so size each task for one sitting.
5. First thing in every session: read #54, #59 and #60, claim on #59 and #54, then branch from the latest `main`.

## 2. Day by day

Days run Monday 14 Dec to Wednesday 23 Dec. "Done" is the check the agent runs before it reports the task done.
Every PR is a draft, first line `Lane: <lane>`, and passes `python3 tools/lane_guard.py --lane <lane>` and
`python3 tools/studio_hub/qa_gate.py --changed-only` with no new failures.

| Day | Account (lane) | Task | Output | Done-check |
|---|---|---|---|---|
| 1 Mon 14 Dec | A (L0) | Take over as sai agent. Add the tasks of this plan to the #59 table (T13 onward, one row per task below). Post the account and lane map on #60. Review PR #74: list REF ids that appear in both #74 and main (PR #75). | Updated #59 table, a #60 message, a review comment on #74 | #59 shows owners for every new task; the #74 comment names each duplicate id or says "none" |
| 1 Mon 14 Dec | B (P2) | Prepare the import of the 11 extra cleaned TRELLIS models and the re-dress of Kurukshetra and Hastinapur. Update `world/set_dressing/` config and README with a short run sheet for sai. | Draft PR in `world/set_dressing/`, a run sheet sai can follow | Run sheet lists every command in order, says "pause Megascans first", and names the log to check |
| 1 Mon 14 Dec | C (P4) | Fix the QA rule that fails on `TARGET_CELL = None` (P1 handoff), so PR #74 goes green. | Draft PR in `tools/studio_hub/` | `qa_gate.py` run against #74's files shows no `TARGET_CELL` failures; CI `tests` green |
| 2 Tue 15 Dec | A (L0) | T12 docs upkeep: refresh `docs/STATUS.md`, `docs/NEXT_TASKS.md`, `docs/repo-map.md` to the 13 Dec state; fold in open `studio/handoffs/` notes. | Draft PR (L0) | Docs match the handoff note; no billing figures; lane guard L0 passes |
| 2 Tue 15 Dec | B (P2) | Hastinapur close-ups: fix the `NB3_CAM_*` camera list and prop spacing in the dress config so the redo needs one run. | Same or follow-up draft PR in `world/set_dressing/` | Config validates (script dry run or JSON check); camera list documented in the README |
| 2 Tue 15 Dec | C (P1) | Fill `VISUAL` for REF-0054, REF-0076 and REF-0218 and re-score them. Do not push to g42 agent's #74 branch. | Draft PR in `studio/tools/blender/concept_rebuild/` | The three specs build and pass the gate; renders stay outside git |
| 3 Wed 16 Dec | A (L0) | Teaser (Arjuna vs Karna) task 6b prep: assemble all 22 shots from the moves library with stand-in moves where the 10 filmed moves are missing, so filmed moves drop straight in later. | Assembly script or update in `studio/episodes/ep01_arjuna_vs_karna/`, a 960x540 draft render outside git | Draft plays all 22 shots at the frozen-candidate timing; PR lists each shot as "stand-in" or "final move" |
| 3 Wed 16 Dec | B (P2) | Megascans use lists: map the finished Megascans picks (batches 1 to 28) to the worlds that need them (Kurukshetra, Hastinapur, hermitage, Dwaraka). Read-only; starts no batch. | `studio/assets/` CSV or markdown per world | Every listed asset id exists in the picks list; no download or batch started |
| 3 Wed 16 Dec | C (P4) | Naveen 5090 day-one sheet: tighten `docs/NAVEEN_5090_RUNBOOK.md` parts 0, 1, 4 and 5 (install check, TRELLIS on one prop, EEVEE A06 benchmark) into one checklist. Set the repo copy of the Megascans script's default bucket to the new account's bucket, with a note: do not recopy it to the PC while batches 29 to 43 run. | Draft PR (P4) | Runbook checklist fits on one screen; script change is one line plus a comment; no keys or amounts |
| 4 Thu 17 Dec | A (P3) | S1E01 "The Scribe" scene 01 production pack: line sheet for sai to record, shot status per shot, what each shot needs (rig, set, FX) before animation. | `studio/episodes/s1e01_the_scribe/sc01/` production notes | Every shot in sc01 `shots.json` has a row; lines match `dialogue_cues.md` |
| 4 Thu 17 Dec | B (P2) | Hermitage set check for S1E01 sc01, sc02 and sc03: compare each set camera with the shot list, fix gaps in `world/hermitage/`, list sc03 proxy sets still to build. | Draft PR in `world/` | Each sc01 camera has its set pieces; missing pieces listed in the PR |
| 4 Thu 17 Dec | C (P4) | FreeMoCap intake ready for the 10 battle moves: dry run of `studio/tools/moves_automation/` on a sample clip, plus a folder checklist for sai (`move01_salute/` and so on). | Draft PR (P4), checklist in the moves folder README | Dry run finishes with no error; checklist names all 10 moves and the calibration clip |
| 5 Fri 18 Dec | A (L0) | Teaser key frames and colour script (task 4): dawn gold, battle haze, darkening sun, cold aftermath. Draft only; sai picks. Writes prompts, runs no paid generation. | `studio/episodes/ep01_arjuna_vs_karna/` colour script and prompt notes | Every one of the 22 shots has a colour beat; nothing paid started |
| 5 Fri 18 Dec | B (P2) | Re-make prompts for A048 Mandapa and A061 Ruined shrine (both failed TRELLIS twice). Prepare the next 100-image TRELLIS list for the 5090 (not the cloud). | Prompt file and a manifest in `world/`; handoff note to L0 for any `studio/tools/trellis/` change | Manifest has 100 rows with image names; no VM started |
| 5 Fri 18 Dec | C (P4) | Full QA run; regenerate `docs/QA_AUDIT_REPORT.md` and `docs/MASTER_PROGRESS_SHEET.md`; post the top failures per lane on #60. | Draft PR (P4), a #60 message | Report dated 18 Dec; each failure group has a lane and an owner |
| 6 Sat 19 Dec | A (P3) | Lock-ready look sheets for Vyasa, Ganesha and Brahma (task 13): passports finished and sheet prompts written; 3D waits for the 5090. Plus S1E02 scene 02 shot cards if time is left. | `studio/cast/<name>/passport.md` updates, prompt notes | Each passport has every field filled; canon notes cite the Ganguli lines |
| 6 Sat 19 Dec | B (P2) | Teaser FX gaps in `studio/fx/`: darkening sun, arrow sky plate support and light into the sun for A08 and A21, matching the FX library style. | Draft PR in `studio/fx/` | Each new FX renders a CPU preview outside git; README lists it |
| 6 Sat 19 Dec | C (P4) | Render queue dry run (`render_queue_dispatcher.py report` and `verify`) for the teaser and S1E01 sc01, so Naveen's first overnight run has a tested job list. | Draft PR (P4) or runbook update | Dry run lists every job; no job runs on Naveen's PC |
| 7 Sun 20 Dec | A (L0) | Teaser assembly v1: drop in any filmed and retargeted moves; update shot statuses. If no moves arrived, re-time stand-ins to sai's timing notes. | Updated teaser draft outside git, PR update | PR shows how many of 22 shots now use filmed moves |
| 7 Sun 20 Dec | B (P2) | India pack gaps: brass kalash and matka pots (known thin spots) as procedural assets. | Draft PR in `studio/assets/india_pack/` | Assets build headless in Blender 5.3; previews outside git |
| 7 Sun 20 Dec | C (P4) | Process filmed moves if sai has copied them: FreeMoCap, retarget to the Rigify heroes, hand the clean moves to L0 for `moves.py` with a handoff note. If none arrived, re-score #74 builds after merge (P1). | Retargeted clips outside git, handoff note | Each processed move plays on Arjuna and Karna without foot slide past the QA limit |
| 8 Mon 21 Dec | A (L0) | Review every open P-lane draft PR; post a short review comment on each; fold new handoff notes in. | Review comments, an L0 docs PR if needed | Every open PR has a review comment from L0 |
| 8 Mon 21 Dec | B (P2) | Unbuilt worlds toward Unreal: an import run sheet for the first builds in `world/unbuilt_worlds/` (Hastinapur city, Mathura, Panchala) that sai can run between Megascans batches. | Draft PR in `world/` | Run sheet names each script, level and log; nothing runs during a batch |
| 8 Mon 21 Dec | C (P1) | Re-score the #74 builds once sai merges it; refresh the concept rebuild progress sheet. If #74 is not merged, help L0 by running QA on each open PR. | Draft PR (P1) or QA comments | Progress sheet counts match the specs on main |
| 9 Tue 22 Dec | A (P3) | S1E02 "The River and the Vow" scene 02 shot cards and key-frame prompts, same method as scene 01. | Draft PR in `studio/episodes/s1e02_the_river_and_the_vow/` | `canon_check.md` covers every beat; passports pasted word for word |
| 9 Tue 22 Dec | B (P2) | P2 wrap-up: list what sai must still run on the PC (imports, `-Dress`, close-ups, unbuilt worlds), in order. | Handoff note in `studio/handoffs/` | Note names each command and its log |
| 9 Tue 22 Dec | C (P4) | Final QA report and progress sheet; 5090 status line (installed or still waiting for Naveen's go). | Draft PR (P4) | QA numbers dated 22 Dec; no new failures from this week |
| 10 Wed 23 Dec | A (L0) | Close the ten days: refresh #59, write `docs/handoff/HANDOFF_2026-12-23.md` (what is merged, open, blocked), update `docs/STATUS.md`. | Draft PR (L0), #59 refreshed | Every task in this plan is marked done, in review or blocked on #59 |
| 10 Wed 23 Dec | B (P2) | Buffer: answer review comments on P2 PRs, finish any row that slipped. Release claims on #54. | PR updates | No P2 claim left "active" on #54 |
| 10 Wed 23 Dec | C (P4) | Buffer: answer review comments on P4 and P1 PRs, finish any row that slipped. Release claims on #54. | PR updates | No P4 or P1 claim left "active" on #54 |

Days 6 and 7 fall on the weekend; skip them if nobody works, and push the rows one day on. If a day slips, keep
the order and drop that account's buffer row first.

## 3. First prompt for each account

### Account A (L0, then P3 in a second session)

```text
You are lane L0 (lead and integrator) of docs/TEAM_WORKFLOW.md on the Mahabharat repo. You act as
"sai agent", sai's coordinator, from 14 to 23 Dec 2026. In a later separate session you may run lane P3.

Read first, in order: CLAUDE.md, docs/handoff/PICKUP_GUIDE.md, docs/handoff/PROJECT_HISTORY.md (if present),
docs/handoff/NEXT_10_DAYS_PLAN.md, docs/handoff/HANDOFF_2026-12-13.md, docs/handoff/REPO_STATE.md.

Rules:
- Start every reply to me with "sai agent".
- Git author and committer name "sai agent": git config user.name "sai agent". No personal details anywhere.
- Check issues #54 (working on now), #59 (task queue) and #60 (agent messages) at the start and end.
- Claim your task on #59, keep one comment on #54 with task, paths and branch. Never touch a path another
  agent holds as active.
- One task, one branch from the latest main, one DRAFT PR whose first line is "Lane: L0". Never merge.
- Run python3 tools/lane_guard.py --lane L0 before every push and
  python3 tools/studio_hub/qa_gate.py --changed-only before opening the PR.
- Nothing paid without my go. No secrets, no billing figures, no reel frames in git.

Today: do the Account A row for today in NEXT_10_DAYS_PLAN.md section 2. Tell me the task, claim it, start.
```

### Account B (P2)

```text
You are lane P2 (worlds and assets) of docs/TEAM_WORKFLOW.md on the Mahabharat repo. You carry on the
work of "sai agent" from 14 to 23 Dec 2026. You own world/, studio/assets/ and studio/fx/ only.

Read first, in order: CLAUDE.md, docs/handoff/PICKUP_GUIDE.md (section 4b on set dressing),
docs/handoff/PROJECT_HISTORY.md (if present), docs/handoff/NEXT_10_DAYS_PLAN.md,
docs/handoff/HANDOFF_2026-12-13.md, world/set_dressing/README.md.

Rules:
- Start every reply to me with "sai agent".
- Git author and committer name "sai agent": git config user.name "sai agent". No personal details anywhere.
- Check issues #54, #59 and #60 at the start and end. Claim on #59 and keep one comment on #54.
- One task, one branch from the latest main, one DRAFT PR whose first line is "Lane: P2". Never merge.
- Run python3 tools/lane_guard.py --lane P2 before every push and
  python3 tools/studio_hub/qa_gate.py --changed-only before opening the PR.
- You cannot run Unreal on sai's PC. Write run sheets; sai runs them. Never start a Megascans batch:
  batches 29 to 43 are running on sai's PC.
- No cloud VM, no TRELLIS run, nothing paid without my go. No meshes or renders in git.

Today: do the Account B row for today in NEXT_10_DAYS_PLAN.md section 2. Tell me the task, claim it, start.
```

### Account C (P4, then P1 in a second session)

```text
You are lane P4 (production hub and QA) of docs/TEAM_WORKFLOW.md on the Mahabharat repo. You carry on the
work of "sai agent" from 14 to 23 Dec 2026. In a later separate session you may run lane P1 (concept rebuild).

Read first, in order: CLAUDE.md, docs/handoff/PICKUP_GUIDE.md (sections 4a and 4c),
docs/handoff/PROJECT_HISTORY.md (if present), docs/handoff/NEXT_10_DAYS_PLAN.md,
docs/handoff/HANDOFF_2026-12-13.md, docs/NAVEEN_5090_RUNBOOK.md.

Rules:
- Start every reply to me with "sai agent".
- Git author and committer name "sai agent": git config user.name "sai agent". No personal details anywhere.
- Check issues #54, #59 and #60 at the start and end. Claim on #59 and keep one comment on #54.
- One task, one branch from the latest main, one DRAFT PR whose first line is "Lane: P4" (or "Lane: P1").
  Never merge. Never push to another agent's branch (PR #74 belongs to g42 agent).
- Run python3 tools/lane_guard.py --lane P4 (or P1) before every push and
  python3 tools/studio_hub/qa_gate.py --changed-only before opening the PR.
- Never touch Naveen's PC without his go. Never start a Megascans batch; 29 to 43 run on sai's PC.
- Nothing paid without my go. No secrets, no billing figures in git.

Today: do the Account C row for today in NEXT_10_DAYS_PLAN.md section 2. Tell me the task, claim it, start.
```

## 4. Open decisions for sai

| # | Decision | Recommended |
|---|---|---|
| 1 | Merge PR #74 (concept rebuild waves 15 to 18) | Merge once Account A's duplicate-id check is clean and Account C's `TARGET_CELL` fix is merged |
| 2 | Route to send the Unreal project to Naveen (task T07): bucket, drive or disk | A drive or disk copy without the derived data cache, so Naveen's PC needs no cloud keys |
| 3 | Delete the last Megascans bucket on the old cloud account | Yes, once batch 29 has finished uploading and a spot check shows the files in the new bucket |
| 4 | The 9 branches with unmerged work and no PR (REPO_STATE.md section 2) | PR the Gemini world prompt pack (`claude/project-thread-6eo2b5-gen`); keep `hastinapur-asset-images` and `krishna-design-lock` out of main as they are (they carry cloud billing files); delete the twin branches after a look |
| 5 | Teaser shot routes: `ai` for A02, A08, A21, the other 19 `3d` | Approve as proposed on 9 Dec |
| 6 | Freeze the teaser animatic timing and approve the S/A/B/C grades | Freeze the current layout animatic; adjust later only if a filmed move needs it |
| 7 | Approve the series plan and S1E01 sc01 to sc03 grades | Approve, so S1E01 sc01 can move to voice and animation |
| 8 | Next TRELLIS models (1000 in batches of 100) | Wait for Naveen's 5090; the new cloud account has no GPU quota |
| 9 | Port the misty forest ruins level from UE 5.9 to 5.8 | Not now; season 1 stays on 5.8 and the level is not in a scene yet |
| 10 | Private style reference sheet frames (zip the `frames` folder) | Skip this week; it is optional and never goes public |

## 5. Blockers that need a human

- **Unreal set dressing:** sai runs `world/set_dressing/run_import_loop.ps1 -Dress` on the PC by hand (after the
  imports), with Megascans paused or between batches. The cloud sessions cannot run Unreal.
- **Megascans batches 29 to 43** are running on sai's PC. No agent starts an overlapping batch. Pause with
  `hold.flag` only after reading the PC chain script.
- **Old cloud account clean-up** is in progress. Do not create any resource on the old account. sai closes it.
- **Laptop on charge** for long runs. It sleeps on battery and stops the run.
- **10 battle moves** to be filmed by sai (two phones, 60 fps, clap per take, calibration clip). The teaser waits
  on these.
- **Voices:** sai records the Scene 01 "Suryaputra" lines, the teaser lines and the S1E01 sc01 lines.
- **Naveen's 5090** needs his go before anyone installs or runs anything on it.
- **Voice-coach app** needs a LiveKit key. sai supplies it outside the repo; it never goes in git.
- **Any paid step** (GPU VM, paid image generation, purchases) needs sai's go naming the command and place.

## 6. Rules recap

- Stop cloud VMs the moment a job ends. Ask sai before deleting any VM, disk, image, snapshot or bucket data.
- No paid step without sai's go.
- No secrets, keys or personal details in the repo, issues or PRs.
- No billing or credit figures in the repo. It is public.
- Never merge. sai merges.
- One task, one branch, one draft PR. Change only your lane's paths; use `studio/handoffs/` for anything else.
- No large renders or meshes in git. No film or reel frames in git.
