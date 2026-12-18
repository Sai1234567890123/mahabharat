Demonstrates the video's main lesson (lighting, not more modelling, turns a "wax figure" into a finished model) as a one-command bible light rig for our hero rigs, rendering before/after stills; targets the S1E01 sc01 S02 Vyasa close-up look and any hero turntable.

# 008 look-dev light rig (from study 008)

## Files
- `lookdev_light_rig.py` Blender 5.x. Opens a hero rig .blend, renders one still with whatever light is there
  ("before"), then removes nothing but hides existing lights, adds the bible rig and renders "after":
  - key: sun, `#FFC27A`, low (18 degrees elevation), from camera-left front
  - fill: large area light, `#3E5A86`, opposite side, 0.25x key
  - rim: spot from behind, pale gold `#FFE9A8`, separates silhouette from background
  - world: ambient `#7F93B8` at low strength
  Also writes a 4-frame turntable (0, 90, 180, 270 degrees) so shadows can be judged from all sides.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\cast\arjuna\model\rig\arjuna_hero_v4.blend ^
  -P youtube-study\demos\008_lookdev_light_rig\lookdev_light_rig.py -- --out lookdev\arjuna_v4 --height 1.8
```
`--target` picks the object to frame (default: the largest mesh). Nothing is saved back into the rig file.

## What the result should look like
`before.png` (whatever the rig file had, often flat) next to `after.png`: warm gold light on the face side,
blue-leaning shadows, a thin pale-gold rim on the shoulders and head; `turn_000.png` ... `turn_270.png`.
If shadows look brown or black instead of blue, raise the fill or the world strength.
