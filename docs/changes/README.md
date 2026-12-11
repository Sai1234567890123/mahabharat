# Change notes

Every PR adds one small file here instead of editing `docs/STATUS.md` or `docs/history.md` by hand.
Each note is its own file, so two PRs never touch the same line and never conflict.

After a PR merges, the **Regenerate** GitHub Action runs `tools/workflow/fold_changes.py`, which
rebuilds the "Latest changes" block in `docs/STATUS.md` (newest 15) and the "Change log" block in
`docs/history.md` (all notes) from these files.

## File name

`YYYY-MM-DD-<short-slug>.md`, for example `2026-12-12-s1e01-sc02-animatic.md`. Use today's date (UTC).

## Contents

```markdown
# One-line summary of what changed (shows in STATUS and history)

PR: #52
Date: 2026-12-12
Account: B
Issue: #50

- Optional bullets: what a reader of STATUS needs to know.
- Name the folders or files that changed and any gate now waiting on sai.
```

`PR:` can say `#?` until the PR exists; fix it in the same PR once you know the number.
Only the title line and the four fields are folded; the bullets stay in the note file, linked
from history.
