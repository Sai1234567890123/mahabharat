Demonstrates study 059's "the lens changes the meaning of a dialogue scene" exercise as a Blender lens ladder at equal subject size, targeting S1E01 sc01 shot S07 (the_condition, Vyasa and Ganesha across the fire), plus a tilt-shift miniature mode for a Kurukshetra establishing shot.

# 059 lens ladder (from StudioBinder, Ultimate Guide to Camera Lenses)

## Files
- `lens_ladder.py` Blender 5.x script.
  - Default mode: takes `--camera` (default `CAM_S07_the_condition`) and its target point (default the S07 target
    (1.10, -0.05, 0.42) from `sc01/set_cameras.md`), then for 24, 35, 50 and 85 mm moves a copy of the camera
    along the same line of sight so the subject keeps the same size in frame (distance scales with focal length).
    Renders 480x270 EEVEE stills and tiles them into `lens_ladder.png` with labels in the filename.
  - `--tiltshift`: high aerial camera over a target (default Kurukshetra centre 0,0,0), 35 mm, DOF on with f/0.6
    focused on the target, so only a band is sharp: the miniature look. Renders `tiltshift.png`.
- `lens_story_card.md` lens, feeling, and S1E01 shot it suits, to paste into shot cards.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\059_lens_ladder\lens_ladder.py -- --out lenses\s07
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b <kurukshetra layout .blend> ^
  -P youtube-study\demos\059_lens_ladder\lens_ladder.py -- --tiltshift --target 0,0,0 --height 120 --out lenses\kuru
```
(Use the .blend produced by `world/kurukshetra/layout.py`.) Never saves the file.

## What the result should look like
24 mm: Ganesha big, Vyasa and the hut far behind and small, fire and figures feel far apart (the video's "Drive"
effect). 35 to 50 mm: neutral, the fire sits between them naturally. 85 mm: background hut and banyan pulled up
close and soft, the two feel pressed together, watched. Pick by the feeling the canon line needs.
Tilt-shift: a sharp band across the field with soft near and far edges, armies look like toy pieces.
