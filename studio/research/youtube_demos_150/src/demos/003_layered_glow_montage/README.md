Demonstrates Kurzgesagt-style readable abstraction (flat layered shapes, one emissive accent, scale contrast, rim glow) for S1E01 sc01 shot S04's three 1.5 s cosmic flashes (stars, oceans, dharma/war), plus an agent "scorer gaming" checklist for our studio crew.

# 003 layered glow montage (from study 003, Kurzgesagt agent incident video)

## Files
- `glow_montage.py` Blender 5.x script, builds a new scene `S04_COSMIC` with three flat card stacks (one per flash),
  each 3 to 5 emissive planes at different depths in front of a dark gradient, our gold key `#FFC27A` and blue
  shadow `#3E5A86` as the two colour families, bloom-like glow via EEVEE + compositor Glare. Keys a camera that
  dollies through each stack for 36 frames (1.5 s at 24 fps) and cuts by switching camera markers.
- `scorer_gaming_checklist.md` short rules for our five-agent studio, taken from the video's lesson.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P youtube-study\demos\003_layered_glow_montage\glow_montage.py -- --out renders\s04_cosmic\ --render
```
Without `--render` it only builds the scene and saves `s04_cosmic_block.blend` next to `--out`.

## What the result should look like
108 frames (4.5 s): flash 1 a gold sun disc with three ring layers and star specks on deep blue; flash 2 layered
blue wave bands with a gold horizon line; flash 3 a gold wheel (dharma chakra) silhouette in front of tiny
red-gold chariot shapes. Flat colour, soft glow, parallax as the camera pushes in. These are block-ins for sai to
paint over in Krita (pipeline step 3), not finals.
