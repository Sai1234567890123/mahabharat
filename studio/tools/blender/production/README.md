# Production pipeline: from a TRELLIS mesh to a rigged, textured, animated asset

Varsha asked (12 Dec 2026) for the existing 3D models to be brought to studio production quality: retopology and
sculpt clean-up, textures, rigging, then animation with emotions and fight moves. The steps follow the shape of a
Meshy-style pipeline (generate, remesh, texture, rig, animate), but every step here is our own code, running in a cloud
container on **Blender 5.3** (`pip install bpy==5.3.1`, season-1 lock). No paid service, no GPU, no third-party
animation (no Mixamo); renders use Cycles on the CPU.

Run every script with `python3 -I script.py ...` (the `-I` flag avoids a crash in this container when bpy loads).

## Stages

| # | Script | What it does | Input | Output |
|---|---|---|---|---|
| 1 | `retopo.py` | Clean the raw mesh (weld TRELLIS seam splits, drop floaters, fill holes, fix normals), sculpt clean-up (smooth noise, keep forms), quad retopology (QuadriFlow / voxel remesh), LOD0-2, optional symmetry | raw `.glb` | `<name>_retopo.blend` with `<NAME>_body` (LOD0 quads) + `<NAME>_body_LOD1/2` + `<NAME>_high` (hidden, for baking) |
| 2 | `texture.py` | UV unwrap with seams, bake base colour (de-lit), normal, AO, roughness, metal from `<NAME>_high` to LOD0, material masks (skin, cloth, gold, bronze, wood, hair), Principled PBR set-up, 4K and 2K texture sets | stage 1 `.blend` | `<name>_textured.blend`, `<name>_textured.glb`, `textures/<name>_{BC,N,ORM}.png` |
| 3 | `body_rig.py` | Humanoid joint detection from mesh slices (any height and build), Rigify human rig (no face bones), skin weights (distance + edge smoothing + masks, as `karna_rig.py`), game skeleton export, deformation check poses | stage 2 `.blend` (or an existing hero `.blend`) | `<name>_rigged.blend`, `<name>_rigged.glb` |
| 4 | `face_rig.py` | Face rig: mouth cavity, teeth, eyelids, ARKit-style blendshapes, emotion presets, visemes | stage 3 `.blend` | `<name>_face.blend`, `emotions.json`, `visemes.json` |
| 5 | `anim_library.py` | Action library on the Rigify rig: fight moves (bow, sword, mace, spear, unarmed, block, dodge, hit, fall), locomotion, acting and emotion clips | any rig from stage 3/4 or an existing `cast/<hero>/model/rig/*_hero_v*.blend` | `<name>_anim.blend` (one Action per clip, NLA strips), `<name>_anim.glb`, preview MP4s |
| 6 | `props.py`, `run_batch.py`, `qa.py` | Hard-surface props and vehicles (chariot, bows, mace, KRK props): clean-up, retopo, UVs, bake, pivots, simple rigs (wheels, bow limbs and string, flags); batch runner over all models; QA report and contact sheets | raw `.glb` / `.blend` | `<name>_prop.blend/.glb`; `qa/<name>_qa.json`, sheets |

`common.py` holds the shared helpers (loading, normalising, reports, check renders, contact sheets).

## Contract (every stage keeps to this, so the stages can be built in parallel)

* **Units and axes:** metres, Z up, the asset faces **-Y**, a character's left is **+X**, feet or base at z = 0.
* **Names:** `<NAME>` is the upper-case asset id (`KARNA`, `ARJUNA`, `KRK_GANDIVA`). Character mesh `<NAME>_body`,
  armature `<NAME>_rig`, extras `<NAME>_<part>` (`_teeth`, `_eyes`, `_bow`), LODs `<NAME>_body_LOD1`, `_LOD2`, bake
  source `<NAME>_high`.
* **Files:** a stage never writes over its input and never into git. Default output folder:
  `/mnt/project-files/production_assets/<name>/` (env `PROD_OUT` changes the root). Each stage writes a JSON report
  (`<name>_<stage>.json`: counts, timings, warnings) and check renders in `checks/`.
* **Skeleton:** Rigify `human` metarig without face bones, generated with Rigify's standard names (`DEF-spine`,
  `DEF-spine.001` ... `DEF-spine.006` (head), `DEF-upper_arm.L`, `DEF-forearm.L`, `DEF-hand.L`, `DEF-thigh.L`,
  `DEF-shin.L`, `DEF-foot.L`, `DEF-toe.L`, fingers `DEF-f_index.01.L` ...). Controls as Rigify makes them
  (`torso`, `hips`, `chest`, `head`, `neck`, `upper_arm_fk.L`, `hand_ik.L`, `foot_ik.L`, `upper_arm_parent.L` with
  `IK_FK`). This matches the existing hero rigs, so `anim_lib.py` and `moves.py` work on both.
* **Face:** shape keys on `<NAME>_body` (or `<NAME>_head` if separate). Names: the ARKit 52 set
  (`jawOpen`, `mouthSmileLeft`, `eyeBlinkLeft`, `browInnerUp`, ...) as far as the mesh allows, **plus** the older
  names used by `anim_lib.py` (`jaw_open`, `smile_L`, `blink_L`, `brow_angry`, ...) kept as aliases.
  `emotions.json` maps each emotion (neutral, joy, anger, rage, grief, fear, surprise, disgust, contempt, resolve,
  pain, serenity, love, shame) to key weights; `visemes.json` maps Rhubarb shapes A-H, X.
* **Animation:** one Blender Action per clip, named `<category>_<move>` (`bow_draw`, `sword_slash_combo`,
  `gada_overhead`, `hit_react_front`, `emote_grief_collapse`), 24 fps, frame 1 start, in-place (root motion on the
  `torso`/`root` control only where the clip travels), listed with frame ranges in the report.
* **Props:** mesh `<NAME>_mesh`, optional armature `<NAME>_rig` (bones `wheel.L`, `wheel.R`, `limb_upper`,
  `limb_lower`, `string`, `flag.001` ...), pivot at the grip or base, PBR texture set like stage 2.

## Inputs today

* Hero rigs (existing, keep them read-only): `studio/cast/{karna,arjuna,arjuna_bare,krishna,shalya}/model/rig/*_hero_v*.blend`
* Raw TRELLIS GLBs: `studio/cast/{karna,arjuna,krishna}/model/trellis_out/*.glb` (about 1M triangles each, 4K textures)
* Game props: `world/kurukshetra/game_props/KRK_*/SM_KRK_*.blend`
* Arriving: the 171 TRELLIS.2 NB3 models from `krk-trellis-l4-b` (sai agent, T02) go through `run_batch.py` as they land.
