Demonstrates Stay Tooned's 2D-over-3D method on our hermitage set: an unlit "painted light" version of the set for an A/B against our lit EEVEE look, and a character-sized reference cube with a follow camera and a Grease Pencil rough layer, targeting S1E01 sc01 S06 (Ganesha arrives) and S05 (Brahma vanishes in light).

# 011 unlit painted set + reference cube (from study 011)

## Files
- `unlit_and_ref_cube.py` Blender 5.x, two independent options:
  - `--unlit` rewires every material's output to an Emission shader fed by whatever drives its Base Color
    (painted texture or flat colour), hides all lights, sets the world to a flat sky colour, and renders the
    chosen `CAM_S*` cameras to `<out>/unlit_Sxx.png`. Run it once without `--unlit` (`--lit-only`) to get the
    matching `lit_Sxx.png` for comparison. Never saves over the input.
  - `--ref-cube` adds `REF_cube` (size from `--size w,d,h`), keys it along `--path "x,y,z@frame;..."`, adds a
    `CAM_REF_follow` camera with a Damped Track + child-of-offset follow, and a Grease Pencil object
    `GP_rough` in the 2D-animation "Front" plane for roughs. Saves `<out>/refcube_setup.blend`.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
:: A/B lit vs unlit for S01, S06, S10
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\011_unlit_painted_set_ref_cube\unlit_and_ref_cube.py -- --lit-only --shots S01,S06,S10 --out ab\hermitage
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\011_unlit_painted_set_ref_cube\unlit_and_ref_cube.py -- --unlit --shots S01,S06,S10 --out ab\hermitage
:: reference cube for Brahma's light form rising out of frame in S05 (frames 1-120)
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\011_unlit_painted_set_ref_cube\unlit_and_ref_cube.py -- --ref-cube --size 0.9,0.9,1.9 ^
  --path "0,1.5,0.6@1;0,1.5,0.9@48;0,1.7,2.4@96;0,1.9,4.0@120" --out ab\s05_refcube
```
## What the result should look like
`lit_S06.png` vs `unlit_S06.png`: the unlit one is flat, with no cast shadows and no gold/blue modelling,
because our textures do not yet have painted light. That gap is the measure of how much painting the method
needs. If sai paints gold-key / blue-shadow light into the mat, altar and hut textures (Krita, step 3 colours),
the unlit render should approach the key frame while the camera stays free. `refcube_setup.blend` opens on a
grey cube rising in front of the altar with a camera tracking it, and an empty `GP_rough` ready for drawing.
