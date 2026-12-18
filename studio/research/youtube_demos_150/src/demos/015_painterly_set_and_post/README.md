Demonstrates the video's 2D-on-3D finishing tricks (hand-painted brush-stroke texture driving a painterly surface shader, plus a compositor pass of glare, filter and grain) on our hermitage set, as a first free test of pipeline steps 6 and 11 for S1E01 sc01 S01 (extreme wide, dawn) and S11 (fire glow crane up).

# 015 painterly set and post (from study 015, zezuart "How I Made These 2D/3D Animations Using BLENDER")

The student keeps his sets simple and low poly, then gets the hand-made feel from two places: a brush-stroke texture
he painted himself (Procreate) mixed into the materials with a Gabor texture, and a compositor stack (glare/bloom,
sharpen and soften filters, noise) that also hides the joins between the 2D character and the 3D set. Our bible wants
the same: painted 3D, gold key, blue shadow, and step 11 already lists glow, a light Kuwahara paint filter and paper grain.

## Files
- `painterly_set_post.py` Blender 5.x script. On an open set file it:
  1. adds a `PaintStroke` shader node group: a brush-stroke image (`--strokes`, any greyscale PNG sai paints in
     Krita) or, without one, a procedural Gabor + noise stand-in, which nudges each material's base colour
     lighter/darker by `--amount` and breaks up flat areas;
  2. inserts that group in front of Base Color of every Principled material on the set (skips cast and FX);
  3. builds a compositor chain: Render Layers > Glare (Bloom) > Kuwahara (anisotropic, small) > grain (noise
     texture multiplied in) > Lens Distortion (slight dispersion for the colour offset at the edges) > Composite;
  4. renders a 960x540 EEVEE still from `--camera` and saves `<out>.png` and `<out>_painterly.blend`.
- `post_recipe.md` the node values and why, so sai can rebuild it by hand or tune it.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\015_painterly_set_and_post\painterly_set_post.py -- --camera CAM_S01 --amount 0.12 ^
  --strokes studio\refs\krita_strokes_01.png --out painterly\S01
```
- Leave out `--strokes` to use the procedural stand-in. `CAM_S01` is from `sc01/set_cameras.md`.
- No network, no paid service. Not run in the study container (no Blender there). About a minute on the GTX 1650.

## What the result should look like
`S01.png`: the hermitage at dawn where walls, thatch and ground no longer read as flat CG colour but as broad
brush patches a few pixels wide; highlights on the fire altar bloom softly, edges carry a faint warm/cool fringe,
and a fine grain sits over everything. Compare against an untouched render: if the stroke pattern is visible as
a repeating texture, lower `--amount` or raise `--scale`.
