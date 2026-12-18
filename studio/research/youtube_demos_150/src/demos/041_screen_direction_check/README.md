Demonstrates study 041's screen-direction lesson (he mirrored AI clips to keep hero and pursuers on one screen direction) as a free Blender layout check for S1E01 sc01 (all 12 hermitage cameras, Vyasa screen-left / Ganesha screen-right) and the teaser duel cameras, plus his credit-saving rules rewritten as our money-gate rules.

# 041 screen direction check (Acrylic, "Remaking a $39,000 Higgsfield Film with $100")

The video is an AI-video budget workflow (Seedance 2.0 inside the Acrylic agent): headless character sheets, 2K
stills, batches of three, 480p drafts upscaled only at the end, one side of a scene per generation, and fixing
problems in the edit (trim, mirror, cut on a music drop) before paying for another generation. We dropped AI video
for finals, so the demo takes the one craft rule that matters for our layout: keep screen direction consistent.
Our bible locks it (Arjuna and Krishna left facing right, Karna and Shalya right facing left). Mirroring is not an
option for us (asymmetric costumes, Ganesha's broken right tusk), so the check runs on the cameras instead.

## Files
- `screen_direction_check.py` Blender 5.x: projects a LEFT and a RIGHT subject through every `CAM_S*` camera and
  flags cameras that cross the line. Writes `screen_direction_report.md` next to the .blend.
- `budget_draft_rules.md` his seven credit-saving rules mapped to our money gates and folders.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\041_screen_direction_check\screen_direction_check.py
```
For the teaser duel, open the shot .blend and pass `--left arjuna_hero_v4 --right karna_hero_v4 --cams CAM_A`.
Free, takes seconds, saves nothing.

## What the result should look like
A table in the console and in `screen_direction_report.md`: one row per camera with Vyasa's and Ganesha's screen x.
Every two-shot (S03, S06, S07, S10) should show Vyasa x < Ganesha x and verdict `ok`; single-subject shots read
`ok (one off frame)` or `insert / one subject`. Any `CROSSED` row names a camera to move before step 2's animatic lock.
