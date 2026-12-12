# Team workflow: five Claude accounts on one repo

How the five Claude accounts work on this repo at the same time without stepping on each other.
The rules for every session are short and live in the root [`CLAUDE.md`](../CLAUDE.md), which Claude Code reads
on its own at the start of each session. This page is the full version for sai.

## 1. Who is who

The repo is split into **lanes**. Each account owns one lane, and a lane is a set of folders. Two lanes never own the
same folder, so two accounts never edit the same file, and pull requests do not conflict. The lanes are defined in
[`.github/lanes.json`](../.github/lanes.json) (print them with `python3 tools/lane_guard.py --list`).

| Lane | Account | Owns | Typical work |
|---|---|---|---|
| **L0** Lead and integrator | Claude Duet (the $500 API-credit account) | Everything no other lane owns: `docs/` (except P4's three files), `studio/episodes/ep01_arjuna_vs_karna/` (the teaser), `studio/bible.md`, `studio/pipeline.md`, `studio/tools/blender/` (except P1's folder), `.github/`, `.claude/`, root files | Teaser assembly (task 6b), shared docs, folding handoff notes in, reviewing P-lane PRs, fixing conflicts, writing the task issues |
| **P1** Concept rebuild | Claude Pro 1 | `studio/tools/blender/concept_rebuild/` | Was stream T1: build and score the remaining rebuild targets |
| **P2** Worlds and assets | Claude Pro 2 | `world/`, `studio/assets/`, `studio/fx/` | Was T2: unbuilt worlds, India pack, FX library |
| **P3** Series episodes and cast | Claude Pro 3 | `studio/episodes/` (not the teaser folder), `studio/cast/` | Was T3: episode specs, scenes, passports, canon warnings |
| **P4** Production hub and QA | Claude Pro 4 | `tools/`, `studio/tools/moves_automation/`, `docs/MASTER_PROGRESS_SHEET.md`, `docs/QA_AUDIT_REPORT.md`, `docs/NAVEEN_5090_RUNBOOK.md` | Was T4: QA suites and their failures, dashboard, progress sheets, move capture, 5090 queue |

`mahabharat-research/` (the canon) is read by everyone and owned by L0; nobody changes it without sai's go.

**Why the Duet account leads.** API credits have no five-hour usage window, so the lead can run long sessions,
review the other PRs and keep `main` healthy. Pro accounts have usage limits that reset every few hours, so give each
Pro lane tasks sized for one sitting: one task, one branch, one PR.

## 2. The loop for every account

1. **Pick a task.** Tasks are GitHub issues made from the *Task* template, labelled `task`, with the lane in the
   title, like `[P2] First build of Kampilya palace`. A session takes the oldest open task for its lane and comments
   `Claimed by P2` on it so nobody else starts it.
   It also edits its own comment on the **Working on now** issue
   [#54](https://github.com/Sai1234567890123/mahabharat/issues/54) (agent, task, paths, branch/PR, status), which
   Antigravity and threads without a lane use too. See [`WORKING_ON.md`](WORKING_ON.md).
2. **Branch from the latest `main`.** One task per branch. Claude Code on the web names the branch itself, which is
   fine: the lane is declared in the PR, not in the branch name.
3. **Work only inside the lane's folders.** Before pushing, run
   `python3 tools/lane_guard.py --lane P2` and `python3 tools/studio_hub/qa_gate.py --changed-only`.
4. **Need something outside the lane?** Do not edit it. Add a new file
   `studio/handoffs/YYYY-MM-DD_<from>-to-<to>_<topic>.md` saying what is needed and why. Any lane may *add* files
   there (never edit or delete someone else's), so notes never conflict. The owning lane, or L0, picks it up.
5. **Open a draft PR** from the template. Its first line is `Lane: P2`, and it links the issue (`Closes #N`).
6. **The lane-guard check runs on the PR.** It fails if a file outside the lane changed, and it warns when another
   open PR touches the same file.
7. **L0 reviews, sai merges.** Merge in any order: lanes do not overlap. After a merge, that lane starts its next task
   from the fresh `main`.

## 3. Shared files

Files everyone wants to update (`docs/STATUS.md`, `docs/NEXT_TASKS.md`, `studio/pipeline.md`, `docs/repo-map.md`,
`README.md`) belong to L0 only. P lanes report progress in their PR description and, if something should change in
those files, in a handoff note. L0 updates them in one PR, usually once a day. This is the single rule that
prevents most merge conflicts.

Generated files belong to the lane that owns their generator. Example: `docs/MASTER_PROGRESS_SHEET.md` is rebuilt
by P4 only; `studio/episodes/SERIES_PROGRESS_SHEET.md` by P3 only.

Four of P4's generated files are also rebuilt on `main` by the **Regenerate** GitHub Action after every merge:
`docs/MASTER_PROGRESS_SHEET.md`, `docs/QA_AUDIT_REPORT.md`, `tools/studio_hub/dashboard.html` and
`tools/studio_hub/qa_results.json`. So no PR needs to commit them. P4 changes their generators, not the outputs, and
leaves the outputs out of its PRs. Otherwise two open PRs both carrying a rebuilt sheet would conflict.

## 3b. Checks on every PR

- **lane-guard**: the PR stays inside the lane named on its first line.
- **CI / tests**: the `studio_hub` unit tests and `qa_gate.py --changed-only` (no new QA failure in the files the
  PR touched). The test that compares the committed progress sheet with a fresh build is skipped there, because
  the Regenerate Action rebuilds the sheet after the merge.

## 4. Starting each account

Each account opens [claude.ai/code](https://claude.ai/code), connects GitHub, picks this repo and starts a session
with one of these first messages. If an account signs in to GitHub as a different user, sai adds that user as a
collaborator first (repo Settings, Collaborators).

- **Claude Duet:** `You are lane L0 (lead and integrator) of docs/TEAM_WORKFLOW.md. Read CLAUDE.md, then review the open PRs, fold in new handoff notes, and continue the oldest open [L0] task.`
- **Pro 1:** `You are lane P1 of docs/TEAM_WORKFLOW.md. Read CLAUDE.md, claim the oldest open [P1] task issue, and do it in one draft PR.`
- **Pro 2, 3, 4:** the same message with `P2`, `P3` or `P4`.

If there is no open task for a lane, the session reads `docs/NEXT_TASKS.md` and its lane's progress sheet, proposes
one task as a new issue, and stops for sai.

## 5. Settings sai can turn on (optional)

- **Protect `main`** (Settings, Branches): require the `lane-guard` and `tests` checks before merging. Let GitHub
  Actions bypass the rule, so the Regenerate Action can push the rebuilt files.
- **Delete head branches after merge** (Settings, General) so finished branches do not pile up.
- **Labels** `task`, `L0`, `P1`, `P2`, `P3`, `P4` make the issue list easy to filter.

## 6. Changing the lanes

Only L0 edits `.github/lanes.json`, in its own PR, when no open PR depends on the old layout. Move a folder from one
lane to another by moving its path between the two `allowed` lists; `exclude` carves a subfolder out of a lane and
hands it to L0. The older guard for the 10 to 11 December streams, `tools/studio_hub/stream_check.py`, still
describes those four branches; P4 can point it at `lanes.json` later.
