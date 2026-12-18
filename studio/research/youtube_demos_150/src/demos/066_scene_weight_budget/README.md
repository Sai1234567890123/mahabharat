Demonstrates study 066's "the PC died at 20-30 million vertices, restart with shaders" lesson as a read-only Blender scene-weight report for the S1E01 hermitage set (hermitage_set.blend, per camera, e.g. CAM_S01 wide and CAM_S07 board close-up) on the GTX 1650.

# 066 scene weight budget (from Nerdforge, "We spent 100 hours learning Blender")

Two learners follow the donut and dungeon-door tutorials, then each build a tower. One models every brick and
shingle, the scene reaches tens of millions of vertices and he restarts with simpler, bigger, stylized pieces; the
other uses a brick shader and wins. Our render PC is a GTX 1650 (4 GB), so the same wall is close for us,
especially when TRELLIS.2 props (dense meshes) are dropped into the hermitage set.

## Files

- `scene_budget.py`: Blender 5.x, `-b -P`, read-only. Evaluated triangles per object (modifiers applied), mesh-data
  users (shared vs copied), image memory estimate, hints: lower subdivision, array to shader/instances, decimate copy,
  link duplicates. `--camera CAM_S07` counts only objects in that camera's view.

## Run (render PC)

```
cd C:\Users\dharm\MahabharatBuild
blender -b world\hermitage\hermitage_set.blend -P youtube-study\demos\066_scene_weight_budget\scene_budget.py -- --out youtube-study\demos\066_scene_weight_budget\hermitage_all.md
blender -b world\hermitage\hermitage_set.blend -P youtube-study\demos\066_scene_weight_budget\scene_budget.py -- --camera CAM_S01 --out youtube-study\demos\066_scene_weight_budget\hermitage_S01.md
```

## Budgets (starting points, change after a first run)

| Use | Triangles | Notes |
|---|---|---|
| Whole set, EEVEE on GTX 1650 | 3 M | above this, viewport and bake slow down sharply |
| One prop | 400 k | TRELLIS props: decimate a copy, bake detail (see `karna_prepare.py --bake` pattern) |
| Repeated small things (bricks, leaves, palm thatch) | shader or instances | never real copies |

## Limits

Syntax-checked only (no Blender here). The camera test is a bounding-box corner test (an object behind a wall still
counts). Budgets are guesses for 4 GB VRAM, not measurements.
