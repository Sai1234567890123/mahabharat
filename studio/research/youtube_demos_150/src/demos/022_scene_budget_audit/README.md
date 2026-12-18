Demonstrates a scene render-budget audit (polys, textures, light strength, emissive surfaces, Cycles device) before a long render, for the S1E01 sc01 hermitage set (`world/hermitage/hermitage_set.blend`, cameras CAM_S01..CAM_S12) on the GTX 1650.

Source: study 022 (Isank, "Learning Blender so I can 3D model my room"). His long render crashed after about 48 hours; the causes were a sun lamp far too strong, emissive walls, an extra light panel at the window, heavy downloaded assets and the GPU running at 20 to 30 percent on the gaming driver. The NVIDIA Studio driver took it to 90 to 100 percent and about 2 minutes a frame. This script finds the scene-side causes before we press render.

## Files
- `scene_budget_audit.py`: reads the open .blend, writes a CSV and prints warnings. Changes nothing.
- `render_checklist.md`: the 8 checks to do before any render longer than one hour.

## Run (sai's PC, Blender 5.x, no paid service)
```powershell
cd C:\Users\dharm\MahabharatBuild
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend -P youtube-study\demos\022_scene_budget_audit\scene_budget_audit.py -- --out renders\audit\hermitage_budget.csv
```
Output: `hermitage_budget.csv` (one row per mesh: name, collection, triangles after modifiers, material count, largest texture) and a WARN list in the console.

## Thresholds (edit at the top of the script)
- mesh over 300k triangles: decimate or bake to a card (downloaded assets first)
- texture over 4096 px: downscale to 2k for background props
- sun strength over 6 (Blender units) or point/area over 2000 W: likely blown highlights
- emission strength over 0 on a large surface: check it is meant (walls glowed in the video)
- Cycles device CPU while a GPU is present: switch to GPU (CUDA on the GTX 1650)

Not tested here: Blender is not installed in the study machine; the script was syntax-checked only.
