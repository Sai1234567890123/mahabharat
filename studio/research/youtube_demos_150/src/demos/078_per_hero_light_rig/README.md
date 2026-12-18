Demonstrates Guilty Gear's "one key light per character, no self-shadows, a separate light for ground shadows" rig and the "camera test" in Blender, for the teaser duel two-shots of Arjuna and Karna (ep01 / teaser, `arjuna_hero_v4`, `karna_hero_v4`) and any S1E01 two-shot (S07, S10).

# 078 per-hero light rig (from study 078, Noggi "I Studied How Guilty Gear Makes 3D Look Perfectly 2D")

The video's point: shading alone does not make the 2D look; control does. Each character gets the light direction
that flatters it (Blender 4.0+ light linking), self-shadows are switched off (they are the ugly part), and ground
drop shadows come from a separate light through shadow-only duplicates. Line thickness is set per vertex with a
vertex group; inner lines are UV edges laid on straight texture lines; poses are judged only through the camera.

## Files
- `hero_light_rig.py` Blender 5.x. For each hero (name prefix): puts its meshes in `LL_<hero>`, adds a sun
  `KEY_<hero>` (gold `#FFC27A`, shadows off) whose light linking only reaches that collection, plus a cool blue fill;
  makes shadow-only linked duplicates (invisible to camera) and a `SHADOW_SUN` that lights only the ground, so the
  heroes get drop shadows on the ground but no self-shadows. Optional `--aim` rotates each key to a per-hero
  azimuth/elevation preset. Renders a still or saves a copy.
- `camera_test.md` the video's camera test and "deliberate imperfection" checks as a pose review list for our
  S and A shots.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b <duel_shot>.blend -P youtube-study\demos\078_per_hero_light_rig\hero_light_rig.py -- ^
  --heroes arjuna,karna --ground Ground --aim "arjuna:35,30;karna:-40,25" --render out\078_duel.png
```
`--heroes` are case-insensitive name prefixes of the hero meshes (e.g. `arjuna_hero_v4_body`). `--ground` is the
ground object's name (default: the largest flat mesh). Without `--render` it saves `<file>_lightrig.blend` (never
over the input). No network, no paid service. Needs Blender 4.2+ (light linking + per-object shadow visibility).

## What the result should look like
Both heroes lit from the side that suits each (Karna from camera-right, Arjuna from camera-left in the example),
clean broad light and shadow shapes on faces and armour with no speckled self-shadow under the crown or across
the chest, and both still casting one consistent drop shadow on the ground in the same direction.
