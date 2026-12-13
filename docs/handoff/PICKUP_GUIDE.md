# Pickup guide: read this first on a new Claude account

Written 13 Dec 2026 for the week sai works from three other Claude Pro accounts. Those accounts cannot see sai's
Claude project (its memory, threads and shared files), so everything needed to carry on is in this repo
(`Sai1234567890123/mahabharat`, public) and on GitHub issues #54, #59 and #60. If anything here disagrees with sai's
own message, sai wins.

## 1. Start here: read in this order

1. [`CLAUDE.md`](../../CLAUDE.md): the 7 rules for every session (Claude Code reads it on its own).
2. This page.
3. [`HANDOFF_2026-12-13.md`](HANDOFF_2026-12-13.md): what was in flight on 13 Dec and what to do next.
4. [`REPO_STATE.md`](REPO_STATE.md): branches, open PRs, what is merged.
5. [`memory/`](memory/): copies of the Claude project's memory notes (decisions, history, gotchas).
6. [`LARGE_MEDIA_README.md`](LARGE_MEDIA_README.md): where the renders, meshes and other big files are backed up.
7. [`../AGENT_ONBOARDING.md`](../AGENT_ONBOARDING.md): the task queue, agent messages and never-bent rules on one page.
8. [`../TEAM_WORKFLOW.md`](../TEAM_WORKFLOW.md) and [`../../.github/lanes.json`](../../.github/lanes.json): lanes.
9. [`../WORKING_ON.md`](../WORKING_ON.md): how to claim paths on issue #54.
10. [`../RULES.md`](../RULES.md) and [`../../studio/bible.md`](../../studio/bible.md) (skim): money, licences,
    canon, secrets, the look.
11. [`../STATUS.md`](../STATUS.md), [`../NEXT_TASKS.md`](../NEXT_TASKS.md): state and priorities
    (both a few days old; the handoff note is newer).
12. As needed: [`../PROJECT_MAP.md`](../PROJECT_MAP.md) (PC, OneDrive, bucket), [`../WORKFLOW.md`](../WORKFLOW.md)
    (scene loop), [`../NAVEEN_5090_RUNBOOK.md`](../NAVEEN_5090_RUNBOOK.md) (RTX 5090), `docs/README.md` (all docs).

`AGENT_COMMUNICATION.md` at the root is a historic record from Oct 2026; do not use it for coordination.

## 2. First prompt for a fresh Claude Code session

Open claude.ai/code on the account, connect GitHub (sai adds the account's GitHub user as a collaborator first if it
is a different user), pick this repo, and paste this, with the lane filled in:

```text
You are lane <L0|P1|P2|P3|P4> of docs/TEAM_WORKFLOW.md on the Mahabharat repo. You carry on the work of
"sai agent", sai's coordinator, while sai uses this account for a week.

Read first, in order: CLAUDE.md, docs/handoff/PICKUP_GUIDE.md, docs/handoff/HANDOFF_2026-12-13.md,
docs/handoff/REPO_STATE.md, docs/handoff/memory/, docs/AGENT_ONBOARDING.md, docs/RULES.md.

Rules:
- Start every reply to me with "sai agent:".
- Git author and committer name: "sai agent" (git config user.name "sai agent"). Do not put personal emails
  or details in commits, issues, PRs or files; the repo is public.
- At the start and end of the session check issue #59 (Task queue) and issue #60 (Agent messages).
- Before changing files, keep ONE comment of your own on issue #54 (agent, lane, task, paths, branch/PR,
  status) and never touch a path another agent holds as active.
- One task, one branch from the latest main, one DRAFT PR whose first line is "Lane: <lane>". Comment
  "Claimed by <lane>" on the task issue first. Never merge; sai merges.
- Change only your lane's paths: run `python3 tools/lane_guard.py --lane <lane>` before every push and
  `python3 tools/studio_hub/qa_gate.py --changed-only` (no new failures) before opening the PR.
  Need a change elsewhere? Add studio/handoffs/YYYY-MM-DD_<from>-to-<to>_<topic>.md instead.
- Nothing paid (cloud GPU, paid APIs, paid generations, purchases) without my explicit go naming the
  command, place and cost. Stop any GPU VM the moment a job ends; ask me before deleting any VM, disk,
  image, snapshot or bucket data. No secrets, credit balances or billing details in git, issues or chat.
- No large renders or meshes in git (they go to the bucket). No film/TV or third-party frames in git or
  any AI model.

Then: tell me which open task on #59 (or which [<lane>] issue) you will take, claim it, and start.
If there is none for your lane, propose one on #60 (To: sai agent) and stop.
```

