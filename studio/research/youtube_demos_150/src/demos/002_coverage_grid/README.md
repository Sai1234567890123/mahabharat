Demonstrates the video's "one reference -> 12-keyframe coverage grid" trick, rebuilt free in Blender on our hermitage set, for S1E01 sc01 shots S02, S06 and S10 (Vyasa / Ganesha framings), plus a four-part teaser structure card.

# 002 coverage grid (from study 002, SuccessZen AI cinematic masterclass)

The video asks an image model for a labelled 3x4 grid of shot sizes and angles from one character picture,
then picks a keyframe. We get the same thing for free and on-model: 12 cameras orbit one subject in our own
set, each renders a small EEVEE still, and the stills are tiled into one labelled contact sheet.

## Files
- `coverage_grid.py` Blender 5.x script. Opens a .blend, aims 12 cameras (ELS, LS, MS, MCU, CU, ECU, low angle,
  high angle, OTS left, OTS right, profile, top-down) at a target object or point, renders 480x270 EEVEE stills and
  writes `coverage_sheet.png` (4 x 3 tiles) plus the single stills.
- `teaser_structure.md` the video's hook / setup / story build / climax trailer shape, mapped to our S1E01 shots.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\002_coverage_grid\coverage_grid.py -- --target 1.45,0.08,0.55 --out coverage\ganesha_mat
```
- `--target` is a point (x,y,z) or an object name (for example a placed Vyasa stand-in). The default is Vyasa's mat
  at (-1.45, 0.08, 0.55), taken from `studio/episodes/s1e01_the_scribe/sc01/set_cameras.md`.
- `--height` subject height in metres (default 1.0 for a seated figure) sets the shot-size distances.
- No paid service, no network. Takes about a minute on the GTX 1650 at 480x270.

## What the result should look like
`coverage_sheet.png`, 1920x810: 12 tiles, each labelled (for example "KF5 | MS low angle"), showing the mat in
dawn light (gold key, blue shadow from the set's own world). Pick the framings you like and copy that camera's
transform into the matching `CAM_Sxx` camera; the script leaves its cameras in a `COVERAGE` collection if you
save the file (it does not save by default).
