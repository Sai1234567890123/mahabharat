Demonstrates the video's "one flat arc first, then two-value flame tongues redrawn on twos, glow last" 2D fire method as a Blender Grease Pencil generator, for S1E01 sc01 S11 (sacred fire swells into golden light) and as the template for later sword/bow/astra trails.

# 093 flat fire arc (from study 093, JOMAnimations FlipaClip timelapse)

## Files
- `fire_arc_gp.py` Blender 5.x (Grease Pencil v3 API). Builds object `D093_FireArc` with three layers:
  `arc_base` (one crescent fill, held), `flame_outer` and `flame_inner` (flame tongues along the arc, a new random
  drawing every 2 frames = on twos). Colours from the bible. No glow in the drawing: add it in the compositor.
- `fx_colour_pairs.md` outer/inner colour pairs for our FX elements.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P youtube-study\demos\093_flat_fire_arc\fire_arc_gp.py ^
  -- --start 1 --end 24 --radius 1.2 --sweep 200 --palette sacred_fire --save fire_arc_test.blend
```
Open `fire_arc_test.blend`, look through the `D093_Cam` camera, scrub frames 1-24: a crescent sweeps open over
6 frames, flame tongues flicker on twos, the inner stripe is lighter. To use in the hermitage set, append
`D093_FireArc` and parent it to the fire altar empty for S11 (scale ~0.4), then render it as its own FX pass.
`--palette karna_sun` gives the gold/black look for Karna's shots.

## Notes
The Grease Pencil v3 Python API (Blender 4.3+) is used: `layer.frames.new()`, `drawing.add_strokes()`,
`point.position`. Not run here (no Blender in the container); if an attribute name differs in 5.x, the
comments show the intent of each block.
