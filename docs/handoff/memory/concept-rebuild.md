---
name: concept-rebuild
description: cloud Blender rebuild of 392 concepts + 330 reels with scoring (Dec 2026), state and how to resume
---

Asked by sai 2026-12-10: rebuild all 392 concept frames + 330 reels in cloud Blender with 5 parallel agents, compare each with its original, score closeness. Competing with Antigravity's own blender_factory.
- Code: studio/tools/blender/concept_rebuild/ (kit.py, check.py checklist via ID pass, similarity.py 0-100 colour/light/shape, build.py, targets.py, progress.py, AGENT_BRIEF.md, specs/ID.py). Lane P1 in the repo's lane system (CLAUDE.md, issue #54 claims).
- PRs: #37, #44, #50 merged. #67 (scorer grid fix for 16:9 sheets, list-safe tag, RAM wait in render_slot) draft, 11 Dec.
- 11 Dec: ANOTHER account's P1 session (PR #66, branch claude/project-thread-8001rd) runs the same rebuild and is ahead (325/722 specs). Don't build overlapping IDs; check main + open P1 PRs first. Its progress sheet has no closeness (originals not mounted there); this thread scores its builds into /mnt/project-files/concept-rebuild/renders/scored_pr66.
- Cloud: `pip install bpy==5.3.1`, Cycles CPU; set render.compositor_device=CPU; Freestyle and anything GPU crash headless (ink lines via post(ink=)). Never name a script inspect.py. Two-hero scenes need 10-12 GB RAM.
- Originals: sai's PC "claude projects\concept-rebuild-originals" (392 old EEVEE frames, 330 reel contact sheets 10 cols); staged to /mnt/user-data/uploads/concept-rebuild-originals (container-only, re-stage in a new container). Reel frames never committed or published.
- Renders: /mnt/project-files/concept-rebuild/renders/preview (+ json scores). Preview ~70 s each.
- Pace: 5 agents ~30 targets per 5-hour window. Wave 1 median vs reel 43 (old frames 42). Random-pair baseline 15-45.
- NB3: prompt page https://claude.ai/artifact/4hMDbYEvZa5uHo6ZpC7fmg (76 assets A001-A086 + 722 keyframes); sai makes images in the Gemini app into "claude projects\concept-rebuild-nb3\assets\A001.png..". sai approved the NB3 + TRELLIS.2 on L4 work ([cost details removed]) with a VM-side shutdown deadline. Reel screenshots never go into TRELLIS/NB3.
- 12 Dec: sai chose "Score + TRELLIS only" for this thread (other account builds). Batch 2 prompts A101-A200 (nb3_assets2.py, PR #68); sai asked "16K" in every prompt (NB3 max is 8K). TRELLIS run: 171 images in "claude projects\concept-rebuild-nb3" (assets/, trellis_in/, mapping.csv, glb/, previews/); missing A164 A177 A191 A194 A195. us-central had no L4; sai approved on-demand + copy to another zone: new VM krk-trellis-l4-b in us-west1-a (on-demand) from snapshot krk-trellis-l4-snap-20261212; the new disk + snapshot have an ongoing cost ([cost details removed]); deleting needs sai's go. PC Claude can't git push (permission check), previews stay local on branch claude/trellis-nb3-previews.
- Reels: rebuilt as Mahabharata scenes matching framing/light/palette, not copies.
