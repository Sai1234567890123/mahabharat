Demonstrates the fix the video finally found for grid lines and texture repetition on a big ground (cell bombing: each random cell samples the same natural texture with its own offset and rotation, plus broad macro variation) as a Blender node group for our EEVEE ground materials: the Kurukshetra plain in every ep01 wide (for example A16's low 18mm wide over red earth) and the forest floors of S1E01 and S2E08.

# 087 cell bomb ground (from study 087, Jack Sather "I Made a Game in Unreal in 14 Days")

He lost two days to tiling before discovering that the landscape material from a tutorial already had cell
bombing. Our grounds have the same risk the moment a real texture goes on a large plane: the UE forest-ruins
floor is set to a tiling of 260 (`world/forest/ue_build_forest_ruins.py`), and low wide lenses (18-24mm) across
hundreds of metres show any repeat. In UE the landscape material handles this; for the Blender/EEVEE side we have
nothing, so this is the Blender version.

## Files
- `cell_bomb.py` Blender 5.x.
  - `NG_CellBomb` node group: Voronoi cells (per-cell random colour used as UV offset and rotation), a second
    shifted Voronoi for sample B, and a blend factor from distance to the cell edge (smoothstep) so borders vanish.
  - `wire_material()`: inserts the group in front of every Image Texture of a material, duplicates the texture
    for sample B, mixes them, and multiplies Base Color by a very broad noise (0.75-1.15), the macro variation.
  - `--demo`: two 60 x 200 m planes with the same texture (left plain, right cell-bombed), 35mm low camera,
    gold sun, blue ambient; a generated earth-like test image with a dark blob and a pale stone (easy to spot
    repeats) unless `--texture` gives a real one.
  - `--blend F --material M`: patches material M in a copy `<F>_cellbomb.blend`; the original is not changed.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -P youtube-study\demos\087_cell_bomb_ground\cell_bomb.py -- ^
  --demo --out renders\cell_bomb --render
```
Seconds. No network, no paid service. Use a CC0 earth texture already on the PC with `--texture` for a real test.
`--cells 3` is cells per texture repeat; raise it for smaller patches, lower for larger.

## What the result should look like
`compare.png`, 1280x540: on the left half, rows of the same dark blob and pale stone march into the distance in a
clear grid; on the right half the same blobs appear at random places and angles with no rows, and the field has
large soft light and dark patches. Up close the right side is as sharp as the left. If cell borders show as
seams, raise the edge blend (`From Max` 0.12 in the group) a little; for bricks or paving do not use it.
