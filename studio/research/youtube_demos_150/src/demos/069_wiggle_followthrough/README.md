Demonstrates study 069's "wiggle bones instead of a muscle simulation" trick as a free Blender keyframe bake for follow-through on Ganesha's trunk and ears (S1E01 sc01 S07 and S09), plus a posture-first duel beat card for the Karna and Arjuna teaser standoff.

# 069 wiggle follow-through (from FilmCore, "I FIXED Jurassic Park's T. REX Fight!")

FilmCore built a full muscle system for his two T. rexes, found it made files too big, and swapped it for wiggle
bones that gave the same secondary motion cheaply. He also reshaped the fight around expert advice: big animals
posture far more than they fight, move with inertia, and are filmed best with long lenses like wildlife footage.

## Files
- `wiggle_bake.py` Blender 5.x, headless, no add-on. Samples a bone chain's animation, runs a damped spring on each
  bone tail, and keys the lag as extra rotation on top of the existing keys (group `WIGGLE`). `--step 2` holds it on
  twos to match our blocking. `--demo` builds a 6-bone test trunk with a head turn that stops dead.
- `duel_posture_beats.md` five-beat standoff card (sight, display, pace, hold, release) for the teaser duel.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
blender -b -P youtube-study\demos\069_wiggle_followthrough\wiggle_bake.py -- --demo --save youtube-study\demos\069_wiggle_followthrough\wiggle_demo.blend
blender -b <S09 shot>.blend -P youtube-study\demos\069_wiggle_followthrough\wiggle_bake.py -- --armature <Ganesha rig> --chain <trunk bones, root to tip> --start 1 --end 144 --step 2 --save <S09 shot>_wiggle.blend
```
There is no Ganesha rig yet (`studio/cast/ganesha/` has the passport only), so start with `--demo`. Bone names for the
real rig come from `studio/tools/blender/hero_rig.py` once Ganesha is built. `--save` writes a copy; the source shot is not changed.

## What the result should look like
Open `wiggle_demo.blend` and play frames 1 to 72: the head turns 40 degrees in 10 frames and stops; the trunk trails
behind, overshoots by a few degrees around frame 14 to 18, and settles by about frame 30, tip moving more than root.
On twos the tip steps every second frame. Tune `--stiff` (higher = tighter) and `--damp` (lower = settles faster).

## Limits
Syntax-checked only (no Blender here). Child bones do not feel the parent's added wiggle (each bone springs on its own
tail); with the falloff this still reads as a ripple. Not a collision solver.
