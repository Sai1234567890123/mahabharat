Demonstrates the video's beginner sculpt workflow (high-poly copy, voxel remesh, X symmetry, Dyntopo for local detail, sculpt-mode colour paint read by a Color Attribute node) as a free repair bench for our TRELLIS hero meshes, targeting pipeline step 5 (hands, faces, ornament) for the S1E01 cast (Vyasa, Ganesha) and the teaser heroes.

# 013 sculpt repair prep (from study 013, Ryan King Art "Sculpting for Complete Beginners")

TRELLIS.2 meshes come out dense but lumpy: fused fingers, soft ears, mushy jewellery. The video's toolkit is exactly
what a repair pass needs: a remeshed copy so the brushes have even faces, X symmetry, Dyntopo only where new detail
goes, crease/pinch for edges, and colour painted straight onto the vertices. The script sets that bench up in one go
and keeps the original mesh untouched, so the fix can be projected back or thrown away.

## Files
- `sculpt_prep.py` Blender 5.x script. For one mesh object it:
  1. duplicates it as `<name>_SCULPT` in a `SCULPT_REPAIR` collection (original hidden, not changed);
  2. applies modifiers on the copy and voxel-remeshes it (`--voxel`, default 4 mm; heads 2 to 3 mm, hands 2 mm);
  3. turns on X mirror symmetry for sculpting, sets Dyntopo to relative detail (left off; switch on for local detail);
  4. adds a `paint` colour attribute seeded from our palette (gold key 0.86/0.62/0.25, blue shadow 0.22/0.30/0.52,
     by facing up/down) so the sculpt-mode Paint brush starts from the house light, and a material that reads it
     through a Color Attribute node, as at 51:38 in the video;
  5. adds a Shrinkwrap-ready `REPAIR_MASK` vertex group (empty) for the region you fix, and saves `<out>_sculpt.blend`.
- `repair_brush_card.md` which brush for which TRELLIS defect, with the video's shortcuts.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\cast\arjuna\model\rig\arjuna_hero_v4.blend ^
  -P youtube-study\demos\013_sculpt_repair_prep\sculpt_prep.py -- --object arjuna_body --voxel 0.003 --out repair\arjuna
```
- `--object` is the mesh name (run with `--list` to print mesh names and vertex counts first).
- Then open `repair\arjuna_sculpt.blend` in the UI, Sculpting workspace, and work on the `_SCULPT` copy with a tablet.
- No network, no paid service. Not run in the study container (no Blender there).

## What the result should look like
A remeshed copy beside the hidden original, even quad faces at about 3 mm, symmetry X lit in the header, and in
Material Preview a warm-top / cool-bottom vertex colour wash ready for paint-over. The original rig and weights stay as
they were; once the shape is right, transfer it back with a Shrinkwrap (target the `_SCULPT` copy, vertex group
`REPAIR_MASK`) on the rigged mesh and apply.
