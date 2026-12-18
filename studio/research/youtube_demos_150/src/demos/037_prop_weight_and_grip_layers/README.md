Demonstrates two indie motion-capture lessons from study 037 (game developers on low-cost sensor capture) for our moves library: re-inject the heft of a real prop into a light-prop capture as an additive layer, and take hands from a grip library instead of capture; targets teaser A04/A06 (Arjuna's bow draw and release) and S1E01 sc01 S08/S09 (Ganesha's stylus and tusk grip) and S03 (Vyasa's joined palms).

# 037 prop weight and grip layers (from study 037, Sony "XYN Tech Talk: mocopi and Motion Data in Practice")

## Files
- `prop_weight_layer.py` (Blender 5.x): samples the IK hand control over the shot, runs it through a mass-dependent
  second-order lag plus a small sag, and writes only the difference into an additive NLA track `WEIGHT_<hand>`.
  `--grip <name>` keys a pose from `grip_library.json` on the fingers in a `GRIP_<name>` track with 3-frame blends.
  Finger naming and maths match `studio/tools/blender/anim_lib.py` (`Hero.fingers`).
- `grip_library.json`: nine grips (bow, string draw, release, stylus, tusk, anjali L/R, abhaya, resting hand).
- `pickup_session.md`: a checklist for recording phone/sensor pickups with weighted props.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b <shot_or_moves_demo.blend> ^
  -P youtube-study\demos\037_prop_weight_and_grip_layers\prop_weight_layer.py -- --rig arjuna_hero_v4 --hand hand_ik.L --mass 1.8 --grip bow_grip_L
```
Add `--save` only on a copy. Free, seconds. Bone names follow the Rigify hero rigs;
if the IK control is named differently, open the rig and pass that name to `--hand`.

## What the result should look like
Two new NLA tracks on the rig. Playing the A04 draw, the bow hand now starts a few frames later, overshoots less and
settles about 1 cm lower at full draw, like a heavy bow (console prints the lag in ms and the largest offset in cm).
Muting `WEIGHT_hand_ik.L` returns the original move. The left fingers close around the grip without capture noise.
