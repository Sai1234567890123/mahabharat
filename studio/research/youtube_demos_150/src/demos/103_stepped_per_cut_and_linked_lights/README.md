Demonstrates Trevor Carlee's LEGO-animation shortcuts on our S1E01 sc01 hermitage shots (S02 Vyasa close-up through S07 the condition): non-destructive twos with a Stepped F-curve modifier per camera cut, the root kept on ones when the camera moves, and per-character linked rim/key lights with the key's glossy moved off the face.

# 103 stepped per cut and linked lights

## Files
- `stepped_per_cut.py` reads `sc01/shots.json` (durations, `camera_move`), adds one Stepped modifier (step 2) per shot to
  every F-curve of the rig's action, offset to the shot's first frame so the twos re-phase at each cut, and leaves the
  `root`/`torso` curves on ones in shots where the camera moves (S01 push-in etc.). Adds a timeline marker per cut.
  Rebuilds its modifiers on every run; keys stay Bezier, so polish on ones is still possible (step 8: impacts on ones =
  just disable that shot's modifier, or delete it for a frame range).
- `linked_character_lights.py` dim blue world, then per character: blue rim light linked only to that character, gold
  key with specular 0, and a weaker specular-only gold copy off to the side (video 26:02-28:34).
- `shot_rules.md` the craft rules from the interview mapped to our shots.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b repo\world\hermitage\hermitage_set.blend -P youtube-study\demos\103_stepped_per_cut_and_linked_lights\stepped_per_cut.py ^
  -- --shots repo\studio\episodes\s1e01_the_scribe\sc01\shots.json --rig <Vyasa rig or stand-in armature> --save scratch\sc01_twos.blend
%B% -b scratch\sc01_twos.blend -P youtube-study\demos\103_stepped_per_cut_and_linked_lights\linked_character_lights.py ^
  -- --chars Vyasa_Standin,Ganesha_Standin --save scratch\sc01_twos_lit.blend
```
Expected: in the Graph Editor every curve shows one Stepped modifier per shot (S01 1-144, S02 145-264, ...); scrubbing
across a cut never shows a held pose from the previous shot. In S01 (push-in) the root glides on ones while limbs step.
Rendering S02 and S07 shows the blue rim only on the character it belongs to and no bright highlight block across the eyes.

## Not done here
Not run (no Blender here; needs an armature with an action). Shot frame ranges assume scene start frame 1 and 24 fps.
Our A06 scripts bake CONSTANT keys; this is an alternative to propose to L0, not a replacement made here.
