Demonstrates study 100's rigging checks on our Rigify heroes: an automatic-weight audit (the video's "auto weights fail half the time" fixes) and hand IK pinned to a prop with a pole, for S1E01 sc01 S08-S10 (Ganesha's stylus hand stays on the palm leaf), tested on the Arjuna v4 rig.

# 100 weight audit + IK pin

## Files
- `weight_audit.py` Blender 5.x. For the rigged body mesh: counts doubles (vertices closer than 0.1 mm, the
  video's "merge by distance" case), vertices with no deform weight, vertices with more than 4 influences, and
  deform groups with zero weight. Writes `weight_audit.json` and, with `--select`, saves a .blend with the bad
  vertices selected in edit mode for painting.
- `ik_pin_to_prop.py` Blender 5.x. Switches one Rigify arm to IK (`IK_FK` = 0), adds an empty `D100_Stylus`
  (or uses `--prop`) and a Child Of constraint on `hand_ik.<side>` so the hand follows the prop, then keys the prop
  sliding 12 cm along X over 48 frames (a line of writing) with a small lift every 12 frames. The pole stays as
  Rigify built it; `--pole-angle` adjusts it like the video's pole angle fix.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b repo\studio\cast\arjuna\model\rig\arjuna_hero_v4.blend -P youtube-study\demos\100_weight_audit_ik_pin\weight_audit.py -- --select --save arjuna_v4_weightcheck.blend
%B% -b repo\studio\cast\arjuna\model\rig\arjuna_hero_v4.blend -P youtube-study\demos\100_weight_audit_ik_pin\ik_pin_to_prop.py -- --side R --save arjuna_v4_ikpin_test.blend
```
Expected: `weight_audit.json` with counts (zero is the goal for "unweighted"; doubles above zero mean merge by
distance before re-weighting). In `arjuna_v4_ikpin_test.blend`, scrubbing frames 1-48 shows the right hand
writing along a line while the elbow stays down; if the elbow flips, rerun with `--pole-angle -90`.

## Not done here
Not run (no Blender in this container). Ganesha's model does not exist yet; the side and prop names are options.
