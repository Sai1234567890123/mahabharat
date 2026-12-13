---
name: series-3d-animation-tools
description: 2026-11-25 free Blender animation toolkit for the series (scene01_3d, moves, bows, battlefield) and the six-task queue sai approved
metadata:
  type: project
  modified: 2026-11-25T14:30:22.290Z
---

2026-11-25 sai approved six free tasks "in sequence": 1 Scene 01 "Suryaputra" in 3D, 2 battle moves library, 3 rigged bows/arrows, 4 Kurukshetra backdrop, 5 voices/lip-sync from sai's own recordings (sai records), 6 look fixes (Arjuna's sandals; Karna's banner, beard, horses).
sai chose "Armed now, swap later": Karna prays in his crown and cuirass in 3D Scene 01 (a prayer-costume model can replace him later).

Code (branch claude/project-thread-uivxze, studio/tools/blender/, all on anim_lib.Hero):
- scene01_3d.py `<out> [shots] [--preview|--still]`: 9 shots, river stage, sun east = -X; `--still` renders 3 frames a shot for layout checks. Cut: studio/tools/scene01_cut.py (subtitles, thoughts in italics, "SURYAPUTRA" title card).
- moves.py: bow_draw / bow_release / block / dodge / run (RUN_SPEED) + arm(..., palm=) and palm_to (palm normal = f_middle.01 +Z, only valid on an open hand).
- bows.py: Bow.vijaya(karna_bow_1536.glb) and Bow.gandiva(); hooks pull the string, flex limbs; attach() into the left fist; make_arrow/place_arrow.
- battlefield.py: ~14k kit instances via geometry nodes, centre |y|<38 clear, Pandavas south facing +Y; battlefield_check.py renders 3 views.
- moves_demo.py: archery, defend, run, bow check.
Gotchas: glTF imports are in QUATERNION rotation mode (set rotation_mode="XYZ" before rotation_euler); IK arms on these rigs do not stretch, keep targets within ~0.55 m of the shoulder; transparent shaders stacked many deep turn black (use volumes for dust); mist planes must not cut through the heroes; kit rank_chariot has no horses (add krk_horse_team(_dark) at local y -1.6, i.e. +4.5 in chariot_team).
Look fixes 2026-11-25: Arjuna rig now arjuna_hero_v3.blend (hero_sandals.py gold sandals); Karna's elephant-rope standard (banners.py) rides on chariot_team; sai chose 2026-11-25: Karna keeps moustache only, no beard (the beard in passport_v3_draft is retired).
Scene 01 v2 (2026-11-25, eef3457): renders/scene01_suryaputra_3d_v2.mp4 with sound from studio/tools/scene01_sound.py `<out.wav> [--voices dir]` (line1..5.wav) muxed by scene01_cut.py `--audio`; only voices/lip-sync left, waiting on sai's recordings.
2026-11-25/26 sai: "all 3 models with epic detail + all EP01 animations" (free). hero_detail.py (metal/relief/skin/cloth from the baked texture; --steel Arjuna, --blue-skin --gold-lo 0.04 Krishna) -> rigs karna_hero_v4, arjuna_hero_v4, krishna_hero_v3. hero_bare.py -> cast/arjuna_bare/model/rig/arjuna_bare_hero_v1.blend (crown off, Cycles hair curves; small crown-rim scraps left at temples). moves_ep01.py = 18 EP01 moves (MOVES dict, plan in episodes/ep01_arjuna_vs_karna/animation_plan.md); moves_ep01_demo.py renders clips, moves_ep01_cut.py captions them. Gotchas: call palm_to BEFORE curling fingers; a scratch file named inspect.py shadows stdlib and crashes bpy; two heavy Blender jobs at once can OOM (16 GB).
PR #7 (branch claude/project-thread-uivxze, all work up to 56d2a98 incl. EP01 moves demo v1) was merged by sai 2026-11-26; new work restarts the branch from the default branch and gets a new PR.
Render time: 960x540, 16 samples, twos, about 8-10 s a drawing on the 4-core cloud box.

**Why:** the next thread can pick up the queue without asking sai again.
**How to apply:** keep everything free and in Blender; related [[web-series-reels-style]], [[kurukshetra-world-build]], [[arjuna-karna-battle-studio]].

2026-11-26 stack: studio/setup/ (PR #10) — install_cloud.sh (bpy 5.2.5, Rhubarb 1.14, ffmpeg, sox, Mesa EGL) + check_stack.sh. **EEVEE works in the cloud container on CPU** via Mesa llvmpipe: set EGL_PLATFORM=surfaceless; ~3.5 s/frame default scene 960x540 at 8 samples (default 64 samples ~20 s). install_pc.ps1 run by sai on the PC 2026-11-26: Krita 5.3.5, FFmpeg 9.1 (Gyan), Temurin JRE 21, Rhubarb 1.14 in C:\Users\dharm\studio-tools. The PC Remote Control session cannot run winget or downloads itself (blocked as "Undermining Oversight"); sai must run installs in their own PowerShell. SheepIt not signed up; PC had 0.8 GB free RAM with Unreal open. The container is wiped per session: rerun install_cloud.sh first.
