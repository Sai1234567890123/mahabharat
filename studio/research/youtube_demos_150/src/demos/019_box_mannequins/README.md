Demonstrates the video's box-modelling recipe (half a cube, Mirror with clipping, extrude torso/legs/arms/head, loop cuts, Subdivision on cage) done by script, to make seated and standing low-poly mannequins at each S1E01 character's passport proportions, as better layout stand-ins than the capsule proxies for sc01 S02, S03, S06 and S10 until the real rigs exist.

# 019 box mannequins (from study 019, PIXXO 3D "Blender MODELLING For Absolute Beginners - Simple Human")

The video builds a simple human from the default cube in about 25 minutes: delete the centre face, Mirror X with
clipping, scale to a slab, extrude legs and arms from rotated faces, add loop cuts for knees, neck and wrists, use
proportional editing to push the arm back, then a level-2 Subdivision Surface shown on cage and shade smooth, origin
at the feet. The sc01 layout uses capsule proxies (`layout_sc01.py figure()`), which hide silhouette and pose
problems. A scripted version of the same box human, sized from the passports, gives readable silhouettes in seconds.

## Files
- `box_mannequin.py` Blender 5.x script. Builds a mannequin with bmesh exactly in the video's order (torso slab,
  hips, legs, feet, shoulders, arms, hands with a thumb nub, neck, head), Mirror X with clipping, Subdivision 2 on cage,
  smooth shading, origin at the floor. Per character it reads height and head-to-body ratio:
  Vyasa 1.70 m / 7.5, Ganesha 1.95 m / 5.5 (bigger head, belly), Brahma 2.00 m / 7 (seated on a lotus disc).
  `--pose seated` folds the legs into a cross-legged block and lowers the hips; `--pose standing` keeps them straight.
  `--place` drops each mannequin at the sc01 staging marks from `set_cameras.md` (Vyasa left mat, Ganesha right
  board, from `set_cameras.md`; Brahma above and behind the altar at a guessed (0, 1.9, 0.6), check it against
  `layout_sc01.py`) inside the open set file; otherwise it builds them side by side.
- No other files: the script prints the vertex counts and where it put each figure.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\019_box_mannequins\box_mannequin.py -- --pose seated --place --save layout\sc01_mannequins.blend
```
- Without `--place` it builds the three figures in a row at the world origin (good for a turnaround check).
- Not run in the study container (no Blender there); no network, no paid service.

## What the result should look like
Three smooth grey mannequins (about 300 to 400 cage verts each) on the hermitage floor: lean Vyasa cross-legged on
his mat, a heavier Ganesha with a larger round head seated at the board, Brahma seated a little higher on a flat
disc above the altar. Through `CAM_S06` (35 mm symmetrical wide) the two seated figures should balance left/right;
if Ganesha's head reads too small, raise `--ganesha-head`.
