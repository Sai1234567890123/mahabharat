Demonstrates the video's beginner toolkit (array modifiers, apply, active and passive rigid bodies, raised gravity, "sabotage" a few blocks, AO and bloom) rebuilt as a procedural house-of-lac blockout that burns through and collapses, for S2E06 "The House of Lac" E06-07-05 (extreme wide, 24mm, slow push-in, the house goes up in flames) and the dawn aftermath E06-10-01.

# 082 lac house collapse (from study 082, CG Fast Track "Blender Beginner Tutorial - Part 1")

The tutorial builds a block temple with Array modifiers, applies them, makes the blocks active rigid bodies on a
passive ground, raises gravity to -30 because the scene is over-scale, nudges a few low blocks to make it fall,
and adds ambient occlusion and bloom. Our version applies the same steps to a Vedic timber-and-lac house: posts,
beams and wall panels made by arrays, a heavy thatch roof, and timed "burn-through" of chosen posts (they switch
from kinematic to dynamic on set frames, which is the controlled form of the tutorial's sabotage), so the roof
sags on the side Bhima fired first.

## Files
- `lac_house_collapse.py` Blender 5.x. Builds the house at real scale (12 x 8 m, posts 3.2 m) from Array modifiers,
  applies them and separates into loose parts, gives every part a rigid body (posts and beams dynamic but
  animated/kinematic until their burn frame, roof planks dynamic), ground passive, sets gravity, keys burn frames
  left to right (Bhima fires the door, then all round), emission ember material on burnt posts, AO and bloom where
  the EEVEE version has them, a 24mm camera with the slow push-in, and bakes the cache. `--render` renders frames.
- `burn_order.md` which posts burn when, tied to E06-07-03 / E06-07-05 beats, and the bible limits (no figures
  in the fire, deaths only by light and silhouette).

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -P youtube-study\demos\082_lac_house_collapse\lac_house_collapse.py -- ^
  --out renders\e06_07_05_collapse --save
```
Bake takes about 1 minute (about 600 parts) on the PC's CPU. Add `--render` for 960x540 EEVEE frames 1-240. No
network, no paid service.

## What the result should look like
A dark night wide of a long timber house; posts start to glow orange from the door side; around frame 60 the first
bay sags, then the roof folds in bay by bay toward the far end, planks sliding off, by frame 200 a low burning heap
with two corner posts still standing. Fire and smoke themselves come later from the 2D FX library (step 9); this is
the timing and the shape of the fall.
