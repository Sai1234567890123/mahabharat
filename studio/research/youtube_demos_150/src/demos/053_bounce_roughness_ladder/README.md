Demonstrates study 053's path-tracing basics (secondary bounces and roughness) as a free Blender test on our hermitage set, targeting S1E01 sc01 shot S02 (Vyasa CU) and the brass lamp props of S11/S12.

# 053 bounce and roughness ladder (from Branch Education, "How does Ray Tracing Work")

The video shows that indirect light is just extra ray bounces and that roughness alone turns a grey sphere from a
mirror into a flat matte ball. For our painted 3D look we want soft bounce fill without muddy colour bleed, and
metals (brass kamandalu, diya, gold armour) that catch the gold key without mirroring the whole set.

## Files
- `bounce_ladder.py` Blender 5.x script, two modes:
  - `--mode bounces`: renders camera `CAM_S02_vyasa_cu` in Cycles at 0, 1, 2 and 4 total bounces (64 samples,
    480x270, denoise on) and tiles them into `bounce_ladder.png` with render times in the filenames.
  - `--mode rough`: adds a temporary row of 3 x 4 spheres in front of the camera (brass, gold, clay, cloth base
    colours x roughness 0.0 / 0.3 / 0.6 / 1.0) lit by the set's own dawn world, renders `rough_swatch.png`.
- `pick_sheet.md` a small table to fill in with the chosen values per material and per shot type.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\053_bounce_roughness_ladder\bounce_ladder.py -- --mode bounces --out ladder\s02
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\053_bounce_roughness_ladder\bounce_ladder.py -- --mode rough --out ladder\swatch
```
The script never saves the .blend. CPU Cycles works on any machine; on the GTX 1650 set `--device CUDA`.

## What the result should look like
`bounce_ladder.png`: four tiles. 0 bounces = hard black shadow side on Vyasa's mat (direct only); 1 = blue sky fill
appears; 2 = warm fire bounce on the hut wall; 4 = little change but slower. Expect to pick 2 for drafts.
`rough_swatch.png`: brass at 0.0 mirrors the whole set (too busy for paint-over); around 0.3 to 0.45 gives one clean
gold highlight, which matches the bible's gold-key rule.
