Demonstrates the video's "sketch Grease Pencil onto a 3D blockout, add remeshed primitive figures, then hunt compositions and relight" workflow on our hermitage set, for the S1E01 colour script / step 3 key frames (shots S01, S06, S10, S11).

# 141 Grease Pencil sketch over set (from study 141, James Lewis-Vines on GP concept art)

## Files
- `gp_sketch_setup.py` Blender 5.x script, run on a set .blend:
  1. Creates a Grease Pencil object `GP_SKETCH` with layers `ink_set`, `ink_figures`, `ink_fx`, `tone`, sets
     stroke placement to Surface with offset 0.02 (the video's tip), a dark umber ink material and a soft
     blue shadow tone material. Draw mode is ready when sai opens the file.
  2. Builds two seated "primitive men" from spheres and cylinders at the Vyasa and Ganesha mats, joins and
     voxel-remeshes each into one clean silhouette (`SIL_vyasa`, `SIL_ganesha`; Ganesha has a larger head mass
     and belly). No rig.
  3. Adds three light presets as collections/worlds: `dawn_gold` (low warm sun, blue sky fill: the bible's gold
     key, blue shadow), `noon_flat`, `night_fire` (only the altar point light).
  4. Renders thumbnails from `CAM_S01`, `CAM_S06`, `CAM_S10`, `CAM_S11` under each preset at 480x270 in EEVEE
     and saves the file as `<set>_gp_sketch.blend`.
- `sketch_session.md` a 20-minute sketch brief for sai (what to draw on which layer).

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\141_gp_sketch_over_set\gp_sketch_setup.py -- --out renders\gp_thumbs
```
Then open `renders\gp_thumbs\hermitage_set_gp_sketch.blend` (not headless), select `GP_SKETCH`, Draw mode,
and draw on the set; re-run with `--thumbs-only` to refresh the thumbnails with the drawings in them.

## What the result should look like
12 PNG thumbnails (`S01_dawn_gold.png` ...): the set in grey-white with two smooth seated silhouettes, lit gold
with blue shadows at dawn, flat at noon, and only an orange pool around the fire at night. After sai draws,
the same thumbnails carry the ink lines from every camera, which is the point: draw once, see it from 4 shots.
