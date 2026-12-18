Demonstrates four of the 12 principles as a scripted Blender pass on our hero rig actions (slow in/out, overlap, twinning, timing on twos with impacts on ones), targeting the S1E01 sc01 S09 tusk snap and any shot blocked with anim_lib.py / moves.py.

# 009 principles pass (from study 009, Alan Becker's 12 principles)

## Files
- `principles_pass.py` Blender 5.x, works on the active action of every armature in the file.
  - `--report` writes `principles_report.csv`: linear keys per bone (no slow in/out), twinning score for each
    .L/.R pair (how alike their rotation curves are, mirrored), keys that land on odd frames outside `--ones`.
  - `--overlap N` delays child bones in the arm, finger, spine-to-head and named cloth chains by N frames per
    chain level (elbow leads, then forearm, then hand), so tips catch up last.
  - `--twos` sets all keys to CONSTANT and bakes every 2nd frame, except frames inside `--ones a-b,c-d`, which are
    baked on every frame (releases and impacts on ones, step 8 of `studio/pipeline.md`).
  - Saves to `<file>_principles.blend` next to the input; never overwrites the original.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
:: report only
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b shots\s1e01\sc01_S09.blend ^
  -P youtube-study\demos\009_principles_pass\principles_pass.py -- --report --out reports\S09
:: overlap + twos with the snap (frames 60-66) on ones
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b shots\s1e01\sc01_S09.blend ^
  -P youtube-study\demos\009_principles_pass\principles_pass.py -- --overlap 2 --twos --ones 60-66 --out reports\S09
```
(`shots\s1e01\sc01_S09.blend` stands for whichever file holds the blocked S09; any rig made with `anim_lib.Hero` works.)

## What the result should look like
Report: a few rows like `upper_arm_fk.L/upper_arm_fk.R, twinning 0.93` (above 0.85 means the arms mirror each
other: offset one by 2 to 4 frames or change its pose). After `--overlap 2 --twos`, playback shows hands and
fingers trailing the forearm by a frame or two, the body stepping on twos, and the snap moving every frame.
