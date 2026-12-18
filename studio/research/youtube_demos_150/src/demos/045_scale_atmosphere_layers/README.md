Demonstrates study 045's scale-compositing lesson (keep the human small, then put moving atmosphere in front of the giant subject) as a Blender script that adds drifting volume layers between camera and subject and prints a scale check, for S1E01 sc01 S03 (Brahma appears, `CAM_S03_brahma_appears`) and the teaser's tiny-figure wides (A02, A08).

# 045 scale atmosphere layers (ErikDoesVFX, "Can AI Video Beat a VFX Artist?")

A VFX artist rebuilt a viral AI "person in front of a giant dragon" shot by hand. He filmed himself smaller in
frame than the reference, bought a dragon model and re-textured it at 200 m scale, built the background (lava,
plumes, extra small dragons), then fixed the "pasted on" look by putting clouds, moving fog and Houdini smoke in
front of the dragon, with smoke breathing in and out of the nostrils, plus sparks, embers, lens dirt, glow,
grain and sound. He uses AI for reference images, roto and outpainting, not for the shot itself.

## Files
- `scale_atmosphere_layers.py` Blender 5.x: N camera-facing volume slabs with drifting noise density, warm near /
  cool far colours, and a printed scale check (subject height in person heights and frame fraction).
- `scale_shot_checklist.md` his order of work as a 7-step checklist for our scale shots.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\045_scale_atmosphere_layers\scale_atmosphere_layers.py -- --camera CAM_S03_brahma_appears ^
  --subject <Brahma stand-in object> --layers 4 --near 2 --render C:\Users\dharm\MahabharatBuild\atmos\S03.png
```
If there is no Brahma stand-in yet, add a 4 m tall cylinder named `Brahma_standin` above the lotus seat first.
Volumes cost render time: draft at 960x540 in EEVEE. Free.

## What the result should look like
In `S03.png` the far trees and the river side fade into cool blue-grey haze, the lotus-seat area has a soft
warm veil in front of it, and Brahma's silhouette sits behind one or two thin layers instead of on top of the
plate, so he reads as large and far. Across frames the haze drifts slowly. The console line gives Brahma's size
in person heights, which is the number to tune against Vyasa's height in frame.
