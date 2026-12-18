Demonstrates the video's palette-texture colouring (one palette image, every face's UVs collapsed onto a swatch, one material for the whole model) on our Kurukshetra kit, so the 13,977 Geometry Nodes soldiers, tents and banners share one material and the colour script can be swapped by swapping one image; targets the teaser/ep 21 battlefield wides and the Unreal duel set.

# 016 palette atlas (from study 016, Joey Carlino "Character modeling for beginners")

Most of the video is box modelling (low-poly human, skin-modifier cat). The part we can use straight away is
the colouring trick at 40:48: a small palette PNG with Closest interpolation, UVs scaled to zero and dropped onto
a swatch. Our `world/kurukshetra/build_kit.py` already restricts every asset to a few shared slots (`MAT_Gold`,
`MAT_Saffron`, `MAT_Sandstone`, ...), so the conversion is mechanical and safe.

## Files
- `palette_atlas.py` Blender 5.x script. On an open kit or layout file it:
  1. builds `palette_<name>.png` (16x16 swatches, 256 px) from the kit's slot colours plus the bible key/shadow
     colours, or from a JSON palette you pass (`--palette dawn.json`);
  2. for every mesh using only known `MAT_*` slots, adds a `PaletteUV` UV map where each face's UVs sit on the
     centre of its slot's swatch, replaces all slots with one `MAT_Palette` (Image Texture, Closest, into a
     Principled BSDF) and keeps the old slot name in a face attribute `slot_id` for reversibility;
  3. writes the palette PNG next to the .blend and saves `<out>_palette.blend`; prints how many materials became one.
- `palette_dawn.json`, `palette_haze.json` two colour-script variants (step 3: dawn gold, battle haze) to swap in.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b kurukshetra\kit\kit_all.blend ^
  -P youtube-study\demos\016_palette_atlas\palette_atlas.py -- --palette youtube-study\demos\016_palette_atlas\palette_dawn.json --out palette\kuru_dawn
```
- Use any .blend that holds the kit meshes (built with `world/kurukshetra/build_kit.py`); the path above is an example.
- Swap the look later without touching meshes: overwrite `palette_<name>.png` with the haze palette, or re-run with
  `--palette palette_haze.json --reuse-uv`.
- In Unreal, import the palette PNG with Filter = Nearest and no mipmaps, or swatch edges bleed.
- No network, no paid service. Not run in the study container (no Blender there).

## What the result should look like
Visually the same battlefield (flat slot colours), but the material list drops from about 10 to 1 and the
soldiers, tents and banners all read from a 256 px image. Re-running with the haze palette turns the whole
battlefield dusty-ochre in one step.
