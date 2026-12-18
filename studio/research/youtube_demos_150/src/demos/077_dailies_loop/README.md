Demonstrates the studio "dailies" loop from the video (publish a quick version movie, review next morning, log notes, re-version) as a free one-person setup in Blender, for the S1E01 sc01 layout (`layout_sc01.blend`, shots S01-S12, starting with S09 the tusk snap, grade S).

# 077 dailies loop (from study 077, Crafthive "So You Want To Be An Animator?")

The video's day of an animator: take a task, thumbnail and film reference of yourself, block, publish a quick
movie, show it at dailies, address notes, version up. sai is the supervisor and Claude crew agents are the
department, so the loop needs: one command per shot that makes a numbered, burned-in movie, and one log the review
writes into.

## Files
- `dailies.py` Blender 5.x. Opens the sc01 layout file, finds the shot's timeline marker and camera
  (`LAY_<id>_<panel>`, made by `studio/episodes/s1e01_the_scribe/sc01/layout_sc01.py`), renders that frame range
  with Workbench (fast, no GPU needed) at 640x268 to `dailies/<shot>/<shot>_v###.mp4` with a burn-in (shot, version,
  frame, date, note), picks the next free version number, and appends a row to `dailies/dailies_log.md`.
- `reference_shoot.md` a 10-minute phone reference checklist (pipeline step 8: "phone video of sai's own body")
  for the S and A shots of sc01, from the video's "film yourself acting it out" step.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\episodes\s1e01_the_scribe\sc01\layout\layout_sc01.blend ^
  -P youtube-study\demos\077_dailies_loop\dailies.py -- --shot S09 --note "blocking: tusk snap on 2s, hold 6f"
```
Then open `dailies\dailies_log.md`, write notes under the new row, and run again for v002. If the layout file was not
saved, first run `layout_sc01.py -- --save`. No network, no paid service. About 10 s per shot.

## What the result should look like
`dailies/S09/S09_v001.mp4`: 6 s, grey Workbench proxies, a stamp strip with `S09 v001 | frame 1153 | 2026-12-13 |
blocking: tusk snap on 2s, hold 6f`; `dailies_log.md` gains `| S09 | v001 | date | note | notes: | status: review |`.
