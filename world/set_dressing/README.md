# Set dressing with the NB3 TRELLIS.2 props

These scripts take the TRELLIS.2 models made from the Nano Banana 3 images (ids A001 to A200) and use them to dress
the Kurukshetra and Hastinapur levels in the MahabharataWorld project (UE 5.8). Meshes and renders stay outside git
in `C:\Users\dharm\MahabharatBuild\set_dressing\`.

| File | What it does |
|---|---|
| `sizes.csv` | One row per id: real-world size in metres, which axis it measures (`height` or `long` = longest side), the triangle budget, and the set it dresses (`kuru`, `hast`, `both`, `skip`). |
| `clean_nb3.py` | Blender 5.3, headless. Imports each GLB, joins and welds it, decimates it to its budget, scales it to real-world size, puts the pivot at the bottom centre, makes the material opaque, caps textures at 2048, then exports `<id>.glb` and a line in `report.json`. Runs again without redoing the ids that already passed. |
| `ue_dress_nb3.py` | Unreal 5.8 (also works with `-nullrhi`). Imports the clean GLBs into `/Game/Props/NB3/<id>` with Nanite and complex collision. Then, for each level in `dress_config.json`, it scatters each group of props inside the view of every camera in the level. Props sit on the ground found by a line trace, spots that overlap existing actors are skipped, and hand weapons are laid flat. It adds a close-up camera `NB3_CAM_*` for each view and saves the level. Re-running replaces every actor labelled `NB3_*`. |
| `ue_render_nb3.py` | Unreal 5.8 with a GPU. It runs the stages in `render_config.json` (`before`, `dress`, `after`), takes a SceneCapture2D shot through every camera, and exports PNGs. It does not use HighResShot, which writes nothing while the editor is in the background. |

```
blender -b --factory-startup -P clean_nb3.py -- <glb_dir> sizes.csv <clean_dir> [A001,A002] [--force]
UnrealEditor.exe MahabharataWorld.uproject -unattended -ExecutePythonScript="<dir>\ue_render_nb3.py"
```

Copy the config JSONs next to the UE scripts and point `clean_dir` and `out` at local folders.

**Do not run Unreal while a Megascans batch runs.** `install_megascans_batch.ps1` treats every UE 5.8 editor process as
its own scratch editor.
