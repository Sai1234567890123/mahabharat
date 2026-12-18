Demonstrates the video's Grease Pencil habits (lines / fill / shadow layers, shadow masked by fill, Use Lights off, keys on twos) by building two step-9 library FX procedurally: the S1E01 sc01 S09 two-frame white-gold impact flash and a dust-burst ring on twos.

# 010 Grease Pencil FX on twos (from study 010)

## Files
- `gp_fx_on_twos.py` Blender 5.x (Grease Pencil v3 API). Adds two GP objects at the world origin facing the
  camera (-Y):
  - `FX_S09_impact` 2-frame starburst on ones: frame 1 white-gold (`#FFF1C2` fill, `#FFB02E` lines), frame 2 the
    inverted black/gold "two-tone impact frame", frame 3 empty.
  - `FX_dust_burst` ring of 9 puffs that expands and fades over 16 frames, drawn on twos (a new drawing every
    2 frames), in warm earth `#B8743C` with a darker SHADOW layer masked by the FILL layer.
  Each object has layers LINES, FILL, SHADOW (SHADOW masked by FILL), Use Lights off on all layers, onion skin
  red before / green after as in the video. Saves `gp_fx_library.blend`.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P youtube-study\demos\010_gp_fx_on_twos\gp_fx_on_twos.py -- --out fx\gp_fx_library.blend
```
Open the saved file and append the two objects into the S09 shot (File > Append > Object). Place the impact at
the tusk, scale to taste; the dust ring goes at Ganesha's feet if the snap kicks up dust.

## What the result should look like
Scrubbing frames 1 to 3: a hard white-gold star, then the same star inverted black on gold, then nothing.
Frames 1 to 16 of the dust: nine rounded puffs spread outward, holding each drawing two frames, getting larger and
more transparent; the darker lower half of each puff never spills outside its fill.
If the script stops on an API name, the v3 Python API changed between 4.3 and 5.x: the comments mark each call.
