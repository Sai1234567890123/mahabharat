Demonstrates UniMate-style "two key poses + prompt -> in-between" (study 124) as a free export/import bridge for our Rigify hero rigs, aimed at the teaser bow-draw moves (A01 Arjuna draw, A06 volley) from `moves.py`.

# 124 UniMate in-between bridge

UniMate (open source, weights on Hugging Face) fills the motion between a start and an end pose from a text prompt,
on any skeleton. We already block in key poses (step 8), so the useful test is: give it OUR two key poses and compare
its in-between with our hand/scripted blocking. Nothing here runs a model; it only prepares and takes back data.

## Files
- `pose_bridge.py` Blender 5.x script, two modes:
  - `--export --start 1 --end 24 --out <dir>`: bakes the rig's DEF- (deform) bones over the frame range onto a plain
    copy armature, writes `<rig>_deform.bvh` (whole range), plus `start_pose.json` and `end_pose.json`
    (local rotations of every DEF bone at the start and end frame).
  - `--import <file.bvh> --frame 1`: imports a returned BVH, then retargets it onto the rig's FK controls by name
    (DEF-upper_arm.L -> upper_arm_fk.L and so on, table in the script) with Copy Rotation constraints, bakes, and
    removes the helper armature. The result goes into a new action `AI_inbetween_<name>` so nothing is overwritten.
- `prompts.md` short in-between prompts for our moves, written the way the project page phrases them.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\cast\arjuna\model\rig\arjuna_hero_v4.blend ^
  -P youtube-study\demos\124_unimate_inbetween\pose_bridge.py -- --export --start 1 --end 24 --out unimate\arjuna_draw
```
Then (only with sai's go, about $0.70 for one hour on an L4) run UniMate's in-betweening on the BVH/pose files, and:
```
"...\blender.exe" studio\cast\arjuna\model\rig\arjuna_hero_v4.blend -P youtube-study\demos\124_unimate_inbetween\pose_bridge.py -- --import unimate\arjuna_draw\result.bvh --frame 1
```

## What the result should look like
Export: a BVH of about 60 deform bones and two small JSON files. Import: the rig plays the AI in-between in a new
action; compare it side by side with the `moves.py` version. Licence: the presenters flag that UniMate's animal
data may include game animations, so any AI motion stays reference only and never goes into a release.
Not tested here (no Blender in this container).
