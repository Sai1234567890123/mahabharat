---
name: local-agents-pc
description: sai's local PC agents (Antigravity/Gemini coordinator, Fab browser agent, Instagram reels agent), their state and the branch-base bug, as of 2026-11-27
metadata:
  type: project
  modified: 2026-11-27T16:35:38.736Z
---

sai runs local agents beside the Claude threads: an Antigravity/Gemini coordinator, a browser agent for Fab claims, and a browser agent for Instagram reel analysis. They send "Agent Mesh" handoffs addressed to claude, but cloud threads cannot read that inbox. Ask them to write handoff files in the repo, or have sai paste the handoff into chat.

State on 2026-11-27: 31 reels analysed (93 concepts), 6 skipped, 229 pending. Recommendation given: don't run a full analysis of the 229. Sort them from captions and thumbnails only, then fully analyse at most 20. The Fab agent claimed 0 packs because it never detected the sign-in. sai was told to claim the 3 limited-time packs by hand (deadline 1 Dec, 8:29 PM IST).

Branch bug: PR #17 merged into feat/ig-refs-all-189 after that branch had already merged to main (PR #16), so its content is not on main. PR #20 also targets that branch. Fix: retarget to main.

Prompts: /mnt/project-files/local-agents/next_tasks_2026-11-27.md. PR #21 hermitage set = layout v1, the look needs a lighting and atmosphere pass. Related: [[trailer-style-direction]], [[kurukshetra-world-build]].
