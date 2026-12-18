Demonstrates the video's non-destructive NLA workflow (base layer pushed down, Combine fix layer, stitched clips with blend-in, Decimate clean-up) on our Arjuna hero rig, for the teaser A06 volley (bow_draw then bow_release) and any future mocap or library move.

# 012 NLA layer fix (from study 012, Covingsworth "Hollywood-level animations in Blender")

The video never edits the mocap keys. It pushes the clip down into the NLA, adds a new layer set to **Combine**,
and keys only the correction: hold key, offset key, hold key back. Two clips are stitched with a root-bone offset key
and a few frames of **Blend In**. Glitches in mocap curves get **Decimate** over the bad frames.
Our moves library (`studio/tools/blender/moves.py`) bakes keys straight into one action, so every fix today means
re-running the move. This script gives us the video's layered fix on top of those baked moves.

## Files
- `nla_layer_fix.py` Blender 5.x script. On a hero rig it:
  1. bakes two library moves (`bow_draw`, `bow_release`) into two actions, if `--bake` is given; otherwise uses
     the actions named by `--clips`;
  2. puts each action on its own NLA track as a strip, the second starting at the stitch frame with `--blend`
     frames of blend-in, extrapolation Nothing (the video's fix for "first clip not playing");
  3. adds a `FIX` track in Combine mode with a 4-key correction on one bone (default: lift the bow hand 6 cm
     and turn it 8 degrees in frames 20 to 40, back to zero by 48): hold, offset, offset, hold;
  4. optionally decimates the F-curves of chosen bones between two frames (`--decimate hand_fk.R:30:44`);
  5. renders a 96-frame EEVEE playblast-style PNG sequence if `--render` is given, and saves a copy of the .blend.
- `fix_layer_checklist.md` a one-page rule card for sai's polish pass on S and A shots.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\cast\arjuna\model\rig\arjuna_hero_v4.blend ^
  -P youtube-study\demos\012_nla_layer_fix\nla_layer_fix.py -- --bake --stitch 40 --blend 6 ^
  --fix-bone hand_ik.L --fix-loc 0,0,0.06 --fix-rot 0,0,8 --fix-frames 20,24,40,48 --out nla_demo\arjuna
```
- `--bake` needs `studio/tools/blender` on the path (the script adds it from `--tools`, default
  `C:\Users\dharm\MahabharatBuild\studio\tools\blender`).
- If the rig has no `hand_ik.L` (FK only), use `--fix-bone hand_fk.L`.
- No network, no paid service. Not run in the study container (no Blender there).

## What the result should look like
`nla_demo\arjuna_nla.blend` opens with three NLA tracks on the rig: `CLIP_bow_draw`, `CLIP_bow_release` (starting
at frame 40, 6 frames blend-in) and `FIX` (Combine, orange). Muting `FIX` shows the original move; un-muting shows
the bow hand lifted through the draw with no change to the baked keys. With `--render`, `arjuna_####.png` shows the
draw flowing into the release without a pop at frame 40.
