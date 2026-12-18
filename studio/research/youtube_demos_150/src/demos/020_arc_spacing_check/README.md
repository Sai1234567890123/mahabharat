Demonstrates the pro animator's polish checks from the video (track the head arc for kinks, keep spacing smooth so a move does not speed up and slow down by accident, feet under the hips on landings, a storytelling pose on the first and last frame) as an automatic Blender report on our moves library, for the teaser A06 volley (bow_draw, bow_release), dodge/block and S1E01 S03's rise-and-bow.

# 020 arc and spacing check (from study 020, Isto Inc. "10 Minutes vs. 10 Years of Animation")

In the video the 10-year animator spends most of her polish time on two things that are easy to measure: the head
arc ("an L shape happens right here") and uneven spacing (the 10-day animator's run "goes super fast, then slows
down, then speeds up"). She also points at feet kicked out wider than the hips on the landing. This script measures
all three on any animated rig, so blocked moves from `moves.py` can be checked before sai polishes them.

## Files
- `arc_spacing_check.py` Blender 5.x script. For a rig and a frame range it:
  1. samples world positions of chosen bones per frame (default head, hips/torso, both hands, both feet);
  2. arcs: flags frames where the path turns more than `--kink` degrees between two frames while the bone is moving
     (the L shape), ignoring contacts (speed under 2 cm/frame);
  3. spacing: flags frames where speed changes by more than `--jerk` x the running average (pops);
  4. balance: on frames where both feet are planted (low and still), flags hips more than `--balance` cm outside the
     line between the feet, seen from the front;
  5. draws each sampled path as a curve object (`ARC_<bone>`, coloured gold for OK and red dots at flagged frames) and
     writes `<out>_report.md` and `<out>_paths.csv`.
- `polish_checklist.md` the pro's notes turned into a check list for S and A shots.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b nla_demo\arjuna_nla.blend ^
  -P youtube-study\demos\020_arc_spacing_check\arc_spacing_check.py -- --frames 1,72 --out arcs\arjuna_draw_release
```
- `nla_demo\arjuna_nla.blend` comes from demo 012 (`nla_layer_fix.py --bake`); any animated hero file works.
- `--bones` takes Rigify names, e.g. `head,torso,hand_ik.L,hand_ik.R,foot_ik.L,foot_ik.R` (the default).
- Runs in seconds; add `--save` to keep the arc curves in a copy of the file. No network, no paid service.
  Not run in the study container (no Blender there).

## What the result should look like
`arcs\arjuna_draw_release_report.md`, e.g. "head: 1 kink at f41 (63 deg) - check the join between draw and release";
"hand_ik.R: speed pop at f43 (3.4x) - expected (release on ones)"; "balance: OK". In the saved file, gold curves trace
each bone's path through the move, with small red markers where a kink or pop was found.
