Lane: P?
<!-- One of L0, P1, P2, P3, P4 (see .github/lanes.json). The lane-guard check reads this line. -->
Task: #
<!-- The issue this PR does. Write "Closes #N" if it finishes it. -->

## What changed

## How it was checked
- [ ] `python3 tools/lane_guard.py --lane <lane>` passes
- [ ] `python3 tools/studio_hub/qa_gate.py --changed-only` shows no new failures
- [ ] Generated files rebuilt from their source (for example `shots.md` from `shots.json`), not hand-edited

## Handoff
<!-- Anything another lane or sai must do next. If it changes another lane's files, write it as a note in studio/handoffs/ instead of editing them. -->
