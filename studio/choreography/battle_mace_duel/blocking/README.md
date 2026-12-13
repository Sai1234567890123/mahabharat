# Mace duel: animation blocking (S6E22 sc10, 90 s, frames 1-2160 at 24 fps)

Pose-to-pose blocking of Bhima vs Duryodhana for all six beats of the shared brief (B1-B6), with proxy mannequins.
Frame convention: frame = round(t x 24), so the 45.0 s GUARD handoff is frame 1080.

## Run
    python3 studio/choreography/battle_mace_duel/blocking/block_duel.py            # build, check, save, FBX, playblasts
    python3 studio/choreography/battle_mace_duel/blocking/block_duel.py --no-render  # skip the playblasts (~20 s)
    python3 studio/choreography/battle_mace_duel/blocking/render_stills.py          # 6 Cycles CPU key stills

## What it builds
- Rigs: `BHIMA_rig` (1.98 m) and `DURYODHANA_rig` (1.86 m) from `build_standin_rig` in
  `studio/tools/moves_automation/retarget_freemocap_10moves.py` (imported, not copied), so the bone names are
  the Rigify FK controls (root, torso, hips, chest, neck, head, upper_arm_fk.L/R, forearm_fk, hand_fk, thigh_fk,
  shin_fk, foot_fk, toe_fk). Proxy capsules are parented per bone. Maces are parented to `hand_fk.R`:
  Bhima 150 cm octagonal steel, Duryodhana 140 cm round iron.
- Actions: `BLK_bhima_maceduel`, `BLK_duryodhana_maceduel` (quaternion keys, Bezier auto-clamped; root motion is
  on the `root` bone so it travels with the FBX). Contacts hold for 3 frames (hit-stop).
- Legs and arms are solved inside the script by two-bone IK and written as plain FK keys. Each strike is solved so
  the shoulder, hand and mace head line up and the mace head lands on the target at the contact frame.
- Bhima's thrown mace (50.0 s) follows the empty `BHIMA_mace_free` through a Copy Transforms constraint
  (influence 1 from 50.0 s to the pick-up at 58.5 s).
- Mandalas: Bhima counter-clockwise round the left circle (centre -2.7, 0), Duryodhana clockwise round the right
  (centre +2.7, 0), radius 1 m with advance/recede, 15-28 s; feints at 19, 24, 26.5 s.
- Cameras: `CAM_wide` (static) and `CAM_follow` (keyed every 6 frames, perpendicular to the fighters' line).
- No blood, no wounds: impacts show only through the hit-stop and the body reaction.

## Checks (written to `blocking_report.json`)
Distance from the mace head centre to the target point at each contact frame (pass under 0.25 m):
9.0 s clash 0.22 m (mace head to mace head) | 38.0 head 0.10 | 53.5 chest 0.10 | 63.0 flank 0.10 |
68.0 forehead 0.10 | 71.5 shoulder 0.10 | 78.0 chest 0.10. Both stay within 7.8 m of the centre (ring 9 m).
Lowest foot joint about -5 mm (after a floor-fix pass that keys the root up where a blend dipped a foot).
Handoff at 45.0 s: Bhima (-1.75, 0) facing +X, Duryodhana (+1.75, 0) facing -X, both in GUARD.

## Outputs (not in the repo)
- `/mnt/project-files/choreography/blend/battle/mace_duel_blocking.blend`, `bhima_maceduel_blocking.fbx`,
  `duryodhana_maceduel_blocking.fbx`
- `/mnt/project-files/choreography/previews/battle/mace_duel_blocking_wide.mp4`, `..._follow.mp4` (PIL playblast,
  640x360, 24 fps, 90 s, timecode and beat label burned in), `mace_duel_blocking_stills_sheet.jpg`
- `/mnt/project-files/choreography/renders/battle/maceduel_blocking_*.png` (6 Cycles stills)

## Known problems (next pass)
- `../moves.json` (written by another worker) was found, but its per-key poses are not yet mapped: this pass follows
  the brief; its fixed_events times match the hits used here.
- Strikes land with a straight arm (a thrust look); real overhead arcs need in-between keys on the swing path.
- Steps are only alternating foot keys, so feet slide between keys; no foot-lock yet.
- The floor-fix pass bumps the root on blends between lying and kneeling keys; those rises look floaty.
- The left hand only approximately stays on the handle (its arm is shorter than the reach it is asked for).
- Positions after 45 s are free blocking: the fighters cross sides when Bhima fetches his mace (56-58.5 s).
