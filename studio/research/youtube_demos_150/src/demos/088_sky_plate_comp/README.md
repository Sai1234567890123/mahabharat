Demonstrates the video's "render the hero in Blender, finish it as a comp over a sky plate" workflow, rebuilt free in Blender's own compositor for S1E01 sc01 S01 (dawn extreme wide over the hermitage) and S11 (crane up into golden radiance).

# 088 sky plate comp (from study 088, Isaac VFX "I Made A Spider-Man Animation in 7 Days")

The video is a wordless making-of: he animates in Blender with a small camera-view viewport always open,
dresses the set with a procedural city add-on only where the lens looks, renders the character and set,
then finishes every shot in Nuke by merging the render over a photographic sky. We do not have Nuke and
do not need it: the same merge, light wrap and glow fit in a dozen Blender compositor nodes.

## Files
- `sky_plate_comp.py` Blender 5.x script. Turns on transparent film, builds a compositor tree:
  painted sky plate -> scale to render size -> Alpha Over under the render -> light wrap (blurred plate
  added only on the matte edge) -> gold Glare -> small edge colour offset -> output. Saves the .blend next to
  the input with `_skycomp` added. Works with the Blender 5.x compositor node groups and falls back to
  `scene.node_tree` on 4.x.
- `seven_day_sprint.md` his one-week order of work turned into a checklist for one S1E01 shot.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\088_sky_plate_comp\sky_plate_comp.py -- --plate paint\sc01_dawn_sky_v1.png --wrap 0.35
```
- `--plate` any painted sky (Krita, step 3 colour script). Never a photo or film frame of someone else.
- `--wrap` light-wrap strength 0 to 1 (default 0.3). `--glare 0` turns the gold glare off.
- Then render one frame (`-f 1`) or open the saved `_skycomp.blend` and press F12.

## What you should see
The hermitage and Vyasa stand-in sit on the painted dawn sky with no hard cut line: a thin warm rim where the
sky bleeds onto the thatch and shoulders (light wrap), a soft gold bloom on the brightest sky, cool blue in the
shadows untouched. If the edge looks like a sticker, raise `--wrap`; if it glows like a halo, lower it.
