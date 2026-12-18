Demonstrates study 036's "perceptual realism" argument (dense, living, readable worlds in deep focus feel real even when the characters are not) in Blender on the S1E01 sc01 hermitage wides S01, S03, S06 and S10: hyperfocal deep focus per camera plus one cheap moving element per depth band (birds far, river mist mid, altar embers near), and a pre-render checklist.

# 036 deep focus and living layers (from study 036, Shiny Parts "The Difference That Makes Avatar Feel Real")

## Files
- `living_layers.py` (Blender 5.x): adds a `LIVING_LAYERS` collection (5 drifting birds on a slow circle above the
  river, a scrolling noise mist volume over the Malini, 240 gold ember motes rising from the homa altar with pre-roll),
  then for each chosen camera sets depth of field from the hyperfocal distance so the near subject and far tree line
  are both sharp, and prints lens, focus, f-stop, sharp range and which bands are in frame. `--render` writes one
  960x540 still per camera at frame start + 24.
- `perceptual_realism_checklist.md`: eight checks for S and A shots before render.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\036_deep_focus_living_layers\living_layers.py -- --cams S01,S03,S06,S10 --render
```
Free; four EEVEE stills, a few minutes on the GTX 1650 (the mist volume is the slow part; delete `MIST_river` if needed).

## What the result should look like
S01 (24 mm): roughly f/4 to f/5.6 with focus a few metres out, so hut, altar and tree line all read; two or three dark
bird shapes high over the river, a soft white mist band along the water, a few gold sparks above the altar. S10 (48 mm)
will need a smaller aperture; the printed table shows it. Nothing should look blurred just to hide the background.
