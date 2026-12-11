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
| `export_validator.py` | Exports FBX and GLB with UE 5.8 settings, imports the FBX back into an empty scene and parses the GLB in pure python; checks bones, frames, fps, scale, NaN keys and root motion. |
| `CHARUCO_CHECKLIST.md` | sai's checklist for the shoot: board, phones, calibration clip, per-take routine, post-shoot thresholds and the take log for the 10 moves. |
| `tests/` | Synthetic takes with known joint angles (`synth_mocap.py`) and the tests (below). |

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

A `take.json` in a move folder fixes a take by hand: `{"start_s": 1.2, "end_s": 6.0, "mirror": false, "notes": "take 2"}`.

## What comes out (in `--out`)

- `reports/<folder>.json`: frame conversion (units, up axis, yaw removed), sync (clap frame, trim), clean-up (outliers, % frames missing, % filled, long gaps, jitter before and after in mm), bone-length variation per segment (%), foot contacts and slide before and after the lock (cm), anchors, every acceptance check with its value, retarget error, bake fidelity, and with `--export` the export check. `status` is `pass`, `warn` (one check failed, or a long gap was bridged, or the export check failed) or `fail`.
- `summary.json`: one line per move (also `missing` for a move without a folder).
- `<hero>_moves_captured.blend`: the rig with one action per move, `MOV_move02_full_draw` and so on (fake user set).
- `captured/<folder>.json` and `moves_captured.py`: one function per move, `move02_full_draw(h, t)`, in the same style as `moves.py` (call after `h.reset()`, before `h.key_all(frame)`). It sets the FK arms and legs (IK/FK switched to FK), the torso offset and the finger curls from the hints. `moves.py` is never edited by this tool: a person copies a passing move in.
- `exports/MOV_<folder>.fbx`, `.glb`, `.export_check.json` with `--export`.

## How the retarget works

1. **Hero frame.** FreeMoCap writes millimetres in the ChArUco board's frame. Up is found from the body (ankles to shoulders) and snapped to the nearest axis, the performer is turned to face -Y at the start (turns later in the take are kept), and the hips start over the origin. Hero frame: metres, Z up, front -Y, his left +X.
2. **Sync and trim.** The clap is where the two wrists meet after their fastest closing; the take starts once the hands have left the clap and slowed down. `camera_offsets()` checks two cameras against each other (clap for 3-D tracks, wrist-speed cross-correlation for 2-D pixel tracks) and prints `ffmpeg` trims.
3. **Clean.** Hampel outlier rejection (a single-frame teleport goes, a fast clap or release stays), cubic gap fill up to 12 frames (0.2 s), longer gaps bridged linearly and flagged, a landmark missing in over 80% of the take (lost heels, for example) rebuilt rigidly from its parent and flagged (status warn), then a zero-phase 2nd-order Butterworth low-pass (cutoff per move: 5 Hz for the slow bow lowering, 8 to 10 Hz to keep the snap of a release).
4. **Handedness.** Archery takes drawn with the left hand are mirrored (bow in the LEFT hand, draw with the RIGHT, as in `moves.py`).
5. **Hero proportions.** Every segment keeps its captured direction and gets the hero's length; the hips' path is scaled by leg length. Hand-to-body contacts (string hand at the cheek, bow at the forehead, palm in the hair) are re-solved with two-bone IK so they survive the change of arm length. The lowest foot point goes to the floor.
6. **Feet.** A foot is planted when it is near the floor and slower than 0.25 m/s; planted feet are held where they landed and the leg is re-solved with IK.
7. **Rotations.** Each Rigify control gets a world rotation from two landmark vectors (TRIAD): the segment direction exactly, and a second vector for the twist (elbow or knee bend plane, hip line, shoulder line, ear line, heel-toe triangle). While a limb is straight the last good bend plane is carried. In Blender the pose is set level by level, so Rigify's MCH parents and follow options are taken into account; the bake checks every frame against the target.

## Unreal 5.8 export settings (in `export_validator.py`)

FBX: armature (and skinned mesh) only, deform bones only (the root is made deforming for the export so root motion survives; Rigify's few MCH/ORG parents of DEF bones come along to hold the hierarchy), no leaf bones, scale 1.0 with "FBX All" scaling so the hero imports 185 cm with scale 1 on the root, Blender's default axes (-Z forward, Y up) so a hero facing -Y in Blender faces +Y in UE like the mannequin, armature renamed `Armature` during the export so UE adds no extra root bone, the scene renamed to the action so UE's take is `Armature|MOV_move02_full_draw`, every frame baked, one action per file. GLB beside it for the Interchange glTF importer. In UE: Convert Scene on, Import Uniform Scale 1.0, Import Animations on. The checks: one armature, same bone names, no `_end` bones, skeleton size within 1 % (sum of bone lengths, which a pose cannot change), height on the mesh, frame count, fps in the file, no NaN keys, root travel when root motion is on.

## Tests

```
python3 -m pytest studio/tools/moves_automation/tests -q -k "not render_queue"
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

The Blender tests (`test_retarget_bpy.py`, `test_export_validator.py` second half) skip themselves when `bpy` is not importable; with `bpy==5.3.0` they run for real, including one on `studio/cast/arjuna/model/rig/arjuna_hero_v4.blend` when it is in the checkout.

## Known gaps

- No real FreeMoCap session has been through this yet: the file layout and the board frame are as FreeMoCap 1.x documents them; check the first real session's `report.frame` (units, up axis) before trusting a batch.
- Fingers are not captured (FreeMoCap's body model has no finger joints): curls come from the move's hints. Hand twist (pronation) comes only from the index-pinky line, which phone tracking gets roughly.
- The legs are baked in FK with IK/FK switched to FK; Rigify's FK-to-IK snap is a click per move if an animator wants IK feet.
- Root motion puts the hips' horizontal path on the root bone; turning in place stays on the torso.
- The Rigify FBX carries a few MCH/ORG bones as parents; a clean game skeleton (DEF bones re-parented) would be tidier in UE.
- Smoothing is one cutoff per move; a release frame could be kept sharper with a cutoff that rises with speed (One-Euro is there, not wired per phase).

## Render queue

`render_queue_dispatcher.py` and `render_queue.json` (with `tests/test_render_queue.py`) are the render-queue side of this folder, kept by another worker: they send finished shots to Naveen's RTX 5090. See [`docs/NAVEEN_5090_RUNBOOK.md`](../../../docs/NAVEEN_5090_RUNBOOK.md) for setting up and running it on that machine.
