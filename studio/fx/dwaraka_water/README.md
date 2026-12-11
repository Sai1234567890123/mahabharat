# Dwaraka sinking: water FX test

The sea swallows Dwaraka after Krishna's departure (Mausala Parva). Headless Blender 5.3 (`bpy`), Cycles CPU,
made on 11 Dec 2026. `dwaraka_water_contact_sheet.jpg` shows 12 key frames of a 10 s (240 frame) shot; the frames
themselves are in `frames/` (960x540, 16 samples, denoised).

```
pip install bpy==5.3.1 pillow
python3 dwaraka_water.py <out_dir> [--frames 240] [--res 960x540] [--samples 32] [--keys 1,50,...] [--preview]
python3 dwaraka_water.py <out_dir> --sheet-only      # rebuild the contact sheet from frames already rendered
```

## How it works

- **City.** The existing Dwaraka builder (`world/cities/build_city.py`, `dwaraka()`) is imported read-only; its flat
  sea is replaced. The camera sits on a tower inside the fort ring, looking west over the wall to the open sea.
- **SM_Ocean.** A camera-frustum grid with an Ocean modifier (storm chop, foam written to the `foam` attribute),
  then the geometry-nodes group `DW_Surge`: rising sea level, a bore, and a breaking crest that rolls in from the
  west and hits the fort walls, plus wall-impact spray and crest mist, and the attributes `surge_foam`,
  `surge_crest` and `depth` for the shader.
- **SM_FloodWater.** A disc inside the fort (`DW_Flood`) that rises through the streets once the wall is overtopped,
  with a spill bump travelling with the surge, contact foam around buildings (Geometry Proximity), and debris.
- **M_DW_Water.** Principled with transmission, depth-tinted colour, foam from the ocean foam attribute, surge foam
  and Cycles pointiness (crest curvature), broken into streaks by noise. **M_DW_Spray** is the soft whitewater.
- **Light.** Storm sky with a low gold sun break (bible key `#FFC27A`, cool shadow `#3E5A86`).

## Parameters

All timing is in `TIMELINE` at the top of the script (frames at 24 fps for a 240-frame shot; other lengths are
rescaled): `Sea Level` (0 to 26 m), `Front` (surge front position), `Bore Height`, `Crest Height` (peaks at 34 m
around frame 140), `Lean` (how far the crest leans forward), `Spill` (the flood bump inside the walls). The fort
centre, radius and wall height (`FORT_C`, `FORT_R`, `WALL_H`) and the camera (`CAM_LOC`, `CAM_TARGET`, `CAM_LENS`)
are constants beside it. `--grid` sets the ocean grid density; `--volume-mist` adds a volume mist layer (slow on CPU).

## Reusing it for shots

Change the camera constants and `TIMELINE`, keep the node groups. For Unreal, render the water as a plate here
and composite, or bake the surge surface to an Alembic cache from the saved `.blend` (kept out of git).

## Known limits

- Not a fluid simulation: the surge is procedural displacement, so water does not flow around individual houses;
  contact foam fakes the interaction. A Mantaflow FLIP test was not done.
- Frame 148 (the wall impact) is mostly whitewater and spray and reads as a white-out; it needs a cut or a grade.
- Spray drops are instanced spheres and can read as snow at close range.
- The MP4 preview was not rendered (the run stopped first); `--preview` makes one.
