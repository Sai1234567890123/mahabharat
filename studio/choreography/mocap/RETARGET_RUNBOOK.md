# Free mocap onto our heroes: runbook for sai's PC

This takes free BVH clips (CMU, Mixamo, Bandai-Namco and similar) through `bvh_adapter.py` into the repo's existing FreeMoCap pipeline (`studio/tools/moves_automation/`, not edited here), onto the hero rigs, and out as FBX for Unreal 5.8. A second route covers moves with no free clip: filming them with two phones and FreeMoCap.

Everything here is free: Python 3 with numpy, Blender 5.3 (or `pip install bpy==5.3.0`), ffmpeg. Allowed licences only: CC0, CC-BY, Mixamo, Epic, Fab Standard. Never NC, ND, SA, game rips or film frames.

## 0. One-time setup

```
cd <repo>
python3 -m pip install numpy bpy==5.3.0      # bpy only if you run outside Blender
python3 -m pytest studio/choreography/mocap/tests -q                 # 16 tests: adapter, FK, Blender importer, bake
python3 -m pytest studio/tools/moves_automation/tests -q             # the pipeline's own 130 tests
```

Both should pass before you trust a batch. (On the build machine, 2026-12-13: 16/16 and 130/130.)

## 1. Fetch the clips

Run `studio/choreography/mocap/fetch_free_mocap.py` (written by another worker; it holds the exact clip IDs, sources and licences) on the PC, where the downloads are not blocked. Put each clip in its own new folder, for example `D:/mocap/raw/<source>/<clip>.bvh`, and keep the licence note it writes beside the clip. Check the licence line yourself before using a clip in a render.

Mixamo clips: download "FBX" or "BVH" without skin. If you only get FBX, import it into Blender 5.3 and export BVH (File > Export > Motion Capture (.bvh)), rotation mode "Native", scale 1.0.

## 2. Convert each BVH

```
python3 studio/choreography/mocap/bvh_adapter.py D:/mocap/raw/cmu/02_01.bvh --out D:/mocap/sessions/mace_overhead --fps 24
```

