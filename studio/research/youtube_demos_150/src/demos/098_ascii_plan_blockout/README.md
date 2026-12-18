Demonstrates the video's only transferable idea (walls blocked out from scaled cubes, lit by emissive ceiling panels) as a faster, repeatable "ASCII floor plan -> wall blockout" script; no S1E01 shot uses it, it targets the later Lakshagriha (house of lac) interior and any palace corridor layout pass.

# 098 ASCII plan blockout (from study 098, "making backrooms in blender", Ur local bucket)

The stream places and rotates wall cubes one at a time and lights the room with a single emissive plane. Doing that
by hand for a whole floor took the whole 25-minute stream. Here the plan is typed as text, the script builds the walls,
floor, ceiling panels and a walk camera in seconds, so layout time goes into camera and story instead.

## Files
- `plan_blockout.py` Blender 5.x. Reads `lakshagriha_plan.txt` (`#` wall, `.` floor, `L` ceiling lamp, `C` camera start,
  `D` doorway), builds one joined wall mesh (2.8 m high, 0.25 m thick, 1 cell = 1.5 m), a floor, lamp-oil-lamp
  emissive panels (warm `#FFC27A`, low strength, our gold key) and a camera at `C` looking along the first free
  corridor. Everything lands in collection `D098_blockout`; re-running replaces it.
- `lakshagriha_plan.txt` a sample plan: the lac house with a hidden tunnel exit (Adi Parva), 20 x 12 cells.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P youtube-study\demos\098_ascii_plan_blockout\plan_blockout.py -- ^
  --plan youtube-study\demos\098_ascii_plan_blockout\lakshagriha_plan.txt --save lakshagriha_blockout.blend --render
```
Expected: a grey walled maze of rooms, warm pools of light under each `L`, a 1280x720 EEVEE still from the `C`
camera saved next to the .blend. Then dress with props, or use it as the projection blockout from study 097.
