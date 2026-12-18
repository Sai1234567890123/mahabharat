Demonstrates two habits from the video's solo-filmmaker interview in our pipeline: (1) a phone video of yourself acting the beat, loaded in Blender beside the rig and traced pose for pose (he copied his own eyebrows beat for beat), and (2) a "three strikes" shot tracker with a ranked fix list, so S1E01 sc01 gets from first to last shot instead of looping on early shots; targets sc01 S02 (Vyasa opens his eyes) and S10 (Vyasa's quiet smile) and the whole sc01 list.

# 021 phone reference + three-strikes tracker (from study 021, The VFX Process podcast with Dave Brain)

Dave is a hospital administrator making a 20 to 25 minute Blender film alone in his spare time. His working rules:
start now; a three-strikes limit per shot; make the beginning and end first so the middle has a target; show cuts
to non-filmmakers (his 9-year-old is his best critic); keep a ranked fix list (must fix / would like / don't know how
yet / only visible on a big screen); clean folders and an off-site backup; and for acting, film yourself on a phone,
put the video next to the character in Blender and copy it beat for beat.

## Files
- `phone_ref_plane.py` Blender 5.x script. Loads a phone video as a movie-texture image plane parented to the shot
  camera (corner picture-in-picture, never rendered) or standing beside the rig, synced to the timeline with
  `--offset` frames and `--speed`; sets the scene to 24 fps and marks every `--every` frame of the clip with a
  timeline marker `REF_nn` so key poses can be matched; the plane is `hide_render` so it never reaches a final frame.
- `make_tracker.py` plain Python (no Blender). Reads `sc01/shots.json` and writes `sc01_tracker.csv`: shot, grade,
  duration, status (todo / blocked / animated / lit / final), strikes (0 to 3), last_review, fix_priority
  (must / nice / unknown / bigscreen), notes. Existing CSV values are kept when re-run.
- `review_rules.md` his rules in our words: three strikes, beginning and end first, non-filmmaker reviews.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" layout\sc01_layout.blend ^
  -P youtube-study\demos\021_phone_ref_and_tracker\phone_ref_plane.py -- --video phone\S02_eyes_open.mp4 ^
  --camera LAY_S02_<panel> --mode corner --offset 0 --every 6
python youtube-study\demos\021_phone_ref_and_tracker\make_tracker.py studio\episodes\s1e01_the_scribe\sc01\shots.json sc01_tracker.csv
```
- `phone_ref_plane.py` is meant for the UI (open the file, run, then pose along); it also works with `-b` to save a copy.
- Phone videos are sai's own reference and stay out of git and out of any model input (house rule).
- `phone_ref_plane.py` was not run here (no Blender in the study container). `make_tracker.py` was run here on
  `sc01/shots.json` and produced the 12-row CSV described below. No network, no paid service.

## What the result should look like
In the S02 camera view, sai's phone clip plays in the top-right corner, in sync with the timeline, with markers
REF_01, REF_02 ... every 6 frames. `sc01_tracker.csv` opens in a spreadsheet with 12 rows (S01 to S12), grades
filled from shots.json and status "todo", ready for the three-strikes counts.
