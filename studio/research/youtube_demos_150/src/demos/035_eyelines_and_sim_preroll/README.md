Demonstrates two production habits from study 035 (Weta FX's supervisor on Avatar: The Way of Water) for S1E01 sc01: eyeline targets so every look in S01 to S11 lands at the right height (Vyasa looking up at Brahma in S03/S05, across to Ganesha in S06/S07, Ganesha down at the leaf in S08 to S10), and simulation pre-roll so the homa fire smoke, flames and any cloth are settled on frame 1.

# 035 eyelines and simulation pre-roll (from study 035, Corridor Crew "VFX Artists React to Avatar 2 CGi (ft. Weta FX)")

## Files
- `eyelines_and_preroll.py` (Blender 5.x):
  - adds an `EYELINES` collection (render-hidden): one target empty and one thin line per look per shot, from the
    looker's seated eye height to the target, with the up/down angle stored on the empty (`pitch_deg`) and printed;
  - with `--rig <armature>`, puts a Damped Track guide (influence 0) on the head bone per shot, for the animator to key;
  - moves the start of every cloth, soft body, particle, fluid and Geometry Nodes simulation cache to
    `frame_start - 48`.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\035_eyelines_and_sim_preroll\eyelines_and_preroll.py -- --save world\hermitage\hermitage_set_eyelines.blend
```
Free; seconds. Open the saved copy and look through `CAM_S03_brahma_appears`: the thin line from Vyasa's
eyes should rise steeply to Brahma's seat; through `CAM_S07_the_condition` the two lines should cross the frame
without breaking the 180-degree line.

## What the result should look like
Console lines like `S03: vyasa -> brahma pitch +28.1 deg` and `S08: ganesha -> leaf pitch -60.6 deg`. Those numbers go
straight onto the S03/S08 animation notes (eyes take about a third, head the rest). The smoke on frame 1 of S01 should
already be rising instead of starting from the altar.
