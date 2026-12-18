Demonstrates the video's cheap battle-atmosphere layers (study 127) as one Blender script for our Kurukshetra shots, first target the teaser A06 arrow volley (grade S), then the `KRK_CAM_Battle` wide.

# 127 battle atmosphere

## Files
- `battle_atmosphere.py` Blender 5.x. Opens or works on the current shot .blend and adds, each in its own `ATMOS_*`
  collection so re-running replaces only its own objects:
  1. **March**: every armature whose name matches `--soldiers` (default `soldier`) gets its action made cyclic
     (Cycles F-modifier) and is parented to one `ATMOS_march` empty that moves `--march` metres over the shot.
  2. **Camera noise**: Noise F-modifiers (small, fixed seed) on the scene camera's location and rotation.
  3. **Haze**: a box volume around the field, Principled Volume, low density, dust colour warm in the key and a faint
     blue emission for the shadow side (bible: gold key, blue shadow).
  4. **Embers and dust**: a volume-emitting particle system rendering tiny emissive icospheres, no gravity.
  5. **Impacts**: for each frame in `--hits`, a point light keyed 0 -> peak -> 0 over 4 frames at an impact point,
     and an FX card (image sequence plane, or a placeholder ring) starting on that frame.
- `hits_A06.json` example impact list (frame, x, y) for the volley.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b shots\A06_volley_v3.blend -P youtube-study\demos\127_battle_atmosphere\battle_atmosphere.py -- ^
  --hits youtube-study\demos\127_battle_atmosphere\hits_A06.json --march 6 --fx C:\Users\dharm\MahabharatBuild\fx\dust_burst\ ^
  --save shots\A06_volley_v3_atmos.blend
```
`--fx` is a folder of PNG frames (our own step 9 dust burst); without it a flat emissive ring is used. The input file
is never overwritten.

## What the result should look like
The foreground soldiers run in place but advance as a block; the camera drifts like hand-held; the far army softens into
warm haze with blue in the shadows; embers float; each arrow hit flashes gold light on the ground for 4 frames and a dust
card blooms there. Nothing graphic. Not tested here (no Blender in this container).
