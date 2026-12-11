# Working in this repo (read first)

Up to five Claude accounts work on this repo at the same time: four Pro accounts (`acct:A` to `acct:D`)
and one credit-funded account (`acct:E`). They all push as the same GitHub user, so the only way to
tell work apart and keep it from clashing is the routine below. sai (the owner) merges every PR.

Start from [`README.md`](README.md) and [`docs/README.md`](docs/README.md) for what the project is.
The house rules in [`docs/RULES.md`](docs/RULES.md) (money, licences, secrets, tool versions) always
apply. The pipeline is in [`docs/WORKFLOW.md`](docs/WORKFLOW.md). Agents for each craft step are in
`.claude/agents/`.

## Your account letter

Your project instructions or sai's first message tell you which account you are (A to E). If nothing
says so, ask sai in your first reply and don't claim a task until you know.

## The routine, every task

1. **Sync.** `git fetch origin main` and start your branch from `origin/main`.
2. **Find or make the task issue.** One task = one GitHub issue with the `task` label, made from the
   *Task* issue form. Its *Folders this task will change* section lists every folder (ending `/`) or
   file the work will touch. If sai gave you work with no issue, create one with the form's headings.
3. **Claim it.** Add the label `acct:<your letter>` to the issue and comment
   `Claimed by acct:<letter>, branch <branch>`. Then:
   - Don't claim an issue that already has an `acct:*` label.
   - Don't claim one whose folders overlap a folder in another open claimed issue
     (`gh api 'repos/sai1234567890123/mahabharat/issues?state=open&labels=task&per_page=100'`).
   - Re-read the issue after labelling. If two `acct:*` labels are on it, the earlier letter keeps it;
     the other removes its label and picks something else.
4. **Work only inside the claimed folders.** If you find you need another folder, add it to the issue
   first, and only if no other claimed issue has it. Otherwise note it for sai and leave it.
5. **Write a change note** instead of editing `docs/STATUS.md` or `docs/history.md`:
   `docs/changes/YYYY-MM-DD-<slug>.md`. Format in [`docs/changes/README.md`](docs/changes/README.md).
6. **Check before the PR:**
   ```bash
   python3 -m pytest tools/studio_hub/tests tools/workflow/tests -q \
     --deselect tools/studio_hub/tests/test_progress_sheet.py::test_real_sheet_up_to_date
   python3 tools/studio_hub/qa_gate.py --changed-only
   python3 tools/workflow/check_pr_scope.py --issue <N>
   ```
7. **Open a draft PR** whose description contains `Closes #<N>`, add the `acct:<letter>` label to the
   PR too, and mark it ready when CI is green. Keep a PR to about a day of work. If main moves, merge
   `origin/main` into your branch; never force-push or rebase a pushed branch.
8. **When the PR merges or is closed**, the issue closes or you remove your `acct:*` label, so the
   folders are free again.

## Never touch these in a PR

They are rebuilt on main by the **Regenerate** GitHub Action after every merge. Editing them in
parallel PRs is what caused the conflicts before.

- `docs/MASTER_PROGRESS_SHEET.md`, `docs/QA_AUDIT_REPORT.md`
- `tools/studio_hub/dashboard.html`, `tools/studio_hub/qa_results.json`
- The generated blocks between `<!-- CHANGES:... -->` in `docs/STATUS.md` and
  `<!-- CHANGELOG:... -->` in `docs/history.md`

If your branch changed one of them, restore it: `git checkout origin/main -- <file>`.

`studio/pipeline.md`, `docs/NEXT_TASKS.md` and `docs/STATUS.md` (outside the generated block) are
shared hand-written files: edit them only when your issue claims them, so only one task holds each at
a time.

## Big and binary files

- Renders, meshes and Unreal content go to the bucket or the PC folders in
  [`docs/PROJECT_MAP.md`](docs/PROJECT_MAP.md), not git. Nothing over 50 MB in git.
- A `.blend`, `.glb` or image in git can't be merged, so it belongs to exactly one claimed task at a
  time. The folder claim enforces that; don't edit one outside your folders even for a small fix.

## What CI checks on every PR

- **tests** (required to merge): the `studio_hub` and `workflow` unit tests, the QA gate on the files
  the PR touched, and the change-note file names.
- **scope**: the PR links a task issue, stays inside its folders, adds a change note and touches no
  generated file. A one-off PR without an issue needs sai to add the `no-issue` label.

## Messages between sessions

Talk on the task issue (comments), not in repo files. Hand-offs to local agents (Antigravity, Gemini,
Naveen's PC) still go in `studio/handoffs/`. `AGENT_COMMUNICATION.md` is a historic record only.
