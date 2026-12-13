---
name: web-series-reels-style
description: 2026-11-20 sai wants the web series to look like 3 Instagram reels; what they are, and that 2 of 3 are AI video (conflicts with the 16 Nov no-AI-video decision)
metadata:
  type: project
  modified: 2026-11-21T03:28:34.747Z
---

2026-11-20 sai shared 3 reels (DdY1hEjIwN0, DfSrVG2yepw, Df8xpvXt6Y_): "i want this type of style in our web series".

The PC session (signed-in browser) analysed them:
1. Rama asks the tree about Sita (31 s, AI-generated): Arcane-like stylized 3D, long angular faces, big expressive hands, painted textures, natural warm daylight, slow emotional close-ups, one subtitle per shot. Closest to sai's target.
2. "The Chase" by arkizen.studio (30 s): made with Seedance 2.5 (AI video). Chunky stylized characters, painted brushstroke backgrounds, golden hour, new location every 3-4 s.
3. INSTINCT vol. 3 manga teaser by alcyde_studio (59 s): real studio CG, two-colour red/blue-black VHS glitch look.

Key gap with our work: character DESIGN (stylized faces, painted textures) and story close-ups, not just grading. Our Karna is a realist oil-painting TRELLIS model.

Route decided by sai 2026-11-20 ("both"): HYBRID with redesigned heroes. Heroes redesigned in the stylized look (tools/gen_style_redesign.py, 4 images, [cost details removed], run from the PC) and rebuilt in TRELLIS.2/Blender for fights; quiet story close-ups (eyes, hands, dialogue) from stylized key frames via image-to-video. This partly reverses the 16 Nov no-AI-video rule: AI video only for simple one-action close-ups.
Redesign results (branch claude/project-thread-uivxze, cast/*/web/): style frame = cast/karna/web/close_v1.png; Karna full_v2, Krishna close_v2, Arjuna close_v3 (take 2 copied Karna's face; v3 leaner but moustache still thick). Vertex image quota hits 429 when other sessions generate; us-central1 endpoint does not serve gemini-3.1-flash-image (global only).
2026-11-21: sai picked series armour "Arjuna silver-steel, Karna gold" (cast/arjuna/passport_web.md, deep blue dhoti, green sash kept); bible gained astra-moment and painted-world rules from screenshots sai shared (concept screenshots of Karna fire / Arjuna lightning, Himalaya city painting, statue canyon, a TV still: study only).
Workflow that works: cloud thread writes files, zips them in /mnt/project-files/arjuna-karna/web-look/, sai downloads+unzips on PC, PC session commits/pushes and runs paid steps.
Gotcha 2026-11-20: auto mode blocked git commit in the cloud thread even after sai's approval line that was pasted together with other text; sai must send the commit/push approval as its own plain message naming files and branch. Reel frames are study only: never model input, never committed.
2026-11-21: hero set LOCKED (sai "yes"). Story scene 01 "Suryaputra" (Karna dawn prayer, 9 shots, 45 s) approved; key frame script studio/tools/gen_scene01_keyframes.py pushed 52b9acd (group scene01, [cost details removed]), awaiting sai's run line.
2026-11-22: talking heroes. AI talk clips (tools/gen_talk_test.py, Veo 3.1 Fast + audio, [cost details removed]) for all three; use head-and-shoulders key frames. Series-look 3D models for all three (TRELLIS heads OOM at 1536 on L4, use 1024), face rigs (tools/blender/face_rig.py), joined and rigged by hero_rig.py -> cast/<hero>/model/rig/<hero>_hero_v1.blend.
2026-11-23 (sai "go ahead", free): hero_hands.py -> <hero>_hero_v2.blend (commit 3e291f2). Finger bones fitted inside the TRELLIS hands and rig regenerated from metarig (tube-hand rebuild looked like gloves: don't). v1 mouth cavity/teeth were ~7 cm too high (hero_rig parent bug), fixed in v2. Arjuna thin moustache painted in head texture. Known limits: skin between touching fingers stretches in point/spread; Krishna lips rest parted. Karna v3 (hero_crown.py, e75ca5b): crown deep gold with AO, stray old-crown scrap removed; latest rigs = arjuna/krishna v2, karna v3.
2026-11-25: animation test demo (tools/blender/anim_demo.py + anim_lib.py, direction-based posing; renders/anim_test_demo_v1.mp4, 28 s, free, ~36 min CPU). No EEVEE in cloud bpy (no EGL): Cycles CPU only. (Later fixed: EEVEE works on CPU via Mesa, see series-3d-animation-tools.)
