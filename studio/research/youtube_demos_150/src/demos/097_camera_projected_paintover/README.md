Demonstrates Coup de Foudre's "block in 3D, render a flat plate, paint over it, project the painting back from the shot camera" environment method, plus their UV-driven 2D eye, rebuilt on our hermitage set for S1E01 sc01 S01 (hermitage dawn wide) and S06 (Ganesha arrives).

# 097 camera-projected paint-over (from study 097, J Hill Pixel Peeps ep. 25, La Nuit Rouge)

Their whole environment for a shot is a few blocks, UV-unwrapped by projection from the shot camera, wearing one
hand-painted 2K image; Grease Pencil strokes then spill over the mesh edges so nothing reads as clean 3D. Characters
are low-poly with base-colour-only texture into a toon shader, with eyes and mouth as separate alpha layers and the
pupil moved in UV space by an empty. This is our step 6 ("far ground is painted mattes projected onto blockout
geometry") made concrete for one shot.

## Files
- `project_paintover.py` Blender 5.x. Two stages:
  - `--stage plate`: renders a flat, shadow-light 2048x2048 grey plate plus a line/AO-ish pass from the chosen camera
    (`CAM_S01_hermitage_dawn` by default) to `paintover/<cam>_plate.png` for Krita.
  - `--stage project`: for every mesh in the collection you name (default: all visible non-character meshes), adds
    a UV map `PROJ_<cam>` made by projecting from that camera, and swaps in one shared material `M_D097_paint` that
    shows `paintover/<cam>_paint.png` through that UV, emission-heavy with a little diffuse so our gold key / blue
    shadow lights still read. Re-run after each Krita save, or just reload the image (Image > Reload, Alt+R).
- `uv_eye.py` Blender 5.x. Adds an empty `D097_eye_ctrl` and a Mapping node chain so moving the empty in X/Y slides a
  painted pupil texture across the eye in UV space (their 2D-face trick; candidate for Ganesha's S10 "pause to ponder" glance).
- `paintover_checklist.md` Krita rules for the paint-over so it matches our bible.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b world\hermitage\hermitage_set.blend -P youtube-study\demos\097_camera_projected_paintover\project_paintover.py -- --stage plate --cam CAM_S01_hermitage_dawn
:: paint world\hermitage\paintover\CAM_S01_hermitage_dawn_paint.png in Krita over the plate (same size)
%B% -b world\hermitage\hermitage_set.blend -P youtube-study\demos\097_camera_projected_paintover\project_paintover.py -- --stage project --cam CAM_S01_hermitage_dawn --save hermitage_S01_projected.blend
```
Expected: from `CAM_S01` the render looks exactly like the Krita painting; nudging the camera a little (the S01
slow push-in) gives real parallax between hut, banyan and altar; from far off-axis the paint smears, which is the
limit of the method (keep projected sets to one camera per shot, as they did; avoid "two shots in one scene").
