Demonstrates the video's cheap muscle simulation (cloth-simmed muscle shapes driving the body through a masked Surface Deform) on our Rigify hero rigs, aimed at teaser shots A04 and A19 (Arjuna's draw: biceps and chest) and later Bhima, Ghatotkacha and Hidimba; plus a 1 h / 10 h / 100 h effort card tied to our S/A/B/C shot grades.

# 091 muscle jiggle (from study 091, FxForge "I made a MONSTER in 1h vs 10h vs 100h in BLENDER")

He adds a few muscle objects with a cloth sim, weight-paints where the body may be moved by them, and connects
the two with a Surface Deform modifier. Not a real muscle system, but it adds settle and wobble to big moves
for almost no setup. Our hero rigs are Rigify (DEF bones), so the script places the muscles from bones.

## Files
- `muscle_jiggle.py` Blender 5.x script: builds one `MUSCLES` mesh (ellipsoids at DEF-upper_arm, DEF-spine.003,
  DEF-thigh), skins it to the rig, adds a pinned cloth with internal springs and pressure, writes a `muscle_mask`
  vertex group on the body by distance, adds and binds Surface Deform after the Armature modifier.
- `effort_tiers.md` his three time budgets mapped to our shot grades.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b cast\arjuna\arjuna_hero_v4.blend ^
  -P youtube-study\demos\091_muscle_jiggle\muscle_jiggle.py -- --body arjuna_body --rig arjuna_rig --strength 0.6
```
Object names are placeholders: use the body mesh and armature names from the hero file. Open the saved
`_muscles.blend`, play the A04 draw action once to bake the cloth, then render.

## What you should see
On the bow draw the biceps and chest settle a few frames after the pose lands instead of stopping dead; the
thighs wobble slightly on the stance change. Nothing moves in the rest pose. If skin swims at the shoulder,
lower `--strength` or `--falloff`; if nothing shows, raise the cloth mass in the Jiggle modifier.
Keep it subtle: we animate on twos, so the settle must read in 2 to 4 drawings (bible: anticipation 4 to 8 frames).
