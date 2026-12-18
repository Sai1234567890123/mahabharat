Demonstrates three ideas from CGDive's "Rigging isn't Scary" level 3 (driven corrective shape keys, a range-of-motion test action for weight painting, and a few face control bones that drive many shape keys) on our Rigify hero rigs, targeting the teaser hero Arjuna and S1E01 sc01 S02 (Vyasa close-up, speaking).

# 148 correctives and face controls (from study 148, CGDive)

Our heroes are already rigged by `studio/tools/blender/hero_rig.py` (Rigify, DEF- bones, distance weights) and
their faces move by shape keys from `face_rig.py` (smile_L/R, frown, blink_L/R, brow_up, brow_angry, brow_sad,
jaw_open, mouth_wide, mouth_round, mouth_press). The course fills three gaps we have:
1. **Correctives** (ch10): elbow and knee lose volume at full bend. A shape key on the body, driven by the bend angle
   of the DEF forearm/shin bone, fixes it without touching weights.
2. **ROM action** (ch6): weight painting is judged on a fixed set of extreme poses on known frames, not on the rest pose.
3. **Face controls** (ch11): a handful of small bones near the face, each moved on one axis, drive pairs of keys
   (corner up = smile, corner down = frown; brow bone up/down = brow_up/brow_sad) so animators never touch sliders.

## Files
- `correctives_face_controls.py` Blender 5.x, runs headless:
  - `--stage rom`   adds action `ROM_test` (frames 1-80: arms up/forward, elbows 140 degrees, knees 120 degrees,
    spine twist, head turn), each pose held 10 frames, so you scrub and paint.
  - `--stage correctives` adds empty shape keys `fix_elbow_L/R`, `fix_knee_L/R` on the body with drivers
    (transform channel, local space, swing-twist rotation of `DEF-forearm.*` / `DEF-shin.*`, mapped 0 at 90 degrees to 1 at
    140 degrees). The keys are empty: sculpt them at frame 30 / 50 of `ROM_test` (see below).
  - `--stage face` adds bones `CTL-mouth_corner.L/R`, `CTL-brow.L/R`, `CTL-jaw` parented to the head, in a bone
    collection `Face controls`, and drivers from their local Z/Y location to the face_rig keys.
- `sculpt_correctives.md` the 10-minute manual part.

## Run on sai's PC
```powershell
cd C:\Users\dharm\MahabharatBuild\cast\arjuna
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" arjuna_hero_v4.blend -b -P correctives_face_controls.py -- --stage rom --stage correctives --stage face --save arjuna_hero_v4_d148.blend
```
Never overwrites the input (folder law 1); `--save` must be a new name.

## Expected result
In `arjuna_hero_v4_d148.blend`: the Action editor has `ROM_test`; the body has four new shape keys whose value
rises as you bend an elbow or knee past 90 degrees (driver editor shows them as valid, no red underline); five small
circle widgets float in front of the face, and moving `CTL-mouth_corner.L` up 1 cm reads as a full left smile.
