# Unreal 5.8 level setup for the worlds, kit and props

Two steps turn the repo's worlds and assets into Unreal levels in one run each.

| Step | Script | Runs in | Makes |
|---|---|---|---|
| 1 | `export_kits_fbx.py` | Blender 5.3 (or `pip install bpy==5.3.1`) | `<out>/<world>/kit/SM_*.fbx`, `manifest.json`, `layout.json`, `world_index.json` |
| 2 | `ue_build_levels.py` | Unreal 5.8 editor Python | one level per world, a kit gallery level, `<out>/ue_build_report.json` |

Worlds: `hastinapur`, `mathura`, `panchala`, `hill_kingdoms`, `exile_camps`, `vishvarupa`.
Kits: `india_pack` (the 282 GLBs in `studio/assets/india_pack/`) and `game_props` (chariot, Gandiva, mace in
`world/kurukshetra/game_props/`). Kurukshetra keeps its own script, `world/kurukshetra/ue_assemble_kurukshetra.py`.

## 1. Export (Blender)

```
blender -b --factory-startup -P studio/tools/unreal/levels/export_kits_fbx.py -- <repo> %USERPROFILE%\MahabharatBuild\levels
```

Add world names after the out folder to export only those. The five worlds without committed meshes are rebuilt
from their own `build_<world>.py --no-render` in a scratch folder (nothing in the repo changes); Hastinapur and the
India pack are converted from their committed GLBs. FBX settings follow `world/ASSEMBLY_METHOD.md` step 4.

## 2. Build the levels (Unreal 5.8)

Open the MahabharataWorld project, enable the **Python Editor Script Plugin**, then in the Output Log (Cmd: Python):

```
py "<repo>/studio/tools/unreal/levels/ue_build_levels.py" "C:/Users/<you>/MahabharatBuild/levels"
```

Options: world names after the folder to build only those, `--reimport` to import the FBX again, `--no-gallery`.

What it does:
- Imports each FBX to `/Game/Mahabharata/<World>/Kit/SM_*` as one combined static mesh. Nanite on (off for water).
  Small pieces get simple collision; terrain, water and pieces over 200 m use complex-as-simple.
- Makes flat master materials `M_<slot>` per world from the colours stored in the manifest, and maps slots by name.
  Game props get a textured instance (BC, normal, ORM).
- Creates `/Game/Mahabharata/<World>/L_<World>` and places every layout instance, one instanced-mesh actor per
  piece. Blender metres to Unreal cm: `x*100, -y*100, z*100`, yaw negated (same rule as `world/cities/`).
- Adds sun, sky, sky light, haze and the world's cameras from `world_index.json`.
- Places the rows of `level_dressing.json` (empty for now: add India pack or prop pieces with positions).
- Builds `/Game/Mahabharata/Kit/L_KitGallery` with every India pack asset and game prop in rows by category.
- Re-running replaces only actors labelled `MBL_`. Results and failures go to `ue_build_report.json`.

On the 8 GB PC, build one world per run (pass its name) and save between runs.

## Checks done in the cloud

- Both scripts compile. `tests/dry_run.py` runs `ue_build_levels.py` against a stand-in `unreal` module and checks
  the import calls, level names, instance counts and transforms against the layouts.
- Not run here: Blender export (no Blender in the container) and the real Unreal editor.
