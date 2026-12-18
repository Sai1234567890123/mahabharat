Demonstrates study 071's "model for animation: put geometry where it stretches and test the flow" idea as a free Blender range-of-motion stretch test on our Rigify hero rigs (Karna and Arjuna first), feeding the step 5 repair of hands, faces and finger skin stretch that the S1E01 and teaser close-ups need.

# 071 deform stretch map (from Wryful Arts, "Modeling a character as a beginner was a mistake...")

A 2D artist follows a free "modelling for animation" course: block the body from a reference sheet, add loops where the
body stretches (shoulders, hips, elbows, knees), match pole counts so the leg loops line up, sculpt the face and retopologise
it, build hair from curves. Her honest result: she could never tell if her face flow was "good enough" until rigging,
and the hands stayed the worst part. That doubt is what this script removes: it measures the stretch.

## Files
- `stretch_map.py` Blender 5.x, headless. Poses seven range-of-motion sets (arms up, arms forward, elbows 130,
  knees 120, bow draw, fist, head turn) on the Rigify FK controls from `studio/tools/blender/hero_rig.py`, measures
  every edge against rest, writes colour attribute `STRETCH`, a ranked `stretch_report.md`, and a copy `stretch_map.blend`.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
blender -b cast\karna\karna_rigged.blend -P youtube-study\demos\071_deform_stretch_map\stretch_map.py -- --out youtube-study\demos\071_deform_stretch_map\out_karna --render
```
Use the real path of each rigged hero file (hero_rig.py writes `<OUT_DIR>/<hero>_rigged.blend`). The source file is not saved.
About one minute per hero; no network, no paid service.

## What the result should look like
`stretch_report.md`: a table of the worst edge change per pose (bow draw and fist are expected to be the worst, 30 % or
more on a TRELLIS mesh) and the ten worst vertex groups, likely `DEF-f_*` finger groups, `DEF-forearm`, `DEF-upper_arm`.
In `stretch_map.blend`, viewport Solid mode with Attribute colour shows red bands at the knuckles and the inner elbow.
Those red areas are where to add loops or repaint weights before polishing S and A shots.

## Limits
Syntax-checked only (no Blender here). Edge stretch is a proxy: it misses volume loss (candy-wrapper twist). Rigify FK
axes differ per bone; if a pose bends the wrong way, flip the sign in `ROM`.
