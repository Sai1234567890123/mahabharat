Demonstrates "dress only what the final camera sees, laid out along an old-settlement path pattern" (study 092) on the hermitage set for S1E01 sc01 S01 (24mm dawn wide) and the S03/S06 locked wides.

# 092 camera-only dressing

The video builds a city from a house kit along an old street map and then cares only about the final camera angle.
For us: the hermitage set is small, but Kurukshetra and the city worlds are not, and our render PC is a GTX 1650.

## Files
- `camera_cull.py` Blender 5.x. For every mesh object, tests its bounding-box corners against every `CAM_S*` camera
  frustum (with a margin). Writes `cull_report.json` (object -> cameras that see it) and, with `--hide`, sets
  `hide_render` on objects no camera sees and moves them into a `D092_unseen` collection. Nothing is deleted.
- `path_scatter.py` Blender 5.x. Places copies of a chosen hut/prop object along a Bezier path (the "street map"),
  alternating sides, with small random yaw and spacing, into `D092_scatter`. Draw the path through the S01 frame.
- `material_trio.md` the video's "only leather, fabric, metal" idea as our painted-material library rules.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b repo\world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\092_camera_only_dressing\camera_cull.py -- --margin 0.15 --hide --save hermitage_culled_test.blend
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b hermitage_culled_test.blend ^
  -P youtube-study\demos\092_camera_only_dressing\path_scatter.py -- --source Hut_Small --path VillagePath --count 9 --save hermitage_village_test.blend
```
Expected: `cull_report.json` lists every piece with the shots that see it; pieces only behind the hut drop out of
renders. In `hermitage_village_test.blend` nine huts line both sides of the path, all inside CAM_S01's view.
Object names (`Hut_Small`, `VillagePath`) are examples: use any mesh and any curve in the file.

## Not done here
No asset purchase; no game assets. Scripts not run (no Blender in this container).
