Demonstrates "split a flat painting into depth layers for parallax" (study 125, 22:51) as a free Blender rig, targeting S1E01 sc01 S01 (extreme wide, 24 mm, slow push-in toward the hut, 6 s, grade B) and usable for S12.

# 125 painted layers to parallax

The video has an agent cut a painting into separate 3D layers in Blender. We do it on purpose instead: sai paints
the frame in Krita as a few layers, and this script stands each layer on its own plane at its own depth, scales each
plane so the stack lines up exactly through the camera, and keys a slow push-in. The result is a painted shot with
real parallax and no AI, which fits step 6 (painted far ground) and our 2D-on-3D look.

## Files
- `layers_to_parallax.py` Blender 5.x. Takes a folder of PNG layers named `NN_name_DEPTHm.png`
  (for example `01_sky_200m.png`, `02_trees_40m.png`, `03_hut_12m.png`, `04_grass_3m.png`), builds one emission
  plane per layer (alpha kept, no shading so painted light stays painted), sizes each to fill the 24 mm frame at its
  depth, adds a camera push-in over the shot length, and renders EEVEE frames.
- `layer_plan_S01.md` what to paint on each layer for S01 and how far away it sits.

## Run on sai's PC
```
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P youtube-study\demos\125_painted_layers_parallax\layers_to_parallax.py -- ^
  --layers C:\Users\dharm\MahabharatBuild\paint\S01_layers --seconds 6 --push 2.0 --out C:\Users\dharm\MahabharatBuild\renders\S01_parallax\
```
Without `--layers` it makes four flat colour test cards (sky gold, trees blue-green, hut ochre, grass dark) so the
rig can be checked before painting. Add `--norender` to only build and save `S01_parallax.blend`.

## What the result should look like
144 frames at 1920x1080: the camera moves 2 m forward (keep the push under the nearest layer depth minus 0.5 m); the foreground grass slides past fast, the hut grows, the far
trees barely move and the sky is still. Edges of each layer need 5 to 10 % painted overlap so nothing tears at the
end of the push. Not tested here (no Blender in this container).
