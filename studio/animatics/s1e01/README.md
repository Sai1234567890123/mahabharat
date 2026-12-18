# S1E01 "The Scribe", scenes sc01-sc03: timed animatic

Grey-box animatic for all 60 shots of `studio/episodes/s1e01_the_scribe/sc01`-`sc03` (385 s, 24 fps), timed to each
shot's `dur`, with the dialogue lines from `dialogue_cues.md` burned in as subtitles at their In-Out times and a temp
soundtrack. Reads P3's files, never edits them.

- `build_animatic_s1e01.py`: builds everything below. CPU only, about a minute: `python3 studio/animatics/s1e01/build_animatic_s1e01.py --out <dir>`
- `timeline.json`, `timing_sheet.csv`, `timing_sheet.md`, `s1e01_animatic.edl` (CMX3600): the cut, committed.
- `s1e01_animatic.mp4` (640x360, H.264 + AAC) and `temp_sound.wav`: renders, kept out of git (bucket / project files).
- `blender_vse_assemble.py`: rebuilds the same edit in Blender 5.3's VSE from real per-shot renders (untested, no Blender here).

Staging: pinhole camera with each shot's lens, blockout cam/target where `shots.json` has them, otherwise a default
by shot type; `camera_move` is played over the shot. Cast are coloured capsule proxies, left-to-right per the screen
direction notes. Temp sound is our own numpy synthesis (drone, ambience, cut ticks, hummed voice placeholders): CC0,
no recorded or third-party audio.

Not done: no headless Blender render (Blender and the `bpy` package were not available in this session), so the
shots are a 2D-projected grey box, not the P3 blockout scenes.
