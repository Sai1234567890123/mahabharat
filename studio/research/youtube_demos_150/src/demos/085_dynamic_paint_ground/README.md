Demonstrates the video's Dynamic Paint tip (other objects act as brushes on a canvas: footprints, waves, collisions) on our battlefield ground: the rut and the sinking of Karna's left wheel for ep01 "Arjuna vs Karna" A16 (low wide, 18mm, the wheel half buried in cracked red earth) and the outward ground ripple under Krishna's foot press in A13.

# 085 dynamic paint ground (from study 085, blendereverything "Everything Blender can do in one video")

The video is a feature tour, so most of it is a checklist (see the study). The one feature we are not using yet
and that fits a story beat exactly is Dynamic Paint. A16 needs a wheel that cuts a groove and goes half under,
and A13 needs the earth to answer Krishna's foot. Sculpting those by hand per frame is slow and does not follow a
changed animation; a paint canvas re-bakes from whatever the wheel or the chariot floor does.

## Files
- `ground_paint.py` Blender 5.x, builds its own small scene (16 x 16 m ground, stand-in wheel or chariot floor,
  18mm low camera, gold sun behind, blue ambient).
  - `--shot A16`: canvas with an incremental DISPLACE surface (rut stays and deepens, clamped at 0.55 m) and a
    PAINT surface written to the colour layer `rut_wet`, which darkens the turned earth in the material. The wheel
    rolls in for 45% of the range, stops, then rocks and sinks 0.38 m (Karna heaving).
  - `--shot A13`: canvas with a WAVE surface; the chariot floor slab drops once near frame 24 and lifts, and the
    rings run outward and damp.
  Bakes the canvas, saves `<shot>_ground.blend`; `--render` writes a 960x540 EEVEE still every 20 frames.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -P youtube-study\demos\085_dynamic_paint_ground\ground_paint.py -- ^
  --shot A16 --out renders\a16_ground --render
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -P youtube-study\demos\085_dynamic_paint_ground\ground_paint.py -- ^
  --shot A13 --out renders\a13_ground --render
```
About a minute each on CPU at `--res 260`. No network, no paid service. For the real shot, swap the stand-in wheel
for the chariot's wheel object (give it the same brush settings) and the ground for the Kurukshetra kit ground
with enough subdivision near the wheel.

## What the result should look like
A16: a low view across red earth; a groove darker than the field runs from the left edge to the wheel, the wheel
sits half sunk in a pit with raised darker lips, wobbling slightly as it goes down. A13: the ground under the slab
dips, then two or three low rings spread out across the field and fade by about frame 100; the light of the rings
is added later in FX. If the rut looks faceted, raise `--res`; if A13's rings are too tall, lower `wave_factor`.
The horizon tilt of A16 stays in the layout camera, not here.
