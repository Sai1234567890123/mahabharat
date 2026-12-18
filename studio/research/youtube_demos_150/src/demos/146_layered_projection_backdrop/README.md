Demonstrates PolyPaint's three Blender camera-projection methods (depth-staggered image planes, project-from-view UVs, and Quick Edit multi-angle painting onto clean UVs) on our hermitage set, targeting S1E01 sc01 S01 (hermitage dawn wide, slow push-in) and the S03 banyan behind Brahma.

# 146 layered projection backdrop (from study 146, PolyPaint)

What it adds beyond demo 097 (single camera paint-over): (1) far layers as alpha planes pushed back along the
camera rays so they keep their framing but parallax correctly on a move, and (2) a banyan trunk with clean UVs and
a blank 2K paint target, so sai can Quick Edit it in Krita from several angles without the stretching that
project-from-view gives when the camera travels.

## Files
- `layered_backdrop.py` Blender 5.x, headless-safe for the setup stages:
  - `--stage planes`: imports `layers/far.png`, `layers/mid.png`, `layers/near.png` (Krita exports with alpha) as
    emission+alpha planes parented to an empty, each placed at a depth from `CAM_S01_hermitage_dawn` and scaled so
    it exactly fills the frame at that depth (same trick as "cursor to camera, pivot = 3D cursor, scale").
  - `--stage trunk`: on `Banyan_MainTrunk` adds UV map `PAINT_UV` (Smart UV Project), a new 2048 image
    `T_banyan_paint` in the material as the active image node, and sets Texture Paint bleed and screen-grab size to
    the 16:9 shot, ready for Quick Edit.
  - `--stage move`: keys a 5 s 24 fps push-in on the S01 camera (0.6 m dolly + 3 degree pan) so you can see parallax.
- `quick_edit_steps.md` the manual Krita round trip (Quick Edit can't run headless).

## Run on sai's PC
```powershell
cd C:\Users\dharm\MahabharatBuild\hermitage
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" hermitage_set.blend -b -P layered_backdrop.py -- --stage planes --stage trunk --stage move --save hermitage_d146.blend
```
Put `layers/*.png` next to the script first (any size, 16:9; paint them over the `S01_hermitage_dawn.png` check still).

## Expected result
Opening `hermitage_d146.blend` and playing frames 1-120 from `CAM_S01_hermitage_dawn`: the far forest/river plane
barely moves, the mid plane slides a little, the 3D hut and altar move most, which is the depth the video gets
from three layers. The banyan trunk shows a flat grey paint target until sai does the Quick Edit pass. Keep the
bible lighting: planes are emission so they keep their painted gold/blue; tint them, don't relight them.
