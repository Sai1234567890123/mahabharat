Demonstrates the video's "render each depth layer separately, stack with Alpha Over, blur per layer in the compositor" method (a fake, animatable depth of field that also works for Grease Pencil, which ignores camera DOF) on the hermitage set for S1E01 sc01 S01 (24 mm push-in) and S11 (crane up from the palm leaf), as a first build of pipeline step 10's "render in passes".

# 017 depth layer passes (from study 017, Marco Bucci "Blender's Animation Tools - Amazing for 2D Artists")

Marco paints a set, animates the camera with Camera to View, draws a Grease Pencil character, then hits the
problem we will hit with our 2D FX on twos: GP objects do not take camera depth of field. His fix: toggle
collection renderability, render each layer as RGBA PNGs, and rebuild the shot in the compositor with Alpha Over
and a Blur node per layer, keyframed as the camera nears the gate. We do the same in one render with view layers.

## Files
- `depth_layer_passes.py` Blender 5.x script. On an open shot file it:
  1. sorts every visible object (mesh, GP, curve) into FAR / MID / NEAR / FX collections by distance from the
     shot camera at the first frame (`--split 12,4` metres), unless you pass your own `--layers` mapping; GP objects
     whose name has `fx` go to FX;
  2. makes one view layer per band (other bands set to holdout, so occlusion stays right), film transparent;
  3. builds the compositor: Render Layers per band > Blur (relative size, per band) > Alpha Over chain, back to
     front, then Composite; blur sizes are keyed at the start and end frame (`--blur-start`, `--blur-end`) so focus
     can rack during the push-in, as he keys the gate blur in the video;
  4. renders the frame range at `--res` and saves `<out>_layers.blend` for sai to tune in the UI.
- `layer_plan_S01_S11.md` which set parts go in which band for the two shots, and the blur values to start from.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\017_depth_layer_passes\depth_layer_passes.py -- --camera CAM_S01 --split 14,5 ^
  --blur-start 6,0,0,0 --blur-end 3,0,2,0 --frames 1,144 --res 960x540 --out passes\S01
```
- `--blur-*` are FAR,MID,NEAR,FX blur in pixels at 960 wide. Frames 1 to 144 = S01's 6 s at 24 fps.
- `--still` renders only the first frame for a quick check (about 20 s on the GTX 1650 in EEVEE).
- No network, no paid service. Not run in the study container (no Blender there).

## What the result should look like
`passes\S01_####.png`: the hermitage wide with distant trees softly blurred, the hut and fire altar sharp,
and any near grass/branches lightly blurred, the blur easing as the camera pushes in. In `S01_layers.blend`,
the compositor shows four Render Layers nodes chained back to front; change a Blur value and the viewer updates
without re-rendering.
