Demonstrates a click-to-select rig picker (study 123, "Free Picker") on our Rigify hero rigs, for sai's hand polish of the S/A shots of the teaser (A01, A06 Arjuna/Karna) and later S1E01 cast rigs.

# 123 rig picker

The video shows a floating window of buttons, each one a saved bone selection, laid out like the body. This demo
rebuilds the same idea as a tiny Blender 5.x add-on script that knows our Rigify control names
(from `studio/tools/blender/hero_rig.py`), so it works on every hero rig without setup.

## Files
- `mb_picker.py` registers a sidebar tab **MB Picker** (View3D > N panel) in Pose Mode. Buttons are laid out
  head / arms / torso / legs, left and right mirrored. Click = select that group (Shift-click adds). Extra buttons:
  "Key selected" (inserts LocRotScale keys on the selected bones at the current frame), "Save set" (stores the current
  bone selection as a new named button in the rig's custom property `mb_picker_sets`, so it travels with the .blend).
- `picker_layout.json` the default layout (button label, row, column, bone names); edit to add buttons.

## Run on sai's PC
1. Open `C:\Users\dharm\MahabharatBuild\...\studio\cast\arjuna\model\rig\arjuna_hero_v4.blend` (or any hero rig).
2. Scripting workspace > open `youtube-study\demos\123_rig_picker\mb_picker.py` > Run Script.
3. Select the rig, enter Pose Mode, press N, open the **MB Picker** tab.

Headless check (no UI, just verifies every bone in the layout exists on a rig):
```
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\cast\arjuna\model\rig\arjuna_hero_v4.blend ^
  -P youtube-study\demos\123_rig_picker\mb_picker.py -- --check
```
It prints `OK <button>` or `MISSING <bone>` per button.

## What the result should look like
A side panel with about 20 buttons in a body shape (Head, Neck, Chest, Torso, Hips, Root; Arm FK/IK and Hand per
side; Leg FK/IK and Foot per side; Fingers L/R). Clicking "Arm FK L" selects `upper_arm_fk.L`, `forearm_fk.L`,
`hand_fk.L` in the viewport. Not tested here (no Blender in this container).
