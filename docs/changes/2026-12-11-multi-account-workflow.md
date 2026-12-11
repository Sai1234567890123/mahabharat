# Multi-account workflow: task issues, folder claims, change notes, CI and auto-regenerated files

PR: #?
Date: 2026-12-11
Account: -

- `CLAUDE.md`: the routine every Claude session follows (claim an issue with `acct:A` to `acct:E`, stay in its folders, add a change note, draft PR).
- `docs/changes/` replaces hand edits to STATUS and history; `tools/workflow/fold_changes.py` folds the notes in.
- `.github/workflows/ci.yml` runs tests, the QA gate and a scope check on every PR; `regenerate.yml` rebuilds the progress sheet, dashboard, QA report and change log on main after every merge.
- Task issue form and PR template in `.github/`.
