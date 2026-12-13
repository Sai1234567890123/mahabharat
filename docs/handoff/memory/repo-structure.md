---
name: repo-structure
description: Repo layout after the 2026-12-05 reorganisation (archive/, docs/), PR #27, open decisions
---

On 2026-12-05 sai asked for the repo to be organised, every file reviewed, and documented. PR #27 MERGED 2026-12-05 (includes PC session's #26 and #28 content; those two should be closed) (branch claude/project-thread-cp8fvx, shares the branch with the PC session's asset-catalogue commits).

Layout: live = studio/, world/, mahabharat-research/, tools/, .claude/agents/. Reference = preproduction/ (crew agents still read its 02-style-bible.md, 03-characters.md, art/shorts/upload_checklist.md), trailer-analysis/. Archived (git mv, nothing deleted) = archive/ai-trailer-2026-10/ (old web studio, PROMPTS.md, shots/, manga_sketches/, quality_refs/, pilot MP4) and archive/studio-cut-b/. Docs: root README.md, docs/ (repo-map, history, conventions, asset-catalogue, cleanup-notes).

Do not move: studio/cast paths (Blender scripts), tools/asset_catalogue and studio/refs/asset-catalogue (the PC's Megascans loop reads them), AGENT_COMMUNICATION.md (agents look for it at the root).

Decided (sai, 2026-12-05): the repo is PUBLIC and holds 170 film/TV frames in archive/.../shots/; keep them for now, maybe make the repo private later. Open decisions for sai (docs/cleanup-notes.md): 21 stale branches (15 safe to delete, 3 with unmerged work: 0l2fba shorts, hastinapur-asset-images, krishna-design-lock; 2 superseded); about 0.5 GB of old rig versions; whether to move the crew's two live docs out of preproduction/.

**Why:** a later thread would otherwise redo the audit or move paths the PC and agents depend on.
**How to apply:** check docs/repo-map.md before moving anything; ask before deleting branches or rewriting history. Related [[free-asset-catalogue]], [[local-agents-pc]].
