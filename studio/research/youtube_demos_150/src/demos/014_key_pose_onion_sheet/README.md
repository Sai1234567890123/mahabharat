Demonstrates the video's "key poses first, check with onion skin, then inbetween" habit in 3D: a Blender script that ghosts a hero rig's key poses into one onion-skin still plus a key-pose strip, so a blocked move can be judged before any inbetweens; targets S1E01 sc01 S03 (Vyasa rises and bows) and S09 (tusk snap), and any moves.py clip.

# 014 key-pose onion sheet (from study 014, Shrimpy "I Learned ANIMATION in 1 WEEK")

The video's lessons that carry over to our pipeline are workflow, not tools: draw the keys first, look at them
with onion skin, film yourself doing the move when the keys feel off, storyboard with notes, then inbetween,
then line, then flat colour in three tones (base, highlight, shadow). Blender has no onion skin for meshes, so
this script makes one: it bakes the evaluated mesh at chosen frames into see-through ghost copies.

## Files
- `onion_sheet.py` Blender 5.x script. For a rigged mesh and a list of key frames it:
  1. copies the evaluated (posed) mesh at each key frame into a `ONION` collection, tinted from blue (early)
     to gold (late) and faded (current key opaque), as Clip Studio's onion skin does;
  2. renders `<out>_onion.png` from the scene camera (or `--camera CAM_S03`) with all ghosts at once;
  3. renders `<out>_keys.png`, a strip with one tile per key pose, left to right in key order (tile files keep the frame number);
  4. deletes the ghosts again unless `--keep`.
- `timing_chart_S03_S09.md` key / breakdown / inbetween plan on twos for the two shots, with the video's
  self-reference and three-tone rules.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\episodes\s1e01_the_scribe\sc01\layout\layout_sc01.blend ^
  -P youtube-study\demos\014_key_pose_onion_sheet\onion_sheet.py -- --mesh <Vyasa proxy name> --keys 1,25,49,73,97,121 ^
  --camera LAY_S03_<panel> --out onion\S03
```
- `layout_sc01.blend` is written by `sc01/layout_sc01.py --save` (git-ignored); its proxies and `LAY_<id>_<panel>`
  cameras are listed in `sc01/layout.md`. Ghosts work on animated proxies (object motion) and on skinned rigs alike.
- Any .blend with an animated rig works, e.g. a `moves_demo.py` scene with `--mesh <arjuna mesh> --keys 1,13,25,37`.
- No network, no paid service. Not run in the study container (no Blender there).

## What the result should look like
`S03_onion.png`: one frame of the hermitage with five see-through Vyasa ghosts going blue to gold from seated to
bowing, the last key solid. Read the arc: if the head path wobbles or two ghosts overlap almost exactly, a key is
missing or wasted. `S03_keys.png`: six 320x180 tiles side by side, each one key pose in key order.