Options: `--units auto|m|cm|mm|inch` (auto picks the unit that makes the rest skeleton human-sized; Mixamo is cm, many CMU conversions are in inches-like units, so check the printed rest height), `--up auto|y|z` (auto takes the axis from feet to head in the rest pose), `--fps 24` (resampled; `0` keeps the file's rate).

It writes, in the session folder:

- `output_data/mediapipe_body_3d_xyz.npy`: the 33 MediaPipe body points in millimetres, Z up, as FreeMoCap writes them.
- `take.json`: `start_s 0`, `mirror false`, so the pipeline does not hunt for a sync clap (a two-handed mace grip looks like one) and does not mirror.
- `adapter_report.json`: which BVH joint fed which point, units, up axis, fps, frames. Points marked `(placed)` (face, heel, fingers when the clip has none) come from the head, foot and hand joints' rotations by Arjuna v4's proportions.

Check the printed line: rest height should read about 1.4 to 1.6 m (ankle to the head joint, not the crown). If not, re-run with `--units`.

## 3. Retarget onto a hero

The 10 teaser moves (archery) keep their own CLI and checks; for the mace duel and dance clips use the adapter's `retarget` step, which runs the same chain (`freemocap_io.to_hero_frame` -> `process_take` -> `bake_action`) with a generic move entry (no archery checks, root motion on):

```
# stand-in armature with Rigify FK names, scaled to the character (no hero rig needed)
python3 studio/choreography/mocap/bvh_adapter.py retarget D:/mocap/sessions/mace_overhead \
    --hero bhima --height 1.98 --out-blend D:/mocap/out/bhima_mace_overhead.blend --export D:/mocap/out/exports

# a real Rigify hero (only <HERO>_rig is loaded; its DEF bones set the lengths)
python3 studio/choreography/mocap/bvh_adapter.py retarget D:/mocap/sessions/mace_overhead \
    --hero arjuna --blend studio/cast/arjuna/model/rig/arjuna_hero_v4.blend --out-blend D:/mocap/out/arjuna_mace.blend
```

Heights: Bhima 1.98, Duryodhana 1.86, Brihannala 1.80. Bhima, Duryodhana and Uttara have no hero rig yet, so use the stand-in at their height until their rigs exist, then re-run with `--blend`. The action is named `BVH_<session folder>`; `--root-motion in_place` keeps the hips over the origin.

To run a clip through the 10-moves CLI instead (for example a CMU clip standing in for move05), name the session folder after the move (`move05_head_hit_kneel/`) and add `--capture-fps 24` (the adapter's output rate) to `retarget_freemocap_10moves.py`.

## 4. Check

- Print of the retarget step: `bake_fidelity_deg_max` under 0.5 degrees.
- Open the `.blend`, scrub the action: feet on the floor, no knee pops, hands meet on the mace grip. Two-handed holds are not constrained by the pipeline; if the hands drift apart, fix them with a Child Of constraint on the mace in the shot file.
- For a quick MP4 without rendering, copy the pattern of `tests/playblast_swing.py` (PIL playblast, ffmpeg).
- Canon and safety: no gore, no blood, no wound shapes; dance clips keep the teacher-and-pupil staging of the brief.

## 5. Export for Unreal 5.8

`--export DIR` writes `BVH_<clip>.fbx` and `.glb` with the pipeline's UE 5.8 settings (`export_validator.export_and_validate`: deform bones, no leaf bones, scale 1.0, FBX All, 24 fps, every frame baked) and re-imports them to check bones, frame count, fps, NaN keys, height and root travel. In UE: Convert Scene on, Import Uniform Scale 1.0, Import Animations on, pick the hero's skeleton.

## 6. Moves with no free clip: film them (FreeMoCap)

Mace-specific moves (the Kausika side-jump, the mandala circling with a 150 cm mace, the knee-strike-and-rise) and the dance hastas usually have no free clip. Film them:

1. Follow `studio/tools/moves_automation/CHARUCO_CHECKLIST.md`: two phones at 60 fps about 90 degrees apart, ChArUco calibration clip, a sync clap at the start of every take, a broom handle or PVC pipe of the mace's length as the prop.
2. Run FreeMoCap (free) on the session; it writes `output_data/mediapipe_body_3d_xyz.npy`.
3. Retarget exactly as in step 3 (`bvh_adapter.py retarget <session>`), but delete the `take.json` the adapter would write (there is none for a FreeMoCap session) so the clap is found and trimmed, and keep the capture rate: run `retarget_freemocap_10moves.py` with `--capture-fps 60` for the 10 moves, or convert the rate first for the adapter's `retarget` step (it assumes the file's rate equals `--fps`).
4. Check the first real session's `report.frame` (units, up axis) and `cameras` (phone offsets) before trusting a batch.

## What was tested here (sandbox, synthetic data only)

No real mocap file could be downloaded in the build sandbox, so the tests use `tests/synth_bvh.py`: a CMU-style (and a Mixamo-named) BVH, cm, Y up, 30 fps, of a two-handed overhead mace swing and a 40 cm side-step with a 20 degree turn, from known joint angles.

| Check | Result |
|---|---|
| FK vs the known joint angles (hands, foot, head; 6 times) | within 0.001 cm |
| Same motion written in ZXY, XYZ, YXZ, ZYX channel orders | within 0.001 cm |
| CMU names vs `mixamorig:` names | same landmarks within 0.01 mm |
| Blender 5.3's own BVH importer vs the adapter | bone heads within 0.1 mm |
| Pipeline (numpy) onto a 1.98 m stand-in: limb directions vs source | worst 1.2 degrees |
| Wrist path | peaks in the wind-up (0.75 s), 0.10 m above the ears, 7 cm from over the head |
| Side-step on the hero | 0.44 m to his left (0.40 m source, scaled by leg length) |
| Blender bake on the stand-in | 0.06 degree fidelity; rig wrists within 1.3 cm of the targets |

Known gaps: real CMU and Mixamo files have not been through it yet (check `adapter_report.json` on the first one); hand twist and fingers are placed, not measured; two-handed grips are not constrained.
