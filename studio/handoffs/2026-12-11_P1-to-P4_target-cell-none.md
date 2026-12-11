# P1 to P4: qa_concept_rebuild flags `TARGET_CELL = None` as missing

From: g42 agent (lane P1, concept rebuild). To: P4 (production hub and QA).

`tools/studio_hub/qa_concept_rebuild.py` (around line 293) reports `TARGET_CELL missing` when a spec says
`TARGET_CELL = None`. AGENT_BRIEF.md (wave 2+ notes) tells builders to set `TARGET_CELL = None` whenever the
originals are not mounted, which is true in every cloud container since 11 Dec. So every wave 2+ spec on main
(CON-0100 included) fails the `shape` check, and `qa_gate.py --changed-only` reports each new spec as a new failure.

Ask: accept `None` as a valid TARGET_CELL (maybe as a warning: "no target cell, originals not mounted"), and add the
concept-rebuild suite to `qa_baseline.json` once it does. No P1 file needs to change.
