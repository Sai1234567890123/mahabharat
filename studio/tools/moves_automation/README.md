# Moves automation: phone capture to hero actions

Turns sai's two-phone takes of the 10 teaser battle moves ([`docs/NEXT_TASKS.md`](../../../docs/NEXT_TASKS.md)) into baked actions on the Rigify heroes, a quality report per move, and generated code the moves library can call. Free tools only (decision D): FreeMoCap for the 3-D points, Blender 5.3 for the rig, numpy for everything in between.

```
phones (60 fps, clap, ChArUco)  ->  FreeMoCap  ->  output_data/mediapipe_body_3d_xyz.npy
   -> freemocap_io.py        units and axes to the hero frame, clap sync, camera offsets
   -> retarget_core.py       outliers, gaps, smoothing, hero bone lengths, floor, foot lock, contacts, FK rotations
   -> moves_map.py           what each move must look like (acceptance checks)
   -> retarget_freemocap_10moves.py   bake MOV_<folder> actions on the rig, reports, moves_captured.py
   -> export_validator.py    FBX + GLB for Unreal 5.8, re-imported and checked
```

## Files

| File | What it does |
|---|---|
| `moves_map.py` | The 10 moves as data: id, folder, description, teaser shots, expected length, phases, which hand does what, contacts, retarget hints (smoothing cutoff, foot lock, root motion, finger curls, hand-to-body anchors) and the acceptance checks, plus `evaluate_checks()`. |
| `freemocap_io.py` | Finds and loads FreeMoCap output (`.npy` or `.csv`, old and new namings), converts mm and any up axis to the hero frame, finds the sync clap, measures the offset between cameras. |
| `retarget_core.py` | Pure numpy: gap filling, outlier rejection, Butterworth smoothing (scipy if installed, else the same filter in numpy; Savitzky-Golay and One-Euro as options), bone-length normalisation, floor alignment, foot contacts and foot lock (two-bone IK), hand anchors, Rigify FK bone rotations, mirroring, quality metrics. |
| `retarget_freemocap_10moves.py` | The command line and Blender layer: processes each move folder, bakes the action, writes the reports, the captured data and `moves_captured.py`. |
| `export_validator.py` | Exports FBX and GLB with UE 5.8 settings, imports the FBX back into an empty scene and parses the GLB in pure python; checks bones, frames, fps, scale, NaN keys and root motion. On its own it checks one GLB without Blender: `python3 export_validator.py MOV_move02_full_draw.glb [--fps 24] [--height 1.85] [--tol 0.15]` (exit 1 when a check fails). |
| `CHARUCO_CHECKLIST.md` | sai's checklist for the shoot: board, phones, calibration clip, per-take routine, post-shoot thresholds and the take log for the 10 moves. |
| `assemble_shot.py` | Task 6b: `layout.blend` plus the captured move(s) become one shot file, `<shot>_scene.blend`, for the render queue's `ASM_<shot>` jobs (run inside Blender 5.3, or with bpy as a module). Details: [`ASSEMBLE.md`](ASSEMBLE.md). |
| `render_queue_dispatcher.py`, `render_queue.json`, `run_overnight.ps1`, `verify_renders.py` | The render queue for Naveen's RTX 5090 (see [Render queue](#render-queue) below). |
| `tests/` | Synthetic takes with known joint angles (`synth_mocap.py`), a whole synthetic session (`synth_session.py`) and the tests (below). |

## Run it

The move folders sit side by side, one per move: `move01_salute/`, `move02_full_draw/`, `move03_volley/`, `move04_ear_draw/`, `move05_head_hit_kneel/`, `move06_rise_hair_bow/`, `move07_jump_wheel_heave/`, `move08_wait_palm/`, `move09_charioteer_reins/`, `move10_lower_bow/`. Only the first name is written in NEXT_TASKS; any folder starting with `move02`, `move03`... is also found. Each holds a FreeMoCap session (its `output_data/` folder).

```
# inside Blender 5.3
blender -b --python studio/tools/moves_automation/retarget_freemocap_10moves.py -- \
    --clips D:/moves --hero arjuna --blend studio/cast/arjuna/model/rig/arjuna_hero_v4.blend \
    --moves all --out D:/moves/out --export

# or with bpy 5.3 as a Python module (pip install bpy==5.3.0)
python3 studio/tools/moves_automation/retarget_freemocap_10moves.py --clips D:/moves --hero karna \
    --blend studio/cast/karna/model/rig/karna_hero_v4.blend --moves 1,3,4 --out D:/moves/out_karna --export

# numpy only (no Blender): reports and captured data, no .blend
python3 studio/tools/moves_automation/retarget_freemocap_10moves.py --clips D:/moves --moves all --out out --no-blender
```

