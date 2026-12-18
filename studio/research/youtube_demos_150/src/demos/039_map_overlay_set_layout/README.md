Demonstrates study 039's "build the world on top of a scaled top-down map" method for our S1E01 hermitage (sc01 set, all 12 shots): a Blender script renders the hermitage plan, and an Unreal 5.9 editor script lays it into the level at true scale with zone markers, an interior trigger and a foliage volume.

# 039 map overlay set layout (FilmCore, "I Made the Best Jurassic Park Game")

FilmCore had never made a game. He dropped a top-down map of the island into an Unreal open world, scaled it, and
built every location on top of it: landscape sculpt and paint, road splines, a procedural foliage volume to dress
cliffs and trees, blueprints with trigger boxes to swap interiors in and out, and bought or commissioned assets with
upscaled textures. For us the useful part is the layout discipline: the Unreal hermitage (or Kurukshetra) should be
built over the same plan as the Blender set, so the `CAM_Sxx` cameras and staging zones line up in both engines.

## Files
- `render_topdown_plan.py` Blender 5.x: orthographic top-down render of `hermitage_set.blend` + a JSON with the extent.
- `ue_map_overlay_layout.py` Unreal 5.9 editor Python: imports the plan, puts it on an unlit plane at true scale,
  spawns `ZONE_*` target points from the sc01 set manifest, a `TRIG_interior_Kusa_hut` trigger box and a
  `PFV_jungle_edge` procedural foliage volume.
- `layout_checklist.md` the order FilmCore built in, rewritten as our steps.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\039_map_overlay_set_layout\render_topdown_plan.py -- --size 24 --out C:\Users\dharm\MahabharatBuild\plans\hermitage_plan.png
```
Then open the Unreal project with an empty or open-world level and run `ue_map_overlay_layout.py` from
Tools > Execute Python Script. Check `PLAN_PNG` at the top of the script.

## What the result should look like
In the Unreal viewport, a 24 m square of the Blender hermitage seen from above lies flat on the ground; seven labelled
target points sit exactly on Vyasa's mat, the kunda, Ganesha's mat, the scribe board, the diya, the hut and the
banyan; a wireframe trigger box surrounds the hut and a foliage volume covers the band behind the river. Sculpt the
landscape and place Megascans over the plan, then hide `PLAN_OVERLAY_hermitage` for renders. No paid assets needed.
