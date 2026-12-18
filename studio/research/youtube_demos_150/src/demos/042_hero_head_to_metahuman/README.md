Demonstrates study 042's Mesh to MetaHuman route applied to our own hero sculpts (no scan of a real person): a Blender script cuts a clean face-only FBX from a hero rig, plus the Unreal 5.9 step card for turning it into a rigged MetaHuman face for close-up lip sync, targeting S1E01 sc01 S02/S04 (Vyasa) and S05 (Brahma) and the teaser's Arjuna close-ups.

# 042 hero head to MetaHuman (Bad Decisions Studio, "Create your own MetaHuman")

The video scans a friend with Polycam, cleans the face in Blender (cut to face only, delete loose, degenerate
dissolve, merge by distance, FBX with embedded textures), builds a MetaHuman Identity in Unreal (flat FOV, unlit,
promote frame, track landmarks, solve), then finishes in MetaHuman Creator. For us the useful part is that the
same route works from any head mesh: our TRELLIS / sculpted heroes can get Epic's facial rig for Unreal close-ups.

## Files
- `prepare_head_for_metahuman.py` Blender 5.x: duplicate the hero mesh with modifiers applied, keep the face in
  front of the ears and above `--neck-z`, keep the largest island, clean, export FBX (selected only, textures embedded).
- `mesh_to_metahuman_steps.md` the Unreal 5.9 steps with our settings and rules.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\cast\arjuna\model\rig\arjuna_hero_v4.blend ^
  -P youtube-study\demos\042_hero_head_to_metahuman\prepare_head_for_metahuman.py -- --mesh <body mesh name> --neck-z 1.52 ^
  --out C:\Users\dharm\MahabharatBuild\metahuman\arjuna_face.fbx
```
Look up the body mesh name and the jaw height in the .blend first (Outliner; N panel on a jaw vertex). Free.

## What the result should look like
`arjuna_face.fbx`: a single face shell (forehead to chin, cheek to cheek, no ears, no eyes, no neck) with its
texture embedded, a few thousand to tens of thousands of vertices, no loose bits. Imported into a MetaHuman
Identity it should track landmarks on the first try; the solved template should overlay the sculpt closely.
