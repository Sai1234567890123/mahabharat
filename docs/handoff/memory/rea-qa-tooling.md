---
name: rea-qa-tooling
description: REA (morluto/rea reverse-engineering MCP) is set up in the mahabharat repo as a local QA tool via tools/rea_qa.py
metadata:
  type: project
  modified: 2026-10-12T06:36:38.056Z
---

On 2026-10-12 sai asked to install the "REA" MCP and use it to the full. REA = github.com/morluto/rea (npm `rea-agents`, pinned 6.4.0, MIT). It inspects pages, processes, archives and binaries; it does NOT generate media. Registered in repo `.mcp.json`; setup notes in `docs/rea-setup.md`. Merged into main via PR #3 on 2026-10-12.

`python3 tools/rea_qa.py [pages|pipeline|handoff]` runs browser capture of index.html/motion_preview.html, a captured re-run of make_shots.py+docs_from_shots.py checked against the committed files, and a zip-vs-folder check of the Veo handoff.

What it found the first time: the index.html gallery had 100% broken images (wrong sketch path + nonexistent reference_shots/ fallback in a retry loop), and it showed fake 96–98% scores while the real evaluator scores in pipeline_progress.json are 46–72 (median 68, none ≥95). The page also calls /api/reiterate and /api/compare, which nothing in the repo serves. Sketch shot_052 is a near-copy of reference frame shots/shot_052 (correlation 0.99); see [[trailer-style-direction]] on not reusing reference frames.

**Why:** a cheap local gate that costs no Vertex usage.
**How to apply:** run rea_qa.py before committing changes to the pages, shots.json or the handoff; rely on its CLI rather than pasting large MCP outputs into context. Auto mode blocks `npx -y rea-agents`, so use the globally installed `rea`.
