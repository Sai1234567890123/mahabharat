Demonstrates Doodley's three-layer view of rigging (skeleton, skin, controls) as an audit of our Rigify hero rigs before S1E01 and teaser animation (step 5/8), with a range-of-motion pose render that shows the elbow and knee bend the way the video's 50/50 elbow band does.

# 102 rig three-layer audit

## Files
- `rig_audit.py` Blender 5.x, headless, read-only. Finds the armature and the meshes it deforms, then checks:
  1. **Skeleton** (video 1:39-3:16): deform bones with no parent; left/right bones whose roll is not mirrored (bad joint
     orientation makes FK rotations go the wrong way).
  2. **Skin** (4:13-6:50): vertices with no weight, weights that do not add to 1, more than 4 influences (Unreal and EEVEE).
  3. **Controls** (7:13-11:56): Rigify `IK_FK` switches present on both arms and legs, control count.
  With `--pose`, keys an FK elbow 90, knee 90 and a 35 degree head turn and renders a 960x540 check under a gold key.
- `weight_fix_checklist.md` the video's weight-painting order applied to our TRELLIS bodies (hero_rig.py step 3 makes
  distance-based weights; this is how sai hand-fixes them).

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b repo\studio\cast\arjuna\model\rig\arjuna_hero_v4.blend -P youtube-study\demos\102_rig_three_layer_audit\rig_audit.py -- --report checks\arjuna_v4_rig_audit.json --pose checks\arjuna_v4_rom.png
```
Repeat for `karna_hero_v4`, `krishna_hero_v3`, `shalya_hero_v1`, `arjuna_bare_hero_v1`.
Expected: a JSON report per hero (all counts 0 is a pass; `roll_not_mirrored` lists bones to fix in Edit Mode) and a
PNG of the hero with the left elbow and right knee at 90 degrees. Pass = the elbow curves without a crease or a collapsed
inner fold, the knee keeps its volume, the head turn does not drag the shoulders.

## Not done here
Not run (no Blender in this container). Bone names assume Rigify (`forearm_fk.L`, `shin_fk.R`, `upper_arm_parent.L`);
names that are missing are skipped. The script never saves the .blend.
