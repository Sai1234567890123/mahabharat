Demonstrates Critical Giants' ten "epic scale" principles as a Blender kit for our wide shots: the teaser's Kurukshetra wide, a Hastinapura establishing shot, and the S1E01 sc01 S04 cosmic flashes, with a relative-scale lint and a per-shot checklist.

# 109 scale cues kit

## Files
- `scale_cues.py` Blender 5.x, headless. Given `--subject` (the big object), adds to a `SCALE_CUES` collection:
  1.75 m people proxies at its foot, `--n` repeats of a known unit (`--repeat`) receding into depth, a flock of bird
  shapes at half to nine-tenths height, a low-settling blue haze volume (density falls with height), and a 24 mm camera
  at eye height aimed so the top of the subject crosses the frame. Then prints any door/window/step/rail object that is
  not human-sized and the subject's height in "people". Everything it adds can be deleted by removing the collection.
- `scale_checklist.md` the ten principles plus pitfalls, filled in for three of our shots.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b kurukshetra\kurukshetra_layout.blend -P youtube-study\demos\109_scale_cues_kit\scale_cues.py ^
  -- --subject <tallest standard or chariot object> --repeat <one chariot object> --n 9 --render scratch\krk_scale.png
%B% -b hastinapura\hastinapura.blend -P youtube-study\demos\109_scale_cues_kit\scale_cues.py -- --subject <main palace block> --render scratch\hst_scale.png
```
(Use the .blend names that `world/kurukshetra/layout.py` and `world/cities/build_city.py` write under
`C:\Users\dharm\MahabharatBuild\<world>\`.)
Expected: a low-angle 960x540 still where the subject's top leaves the frame, a row of tiny figures at its base,
repeated units into the haze, birds against the upper mass; the console lists any off-scale doors or steps.

## Not done here
Not run (no Blender here). Haze needs EEVEE volumetrics or Cycles; the bird and people proxies are grey stand-ins to
judge scale in layout, to be replaced by crowd instances (step 6) and 2D birds on twos (step 9).
