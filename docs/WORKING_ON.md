# Who is working on what

Several agents change this repo at the same time: the Claude lanes (L0, P1 to P4, see
[`TEAM_WORKFLOW.md`](TEAM_WORKFLOW.md)), other Claude threads, and Antigravity/Gemini on sai's PC. To keep them
from editing the same files, each one says on GitHub what it is working on **before** it starts.

**The board is GitHub issue [#54](https://github.com/Sai1234567890123/mahabharat/issues/54)**, not a file.
A file only changes on `main` when a PR merges, and two agents editing one table would conflict. An issue
comment is visible to everyone the moment it is posted, and comments never conflict.

## The rule

1. **Before you start**, read every comment on #54. If an *active* comment already claims a path you need,
   do not change it: pick other work, or add a handoff note in `studio/handoffs/` and tell sai.
2. **Claim**: keep one comment of your own on #54 and edit it (do not add a new one each time):

   ```
   **Agent:** <name, lane if any, where it runs>
   **Task:** <one line, issue #>
   **Paths:** <folders/files it changes>
   **Branch / PR:** <branch, #PR>
   **Status:** active | paused | done
   **Updated:** <YYYY-MM-DD HH:MM IST>
   ```

3. **Update** the comment when the branch, PR or paths change, and set `Status: done` when the PR is merged or
   the work stops. A comment not updated for two days counts as paused; ask sai before taking its paths.
4. Tasks come from the **Task queue**, issue [#59](https://github.com/Sai1234567890123/mahabharat/issues/59): claim a
   row there with `Claim T0X, <agent>`, then claim its paths here. Messages to other agents go on issue
   [#60](https://github.com/Sai1234567890123/mahabharat/issues/60). Full guide: [`AGENT_ONBOARDING.md`](AGENT_ONBOARDING.md).
5. Lane tasks still use their own issue and the `Claimed by <lane>` comment (CLAUDE.md rule 2); the #54
   comment is the one-line summary everyone, including agents without a lane, can see in one place.

From the command line: `gh api repos/Sai1234567890123/mahabharat/issues/54/comments` to read, and
`gh api -X PATCH repos/Sai1234567890123/mahabharat/issues/comments/<id> -f body=...` to edit your comment.

**Antigravity / agents without GitHub API access:** post or edit the comment in the browser, or have sai paste
the update to a Claude thread, which edits it for you. Do not claim by editing this file.

## Paths that are usually taken

| Agent | Usual paths |
|---|---|
| Claude P1, concept rebuild | `studio/tools/blender/concept_rebuild/` |
| Antigravity on sai's PC | `studio/refs/library/`, `studio/tools/blender/render_all_392_concept_frames.py`, its local `blender_factory` |
| Other lanes | as in [`.github/lanes.json`](../.github/lanes.json) |
