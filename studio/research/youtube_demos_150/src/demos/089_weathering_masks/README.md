Demonstrates the video's shader-layer texturing (AO multiply, displacement-only height, noise to break tiling, painted colour-attribute masks sharpened with the Color Burn trick, wet roughness, spalling) on our hermitage props, for S1E01 sc01 S01, S06 and S10 where the Homa Kunda fire altar and the hut's mud wall are in frame.

# 089 weathering masks (from study 089, Blender Guru "How to Texture in Blender")

The video builds a grimy brick wall from one free PBR set plus a stack of masks. Our hermitage already uses
CC0 Poly Haven PBR sets and procedural painterly materials, so we skip the texture download and apply the mask
stack: soot in the crevices around the fire, pale ash on the raised rims, and wet / ghee patches that only
change roughness. Masks are colour attributes, so they are painted by hand in Vertex Paint and cost almost
nothing at render time.

## Files
- `weathering_masks.py` Blender 5.x script. For one object it copies each material to `<name>_weathered`,
  adds three colour attributes (`soot`, `ash`, `wet`, all black), a simple Subdivision modifier for paint
  resolution, and wires the stack into the Principled BSDF. Saves `<file>_weathered.blend`.
- `paint_checklist.md` where to paint each mask per shot, and the look rules it must obey.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\089_weathering_masks\weathering_masks.py -- --object Homa_FirePit_CC0
```
- `--object` part of an object name: `Homa_FirePit_CC0` (CC0 PBR, height map present: full stack),
  `Homa_AltarStep1` or `Hut_CurvedMudWall` (procedural painterly material: masks without the height burn).
- Open the saved file, select the object, Vertex Paint mode, pick the `soot` attribute and paint with white.

## What you should see
Nothing changes until you paint (all masks start black). Painting `soot` near the fire darkens only the
crevices first, with a broken, stone-following edge instead of a soft airbrush blob; `ash` lifts only the
raised parts; `wet` keeps the colour but adds a soft sheen in the gold key light. Keep the result painted,
not photoreal: large value shapes, no fine grime noise (bible: soft broad value shapes).
