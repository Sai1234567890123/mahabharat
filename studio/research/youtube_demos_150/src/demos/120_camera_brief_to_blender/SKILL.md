---
name: shot-camera-from-brief
description: Turn one S1E01 shot card (camera line + one action + duration) into a Blender 5.x Python script that keys a single smooth camera move on the hermitage set, ready to run headless or through the Blender MCP add-on. Use when a shot's camera move is hard to describe in words.
---

# Shot camera from brief (draft skill, from study 120)

Input: a row from `studio/episodes/s1e01_the_scribe/sc01/shots.md` and the matching camera in `sc01/set_cameras.md`.
Output: one Python file `cam_<shot>.py` in the style of `camera_move.py` (this folder).

Rules
1. Start the camera from the locked camera in `set_cameras.md` (location, target, lens). Never invent a new set.
2. One continuous move per shot. Linear interpolation unless the card says "ease"; the video's brief asks for
   "same speed throughout, no jitters", so default to constant speed.
3. If the shot has dialogue (Sound column names VO), add a HOLD segment covering the line, so the camera does not
   leave the speaker mid-line (the video's dialogue problem at 8:32).
4. Object anchors only: no character meshes are created; stand-ins come from the layout file.
5. Duration in frames = seconds x 24. Write the plan as a KEYS list at the top so a human can read it.
6. Render a 480x270 draft by default; never start a paid render or upload anything.
7. Print the KEYS table at the end so the run log shows what was built.

Through MCP (sai's PC, Blender open, MCP add-on started on localhost:9876): paste the script body as one
`execute_blender_code` call. Headless: `blender -b <set.blend> -P cam_<shot>.py -- --draft`.
