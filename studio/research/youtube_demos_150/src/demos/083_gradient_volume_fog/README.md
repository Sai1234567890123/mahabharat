Demonstrates the video's landscape recipe (displaced terrain, a gradient-density volume box for depth mist, trees scattered by a weighted vertex group through a hair particle system, a hidden emission card as an extra key, DOF) added on top of the existing hermitage set for S1E01 "The Scribe" sc01 S01 (extreme wide, 24mm, slow push-in toward the thatched hut, forest hermitage by a misted river at dawn).

# 083 gradient volume fog (from study 083, vfx world "This Blender Landscape Method Is Used in Hollywood")

The current S01 check still (`world/hermitage/checks/S01_hermitage_dawn.png`) has a clear sky, a flat green tree
band and no mist, so the frame reads as one plane. The video gets its depth from three layers: a fog box whose
density rises with distance (Gradient Texture into a B-spline ColorRamp with the black stop moved in), a forest
whose density comes from a painted weight map, and a soft key from a hidden emission plane. This script adds
those three layers to our set in a new collection `MIST_083`, in the bible colours: blue-grey mist `#7F93B8`, gold
dawn rim `#FFC27A`, no glow anywhere except that rim.

## Files
- `hermitage_mist.py` Blender 5.x. Opens `world/hermitage/hermitage_set.blend` (read only, saves a copy), adds a
  Clouds-displaced far bank behind the river, a `tree_density` vertex group computed from distance to the river with
  the sightline over the hut kept open, three stand-in low-poly trees scattered by a hair particle system (render as
  collection, random pick, size random 0.45), a 200 x 110 x 14 m fog box with depth x height gradient density, a
  hidden gold emission card behind the bank, DOF on `Ashram_KusaHut_Root`, then saves `S01_mist.blend`. If the set
  file is missing it builds a stand-in hut, river and `CAM_S01`.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -P youtube-study\demos\083_gradient_volume_fog\hermitage_mist.py -- ^
  --repo C:\Users\dharm\MahabharatBuild --out renders\s1e01_S01_mist --render
```
Options: `--density 0.06` (max mist density at the back), `--trees 160`, `--seed 3`, `--engine CYCLES` for the
reference still (EEVEE is the default for the series). One EEVEE still at 1280x720 takes well under a minute.
No network, no paid service. Swap the stand-in trees for the CC0 kit trees by putting them in `MIST_TreeKit`.

## What the result should look like
The same S01 framing, but the river now has a pale blue-grey band of mist lying on the water, the far bank rises
into a forest that fades from dark green near the water to a soft blue silhouette at the back, and a warm gold
glow sits behind the trees on the upper left where the sun will rise. Foreground (hut, altar, mats) stays clear
and sharp; the trees and far bank go slightly soft. If the foreground looks hazy, raise the ColorRamp black stop
(0.30) or lower `--density`; if the back trees vanish entirely, lower the far stop (0.95).
