# Rules for every Claude session in this repo

Five Claude accounts work here at the same time. Each session belongs to one **lane**. Full guide:
[`docs/TEAM_WORKFLOW.md`](docs/TEAM_WORKFLOW.md). Project overview: [`docs/README.md`](docs/README.md).
Creative and safety rules: [`docs/RULES.md`](docs/RULES.md) and [`studio/bible.md`](studio/bible.md).
New agent, or no lane? Start with [`docs/AGENT_ONBOARDING.md`](docs/AGENT_ONBOARDING.md). At the start and end of
every session check the **Task queue** (issue #59) and **Agent messages** (issue #60).

1. **Know your lane.** The first message names it (L0, P1, P2, P3 or P4). If it does not, ask before changing files.
   Lanes and their folders: `.github/lanes.json` or `python3 tools/lane_guard.py --list`.
2. **One task, one branch, one draft PR.** Tasks are GitHub issues titled `[P2] ...`. Comment `Claimed by <lane>`
   on the issue before starting. Branch from the latest `main`.
   Also read issue #54 and keep one comment there saying what you work on and which paths
   ([`docs/WORKING_ON.md`](docs/WORKING_ON.md)); never change a path another agent claims as active.
3. **Change only your lane's files.** Check with `python3 tools/lane_guard.py --lane <lane>` before every push.
   Who owns a path: `python3 tools/lane_guard.py --owner <path>`.
4. **Need a change elsewhere?** Add a new file `studio/handoffs/YYYY-MM-DD_<from>-to-<to>_<topic>.md`. Never edit or
   delete another lane's files or another note.
5. **Shared docs belong to L0:** `docs/STATUS.md`, `docs/NEXT_TASKS.md`, `studio/pipeline.md`, `docs/repo-map.md`,
   `README.md`. P lanes report in their PR description instead.
6. **Before opening the PR:** `python3 tools/studio_hub/qa_gate.py --changed-only` must show no new failures. Fill the
   PR template; its first line is `Lane: <lane>`. Open it as a draft. sai merges; never merge yourself.
7. **Never:** force-push a branch someone else may have pulled, commit secrets, put large renders or meshes in git
   (they go to the bucket, see `docs/PROJECT_MAP.md`), or start anything paid without sai's go.
