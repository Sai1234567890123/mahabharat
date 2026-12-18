Demonstrates the useful half of study 128 (varied, live-looking crowd locomotion) without AI: a Blender script that gives the nearest Kurukshetra soldiers staggered, varied motion loops, for the teaser A06 volley background and the `KRK_CAM_Battle` wide.

# 128 crowd motion variety

MotionBricks predicts locomotion live for a game character. For our fixed shots, the problem it would solve is "the
front ranks all move in lock-step or not at all". This script fixes that with what we already have: a few looped clips
(Mixamo, listed in `studio/refs/asset-catalogue/mixamo_clips.csv`) handed out to many soldier rigs with random offsets.

## Files
- `crowd_variety.py` Blender 5.x. For every armature whose name contains `--match` (default `soldier`):
  picks one of the actions named in `--clips` (weighted), adds it as an NLA strip with a random start offset,
  speed 0.85 to 1.15 (strip scale), optional mirror (a second strip with the action's `.mirror` copy if present),
  repeat to cover the shot, and a 2 to 6 frame blend-in. Seeded, so re-runs are identical. Writes `crowd_variety.csv`
  (rig, clip, offset, speed) next to the .blend.
- Hold rule built in: rigs within `--still` metres of the camera get the idle clip only, so nothing busy crosses the
  heroes in the foreground.

## Run on sai's PC
```
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b shots\A06_volley_v3.blend -P youtube-study\demos\128_crowd_motion_variety\crowd_variety.py -- ^
  --clips march:3,idle_shift:2,shield_ready:1 --seed 21 --save shots\A06_volley_v3_crowd.blend
```

## What the result should look like
In the background ranks behind the heroes, soldiers move with no two neighbours in sync: some shifting weight, some
marching on the spot at slightly different speeds, a few readying shields. Render time barely changes (same rigs).
Not tested here (no Blender in this container).
