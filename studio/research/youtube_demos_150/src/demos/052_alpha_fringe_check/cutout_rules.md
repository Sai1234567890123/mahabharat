# Cut-out rules (study 052)

1. Ask for real transparency at the source (NB3 "transparent background", Blender film_transparent), never key a
   white or green background afterwards unless there is no choice.
2. Keep straight vs premultiplied alpha consistent per tool: Blender EXR/PNG output is premultiplied in EXR,
   straight in PNG; label FX library frames `_straight` or `_premult`.
3. Every cut-out passes `fringe_check.py` before it goes to TRELLIS.2, the FX library or the comp.
4. An AI segmentation mask (like phone "cut-out" tools) is a hard mask: fine for TRELLIS inputs, not for hair,
   smoke, motion blur or glow, where the colour must be unmixed. Render those from 3D with alpha instead.
5. Glow and smoke FX are rendered on black and added (Add/Screen), not alpha-composited, so they never fringe.
6. Test on grey and on a saturated colour; a cut-out that looks clean on one background only is not clean.
