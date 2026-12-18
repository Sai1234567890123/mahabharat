Demonstrates a product-shot camera rig (control empty + focus empty + eased key "hops") and a wave-texture gobo on an area light, applied to S1E01 sc01 S08 `writing_speed` (macro insert on the palm leaf and stylus, 85mm, tracking along the line).

Source: study 023 (Kunal Sharma, "Learn Blender Product Animation in 30 Minutes"). His controller ad uses exactly the parts S08 needs: the camera is parented to an empty so one object scales, rotates and moves the shot; a second empty is the depth-of-field target and is keyed with the camera; an area light carries a wave texture with low spread to throw soft streaks that slide across the object.

## Files
- `insert_cam_rig.py`: builds `RIG_S08_CTRL`, `CAM_S08_rig` (85mm, DOF on, f/2.8), `RIG_S08_FOCUS`, and `LGT_S08_gobo` (area light, wave texture gobo, gold key colour). Keys a 120-frame (5 s at 24 fps) track along the leaf with a hold-then-ease at each written word, and the focus empty following the stylus tip.
- Nothing else; settings live at the top of the script.

## Run (sai's PC, Blender 5.x, free)
```powershell
cd C:\Users\dharm\MahabharatBuild
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" world\hermitage\hermitage_set.blend -P youtube-study\demos\023_insert_cam_rig_gobo\insert_cam_rig.py
```
Opens the set with the rig added (not saved). Look through `CAM_S08_rig` and compare with `CAM_S08_writing_speed`. Save as a copy if it reads better; the layout file stays the owner of shot cameras (`sc01/layout_sc01.py`).

Positions come from `sc01/set_cameras.md`: scribe board at (0.96, -0.24, 0.03), set camera at (0.66, -0.72, 0.42) aimed at (0.98, -0.22, 0.055). The leaf line direction (+X) is a guess; set `LINE_DIR` if the strip runs the other way.

Look rules kept: key light gold (0.86, 0.62, 0.25), the gobo stays soft (spread 25 to 40 degrees) so it reads as banyan dappling, not a hard pattern. Not run here (no Blender on the study machine); syntax-checked only.
