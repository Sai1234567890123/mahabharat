---
name: project-status-doc
description: 2026-11-26 project status doc (repo map, pipeline, EP01 status, what we need next) and the epic-film research run
metadata:
  type: reference
  modified: 2026-11-25T22:19:12.373Z
---

Project status doc (Claude Doc), written 2026-11-26 at sai's request "project documentation of project repo and what we require going further": https://claude.ai/artifact/R1PF7mkVbPEsKC3rHu2WpY. Covers vision, repo map (live work is on draft PR #7 branch claude/project-thread-uivxze; main is at 15 Nov state; PR #8 superseded), pipeline table, EP01 status (Scene 01 rendered; 22 duel shots laid out, only A06 proofed), constraints, needs (EEVEE/GPU render, mocap, 2D FX library, voices, music, Gemini-free character route), next steps.

Research report (Claude Doc, 2026-11-26): https://claude.ai/artifact/QvZaycPjDY9ftdQMjHJNPA . Key recommendations: grade shots S/A/B/C (EP01: S = A01, A06, A12, A14, A19), move finals to EEVEE (SheepIt free or a rented RunPod 3090, [cost details removed]), Grease Pencil FX library, colour script + period-accuracy pass, no AI video in EP01. Closest competitor: Netflix Kurukshetra (2025, HiTech Animation). Research "Epic mythological film pipelines" (how epic/mythological films, 2D/3D/AI series and Mahabharata adaptations are made): notes in /home/user/research/research_notes/ of thread "Research how epic mythological films are made" ; report and all notes copied to /mnt/project-files/research/. Subagents share a ~100 page-fetch/hour web limit; plan verification passes after it resets.

Related: [[arjuna-karna-battle-studio]], [[series-3d-animation-tools]].

Pipeline in repo (2026-11-26): PR #9 (merged 2026-11-26 into the PR #7 branch claude/project-thread-uivxze) (branch claude/project-thread-e3zth3, stacked on #7) adds studio/pipeline.md (12 steps + EP01 status table), studio/research/epic_film_pipelines.md, and EP01 canon_check.md (step 1). shots.json now has `grade` and `canon` {lines, verdict} per shot. A22 decided 2026-11-26: keep the quiet ending (deliberate departure from Ganguli 12133-12136). Open: Shalya needed on Karna's car in A02/A06/A16 (no asset yet). Step 1 is done once sai signs off; next is step 2, animatic lock.
