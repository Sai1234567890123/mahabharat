Demonstrates the video's 3D-to-hand-made moves (inverted-hull outline, light-driven shading over evenly painted textures, stepped key poses on twos) on our hero rig, for S1E01 S09 (Ganesha's tusk snap, grade S) style tests and the teaser hero shots, using Arjuna's rig as the available test body.

# 139 painted hull + twos (from study 139, Noggi "I Remade Demon Slayer... but in 3D")

The bible forbids cel shading, so this does NOT use the video's one-shadow toon look. It keeps our painted 3D:
a soft, wide light-to-shadow ramp that leans blue in shadow (`#3E5A86`) and warm in light (`#FFC27A`), on top of
the existing painted albedo, plus a thin dark-umber hull outline (`#14110E` per the bible palette).

## Files
- `painted_hull_twos.py` Blender 5.x script:
  1. **Hull outline**: for each mesh in the chosen collection, adds a Solidify modifier (thickness -0.004 m scaled by
     object size, flip normals, material offset) and an outline material with backface culling, so the hull shows
     only as a rim. Off for objects named `*eye*`, `*teeth*`.
  2. **Painted light ramp**: inserts a Shader-to-RGB, then a 4-stop ramp (blue shadow, cool mid, warm mid,
     gold light) multiplied over each material's base colour. EEVEE only (Shader-to-RGB needs EEVEE).
  3. **Twos preview**: adds a Stepped F-curve modifier (step 2) to every action on the armature, so playback shows
     holds on twos; `--ones-frames 120-126` keeps a release or impact range on ones (step 8 rule).
  4. Renders a 960x540 still from the active camera and saves `<file>_painted_hull.blend` beside the output.
- `checklist_even_light_paint.md` the texture-painting rule for step 5 repaints.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\cast\arjuna\model\rig\arjuna_hero_v4.blend ^
  -P youtube-study\demos\139_painted_hull_twos\painted_hull_twos.py -- --collection ALL --out renders\hull_test
```
`--collection` a collection name or ALL; `--hull 0.004` outline thickness in metres; `--no-twos` to skip the step.

## What the result should look like
`renders\hull_test\painted_hull.png`: Arjuna with a thin dark rim on the silhouette and big inner forms (not on
every crease), warm gold on lit planes falling to blue in shadow with a soft edge (not a hard cel band), and the
saved .blend playing his action in holds on twos. If the outline breaks on thin cloth, lower `--hull` or exclude
the dhoti mesh.
