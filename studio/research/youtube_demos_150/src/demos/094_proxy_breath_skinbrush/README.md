Demonstrates three free Blender ideas from study 094 (FxForge creature tutorial): a procedural skin-brush texture, a multires low-poly animation proxy, and a breathing shape key plus Surface Deform attachments, targeting the S1E01 sc01 S02 Vyasa locked MCU hold (and S06/S10 wides), tested first on the Arjuna v4 rig.

# 094 proxy, breath, skin brush

## Files
- `make_skin_brush.py` Blender 5.x, fully headless, no assets needed. Builds a subdivided plane, displaces only
  its centre (vertex group) with a Voronoi texture, renders the mist pass from an ortho camera, and maps it through
  Map Range (smoother step) so the background is pure black. Writes `brushes/<name>.png` for three presets:
  `bark`, `thatch`, `elephant` (Ganesha's skin). Load each as a Sculpt or Texture Paint brush texture.
- `proxy_and_breath.py` Blender 5.x. On the given body mesh: adds Multires, runs Unsubdivide (if the mesh allows)
  so viewport level 0 is a light proxy and render level stays full; adds a `Breath` shape key that lifts and
  widens the chest region (vertices in a height band, or a vertex group `chest` if present) and keys a 4 s
  breathing cycle; binds any listed attachment objects with Surface Deform.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b -P youtube-study\demos\094_proxy_breath_skinbrush\make_skin_brush.py -- --out youtube-study\demos\094_proxy_breath_skinbrush\brushes
%B% -b repo\studio\cast\arjuna\model\rig\arjuna_hero_v4.blend -P youtube-study\demos\094_proxy_breath_skinbrush\proxy_and_breath.py ^
  -- --body auto --attach "" --amount 0.012 --save arjuna_v4_breath_test.blend
```
Expected: three 1024 px greyscale PNGs with white ridges on black. In the saved .blend, the body plays a slow
breath (chest rises about 1 cm, frames 1-96 loop) and the viewport is lighter at multires level 0. `--body auto`
picks the mesh with the most vertices that has an Armature modifier. If Unsubdivide fails (non-grid topology from
TRELLIS.2), the script says so and keeps going: retopo in Instant Meshes first (video 3:58).

## Not done here
Not run (no Blender in the container). No Instant Meshes run. Vyasa and Ganesha models do not exist yet.
