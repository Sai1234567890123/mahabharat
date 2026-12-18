Demonstrates study 055's "test chamber" lookdev habit (Cornell-style box, one ceiling light) plus his coat highlight and focus-plane ideas in Blender, targeting the step 5 repaint of S1E01 props (kamandalu, Ganesha's stylus) and an optional rack focus for sc01 shot S08 (writing_speed).

# 055 lookdev test chamber (from Sebastian Lague, Coding Adventure: Ray Tracing)

## Files
- `test_chamber.py` Blender 5.x script, two modes:
  - `--mode chamber` (run in an empty file): builds a 2 m closed box with a gold-ochre left wall, a dusk-blue right
    wall (our gold key / blue shadow pair), warm white back wall, earth floor and one ceiling area light.
    Appends `--asset` (an object from any .blend, e.g. the kamandalu prop) or uses a placeholder, then renders
    three versions of its main material: coat 0, 0.5, 1.0 (Principled "Coat Weight"), side by side as
    `chamber_coat_0.png` etc.
  - `--mode rackfocus` (run on `hermitage_set.blend`): turns on DOF for `CAM_S08_writing_speed`, keys focus from
    the stylus/board point (0.98, -0.22, 0.055) at frame 1 to Ganesha's head height at frame 24, f-stop 2.0, and
    renders frames 1, 12 and 24.
- Never saves; never runs paid services.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --factory-startup ^
  -P youtube-study\demos\055_lookdev_test_chamber\test_chamber.py -- --mode chamber ^
  --asset world\hermitage\hermitage_set.blend:kamandalu --out lookdev\kamandalu
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\055_lookdev_test_chamber\test_chamber.py -- --mode rackfocus --out lookdev\s08
```
`--asset` is `file.blend:ObjectName`; if the name is wrong the script lists the objects and uses a placeholder.

## What the result should look like
Chamber: the prop picks up gold on its left and blue on its right (colour bleed like the video's knight). Coat 0
gives a highlight tinted the brass colour; coat 0.5 to 1.0 adds a thin white highlight on top (the "tomato"
effect). Pick the one that reads painted, not plastic. Rack focus: frame 1 sharp stylus tip, frame 24 sharp
face, bokeh on the diya behind.
