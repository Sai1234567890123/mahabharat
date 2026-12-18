Demonstrates the video's Ocean-modifier water kit (study 130) turned into a calm painted river for EP02 "The River and the Vow" (Ganga), with a floating diya and a boat-height camera; the same set can serve the river bed behind S1E01 sc01 S01.

# 130 Ganga river water

## Files
- `ganga_water.py` Blender 5.x, EEVEE, builds a new scene (never touches existing files):
  1. **Tiles**: a fine Ocean tile in front of the camera (resolution 48) and 4 coarse tiles around it (12), same
     spatial size so the seams match; Time driven by `frame/48` (slow river), choppiness 0.6, wave scale 0.35,
     foam layer `foam`.
  2. **Riders**: a small shrinkwrapped plane per rider (Project mode, as the video advises) with a vertex group;
     a placeholder diya (lamp bowl + flame card) and the camera each Copy Location to their plane's group.
  3. **Camera**: 28 mm at 0.9 m above the water, gentle Noise on rotation (scale 40, strength 0.05, per-axis offsets).
  4. **Look**: water material dark teal-blue in the shadow, gold sun glints (Sun from the east, warm), foam from the
     Attribute node clamped through a ramp to thin painted streaks; world a dawn gradient (gold low, blue high).
  5. Renders `--frames` EEVEE frames to `--out`, or only saves with `--norender`.

## Run on sai's PC
```
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P youtube-study\demos\130_ganga_river_water\ganga_water.py -- ^
  --out C:\Users\dharm\MahabharatBuild\renders\ep02_ganga_test\ --frames 120
```

## What the result should look like
A low, slow river at dawn: soft swells, gold glints along the sun line, blue on the far side of each swell, a few thin
foam streaks; the diya bobs and drifts gently in frame centre while the camera rises and falls a little with the water.
Grade with the step 11 paint filter afterwards. Not tested here (no Blender in this container).
