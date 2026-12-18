Demonstrates study 117's "animate a small exercise every day" habit as a 30-day Grease Pencil drill list aimed at S1E01 hand-drawn beats (S01 ghee drop, S08 stylus, S09 tusk snap, S03 uttariya, S11 flame).

# 117 daily drill in Grease Pencil (from tengkuraup, "I make animation every day for 100 days")

The video is a wordless montage of 100 daily Krita exercises: weight studies, walks, sword lunges, cloth
follow-through, FX bursts, eyes. The method is the habit plus a clear progression from mechanics (weight, timing)
to body mechanics to secondary motion and FX.

## Files
- `drill_scene.py`: builds a practice .blend for one drill: locked GUIDE layer (a timing ladder on twos or a pose
  box), empty ROUGH and CLEAN layers, onion skin, front camera.
- `drills.md`: 30 days of drills, each tied to a shot in `studio/episodes/s1e01_the_scribe/sc01/shots.md`.

## Run on sai's PC
```
blender -b -P drill_scene.py -- --drill d03_tusk_snap --out C:\Users\dharm\MahabharatBuild\drills\d03.blend
```
Open the file, draw on ROUGH with onion skin, then ink on CLEAN. Expect a 12-frame scene with a red ladder whose
ticks open up toward the bottom. Not run here (no Blender in this container).
