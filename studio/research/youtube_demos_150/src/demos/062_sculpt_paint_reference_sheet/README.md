Demonstrates study 062's "rough 3D model as the base for paintings" idea: a Blender script that turns any of our models into an 8-angle paint reference sheet (clay, gold key / blue shadow, plus silhouette row), targeting step 3 Krita paintovers for Kurukshetra key frames (war elephant, horse team, rank chariot) and S1E01 hero references.

# 062 sculpt-to-paint reference sheet (from Jesus Conde, Trilobite Back to Life)

## Files
- `reference_sheet.py` Blender 5.x. Imports `--model` (FBX/OBJ/GLB/.blend object) or uses the active object,
  centres it, gives it a neutral clay material, lights it with one warm gold key (sun, 35 degrees up) and a blue
  fill/world (bible colours), and renders 8 angles (every 45 degrees) at 512x512 in EEVEE plus 8 flat black
  silhouettes. Tiles everything into `ref_sheet.png` (4 columns x 4 rows: two clay rows, two silhouette rows).
  Never saves the source file.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --factory-startup ^
  -P youtube-study\demos\062_sculpt_paint_reference_sheet\reference_sheet.py -- ^
  --model kurukshetra_out\krk_war_elephant.fbx --out refsheets\war_elephant
```
(`kurukshetra_out` = the folder you passed to `world/kurukshetra/hero/build_hero.py`.)

## What the result should look like
A 2048x2048 sheet: top two rows show the elephant in warm clay from front, 3/4, side, back and so on, lit gold
from upper left with blue shadow sides; bottom two rows show the same angles as solid black silhouettes, so sai
can pick the most readable silhouette for the key frame before painting.
