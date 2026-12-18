Demonstrates the camera and speed tricks from the "Heritage" interview (the world is a long strip built for the camera, the camera slides along a path curve that travels with the vehicle and ends in an orbit, speed sold by the world rushing past plus motion blur) as a chariot rig for S6E19 "The Wheel Formation" E19-05-04 (wide, 24mm, tracking alongside, then a speed ramp: Abhimanyu's chariot launches toward Drona's army).

# 086 chariot speed-cheat rig (from study 086, The VFX Process interview on "Heritage")

The director says his city was one very long road with a giant curve that "makes no sense" anywhere but through
the lens, because he wanted more speed than a real street allows, and that the camera simply slid along a curve
which moved with the car. For a chariot launch that is the cheapest way to get a speed ramp that reads: keep the
chariot still, scroll the world, and make speed one animated number.

## Files
- `chase_rig.py` Blender 5.x. Builds (or appends with `--chariot-blend` / `--chariot-object`) a chariot at the
  origin; a `TREADMILL` empty carrying a long red-earth strip and roadside dressing 4-20 m off the path (banners,
  wrecks, rocks: near objects sell speed); a far `ARMY_far` band that scrolls at a quarter rate for parallax; the
  speed curve keyed every frame, `--speed` m/s easing to `--speed x --ramp` at `--ramp-at` of the shot; a
  `CAM_path` Bezier parented to the chariot with the 24mm camera on Follow Path (holds alongside left, then
  slides back and round behind after the ramp), tracking a point between chariot and horses; a small chariot
  bounce; gold sun; motion blur on. Saves `E19_05_04_rig.blend`; `--render` writes every 4th frame at 960x540.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -P youtube-study\demos\086_chariot_speed_cheat_rig\chase_rig.py -- ^
  --out renders\e19_05_04_rig --speed 9 --ramp 2.6 --render
```
Seconds to build, a few minutes for the check frames on EEVEE. No network, no paid service. With a real chariot,
pass its blend and root object; the horses' run cycle and Abhimanyu come from the moves pipeline as usual.

## What the result should look like
Frames 1 to about 210: a steady side-on wide of the chariot and four horses on red earth, banners and wrecks
sliding past right to left, the army a dark band on the horizon. Then the world speeds up hard over under a
second, the near dressing turns to streaks, and the camera drifts back and round until it sits behind the
chariot looking toward the army, which now grows quickly. If the ramp feels like a cut, lower `--ramp` or the
tanh factor; if the camera swing beats the ramp, move the middle `offset_factor` key later.
