Demonstrates PixelArtistry's "text to T-pose concept, one 4-panel turnaround edit, split, Pixal3D Multiview" input recipe, adapted to our cast so new S1E01 characters without a rig (Ganesha, Vyasa, Brahma) get consistent front/left/back/right views, then checked against the TRELLIS.2/Pixal3D mesh in Blender.

# 147 turnaround sheet split (from study 147, PixelArtistry)

Study 145 renders views from a rig we already have. This demo covers the other case: a character that exists only
as a passport. One concept image, one turnaround edit on a fixed seed, an automatic split, and a Blender board
that puts the views behind the generated mesh so drift is visible before anyone retopologises.

## Files
- `prompt_pack.md` concept and turnaround prompts built from the video's formula plus our passports (paste the
  passport descriptor verbatim, per `docs/RULES.md`). Run locally only (Qwen Image 2.1 in ComfyUI on the 5090);
  no paid generation.
- `split_sheet.py` Python 3 + Pillow, runs anywhere: splits a 4-panel sheet (front, left, back, right), trims each
  view to its alpha/black-background bounding box, checks that heights and foot baselines agree (warns past 3 %),
  pads all four to the same square canvas at the same scale, and writes `views/front.png` ... plus
  `views/multiview_order.json` in the azimuth order Pixal3D's config node uses (0, 180, 90, -90).
- `ref_board.py` Blender 5.x: imports a generated GLB, adds the four views as reference image empties on the
  front, back, left and right axes at the mesh's height, and renders a 4-up silhouette check (mesh in flat
  white over the view at 50 % opacity).

## Run on sai's PC
```powershell
cd C:\Users\dharm\MahabharatBuild\cast\ganesha
python split_sheet.py ganesha_turnaround_seed7855566168422.png --out views
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P ref_board.py -- --glb ganesha_pixal3d.glb --views views --out ganesha_refcheck.png
```

## Expected result
`views/` holds four equal squares with the figure the same size in each; `split_sheet.py` prints OK or which view
is off (usually the profile views come out a little smaller). `ganesha_refcheck.png` shows four panels where the
white mesh silhouette sits on top of the painted view; mismatched ears, trunk direction (must curl to his left)
or arm count show at once. Fix the input, not the mesh.
