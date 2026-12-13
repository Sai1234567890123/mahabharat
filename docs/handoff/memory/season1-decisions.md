---
name: season1-decisions
description: sai's locked season-1 pipeline decisions (9 Dec 2026), teaser state and FX library
---

Decided by sai 2026-12-09 ("go with your picks"), recorded in docs/NEXT_TASKS.md via PR #30:
- A. AI video only for wides, crowds, sky, water (`route: ai` in shots.json), always driven by our own renders. Hero shots stay 3D.
- B. Finals render on a collaborator's 5090 workstation; prepare install notes only, never touch that PC without the collaborator's go.
- C. Keep current pace; prove the loop with the teaser, then decide scope cuts.
- D. No paid tools yet (no Cascadeur, no Move One); motion via free FreeMoCap from sai's phone video.
- E. Blender 5.3 + Unreal 5.8 locked for season 1 (UE 5.9 = experiments only).

Teaser routes: ai = A02, A08, A21; other 19 shots 3d (sai merged PR #30 on 2026-12-09 without changes).
sai's task: film 10 battle moves (list in NEXT_TASKS.md), two phones ~90 deg apart, 60 fps, clap sync, ChArUco calibration clip.
FX library v1: studio/fx/fxlib.py + fx_reel.py (PR #30); previews in /mnt/project-files/arjuna-karna/fx/. 2026-12-09 FX layout pass: studio/fx/teaser_fx.py + camproj.py place FX via layout/cameras.json (PR #32); preview teaser_fx_layout.mp4 in same folder. Key frames 2026-12-09: sai asked for "neon + nano banana 3" = Gemini 4 Neon (`gemini-4-neon`, judge) + Nano Banana 3 (`gemini-nano-banana-3`, painter, global endpoint, [cost details removed]) loop in studio/tools/iterate_keyframes.py (PR #31 merged); runs on sai's PC via Remote Control (ADC there), outputs keyframes_nb3/. Run done 9 Dec: 66 takes ([cost details removed]), draft PR #33; sai wants Gemini 4 judges only (Argon works; Neon/Carbon 403 on this GCP account, Hydrogen 429). Next pass: forbid gold lion statues on chariots. Remaining teaser tasks are blocked on sai (timing freeze, voices, 10 filmed moves) or the 5090.
