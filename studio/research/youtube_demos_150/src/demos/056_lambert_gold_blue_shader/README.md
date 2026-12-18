Demonstrates study 056's raster shading formula (material x light x max(cos,0) + ambient) as an EEVEE "painted Lambert" node group with a gold key and blue ambient, targeting S1E01 sc01 shot S02 (Vyasa CU) and every hero material after the step 5 repaint.

# 056 painted Lambert, gold key / blue ambient (from Branch Education, "How do Video Game Graphics Work?")

The video's formula is the core of any painted 3D look. We build it literally:
- `Diffuse BSDF -> Shader to RGB` gives the light x cos term from the real scene lights (the dawn sun).
- A 3-stop Color Ramp (constant) turns it into painted bands: shadow, mid, lit.
- Shadow band = base colour x **blue ambient** (bible: blue shadow), lit band = base colour x **gold key tint**.
- Result goes to an Emission shader so EEVEE shows exactly the painted value.

## Files
- `painted_lambert.py` Blender 5.x (EEVEE) script. Creates node group `PaintedLambert` (inputs: Base Color,
  Ambient Blue, Key Gold, Band1, Band2, Ambient Strength) and, with `--apply`, wraps the base colour of every
  material on the objects named by `--objects` (default: all objects whose name contains `vyasa` or `ganesha`, or
  the placeholder stand-ins) by inserting the group before the output. Renders `S02_painted.png` and
  `S02_original.png` from `CAM_S02_vyasa_cu`. Never saves.
- `ambient_by_beat.md` ambient strength and colour per colour-script beat.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\056_lambert_gold_blue_shader\painted_lambert.py -- --apply --objects vyasa,ganesha,mat --out shading\s02
```
## What the result should look like
`S02_original.png` is the normal PBR render. `S02_painted.png` shows Vyasa's figure and mat in two to three flat
tonal bands, lit side warm gold, shadow side cool blue instead of grey-black, edges between bands crisp (good for
outline and Krita paintover). If shadows look too blue, lower Ambient Strength (default 0.35).
