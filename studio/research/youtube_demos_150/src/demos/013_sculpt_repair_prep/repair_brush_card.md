# Repair brush card: TRELLIS hero meshes (from study 013)

| Defect we see | Brush (shortcut) | How |
|---|---|---|
| Lumpy, noisy surface | Smooth (hold Shift) | Light pressure, big radius, circles; never on silhouettes you need |
| Fused fingers | Crease with Ctrl (pinch out) then Crease (cut in) | Remesh at 2 mm first; Front Faces Only on so the far finger is safe |
| Soft ears, nose bridge, lips | Crease, low strength | Ctrl + Crease to sharpen a ridge, plain Crease to cut a line |
| Wrong proportion (head size, arm length) | Grab (G) or Elastic Snake Hook | Huge radius; fix proportion before any detail |
| Mushy ornament (crown bands, armlets) | Clay Strips, then Crease | Stroke spacing 150 to 300 with Draw for bead rows (video 43:20) |
| Stretched faces after Grab | Voxel Remesh (R to size, Ctrl+R) | Then re-check symmetry |
| Need detail in one spot only | Dyntopo, relative detail | Turn off before remesh; Dyntopo drops colour attributes in some versions |

House rules: keep the gold key / blue shadow colour wash, paint only flat colour masses (the painted look comes from
the texture repaint in step 5 and the step 11 filter), and save each repaired mesh as a new version (`_v5`), never over
a locked look.
