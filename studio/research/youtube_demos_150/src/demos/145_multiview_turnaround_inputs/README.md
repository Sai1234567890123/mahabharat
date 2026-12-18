Demonstrates the video's multiview workflow on our heroes: render a consistent 4-view turnaround of our own rig (azimuth 0, 180, 90, -90; FOV 20) as paint-over plates and Pixal3D-multiview inputs, then pack the views in the node's order, for the step 5 repaint of Arjuna (teaser hero) and any S1E01 cast mesh.

# 145 multiview turnaround inputs (from study 145, Pixal3D Multiview in ComfyUI)

## Files
- `turnaround_views.py` Blender 5.x: frames the chosen object/collection, places 4 cameras at the azimuths the
  VisualBruno node expects (0 front, 180 back, 90 right, -90 left; elevation 0; 20 degree FOV), lights it with
  flat even light (no direction, so paint-overs carry no baked light), renders 1024x1024 PNGs with transparent
  background, and writes `multiview_config.json` (azimuths, elevations, fov, image order) next to them.
- `pack_views.py` plain Python + Pillow: takes painted-over views (any size), squares and centres each on white
  at the same scale (largest bounding box wins, so scale stays consistent), writes `mv_0.png ... mv_3.png` in
  config order and a side-by-side contact sheet for a quick check.
- `runbook.md` the billed step on the L4 VM or 5090: which node, which settings, what to log.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\cast\arjuna\model\rig\arjuna_hero_v4.blend ^
  -P youtube-study\demos\145_multiview_turnaround_inputs\turnaround_views.py -- --target ALL --out renders\arjuna_mv
python youtube-study\demos\145_multiview_turnaround_inputs\pack_views.py renders\arjuna_mv\painted renders\arjuna_mv\packed
```
The render step is free and runs on the GTX 1650 (EEVEE, 4 stills). Pixal3D itself needs 8 to 12 GB VRAM.

## What the result should look like
Four 1024 px stills of Arjuna in rest pose, evenly lit grey-white with his current textures, the figure the same
height in every view; `multiview_config.json` with `"azimuths": "0,180,90,-90"`. After paint-over and packing:
`mv_0..3.png` on white plus `contact.png` showing the four views in a row at matching scale.
