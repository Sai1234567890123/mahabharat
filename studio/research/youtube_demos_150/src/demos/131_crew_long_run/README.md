Demonstrates the lessons of study 131 (a week-long lead-plus-helpers Claude run) as a draft long-run protocol and a Blender round-snapshot script for our crew, aimed first at the S1E01 sc01 layout and rig rounds and the teaser A06 shot rounds.

# 131 crew long-run protocol

## Files
- `long_run_protocol.md` a one-page draft for L0: how a lead agent splits a long job, what each round must
  leave behind (snapshot, check image, checked/not-checked list), when to stop, and the rig rule.
- `round_snapshot.py` Blender 5.x. Run at the end of a round inside an open .blend:
  saves `<name>_r###.blend` (next free number) as a copy next to the file, renders a 960x540 EEVEE check from the
  scene camera (or `--turntable` for 8 views around the active armature), and appends one line to `ROUNDS.md`
  (round, time, file, check image, note).

## Run on sai's PC
```
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b shots\A06_volley_v3.blend -P youtube-study\demos\131_crew_long_run\round_snapshot.py -- ^
  --note "haze density 0.012, embers 600" 
"...\blender.exe" -b studio\cast\arjuna\model\rig\arjuna_hero_v4.blend -P youtube-study\demos\131_crew_long_run\round_snapshot.py -- ^
  --turntable --note "armpit weights smoothed"
```

## What the result should look like
Next to the .blend: `A06_volley_v3_r001.blend`, `A06_volley_v3_r001_check.png` (or an 8-tile turntable sheet), and
`ROUNDS.md` with one line per round, so any round can be reopened and every claim has an image. Never overwrites the
working file. Not tested here (no Blender in this container).
