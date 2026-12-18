Demonstrates study 028's before/after lesson (the same symmetric blockout becomes a hero frame through backlight, value and warm base lights) on S1E01 sc01 S03 `brahma_appears` (locked symmetrical wide, 35mm), plus a time-boxed prop sprint card for the sc02/sc03 props.

# 028 blockout to backlit reveal (from study 028, Kaizen "6 Years of Blender in 13 Minutes")

## Files
- `backlit_reveal.py`: Blender 5.x script. Renders `S03_before.png`, then adds a `REVEAL_028` collection (gold
  emissive glow disc 2.5 m behind Brahma's lotus seat, a gold spot from the same spot for rim light, two gold
  uplights at the base, a thin blue world volume for shafts), dims the existing keys to 55 % and renders
  `S03_after.png`. The .blend is not saved.
- `prop_sprint.md`: time boxes and one-question feedback rounds for three upcoming props.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\028_blockout_to_backlit_reveal\backlit_reveal.py -- --out checks\reveal_S03
```
Free and offline; two 960x540 EEVEE stills, a minute or two on the GTX 1650. Works for S05 too: `--cam CAM_S05_think_of_ganesa`.

## What the result should look like
`S03_after.png`: the sky gap above the altar is the brightest gold area, banyan roots and Vyasa get a warm rim,
the foreground falls toward blue shadow, faint light shafts in the air. Brahma's figure (not in the set yet) will
read as a silhouette against the glow, like the figure in the video's final corridor frame. If the shafts are too
thick, lower `Density` (0.015) in the script.
