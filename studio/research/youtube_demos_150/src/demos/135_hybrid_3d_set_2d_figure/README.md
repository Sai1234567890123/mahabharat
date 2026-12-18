Demonstrates the donghua hybrid split (3D set + free camera, figures and FX layered on top) on our hermitage set, for S1E01 sc01 S01 (dawn fly-in) and S10 (slow orbit around Vyasa and Ganesha).

# 135 hybrid 3D set, 2D figure (from study 135, The Baka! on Chinese animation)

Lord of Mysteries keeps characters hand-drawn but builds streets, rooms and FX in 3D so the camera can fly and orbit.
Our bible already says "3D owns form, space and camera". This demo tests whether the hermitage set survives moving
cameras, and gives the S04 montage a heritage-art source list in the way Havoc in the Heavenly Palace used Peking opera.

## Files
- `orbit_flythrough.py` Blender 5.x script. Adds two animated cameras to `hermitage_set.blend`:
  `CAM_FLY_S01` (6 s, 144 f, spline fly-in from the hut path to the fire altar, 24 mm) and `CAM_ORBIT_S10`
  (6 s, 40 degree arc around the mid-point between the Vyasa and Ganesha mats, 48 mm, eye height 1.1 m). It adds a
  `FIGURE_CARDS` collection with two upright planes (1.0 m) at the mats as stand-ins for painted figure layers, and
  renders a 960x540 EEVEE PNG sequence of each move (every 2nd frame, "on twos" preview).
- `heritage_design_sources.md` Indian art traditions to mine for shape and colour, mapped to our cast and shots.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\135_hybrid_3d_set_2d_figure\orbit_flythrough.py -- --out renders\hybrid_test
```
Options: `--only fly|orbit`, `--res 960x540`, `--step 2`. No network, no paid service. About 72 frames per move.

## What the result should look like
Two folders of frames. `fly/` glides low over the path toward the altar in dawn light, parallax on the banyan,
hut and river mist; `orbit/` circles the two mats with the fire between them. Grey figure cards show where
painted figures sit. Look for: holes in the set behind objects, mats that read flat from the side, smoke that
breaks from new angles. Anything that breaks goes on the set fix list before step 6 plates.
