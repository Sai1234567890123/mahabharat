Demonstrates study 038's "design the light in compositing from passes" idea on our hermitage set: a Blender script that renders S1E01 sc01 shot S02 (Vyasa close-up, `CAM_S02_vyasa_cu`) as beauty and as a comp-relit version with a soft gold-key / blue-shadow ramp and a rim, plus a permanent-shadow list for the step 5 repaint.

# 038 comp relight from passes (Noggi, "I Recreated the Arcane of 3D Anime")

The video rebuilds the Naruto Mobile trailer look by rendering a flat colour pass and a normal pass, then drawing the
light in compositing (ramps from the normal direction, rims, masks), with a few shadows painted permanently into the
model. We cannot copy the anime cel look (the bible bans cel shading), but the same tree with a soft three-band ramp
in our bible colours gives sai direct control over "gold key, blue shadow" per shot, after the render.

## Files
- `comp_relight.py` Blender 5.x script. Turns on DiffCol / DiffDir / Normal / AO passes, renders `beauty.png`, then
  builds a compositor tree: base colour x soft ramp (blue `#3E5A86` -> mid -> gold `#FFC27A`) from the normal pass
  facing a key direction, + a narrow warm rim from a second direction, x AO at 50%, and renders `relit.png`.
- `permanent_shadow_list.md` which forms on Vyasa, Ganesha and Brahma get a painted-in shadow in the step 5 repaint.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\038_comp_relight_passes\comp_relight.py -- --camera CAM_S02_vyasa_cu --out relight\S02
```
- `--key` and `--rim` are directions in camera space (x right, y up, z toward camera); the script turns them into
  world space for the Normal node. Default key comes from upper left, matching the dawn sun in the set.
- `--samples 32 --res 960x540` keeps it to a couple of minutes on the GTX 1650 (Cycles, denoised). No network, no paid
  service. Try `--camera CAM_S10_the_knots` for the two-shot.
- If the 5.x compositor node names differ, the script falls back between `CompositorNodeMixRGB` / `ShaderNodeMix`
  and Composite / Group Output; check the console line `[038] wrote`.

## What the result should look like
`relit.png` next to `beauty.png`: the same frame, but the shading is flatter and more designed: lit planes in warm
gold, turned-away planes in cool blue rather than brown-black, a thin warm rim on the edges facing the fire side, and
contact shadows kept from AO. With the Vyasa stand-in it reads as a painted value study; with a repainted hero it
should approach the bible's "painted 3D" look. Move `--key` to relight without re-rendering the 3D (only the comp
changes if you keep the passes in a multilayer EXR, the next step).
