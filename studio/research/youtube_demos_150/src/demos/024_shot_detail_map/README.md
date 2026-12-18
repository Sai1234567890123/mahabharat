Demonstrates a per-shot "detail map": for every set camera, how big each object appears on screen and whether it sits near the focus distance, so texture and modelling hours go only where the 12 S1E01 sc01 shots can see them (`world/hermitage/hermitage_set.blend`, CAM_S01..CAM_S12).

Source: study 024 (Sarah Renae Clark, "I Spent 100 Hours Learning Blender"). Her biggest loss: about six hours of dirt and wear texturing that vanished once depth of field and motion went on. Her guest's advice was to plan the shot early to know where detail is needed. This script makes that plan from the cameras we already have.

## Files
- `shot_detail_map.py`: for each camera, projects each visible mesh's bounding box into the frame; writes screen coverage (% of frame), distance to camera, and a focus flag (inside the depth of field band, or no DOF set). Ends with a ranked list: objects ordered by their biggest in-focus coverage across all shots. Changes nothing in the file.
- `detail_tiers.md`: how to turn the CSV into A/B/C detail tiers and what each tier gets.

## Run (sai's PC, Blender 5.x, free)
```powershell
cd C:\Users\dharm\MahabharatBuild
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend -P youtube-study\demos\024_shot_detail_map\shot_detail_map.py -- --out renders\audit\sc01_detail_map.csv --prefix CAM_S
```
Output: `sc01_detail_map.csv` (shot, object, coverage_pct, distance_m, in_focus) and `sc01_detail_map_rank.csv` (object, best_shot, best_pct, shots_seen, tier).

Limits: bounding boxes overestimate coverage for thin or diagonal objects and ignore occlusion (an object hidden behind the hut still counts). Treat it as an upper bound. When no DOF is set on a camera everything counts as in focus. Not run here (no Blender on the study machine); syntax-checked only.
