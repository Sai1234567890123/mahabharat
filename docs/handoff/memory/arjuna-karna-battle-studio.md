---
name: arjuna-karna-battle-studio
description: 90 s Arjuna vs Karna trailer; since 2026-11-16 a hand-animated 3D pipeline (TRELLIS.2, Blender, Unreal, 2D FX), AI video dropped; looks locked; every paid step needs sai's own go
metadata:
  type: project
  modified: 2026-11-17T05:15:00.000Z
---

Sai wants a ~90 s Arjuna vs Karna battle for YouTube at Eternal War / Soul Land / One Piece anime quality, designs following sai's own concept paintings.

- 2026-11-16: sai rejected the AI video route after four Veo tests ("not good"). Veo cannot be directed: it shrank a seven-arrow fan to one arrow and lifted a stuck wheel. Do not propose AI video again. New plan doc (Claude Doc): https://claude.ai/artifact/JgGeSZT8uu83NfWCjN8QL7. Pipeline: concept art (Nano Banana) -> model sheets -> TRELLIS.2 hero models on the L4 -> Blender cleanup, rig, hand keyframes on twos -> Unreal Kurukshetra for background plates -> Grease Pencil and code 2D FX -> edit -> YouTube. Seven gates; Gate 4 is one 5 s proof shot (Karna's volley) before scaling. Look decided by sai 2026-11-17: MIX of all three directions (painted oil surfaces on stylized 3D + colossal divine-weapon forms with sacred geometry + ink contours and flat 2D anime effects), called M in `tools/gen_concepts.py`.
- Gate 1 done 2026-11-17: concept take 2 (`studio/concepts/directions/M_*_v2.png`) is the look guide, pending sai's lock.
- Gate 2 done 2026-11-17: Karna model sheets v2 (`cast/karna/model/front_v2.png` is the TRELLIS input). Sai: "remove shield of karna back side", nothing on his back (passport v2.1). The side-view prompt in gen_model_sheets.py paints a second front view; fix it before other characters.
- Gate 3 (Karna 3D) 2026-11-17: TRELLIS.2 1536 on spot VM krk-trellis-l4. Free cloud Blender (`pip install bpy`): tools/blender/karna_prepare.py (1.9 m, gold back plate, 120k faces) then tools/blender/karna_rig.py (Rigify, distance weights, bow held at full draw) ; tools/blender/karna_texture_project.py repaints face, sun-face and back from his own model sheets. Current: take 3 body (`trellis_out/karna_front_v3_1536_s2.glb`, prepare `--front feet --bake`) rigged as `rig/karna_fulldraw_v7.blend`.
- Gate 4 2026-11-17, free: v2 `tools/blender/shot_a06_volley_v2.py` + `tools/fx_a06_post.py` v2 (front-on hold, field from world/kurukshetra/hero models); `renders/A06_gate4_v3.mp4` uses the take 3 Karna.
- Repo branch `claude/project-thread-uivxze`, folder `studio/`, draft PR #7. Copies for sai in /mnt/project-files/arjuna-karna/. Retired: `tools/gen_video.py`, paint-over finals.
- Sheets locked: Karna, Arjuna, Krishna (`cast/*/sheet.png`), crownless Arjuna `cast/arjuna_bare/sheet_v4.png`. Do not reopen looks. Sai wants no earrings on Karna, no tilak, shield, parasol or hair band added. Krishna is blue. No gore.
- Only sai's own paintings (`studio/refs/concept`) and our own sheets, renders and models go to AI models. No real-actor likeness; the repo's `shots/` TV frames are never used.
- Vertex project `cs-project-07zg2j2c`. PC: Remote Control folder `C:\Users\dharm\OneDrive\Desktop\claude projects`, worktree `mahabharat-stage1`; 7.5 GB RAM, 4 GB GTX 1650, so fights are animated and rendered in Blender (cloud), Unreal only for plates. The PC session runs a billed command the moment sai sends the line, so push the final direction BEFORE giving sai a line.
- 2026-11-20 old-look (gold armour) Arjuna 1536 prep: draft PR #8, branch claude/project-thread-dfbyqd (sheets never painted, PC blocked the paid command). Superseded: on 2026-11-22 another thread built the series-look Arjuna at 1536 (`cast/arjuna/model/trellis_out/arjuna_web_front_1536.glb`, head GLB, rig up to arjuna_hero_v4). sai merged PR #8 into the uivxze branch on 2026-11-26 (scripts only, no old-look sheets or GLBs made).
- Spend so far: [cost details removed] (includes a GPU overrun on 20 Nov, see trellis-vm-setup-gotchas). The thread is at its 24-attachment limit: link files by path.

**Why:** sai judges by final quality and wants real animation craft, not AI video.
**How to apply:** Nothing paid without sai's own line naming command, folder and cost; one step at a time; report real cost ([[trailer-style-direction]], [[kurukshetra-world-build]], [[trellis-vm-setup-gotchas]]).
- 2026-11-26 Shalya v1 (sai approved): cast/shalya/ (passport, rig shalya_hero_v1.blend from Krishna rig via tools/blender/shalya_build.py; check via shalya_chariot_check.py). Mid-ground/back only. PR #11. Repo .blend files are Blender 5.3; cloud pins bpy 5.3.0; sai's PC Blender 5.2 should update to 5.3.
