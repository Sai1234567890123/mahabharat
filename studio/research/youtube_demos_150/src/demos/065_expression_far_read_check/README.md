Demonstrates study 065's "it looks good up close but not from far" lesson as a headless Blender check: each face expression of a hero is rendered as an 85 mm close-up and as a phone-size thumbnail on one sheet, for Karna's teaser close-up A03 (and the A10/A16/A20 Karna reaction shots).

# 065 expression far-read check (from Isto Inc., "10 Minutes vs. 10 Years of Sculpting")

In the video a beginner, a 10-day learner and a 10-year pro sculpt the same hard smiling expression. The beginner
notices his face reads up close and fails at a distance; the pro blocks the big forms (skull, jaw, cheek mass,
eye sockets) before any detail, and one extra hour of eye painting and lighting changes the result most.
Our heroes get expressions from `studio/tools/blender/face_rig.py` shape keys (smile_L/R, frown, brow_*,
blink_*). Most viewers watch Shorts on a phone, so an expression must read at thumbnail size.

## Files

- `far_read_check.py`: Blender 5.x, `-b -P`. Frames a height band of a mesh (Karna's face sits on `KARNA_body`),
  sets an 85 mm slightly-low camera (A03's lens), adds our gold key / blue fill / gold rim, renders rest plus each
  expression, then builds `far_read_sheet.png`: top row close-ups, bottom row the same frame boxed down to 96 px and
  blown back up.

## Run (render PC, on a copy of the rigged Karna file)

```
cd C:\Users\dharm\MahabharatBuild
copy <rigged karna .blend> youtube-study\demos\065_expression_far_read_check\karna_copy.blend
blender -b youtube-study\demos\065_expression_far_read_check\karna_copy.blend -P youtube-study\demos\065_expression_far_read_check\far_read_check.py -- --object KARNA_body --zmin 1.52 --zmax 1.75 --keys "smile=smile_L+smile_R,frown,brow_angry,brow_sad,blink=blink_L+blink_R" --out youtube-study\demos\065_expression_far_read_check\out
```

Add `--clay` for a grey pass that judges forms only (the pro's order: forms first, paint later).
The face band 1.52-1.75 m comes from Karna's landmarks in `face_rig.py`; other heroes need their own band.

## How to judge the sheet

1. Cover the top row. Can you name each expression from the bottom row alone? If two look the same, push the
   shape key strength or the brow/eye keys, not the mouth.
2. Eyes: is there a dark socket and a catch-light in the thumbnail? If not, the gold key is too flat.
3. Silhouette of the mouth corners: smile vs frown must differ in the thumbnail.

## Limits

Syntax-checked only (no Blender here). Lights already in the file add to ours; hide them first if the sheet looks
over-lit. Never saves the .blend. EEVEE engine name is tried for both 5.x and 4.x.
