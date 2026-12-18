Demonstrates study 120's "describe the camera move to Claude, let it build the Blender scene and camera" method as a draft Claude skill plus its example output for S1E01 sc01 S01 (slow push-in on the hermitage at dawn).

# 120 camera brief to Blender (from Dan Kieft, "Seedance + Blender Unlocks Advanced AI Filmmaking")

The video connects Claude to Blender with the Blender Lab MCP add-on, gives it a start frame and a camera brief,
and gets a blockout scene with an animated camera; that render then locks the camera in Seedance. We drop the
Seedance part (AI video rejected) and keep the first half: Claude writes the camera move as a script on our own
set, which a reviewer can re-run and re-time.

## Files
- `SKILL.md`: draft Claude skill: shot card + set camera -> one smooth camera script (rules: start from the locked
  camera, constant speed, hold on dialogue, no new figures, 480x270 draft).
- `camera_move.py`: what the skill should output, written by hand for S01.

## Run on sai's PC
```
blender -b C:\Users\dharm\MahabharatBuild\hermitage\hermitage_set.blend -P camera_move.py -- --draft
```
Or open Blender, start the MCP add-on (Preferences > Add-ons > MCP, localhost 9876; allow network access in
Preferences > System) and ask Claude to run the file. Expect 145 frames of a steady push from the dawn wide
toward Vyasa at the altar. Not run here (no Blender in this container). The skill would go to L0 to place in
`.claude/` if sai wants it.
