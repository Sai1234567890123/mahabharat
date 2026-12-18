Demonstrates the video's "lights going out one pair at a time down a tunnel" dread beat and its other quiet-suspense devices, rebuilt for S2E06 "The House of Lac" tunnel shots E06-05-03 (the miner digs, 24mm push) and E06-08-01 (the family crawls out under the burning house, 28mm push).

# 076 tunnel dread lamps (from study 076, Wifies "Searching For A World That Doesn't Exist")

The video is a Minecraft found-footage mystery (33.6M views). Its fear comes from the set, not from a monster:
torch pairs vanishing at the far end of a tunnel (7:14), footsteps that stop a beat too late (14:34), long
stretches with music and no voice-over, and clues hidden at the frame edges that pay off much later. The House of
Lac has the same shape: the brothers know they are watched by Purochana, dig in secret, and escape through a
tunnel while the house burns overhead.

## Files
- `tunnel_dread.py` Blender 5.x. Builds a 30 m earthen tunnel blockout (low arch, plank-shored), 8 pairs of clay
  diya lamps in wall niches, and keys them to go out pair by pair from far to near (frames 24-168, one pair every
  18 frames), while a warm fire-glow area light over the entry end pulses (the house burning above) and dust
  falls. Camera: 28mm slow push at crawl height (0.6 m), as in E06-08-01. Renders 960x540 EEVEE frames or a still.
- `suspense_beats.md` the video's suspense devices mapped to S2E06 scenes and shots, with what to plant where.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P youtube-study\demos\076_tunnel_dread_lamps\tunnel_dread.py -- --out renders\e06_08_01_test --still 120
```
Leave out `--still` for all 192 frames (8 s at 24 fps). `--save` also writes `tunnel_dread.blend`. No network, no paid
service. Ground texture: if `AM-Ground068` (ambientCG, CC0, already in the catalogue) is found at `--ground <png>` it
is used, otherwise a flat earth colour.

## What the result should look like
A low earthen tunnel lit by two rows of small warm flames, the far pairs going dark one after another so the
darkness walks toward the camera; the entry end behind the camera flickers orange from above; fine dust drifts
in the lamp light. Shadows lean blue (`#3E5A86`) per the bible.
