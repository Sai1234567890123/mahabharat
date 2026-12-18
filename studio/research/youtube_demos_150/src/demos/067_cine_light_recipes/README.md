Demonstrates study 067's "light like a cinematographer, big sources are free in Blender" idea: three named on-set lighting recipes (book light with negative fill, backlight with haze, practical-motivated) applied headless to S1E01 sc01 shot S02 (Vyasa close-up, CAM_S02_vyasa_cu) in the hermitage set, one render per recipe.

# 067 cine light recipes (from Lawson Cross, "I Learned BLENDER for 730 days")

The creator says his Blender images looked advanced after weeks, not years, because he already knew lighting and
framing from music videos and documentaries, and he learned lighting from cinematographers rather than from
Blender tutorials. In CG there is no budget or location limit, so on-set recipes can be used at full size.

## Files

- `cine_lights.py`: Blender 5.x, `-b -P`. Adds each recipe in its own `CINE_<name>` collection, aims it at a
  target point using the camera's own direction, renders, then hides it before the next. Never saves the file.

## Run (render PC)

```
cd C:\Users\dharm\MahabharatBuild
blender -b world\hermitage\hermitage_set.blend -P youtube-study\demos\067_cine_light_recipes\cine_lights.py -- --camera CAM_S02_vyasa_cu --target -1.42,0.08,0.36 --solo --out youtube-study\demos\067_cine_light_recipes\out_S02
blender -b world\hermitage\hermitage_set.blend -P youtube-study\demos\067_cine_light_recipes\cine_lights.py -- --camera CAM_S11_the_lamp --target -0.15,0.65,1.15 --recipes practical,rim_haze --out youtube-study\demos\067_cine_light_recipes\out_S11
```

Camera names and targets come from `studio/episodes/s1e01_the_scribe/sc01/set_cameras.md`. The diya default
(0.48,-0.68,0.10) is the lamp position from the same set notes.

## Recipes

| Recipe | On set | Here | Use in sc01 |
|---|---|---|---|
| book | Light bounced into a big frame, black flag on the far side | 1.8 m gold area, black card camera-right | S02 Vyasa close-up, S07 condition |
| rim_haze | Backlight into smoke | Hard gold area behind, thin blue volume | S03 Brahma appears, S06 Ganesha arrives |
| practical | Lamp in frame motivates the key | Diya point light + blue sky fill from the river | S11 the lamp, S12 title |

## Limits

Syntax-checked only (no Blender here). Wattages are first guesses for EEVEE; compare the three PNGs, then tune.
Without `--solo` the set's own lights add to the recipe.
