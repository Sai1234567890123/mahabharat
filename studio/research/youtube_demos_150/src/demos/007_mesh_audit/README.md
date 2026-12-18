Demonstrates Blender Guru's checks on AI-made 3D (flipped normals, wasted bevels, no instancing, UV coverage, real texel density) as one headless Blender audit for our TRELLIS.2 hero meshes and the agent-built S1E01 hermitage set, plus colour-per-face facing blocks for layout stand-ins.

# 007 mesh audit (from study 007)

## Files
- `mesh_audit.py` Blender 5.x. For every mesh object: polygon count, shared mesh data (instancing), bevel
  modifiers and their segments, share of faces whose normals point inward (flipped-normal guess, compared with
  the object's centre), lowest point above ground (floating), UV coverage % of the first UV map, and texel density
  in px/m for a chosen texture size. Writes `mesh_audit.csv`. Optional `--checker` puts a UV checker material on
  every mesh for a visual check; optional `--facing-blocks` adds three stand-in blocks coloured by face
  (front red, left green, back black) like the video's direction trick.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
:: the hermitage set
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\007_mesh_audit\mesh_audit.py -- --out audits\hermitage --tex 2048
:: a TRELLIS hero (imports the glb into an empty scene first)
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b ^
  -P youtube-study\demos\007_mesh_audit\mesh_audit.py -- --glb studio\cast\arjuna\model\trellis_out\arjuna_web_front_1536.glb --out audits\arjuna_trellis --tex 2048
```
## What the result should look like
`mesh_audit.csv`, one row per mesh, for example
`Arjuna_mesh, 48211 faces, uv_coverage 0.58, texel_px_per_m 640, inward_faces 0.03, bevel_segments 0`.
Flags column: `LOW_UV` (< 0.70), `LOW_TEXEL` (< `--min-texel`, default 1024), `FLIPPED?` (> 10% inward),
`BEVEL_WASTE` (bevel segments >= 3), `FLOATING` (> 2 cm above z=0 for ground props), `NOT_INSTANCED`.
