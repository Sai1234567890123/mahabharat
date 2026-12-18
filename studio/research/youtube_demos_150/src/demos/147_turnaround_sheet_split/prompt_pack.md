# Prompt pack (study 147): concept + 4-view turnaround for passport-only cast

Formula from the video: subject + proportions + outfit/materials + pose + camera/framing + soft even light +
plain background + cleanup ("no hand-held props"). For 3D input the pose is a T-pose (or A-pose), not the story pose.

Our adaptations:
- Paste the passport descriptor word for word, then override only pose, props and background.
- Even, shadowless light (the painted gold key / blue shadow is added later in Blender, never baked in).
- Remove hand-held props for the mesh pass; model the stylus, lotus and palm-leaf sheets as separate props.
- Seed fixed per character and written into the file name.

## A. Concept (text to image, 1:1)

```
@ganesha descriptor (studio/cast/ganesha/passport.md, verbatim), both tusks whole.
Standing, not seated, for a modelling reference: A-pose, the two upper arms raised out to the sides at 45 degrees,
the two lower arms out and down at 30 degrees, palms down, fingers together, feet shoulder-width apart, feet forward,
trunk curled toward his own left. Hands empty: no stylus, no lotus, no leaves.
Full body head to toe, front view, orthographic, eye level, centred, figure fills 90 % of the frame height.
Soft even studio light, no harsh shadows, no rim light. Painted 3D character, clean readable shapes.
No text, no ground shadow. Plain white background.
```
Four arms: say A-pose instead of T-pose so the upper and lower arm pairs do not overlap in the side views.

## B. Turnaround (image edit, image1 = A, fixed seed, 4:1 canvas)

```
Turn the character in image1 into an orthographic 3D modelling reference sheet: one horizontal row of four equal
panels, evenly spaced. Left to right: 1) front view. 2) left side view, an exact 90 degree profile. 3) back view,
exactly 180 degrees. 4) right side view, an exact 90 degree profile. The camera orbits a completely static
character: same A-pose, same head and trunk direction in every view. Identical colours, ornaments, proportions and
scale in all views, feet on the same baseline, no overlap. Flat even light, solid black background, no text.
```

## C. Props (same two steps)
Lekhani bronze stylus, danta-lekhani tusk piece, tala-patra leaf bundle, Vyasa's kusa mat: replace the pose
block with "lying flat is wrong: standing upright on its end, centred" and keep the turnaround text.

## D. Checks before 3D
- Count arms (4), tusks (2 whole for S06-S08), trunk to his left, tilak present, no vahana, no modak.
- Run `split_sheet.py`; any WARN means regenerate the sheet with a new seed, do not fix in 3D.
- Licence: confirm the Qwen Image 2.1 weights licence on the model card before use (not checked here).