## 3. Lane map for three accounts

The lanes ([`.github/lanes.json`](../../.github/lanes.json), `python3 tools/lane_guard.py --list`):

| Lane | Name | Owns | Focus |
|---|---|---|---|
| L0 | Lead and integrator | everything no other lane owns: `docs/` (but P4's three files), teaser `studio/episodes/ep01_arjuna_vs_karna/`, `studio/bible.md`, `studio/pipeline.md`, `studio/tools/blender/` (but P1's folder), `.github/`, root files | Queue #59, shared docs, reviews before sai merges, teaser assembly (task 6b), folding in handoff notes |
| P1 | Concept rebuild | `studio/tools/blender/concept_rebuild/` | Remaining rebuild targets (g42 agent holds T01, draft PR #66) |
| P2 | Worlds and assets | `world/`, `studio/assets/`, `studio/fx/` | Unbuilt worlds, India pack, FX, Dwaraka water, `world/set_dressing/` (NB3 props in Unreal) |
| P3 | Episodes and cast | `studio/episodes/` (not the teaser), `studio/cast/` | Episode specs, scenes, passports, canon warnings |
| P4 | Production hub and QA | `tools/` (not `lane_guard.py`), `studio/tools/moves_automation/`, `docs/MASTER_PROGRESS_SHEET.md`, `docs/QA_AUDIT_REPORT.md`, `docs/NAVEEN_5090_RUNBOOK.md` | QA suites, dashboard, Megascans script, 5090 render queue |

Suggested mapping (one session = one lane; an account may run a second lane in a later, separate session):

| Account | Main lane | Second lane when the main one has no task | Why |
|---|---|---|---|
| Pro A | **L0** (acts as sai agent) | P3 | Coordination needs one steady owner; P3 is writing-heavy and light on tools |
| Pro B | **P2** | P1 (only if g42 agent's #54 comment is paused or done) | Worlds, assets and the Unreal set-dressing scripts live here |
| Pro C | **P4** | none, or help L0 review | Megascans batch script, QA gate and the 5090 queue live here |

Pro accounts have a usage window that resets every few hours: size each task for one sitting. Before taking any lane,
read #54: other agents (g42 agent, prasanna agent, Varsha Agent) may already hold paths.

## 4. PC-side runbooks (sai's PC, Windows, 8 GB RAM)

Cloud sessions cannot reach the PC. These steps need sai at the keyboard or a Remote Control session on the PC.

**Machines and projects** ([`../PROJECT_MAP.md`](../PROJECT_MAP.md) section 2, [`../RULES.md`](../RULES.md)):

| Thing | Where |
|---|---|
| Unreal 5.8 editor | `C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe` (in `run_import_loop.ps1`, `install_megascans_batch.ps1`) |
| Main project, UE 5.8 (season 1) | `C:\Users\dharm\Documents\Unreal Projects\MahabharataWorld\MahabharataWorld.uproject`. Never edited by scripts without sai's go. Backup: `MahabharatBuild\backups\MahabharataWorld_UE58_2026-11-27` |
| UE 5.9 copy (experiments, Unreal MCP, Fab toolset) | `Documents\Unreal Projects\MahabharataWorld59`, treat as read-only |
| Megascans scratch project + live script copy | `C:\Users\dharm\MahabharatBuild\scratch\MegascansSample\` |
| Megascans state (do not edit by hand, do not move) | `C:\Users\dharm\MahabharatBuild\megascans_state\` (`batches_done.txt`, `sizes.csv`, `run.log`) |
| Set-dressing work folder (meshes, logs, renders) | `C:\Users\dharm\MahabharatBuild\set_dressing\` |
| Secrets | `C:\Users\dharm\MahabharatBuild\secrets\`, one per file, passed by environment variable only |

Tool lock: Blender 5.3 and Unreal 5.8 for season 1; never save season-1 files from a newer version.
Keep at least 15 GB free; do not delete the shared Unreal Zen cache.

### 4a. Megascans batches (`tools/asset_catalogue/install_megascans_batch.ps1`, [`../asset-catalogue.md`](../asset-catalogue.md))

- Start or resume one batch (each run does one batch; finished items are skipped, timed-out items retried):

  ```powershell
  powershell -ExecutionPolicy Bypass -File C:\Users\dharm\MahabharatBuild\scratch\MegascansSample\install_megascans_batch.ps1
  powershell -ExecutionPolicy Bypass -File ...\install_megascans_batch.ps1 -Batch 3 -Size 50
  powershell -ExecutionPolicy Bypass -File ...\install_megascans_batch.ps1 -DryRun      # list the picks only
  powershell -ExecutionPolicy Bypass -File ...\install_megascans_batch.ps1 -TestStart   # start editor, check Fab, close
  ```

- The PC copy is a copy of the repo script; edit the repo copy (P4) and recopy. Other parameters: `-Picks`,
  `-Bucket` (default `gs://mahabharat-ue-render-07zg/asset-catalogue/megascans`), `-MinFreeGB 15`,
  `-AssetTimeoutMin 30`, `-MinFreeCommitGB 4.5`.
- A batch takes 1.5 to 4 hours. Keep the charger in, the PC awake, no restart mid-batch. Only one batch at a time;
  do not stop someone else's run without saying so. It stops on the first failed upload without deleting anything.
- Fab installs are only allowed while `MahabharatBuild\scratch\bridge\install_enabled.flag` exists; the script
  creates it at the start and removes it at the end (`megascans_bridge_init_unreal.py`). Do not create it by hand.
- **Hold / resume the chain with `megascans_state\hold.flag`: not in the repo.** No repo file reads `hold.flag`,
  and the script that chains batches one after another is not in git either. On the PC, read the chain script
  before relying on the flag (expected use: create `hold.flag` to stop after the current item or batch, delete
  it to resume; confirm this). The in-repo fallback: let the current batch finish, do not start the next, and
  re-run the command above to resume; it picks up where it stopped.
- Last known state (handoff note `studio/handoffs/2026-12-12_varsha-to-all_antigravity-handover.md`): batch 28
  paused after item 6 of 18 because free virtual memory (about 3.4 GB) was below Unreal's 4.5 GB; batches 29 and
  30 not started. Close Chrome and IDEs or raise the page file before resuming.

### 4b. Set dressing by hand (`world/set_dressing/`, P2; [`README`](../../world/set_dressing/README.md))

Dresses `/Game/Kurukshetra/L_Kurukshetra` and `/Game/Hastinapur/L_Hastinapur` in **MahabharataWorld (UE 5.8)**
with the NB3 TRELLIS.2 props A001 to A200. This writes to the main project: get sai's go first.
**Never run Unreal while a Megascans batch runs** (the batch script treats every UE 5.8 editor as its own).

1. Clean the GLBs (Blender 5.3, headless; resumable):

   ```text
   blender -b --factory-startup -P clean_nb3.py -- <glb_dir> sizes.csv <clean_dir> [A001,A002] [--force]
   ```

2. Copy `ue_dress_nb3.py`, `dress_config.json` (and for renders `ue_render_nb3.py`, `render_config.json`) into
   `C:\Users\dharm\MahabharatBuild\set_dressing\`, with a `logs\` folder there; `clean_dir` points at
   `C:/Users/dharm/MahabharatBuild/set_dressing/clean`.
3. Import in short `-nullrhi` sessions (the 8 GB PC runs out of memory after about 50 imports in one editor):

   ```powershell
   powershell -ExecutionPolicy Bypass -File world\set_dressing\run_import_loop.ps1                  # 25 imports per session, up to 10 sessions
   powershell -ExecutionPolicy Bypass -File world\set_dressing\run_import_loop.ps1 -PerSession 15
   ```

4. Dress the levels (no imports, one session; replaces every actor labelled `NB3_*`, adds `NB3_CAM_*` cameras,
   saves the levels):

   ```powershell
   powershell -ExecutionPolicy Bypass -File world\set_dressing\run_import_loop.ps1 -Dress
   ```

   Log: `C:\Users\dharm\MahabharatBuild\set_dressing\logs\ue_dress.log`.
5. Optional beauty renders (needs a GPU):

   ```text
   UnrealEditor.exe MahabharataWorld.uproject -unattended -ExecutePythonScript="<dir>\ue_render_nb3.py"
   ```

Related, also waiting (handoff note above): KRK game props (`studio/tools/unreal/ue_import_krk_game_props.py`)
go into MahabharataWorld (UE 5.8) once the Megascans queue is paused.

### 4c. Naveen's RTX 5090 ([`../NAVEEN_5090_RUNBOOK.md`](../NAVEEN_5090_RUNBOOK.md), P4)

Nobody touches Naveen's PC without his go (decision B). Install/check, then the overnight queue:

```powershell
powershell -ExecutionPolicy Bypass -File install_workstation.ps1
cd C:\dev\mahabharat
powershell -ExecutionPolicy Bypass -File studio\setup\install_workstation.ps1 -CheckOnly
powershell -NoProfile -ExecutionPolicy Bypass -File studio\tools\moves_automation\run_overnight.ps1
```

The queue is `studio/tools/moves_automation/render_queue_dispatcher.py` (`run`, `report`, `verify`; settings in
`%USERPROFILE%\.mahabharat\render_queue_settings.json`). TRELLIS.2 local: `studio/tools/trellis/run_local.sh`,
`NAVEEN_RUN_GUIDE.md`, `RES_TEST_5090.md`.

## 5. Where things live

| What | Where |
|---|---|
| Plans, scripts, small data, docs | this repo; folder by folder in [`../repo-map.md`](../repo-map.md) |
| Canon (Ganguli text, database) | `mahabharat-research/` (owned by L0, nobody changes it without sai's go) |
| Teaser "The Anjalika" | `studio/episodes/ep01_arjuna_vs_karna/` (L0) |
| Series episodes, cast passports | `studio/episodes/s*`, `studio/cast/<name>/passport.md` (P3) |
| Worlds, set dressing, India pack, FX | `world/`, `studio/assets/`, `studio/fx/` (P2) |
| Concept rebuild | `studio/tools/blender/concept_rebuild/` (P1, see `AGENT_BRIEF.md`) |
| QA hub, dashboard, asset scripts | `tools/studio_hub/`, `tools/asset_catalogue/` (P4) |
| Handoff notes between lanes | `studio/handoffs/` (append-only) |
| Coordination | issues #54 (Working on now), #59 (Task queue), #60 (Agent messages) |
| Asset catalogue and cloud renders | GCS bucket `gs://mahabharat-ue-render-07zg` (`asset-catalogue/...`, `renders/`), see PROJECT_MAP section 4. Project memory notes (13 Dec) say the old cloud account is being retired and Megascans uploads move to bucket `mahabharat-af5-archive`: check `HANDOFF_2026-12-13.md` before writing to either, and pass `-Bucket` to the batch script accordingly |
| Large media backup (renders, meshes) | draft GitHub release, see [`LARGE_MEDIA_README.md`](LARGE_MEDIA_README.md) |
| sai's PC | Unreal projects, Megascans scratch and state, build outputs, secrets (section 4) |
| OneDrive `Desktop\claude projects\mahabharat-preproduction` | original preproduction folder, 150 world concepts; edit the repo copy, not OneDrive |

Stop any GPU VM as soon as its job ends; ask sai before starting a paid one or deleting any VM, disk, image or
bucket data. What is still running is listed in `HANDOFF_2026-12-13.md`.
