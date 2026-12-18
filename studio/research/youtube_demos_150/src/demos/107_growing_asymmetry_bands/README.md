Demonstrates the orc timelapse's "widening asymmetry" habit (symmetry on for big shapes, off in a centre band that grows each pass) on our TRELLIS hero heads, aimed at Vyasa's weather-worn face for the S1E01 sc01 S02 close-up and reusable for any head repair in step 5.

# 107 growing asymmetry bands

The video is a wordless 3-minute timelapse of a 3-hour ZBrush bust. Order seen: planar blockout, symmetric primary
forms, asymmetry from the centre line outward (brow, mouth corner, tusks), then wrinkles, skin breakup and accessories.

## Files
- `asymmetry_bands.py` Blender 5.x, headless. Adds vertex groups `ASYM_1..ASYM_4` (centre-line bands, 6/15/30/55 % of the
  half-width), a `asym_heat` colour attribute (mirror distance, blue = mirrored, red = 4 mm or more), prints median and
  95th percentile asymmetry in mm, optional front heat render.
- `sculpt_passes.md` the four-pass order with what to change on our faces in each band.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b repo\studio\cast\arjuna\model\rig\arjuna_hero_v4.blend -P youtube-study\demos\107_growing_asymmetry_bands\asymmetry_bands.py ^
  -- --obj <head mesh name> --render checks\arjuna_v4_asym_heat.png --save scratch\arjuna_v4_asym.blend
```
Expected: the console prints e.g. "median 0.3 mm, p95 0.9 mm" for a near-mirrored TRELLIS head; the PNG is mostly blue.
Open the saved copy, Sculpt mode, Mask from `ASYM_1`, invert, X symmetry off, then sculpt pass 1 from `sculpt_passes.md`;
rerun the script after each pass and keep the numbers in the hero's `checks/` notes. Shape keys from `face_rig.py` must
be re-checked after sculpting (sculpt on the basis only, then re-run the face rig on a new version).

## Not done here
Not run (no Blender here). Vyasa and Ganesha have passports but no head mesh yet; test on Arjuna or Karna first.
