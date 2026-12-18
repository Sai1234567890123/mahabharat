Demonstrates study 030's comp fix (an inserted creature looked flat until it was rendered alone with its own shadow and reflection and colour matched) as a Blender pass split for S1E01 sc01 S06 `ganesha_arrives` (locked symmetrical wide, 35mm), reusable for S03 Brahma.

# 030 insert shadow and reflection passes (from study 030, Maria Kallevik "I Spent 7 Years Learning VFX for This")

## Files
- `insert_passes.py`: renders four images from one camera:
  `plate` (set only, EEVEE), `subject` (figure only, the set as holdout so banyan roots and the altar still occlude it,
  transparent), `shadow` (Cycles shadow catcher on the set: only the figure's shadow and contact darkening), and
  `comp` (plate darkened by the shadow alpha, subject laid over it with a gentle per-channel colour match, max 30 %).
  Ganesha and Brahma have passports only so far, so without `--char` it places a 1.2 m seated stand-in on Ganesha's mat.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\030_insert_shadow_reflection_passes\insert_passes.py -- --cam CAM_S06_ganesha_arrives --out renders\insert\S06_
```
Free; one still at 960x540; Cycles CPU at 32 samples for the shadow pass takes a few minutes. Not saved into the set.
For a real rig: `--char GANESHA` (a collection name) once the model exists.

## What the result should look like
`S06_comp.png` should look like `S06_plate.png` with the figure sitting on the mat, a soft blue-grey contact shadow
under it, and its colours pulled slightly toward the dawn plate. Compare with a plain render of the same scene: the
pass version lets the shadow strength (0.85) and the subject grade be changed without re-rendering, which is the
point for an "appears in light" shot. Reflection is not needed here (no water in S06); for river shots add a
`--char` copy mirrored on the water plane as she did.
