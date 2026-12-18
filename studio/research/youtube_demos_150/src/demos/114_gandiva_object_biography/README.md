Demonstrates what transfers from a viral AI "Gandiva" mythology film to our series: the object-only shot (the bow in Varuna's water under god-rays) rebuilt in Blender with our own KRK_Gandiva prop for S2E08 "Khandava" sc12, a canon diff of the film's claims, and a 9:16 object-biography short plan.

# 114 Gandiva object biography

## Files
- `gandiva_from_the_water.py` Blender 5.x, headless. Appends every object of
  `world/kurukshetra/game_props/KRK_Gandiva/SM_KRK_Gandiva.blend`, builds a water surface and a blue depth volume, a gold
  sun for rays and a blue fill, keys the bow rising from -3.5 m through the surface on twos (96 frames, ease-out
  hold), and a 24 mm camera just under the surface with a slow push.
- `canon_diff.md` each claim in the film against our canon and episode, with unverified line numbers marked "check".
- `short_plan_9x16.md` a 45 s object-biography short built only from our 3D.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b -P youtube-study\demos\114_gandiva_object_biography\gandiva_from_the_water.py -- --repo repo ^
  --save scratch\e08_sc12_gandiva_layout.blend --render scratch\e08_sc12\f_####.png
```
Expected: 96 half-resolution frames: dark blue water, gold shafts from above, the bow climbing toward the camera and
breaking the surface around frame 70, then holding. Open the saved .blend to swap the stand-in timing into sc12's
real duration (90 s scene, this is its first 4 s).

## Not done here
Not run (no Blender here). The prop file's object names were not checked; the script appends all of them. Varuna is
not in the shot (his tag is still "needed" in `s2e08_khandava/episode.md`).
