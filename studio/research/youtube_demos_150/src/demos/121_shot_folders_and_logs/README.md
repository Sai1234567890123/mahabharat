Demonstrates study 121's production-hygiene rules (per-shot folders named by content, a thorough log per shot, image-sequence renders, 3-2-1 backups) for S1E01 sc01 S01-S12.

# 121 shot folders and logs (from Austin McConnell, "How To Learn 3D Animation in Just 1,506 Days")

A four-year solo animated feature, told as lessons: write for what you can animate; the animatic is the north
star; animate only what the camera sees; hide problems with cuts, out-of-focus stock and sphere backdrops; record
voices before animation; mocap saves time but costs cleanup; organise files and keep logs; avoid endless revision.

## Files
- `scaffold_shots.py`: reads `sc01/shots.json`, makes `01_preproduction`, `02_production/scene<NN>/<id>_<words>/`
  (blend, fx, audio, LOG.md) and `03_post/.../frames/` under sai's build folder.
- `render_to_sequence.py`: sets a shot's output to a PNG sequence in its post folder; `--from/--to` re-renders
  only a broken range.
- `backup_321.md`: three copies, two media, one off-site, with our paths.

## Run on sai's PC
```
python scaffold_shots.py --shots <repo>\studio\episodes\s1e01_the_scribe\sc01\shots.json --root C:\Users\dharm\MahabharatBuild\s1e01
```
Expect 12 shot folders such as `scene01\S01_quiet_forest_hermitage_dawn` each with a LOG.md. Not run here
against the real build folder (Windows paths); the Blender script was not run (no Blender in this container).
