Demonstrates study 061's two cheap tricks on our sets: a painted matte projected from a camera onto simple hill geometry in Blender (S1E01 sc01 S01 river/forest backdrop, step 6), and a spline-driven chariot with Perlin-noise jiggle in Unreal 5.9 Sequencer (EP01 Kurukshetra duel set).

# 061 chariot path and matte projection (from The VFX Process #69, Arthur Baum)

## Files
- `project_matte.py` Blender 5.x. Creates (or uses `--mesh`) a low hill strip behind the hermitage at Y = +9 m,
  adds a UV Project modifier from a projector camera that copies `CAM_S01_hermitage_dawn`, and a material that
  shows `--image` (a Krita painted matte, or a placeholder gradient) through that projection. Renders S01 so you
  can see the matte sitting on geometry with real parallax for small camera moves. Never saves unless `--save`.
- `ue_chariot_spline.py` Unreal 5.9 editor Python. In the open level (`L_EP01_Duel`) it spawns a spline actor
  along a curved path, finds or spawns a chariot static mesh actor (`--chariot` asset path), creates a Level
  Sequence `SEQ_EP01_ChariotSpline` and keys the chariot's transform along the spline every 2 frames (on twos),
  adding Perlin-style noise to roll and pitch from a small built-in noise so it is not "floaty".

## Run on sai's PC
Blender:
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\061_chariot_path_and_projection\project_matte.py -- --image mattes\malini_far_v1.png --out matte_test
```
Unreal 5.9: open the EP01 duel level, then Tools > Execute Python Script > `ue_chariot_spline.py`
(edit `CHARIOT_ASSET` at the top if the mesh path differs; the kit's chariot meshes are listed in
`world/kurukshetra/layout.json`).

## What the result should look like
Blender: the S01 render shows the painted hills behind the river at the right scale, and a 0.5 m camera
push-in shows slight parallax between the hut, banyan and the projected hills (not a flat card).
Unreal: scrubbing the sequence, the chariot runs along a gentle S-curve across the strip at a steady 8 m/s,
rocking a few degrees on uneven ground, keyed on twos to match the 2D FX timing.
