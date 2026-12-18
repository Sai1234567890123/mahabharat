Demonstrates study 049's integration tricks (render at plate resolution, depth pass to sink CG into haze, one-light overhead utility mask, static overscan render with the camera move added in comp) as a Blender 5.x script for the S1E01 sc01 hermitage, first target S01 hermitage dawn (blue-grey mist, gold rim).

# 049 Plate-match haze (FilmCore, "I FIXED my Worst Jurassic Park VFX!")

FilmCore's fixes were: render no sharper than the plate, carry a depth pass and use it to tint and soften the CG
into the atmospheric haze, light first, render a one-light "top" mask for surface effects (raindrops), and keep the
shot static with extra frame so the move is added in comp. All four map onto our painted plates.

## Files
- `plate_match_haze.py` Blender 5.x, run on a shot file or the hermitage set with a camera name:
  1. resolution set to the plate's (default 1920x1080 at 100%, never above), plus `--overscan 0.1` widening the
     sensor so a 10% push can be added later without re-rendering;
  2. Mist pass from the camera's near point to the far banyan / river (start/depth args), a view layer `TOPMASK`
     with a world-off material override and one strong sun straight down;
  3. compositor: Mist -> colour ramp -> mix toward the S01 mist colour `#7F93B8` and a depth-weighted blur, then a
     Crop/Scale node pair that animates the overscan push in comp (C-shot camera move at zero render cost).
- `comp_recipe.md` the same steps for Resolve/Fusion or Krita if sai prefers to comp outside Blender.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b mahabharat\world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\049_plate_match_haze\plate_match_haze.py -- --camera CAM_S01_hermitage_dawn ^
  --mist-start 2 --mist-depth 14 --overscan 0.1 --push-frames 144 --out out\049\S01 --render
```
Writes `out\049\S01\` frames; saves `out\049\S01_platematch.blend` (the set file is never overwritten). A 960x540
draft first (`--draft`) takes a minute or two per frame on the GTX 1650 in EEVEE. Free.

## What the result should look like
The banyan, hut and river recede into blue-grey mist with distance while Vyasa and the altar stay warm and crisp;
`TOPMASK` frames show white only on upward-facing surfaces (shoulders, hut ridge, palm-leaf stacks), ready to drive
dew sparkle, dust or ash; the composite slowly pushes in about 9% over 6 s although the camera never moved.