Without `--blend` the actions go onto a stand-in armature that has the Rigify FK names on the default hero skeleton (Arjuna v4 proportions), so the whole chain runs without the 75 MB hero files. With `--blend` only the `<HERO>_rig` object is loaded, and its DEF bones give the hero's real lengths. Useful options: `--moves 2,5`, `--fps 24` (project fps of the actions), `--capture-fps 60`, `--up z|y|-y|auto`, `--units mm|m|auto`, `--mirror auto|yes|no`, `--root-motion hint|root|in_place`, `--max-gap 12`.

Round 2 options (all tested; defaults in brackets):

| Option | What it does |
|---|---|
| `--phase-filter on\|off` [on] | per-phase smoothing from `moves_map` hints: lower cutoff in holds (3 Hz, 2.5 Hz for move10's stand-still), 15 Hz around releases and impacts (the `release` phase and every frame where a hint point is fast: string hand, head snap, landing, stamp). `off` = one Butterworth cutoff per move, as in round 1. |
| `--root-yaw auto\|yes\|no` [auto] | with root motion, the hips' heading goes on the root bone's rotation as well as the hips' path on its location; the torso keeps only what is left (auto = yes for the root-motion moves 05, 06, 07). |
| `--foot-ik off\|key\|ik` [off] | `key`: after the FK bake, Rigify's `foot_ik.L/R` (and the pole `thigh_ik_target.L/R`) are keyed onto the FK feet every frame and held still through every planted run, legs stay on FK; an animator can switch a leg to IK and get the same leg with a locked foot. `ik`: the same, and the legs are switched to IK (`IK_FK` 0, `pole_vector` on). |
| `--fingers on\|off` [on] | keyed finger poses (the body model has none): bow grip on the left hand, Mediterranean draw on the right until each release, open within two frames of the loose, relaxed after, the next arrow taken 0.6 s later in the volley; an open palm for move08's hold; fists on the reins and the wheel; the curl hint otherwise. |
| `--deform-only` [off] | with `--export`: a copy of the rig with only its DEF- bones (and `root`) re-parented to each other, every frame baked from the rig, is what gets exported; the check fails on any MCH-/ORG- bone. Arjuna v4: 72 bones instead of 98, bone heads within 1 micrometre of the rig's. |

A whole synthetic session (all 10 move folders in FreeMoCap's layout, two unsynced phone tracks each) for trying the chain:

```
python3 studio/tools/moves_automation/tests/synth_session.py /tmp/moves_session
python3 studio/tools/moves_automation/retarget_freemocap_10moves.py --clips /tmp/moves_session --moves all \
    --out /tmp/moves_out --export --deform-only --foot-ik key --blend studio/cast/arjuna/model/rig/arjuna_hero_v4.blend
```


A `take.json` in a move folder fixes a take by hand: `{"start_s": 1.2, "end_s": 6.0, "mirror": false, "notes": "take 2"}`.

## What comes out (in `--out`)

- `reports/<folder>.json`: frame conversion (units, up axis, yaw removed), sync (clap frame, trim), clean-up (outliers, % frames missing, % filled, long gaps, jitter before and after in mm), bone-length variation per segment (%), foot contacts and slide before and after the lock (cm), anchors, every acceptance check with its value, retarget error, bake fidelity, and with `--export` the export check. `status` is `pass`, `warn` (one check failed, or a long gap was bridged, or the export check failed) or `fail`.
- `summary.json`: one line per move (also `missing` for a move without a folder).
- `session_report.json` and `session_report.md`: the whole session at a glance, a table of every move (status, checks passed, length, jitter, gaps, foot slide, bake fidelity, export, phone offset) and a second table with every acceptance check, its value and its target.
- In each report: `cameras` (when the move folder has FreeMoCap's 2-D file): the offset of each phone against phone 0 in frames and the `ffmpeg` lines that trim them into sync; `clean.filter_phases` (which frames got which cutoff); `fingers` (the finger pose keys); `bake.root_yaw_deg_range`, `bake.foot_ik` (planted % and runs per foot), `bake.fingers`; `export.deform_only` (bone count, worst head error of the copy).
- `<hero>_moves_captured.blend`: the rig with one action per move, `MOV_move02_full_draw` and so on (fake user set).
- `captured/<folder>.json` and `moves_captured.py`: one function per move, `move02_full_draw(h, t)`, in the same style as `moves.py` (call after `h.reset()`, before `h.key_all(frame)`). It sets the FK arms and legs (IK/FK switched to FK), the torso offset and the finger curls from the hints. `moves.py` is never edited by this tool: a person copies a passing move in.
- `exports/MOV_<folder>.fbx`, `.glb`, `.export_check.json` with `--export`.

## How the retarget works

1. **Hero frame.** FreeMoCap writes millimetres in the ChArUco board's frame. Up is found from the body (ankles to shoulders) and snapped to the nearest axis, the performer is turned to face -Y at the start (turns later in the take are kept), and the hips start over the origin. Hero frame: metres, Z up, front -Y, his left +X.
2. **Sync and trim.** The clap is where the two wrists meet after their fastest closing; the take starts once the hands have left the clap and slowed down. `camera_offsets()` checks two cameras against each other (clap for 3-D tracks, wrist-speed cross-correlation for 2-D pixel tracks) and prints `ffmpeg` trims.
3. **Clean.** Hampel outlier rejection (a single-frame teleport goes, a fast clap or release stays), cubic gap fill up to 12 frames (0.2 s), longer gaps bridged linearly and flagged, a landmark missing in over 80% of the take (lost heels, for example) rebuilt rigidly from its parent and flagged (status warn), then a zero-phase 2nd-order Butterworth low-pass (cutoff per move: 5 Hz for the slow bow lowering, 6 Hz for the salute, the rise and the open palm, 8 to 10 Hz to keep the snap of a release), and on top of it the per-phase cutoffs (`moves_map.filter_schedule()`, `retarget_core.smooth_phased()`: the take is filtered once per cutoff and the frames are blended between them with 0.08 s ramps, so there is no edge or lag at a phase change). The take is cleaned with up to 0.5 s of capture either side of the trim, so the filter has real data at the cut, and the take's start (hands settled after the clap) is judged on cleaned, smoothed wrists, not on raw phone jitter.
4. **Handedness.** Archery takes drawn with the left hand are mirrored (bow in the LEFT hand, draw with the RIGHT, as in `moves.py`).
5. **Hero proportions.** Every segment keeps its captured direction and gets the hero's length; the hips' path is scaled by leg length. Hand-to-body contacts (string hand at the cheek, bow at the forehead, palm in the hair) are re-solved with two-bone IK so they survive the change of arm length. The lowest foot point goes to the floor.
6. **Feet.** A foot is planted when it is near the floor and slower than 0.25 m/s; planted feet are held where they landed and the leg is re-solved with IK. With `--foot-ik`, the same contacts (at 24 fps) decide where Rigify's IK foot controls are held still.
7. **Rotations.** Each Rigify control gets a world rotation from two landmark vectors (TRIAD): the segment direction exactly, and a second vector for the twist (elbow or knee bend plane, hip line, shoulder line, ear line, heel-toe triangle). While a limb is straight the last good bend plane is carried. In Blender the pose is set level by level, so Rigify's MCH parents and follow options are taken into account; the bake checks every frame against the target. With root yaw the root is posed first (path and heading) and every control is still set in armature space, so the world pose is the same with the turn on the root.
8. **Fingers.** `moves_map.finger_keys()` turns the move into finger pose keys (`FINGER_POSES`: open, palm, relaxed, grip, draw, fist; degrees per joint about each finger bone's X, the convention of `anim_lib.Hero.fingers`), releases found in the take itself (`release_frames()`: the string hand leaves the face fast, away from the bow hand). They are keyed on `f_index.01.L` ... `thumb.03.R` and written into `captured/<folder>.json` (`finger_deg`) for `moves_captured.py`.

## Unreal 5.8 export settings (in `export_validator.py`)

FBX: armature (and skinned mesh) only, deform bones only (the root is made deforming for the export so root motion survives; Rigify's few MCH/ORG parents of DEF bones come along to hold the hierarchy), no leaf bones, scale 1.0 with "FBX All" scaling so the hero imports 185 cm with scale 1 on the root, Blender's default axes (-Z forward, Y up) so a hero facing -Y in Blender faces +Y in UE like the mannequin, armature renamed `Armature` during the export so UE adds no extra root bone, the scene renamed to the action so UE's take is `Armature|MOV_move02_full_draw`, every frame baked, one action per file. GLB beside it for the Interchange glTF importer. In UE: Convert Scene on, Import Uniform Scale 1.0, Import Animations on. The checks: one armature, same bone names, no `_end` bones, skeleton size within 1 % (sum of bone lengths, which a pose cannot change), height on the mesh, frame count, fps in the file, no NaN keys, root travel when root motion is on.

The skeleton-size check sums only the bones connected to their parent (an unconnected child, such as the hips under the root in a kneel or a jump, moves against its parent; round 1 summed every segment and failed move05 and move07 on Arjuna). `--deform-only` (`make_deform_copy`, `bake_deform_copy`) exports the clean game skeleton: DEF bones re-parented to their nearest DEF ancestor, connected where the rig's are, the root kept for root motion, local matrices solved from the rig's evaluated pose on every frame; FBX and GLB both get a `deform_only` check (no `MCH-`/`ORG-`).

## Tests

```
python3 -m pytest studio/tools/moves_automation/tests -q -k "not render_queue and not verify_renders"   # the capture side
python3 -m pytest studio/tools/moves_automation/tests -q                                                # everything, render queue too
```

The takes in `tests/synth_mocap.py` are built by two-bone IK on a 1.74 m performer with other proportions than the hero: a bow draw (raise, draw to the cheek, 2 s hold, release) and a kneel-and-rise (right knee down, rise, hand through the hair, bow up), with a sync clap before each. `corrupt()` adds 8 mm jitter, three single-frame 25 cm spikes, three NaN dropouts (5 to 10 frames); `to_freemocap_frame()` turns them into millimetres, Y up, turned 35 degrees and moved off centre; `project()` and `delay()` make two 2-D cameras 90 degrees apart with a time offset.

Measured on those takes (5 noise seeds, `pytest` asserts looser bounds):

| What | Result |
|---|---|
| Jitter (RMS frame-to-frame 2nd difference) | 36 mm raw (with spikes) to 2.4 mm after clean-up (clean truth 2.7 mm) |
| Position error vs truth | 14.6 mm raw to 6.9 mm |
| Limb direction error, 8 FK limb bones | mean 1.2 degrees, 95th percentile 2.7 to 2.9 degrees |
| Elbow and knee angle error | mean 1.2 degrees, 95th percentile 3.1 to 3.3 degrees |
| Gaps of up to 0.2 s filled; spikes found | 100 % filled; all 3 spikes found, no false alarm on the clap or the release |
| Foot slide on planted feet | 1.7 to 2.7 cm before the lock, under 0.1 mm after |
| Clap frame | within 0.6 frame (60 fps) |
| Camera offset, 2-D cross-correlation (true 7.4, -12, 3, 25.5 frames) | within 0.8 frame |
| Bake on the stand-in and on Arjuna v4's real Rigify rig | under 0.06 degree from the target on every bone and frame; Arjuna's DEF bones (what UE gets) follow their captured segments within 0.02 degree |
| Acceptance checks | move02 7/7 on the bow take; move06 5/5 on the kneel take; failing cases are caught |
| FBX and GLB round trip | all checks pass, including 24 fps, root travel and the real rig's 98-bone export |

Round 2, measured (`tests/test_session_e2e.py`, `tests/test_round2_features.py`):

| What | Result |
|---|---|
| Whole synthetic session, 10 moves (`synth_session.py`: clap, 8 mm jitter, 3 spikes, 3 dropouts, FreeMoCap frame, 2 of 10 as `.csv`) | 10/10 pass, 49/49 acceptance checks, numpy only, on the stand-in and on Arjuna v4's rig; every move also passes on 6 noise seeds |
| Key values on that session (Arjuna v4) | string hand 4.5 cm from the cheek (move02) and from the ear (move04) at the hold; move05 ends with a knee 0.087 m above the floor (check 0.12) and the hips at 0.54 m; move06 starts with the knee at 0.077 m; move07's ankles start 0.42 m up (on the 30 cm step), the hands go down to 0.43 m and the hips heave back up to 0.98 m |
| Phone offsets from the 2-D tracks (true -20.5 to 31 frames) | within 0.8 frame on all 10 moves |
| Arjuna v4, full session, `--export --deform-only` | 10/10 exports pass; 72 bones (DEF bones and the root), no MCH/ORG; bake within 0.046 degree; about 55 s for the 10 moves on this machine |
| Per-phase filter, release peak speed of the string hand (true 5.1 m/s) | one cutoff: -9 %; per phase: within 1 % (4 seeds, move02 and move04 takes) |
| Per-phase filter, hold jitter (RMS 2nd difference of the anchored hand) | 1.5 mm to 0.34 mm (move02), 1.5 to 0.64 mm (move04); whole-take position error 6.8 to 6.6 mm. The whole-take jitter number in the report rises (2.5 to 4.1 mm; truth 2.7 mm) because the release frames keep their real snap |
| Root yaw (body turned 90 degrees in place) | root heading within 0.001 degree of the hips' heading, at most 1.8 degrees left on the torso, every FK bone still within 0.5 degree |
| Foot IK on Arjuna v4 (move06 take, `--foot-ik ik`) | planted DEF-foot slide 1.2 cm in FK, 0.005 cm in IK; IK feet within 2 cm of the FK feet on average, knees 2 to 4 cm |
| Finger poses | release found within 3 frames of the hold's end; 3 loosings found in the volley; draw 68 degrees on the middle joints before the loose, 3 degrees two frames after, bow grip held |

`tests/synth_session.py` holds the other eight moves (salute, volley, ear draw, head hit and kneel, jump and heave, wait palm, reins, lower bow) built the same way, and writes a session (`<move folder>/recording_.../output_data/mediapipe_body_3d_xyz.npy|csv`, `output_data/raw_data/mediapipe_2dData_numCams_numFrames_numTrackedPoints_pixelXY.npy` with the two phones out of sync, `session_truth.json`).

The Blender tests (`test_retarget_bpy.py`, `test_export_validator.py` second half, most of `test_round2_features.py` and `test_session_e2e.py`) skip themselves when `bpy` is not importable; with `bpy==5.3.0` they run for real, including one on `studio/cast/arjuna/model/rig/arjuna_hero_v4.blend` when it is in the checkout.

## Known gaps

- No real FreeMoCap session has been through this yet: the session test is synthetic (same layout and frame as FreeMoCap 1.x documents them). Check the first real session's `report.frame` (units, up axis) and `cameras` before trusting a batch.
- Fingers are still not captured: the poses are keyed from the move, not measured. Hand twist (pronation) comes only from the index-pinky line, which phone tracking gets roughly.
- `--foot-ik` places the knee pole 45 cm in front of the FK knee; in IK mode the knees land 2 to 4 cm from the FK knees on Arjuna. The FK bake stays the default because it is what was measured against the capture; IK mode is for an animator who wants to edit the feet.
- A landmark missing in over 80 % of a take is still rebuilt rigidly from its parent (flagged warn).
- The phase filter uses one cutoff schedule for the whole body at a time (a release also sharpens the legs for those frames).
- The deform-only copy drops Rigify's B-bone segments (UE has none anyway) and is baked with every frame keyed.

## Render queue

The render-queue side of this folder sends finished shots to Naveen's RTX 5090. See [`docs/NAVEEN_5090_RUNBOOK.md`](../../../docs/NAVEEN_5090_RUNBOOK.md) (part 7) for setting it up and running it on that machine.

| File | What it does |
|---|---|
| `render_queue_dispatcher.py` | `build` (writes the queue from `shots.json`), `init-settings`, `run`, `status`, `verify`, `report`, `lock-check`. Global options go before the command: `--queue`, `--settings`, `--out-root`, `--captures-dir`. Standard library only. |
| `render_queue.json` | The queue as built in the repo: 16:9, EEVEE, Wan 2.2 for the AI shots (39 jobs). |
| `run_overnight.ps1` | Windows: lock-check, build, dry run, run until 07:00, verify and report in one go. |
| `verify_renders.py` | The checks behind `verify` and `report`: every frame there, the right size, no black/white/flat/pink frames (needs Pillow), video lengths (needs ffprobe). Writes `verify.md` and `verify.json`. |
| `tests/test_render_queue.py`, `tests/test_verify_renders.py` | Their tests. |

How a filmed move reaches the queue: run the retarget with `--out` pointing at the queue's captures folder (default `<out_root>/_captures`; the dispatcher's `--captures-dir` or the `captures_dir` setting point elsewhere). The queue then finds `captured/<folder>.json` and `reports/<folder>.json` there; a report whose `status` is `pass` or `warn` counts as captured (setting `capture_accept`), and the shots that use that move leave `waiting_on_capture` on the next run.
