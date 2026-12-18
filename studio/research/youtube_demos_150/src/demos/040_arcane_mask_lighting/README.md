Demonstrates study 040's Arcane lighting method (texture pass + direct-light pass + rim pass, merged with painted masks) in Blender for S1E01 sc01 shot S06 (Ganesha arrives, `CAM_S06_ganesha_arrives`), in our gold key / blue shadow palette with soft edges.

# 040 Arcane mask lighting (TheBean, "I cracked Arcane's SECRET Lighting Process!")

The video shows that the Arcane look puts almost no 3D light into the final picture. Three things are rendered: a flat
texture pass, a pure white direct-light pass (white diffuse, one sun, world off, zero bounces) and a rim pass. In
compositing the light pass is used as a mask: dark parts reveal a darker shadow version of the base colour, bright
parts of the rim pass reveal a solid rim colour. Then the artist paints soft masks onto the light pass to shape the
light by hand (floor gradient, a darker side, the face lifted). Base colour, shadow, rim: almost every shot.

For us this is the most direct way to get the bible's painted-3D rules: shadows lean blue (the shadow colour is
a blue-tinted copy of the base, not black), edges crisp on the silhouette and soft inside (the `--edge` softness),
and sai can paint the light in Krita instead of moving lamps.

## Files
- `mask_lighting.py` Blender 5.x script: renders `tex.png` (Workbench flat texture), `light.png` and `rim.png`
  (Cycles, white override, world 0, bounces 0, its own suns) and merges them in numpy into `final.png`.
- `masks/` drop `darken_*.png` / `lift_*.png` painted masks here (alpha only) and pass `--masks`.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\040_arcane_mask_lighting\mask_lighting.py -- --camera CAM_S06_ganesha_arrives --out masklight\S06
```
Then paint masks over `masklight\S06\light.png` in Krita, save them into `masks\`, and run again with
`--masks youtube-study\demos\040_arcane_mask_lighting\masks`. `--edge 0.0` gives the hard Arcane edge (not our look);
0.1 to 0.2 is the painted-3D softness. `--key-az -40` puts the dawn key on the left as in the set. Free, a few minutes
on the GTX 1650 at 960x540. The .blend is not saved.

## What the result should look like
`final.png`: the S06 wide with every surface in its own texture colour, lit areas slightly warm, turned-away areas in
a cool blue-tinted copy of the same colour (not grey or brown), a thin gold rim on the edges away from camera, and
the bottom of the frame sinking gently into shadow. With masks, the faces read brightest and the edges of the frame
quieter. Compare with the set's own check render `world/hermitage/checks/S06_ganesha_arrives.png`.
