# Post recipe: painterly set + step 11 finish (study 015)

| Node | Setting | Why |
|---|---|---|
| PaintStroke group | strokes image or Gabor (scale 6, frequency 2, anisotropy 0.8) + Noise (scale 40) | Breaks flat CG colour into brush patches; Gabor gives direction like strokes |
| Mix into Base Color | Overlay-like: base * (1 + amount * (s - 0.5) * 2), amount 0.08 to 0.15 | Keeps hue; only value varies, so passports' locked colours stay true |
| Glare | Bloom, threshold 0.9, size 6, mix 0 | Soft glow on the fire, lamps and gold trim |
| Kuwahara | Anisotropic, size 4, uniformity 4, sharpness 0.5 | The "light paint filter" from pipeline step 11; size above 6 starts to smear faces |
| Grain | Noise texture scale 400, multiplied at 4 % | Paper grain; animate the noise W per frame so grain moves |
| Lens Distortion | distort 0, dispersion 0.01 | Slight colour offset at the edges (step 11) |

The video adds pixelation and VHS sharpen for a retro look; we do not (bible: painted, not retro).
Apply the PaintStroke group to sets and props only. Characters get their own repaint (step 5).
