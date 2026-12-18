Demonstrates study 132's previz discipline (camera beats written first, then a designed speed ramp) on our Blender layouts, targeting teaser A06 (the volley: draw, apex hold, release, flight) and S1E01 sc01 S01 (slow push-in).

# 132 previz beats and retime

## Files
- `beat_sheet_template.md` one table per shot: beat number, frame range, subject position in frame (thirds grid),
  camera height and lens, what accelerates or turns, hold length. Filled example rows for A06 and S01.
- `previz_retime.py` Blender 5.x. Takes a camera (or any animated object) and a ramp list
  `start-end:speed` (for example `1-30:1.0,31-44:0.35,45-52:2.5,53-96:1.0`), bakes the object's animation, then
  re-samples it on a new timeline so slow segments stretch and fast ones compress, and writes a new action
  `<name>_ramped`. The original action is kept; switch between them to compare. Prints the new shot length.

## Run on sai's PC
```
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" shots\A06_layout.blend -P youtube-study\demos\132_previz_beats\previz_retime.py -- ^
  --object CAM_A06 --ramp 1-30:1.0,31-44:0.35,45-52:2.5,53-96:1.0
```

## What the result should look like
The A06 camera holds almost still while Arjuna's draw peaks (about 0.35x), then snaps through the release (2.5x) and
settles into the arrow flight at normal speed; the shot gets a few frames longer at the apex and shorter at the snap.
Compare in the layout animatic before animation (step 2). Not tested here (no Blender in this container).
