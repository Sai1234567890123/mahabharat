# Studio finishing pass for the static kit

Takes the India pack (`studio/assets/india_pack/*/glb/`, 282 models) and the Hastinapur kit
(`world/unbuilt_worlds/hastinapur/kit/`, 86 models) from flat-colour, no-UV blockout GLBs to Unreal-ready assets.
Runs headless on Blender 5.3 (`pip install bpy==5.3.1`, CPU only). Outputs never go into git: they land in
`$SF_OUT/assets/<category>/<ID>/` (default `/mnt/project-files/studio-finish`). Results and the per-asset table:
[`docs/STUDIO_FINISH_REPORT.md`](../../../../docs/STUDIO_FINISH_REPORT.md).

| Script | Job |
|---|---|
| `finish_asset.py` | One model: join, weld and clean, base-centre pivot, UVs, bake every flat material into one BC + ORM (AO) set (plus an emissive map for flames), LOD1/LOD2, UCX hull for props, FBX + GLB + packed .blend, Cycles preview, JSON report. Rigged chariots and banners keep their rig and actions and export as skeletal meshes. Hastinapur kit pieces keep their `MAT_*` slots (worldlib palette), their layout pivot and get 1 m tiling UVs plus a lightmap UV. |
| `run_batch.py` | Runs a list (`<glb path> <category>` per line); every runner on the machine shares `--slots` CPU slots. `--only`, `--override-file` (per-asset `scale`, `rot_z`, `tex`, `no_ucx`, `ao_samples`), `--force`. |
| `contact_sheet.py` | Contact sheet of previews with status and size, for review. |
| `build_report.py` | Collects every report and review verdict into one CSV/JSON. |
| `ue_import_studio_finish.py` | Unreal 5.8 editor import: textures, shared masters (`M_StudioProp`, `M_StudioProp_Emissive`, `M_StudioKit`), instances, static meshes with UCX and LODs, Nanite above 100k tris, skeletal meshes with actions. |
| `AGENT_BRIEF.md` | The brief each parallel review agent followed. |

Contract: metres, Z up, front -Y, base at z = 0 (kit pieces: their layout pivot), names `SM_<ID>`, `M_<ID>` /
`MI_<ID>`, `T_<ID>_BC|ORM|E`, `UCX_SM_<ID>_00`, `SK_<ID>_rig`. Same as `studio/tools/blender/production/README.md`.

```bash
python3 run_batch.py --list batches/batch_01.txt          # from the repo root: studio/tools/blender/studio_finish/
```
