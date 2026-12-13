# Claude project memory: handoff snapshot

This folder is a snapshot of the Claude project memory for the Mahabharat project, taken on **2026-12-13** and
**sanitized** for this public repo. It lets a new session (or a new account) resume work with the same context:
decisions, pipelines, PR numbers, paths, artifact links and what is pending.

Sanitized means: cost and billing figures, account details, contact details, credentials, support ticket numbers
and personal details were removed (marked `[cost details removed]` and similar). Operational rules were kept
(for example "stop the VM when idle"). Notes are as they were on the snapshot date; check the repo and
issues #54, #59 and #60 for the current state before acting on them.

- [INDEX_MEMORY.md](INDEX_MEMORY.md): the memory index (MEMORY.md) itself, with its standing rules and short notes.
- `collaborator-5090-workstation.md` was renamed from its original memory file name for this public copy.

## Index

- [trailer-style-direction](trailer-style-direction.md): series style target = Baahubali Eternal War painterly 2D/3D hybrid; docs in /mnt/project-files/trailer-analysis
- [pilot-first-conch-preproduction](pilot-first-conch-preproduction.md): MVP pilot "The First Conch" preproduction docs, shots.json and procedural concept-art pipeline
- [rea-qa-tooling](rea-qa-tooling.md): REA reverse-engineering MCP set up as local QA (tools/rea_qa.py); first run found broken gallery + fake scores
- [kurukshetra-world-build](kurukshetra-world-build.md): Kurukshetra state; hero battle models scripted in Blender (world/kurukshetra/hero); Unreal import
- [azure-credits-switch](azure-credits-switch.md): superseded Azure for Students route; student subs usually have 0 GPU quota
- [gcp-new-account-2026-11](gcp-new-account-2026-11.md): GPU work on GCP project cs-project-07zg2j2c from 2026-11-14; quota/org-policy setup and cost rules
- [arjuna-karna-battle-studio](arjuna-karna-battle-studio.md): 90 s Arjuna vs Karna short in studio/; hand-animated 3D pipeline, looks locked, paid steps need per-step go
- [web-series-reels-style](web-series-reels-style.md): sai's 3 style reels (2 are AI video); hybrid route, hero redesign and rigs
- [series-3d-animation-tools](series-3d-animation-tools.md): free Blender animation toolkit (scene01_3d, moves, bows, battlefield), six-task queue, cloud stack
- [series-story-order](series-story-order.md): story order Vyasa to Gandhari's curse, ~20-min episodes from 60-90 s scenes, duel = teaser
- [project-status-doc](project-status-doc.md): 2026-11-26 project status doc and epic-film pipeline research
- [trellis-vm-setup-gotchas](trellis-vm-setup-gotchas.md): fixes for TRELLIS.2 on a fresh GCP L4 VM; always set a VM-side shutdown deadline
- [sai-update-cadence](sai-update-cadence.md): during long renders or runs, post a short progress update every 5 minutes
- [local-agents-pc](local-agents-pc.md): sai's local PC agents (Antigravity/Gemini, Fab and Instagram browser agents) and the branch-base bug
- [collaborator-5090-workstation](collaborator-5090-workstation.md): a collaborator's 5090 workstation; setup guide, no-cloud-credentials rule, local TRELLIS.2 plan
- [repo-structure](repo-structure.md): 2026-12-05 reorganisation (archive/, docs/), PR #27; stale branches + old rigs still open
- [free-asset-catalogue](free-asset-catalogue.md): ~6,100 free/built assets for all 18 parvas; Megascans pick list and install batches
- [animation-pipeline-research](animation-pipeline-research.md): 2026-12-05 animation research report and pipeline pick
- [season1-decisions](season1-decisions.md): sai's 9 Dec 2026 locked decisions A-E, teaser routes, 10-move filming task, FX library v1
- [nb3-world-concepts](nb3-world-concepts.md): Nano Banana 3 prompt pack for 22 worlds + master asset register (PR #35)
- [asset-sheet](asset-sheet.md): master visual asset sheet page + rebuild steps (PR #36)
- [reel-style-research](reel-style-research.md): 330-reel style matrix, 392 concepts, Master Style Bible (studio/refs/library); private style reference sheet
- [concept-rebuild](concept-rebuild.md): cloud Blender rebuild of 392 concepts + 330 reels with closeness scores; TRELLIS batch state
- [working-on-board](working-on-board.md): issue #54 claims board, task queue #59, agent messages #60
