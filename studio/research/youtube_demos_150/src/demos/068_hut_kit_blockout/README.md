Demonstrates study 068's "scaled boxes first, then cut detail in, keep every part named" low-poly modelling workflow as a small modular hut kit (plinth, wattle wall with door, sal posts, kusa-thatch cone with eave tufts) for the background huts of S1E01 sc01 shot S01 (extreme wide on the hermitage).

# 068 hut kit blockout (from buggymesh, "Creating a Low Poly House from Scratch")

The video is a silent 66-minute timelapse: the artist blocks a house out of scaled cubes, adds gable roofs and a
porch canopy, then spends most of the time cutting window frames and recesses with loop cuts, inset and extrude,
and ends with a whitebox lookdev under an HDRI. The lesson for us is the order (mass, then secondary shapes,
then repeated detail) and keeping every part a named, separate object so it can be reused.

Our hermitage has one hero hut (`Ashram_KusaHut_Root` in `world/hermitage/hermitage_set.blend`). S01 is an extreme
wide that would read better with two or three smaller huts behind it. Instead of hand-modelling each, this script
builds them from one kit of four parts, in three sizes.

## Files
- `hut_kit.py` Blender 5.x, headless. Builds `HUTKIT_<variant>_<part>` objects under three empties in a `HUT_KIT`
  collection. Wall thickness is a Solidify modifier and the plinth edge a 1-segment Bevel, so the kit stays
  low poly and editable. Optional clay render in our light (gold sun `#FFC27A`, blue world `#3E5A86`).

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
blender -b -P youtube-study\demos\068_hut_kit_blockout\hut_kit.py -- --out youtube-study\demos\068_hut_kit_blockout\out --render
blender -b world\hermitage\hermitage_set.blend -P youtube-study\demos\068_hut_kit_blockout\hut_kit.py -- --origin 6,9,0 --out youtube-study\demos\068_hut_kit_blockout\out_set --render
```
The second command adds the kit into a copy of the hermitage set (saved as `out_set\hut_kit.blend` with
`copy=True`; the original set file is never overwritten). Pick `--origin` behind the hero hut as seen from
`CAM_S01` (see `studio/episodes/s1e01_the_scribe/sc01/set_cameras.md`); 6,9,0 is a first guess.

## What the result should look like
`hut_kit_clay.png`, 1280x540: three round huts in a row, small, medium and store size, earthen plinths,
door openings facing camera, two posts each, ten-sided thatch cones with a ring of downward tufts, warm sun
from the left with bluish shadow sides. Low poly (under about 2,000 triangles in all), so they can sit in
S01's background and be painted over in Krita at step 3.

## Limits
Syntax-checked only (no Blender in this container). Sizes are first guesses in metres; tune `VARIANTS`.
Next step if kept: send the kit through `world/ASSEMBLY_METHOD.md` (one asset per FBX) for the Unreal plate.
