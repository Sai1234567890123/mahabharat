---
name: prop-sheet-review
description: Compare a rendered prop sheet with the concept sheet and fix the kit in rounds. Use after prop_sheet.py.
---
# Prop sheet review loop (draft, from study 073)

Inputs: `concept.png` (our own concept or Krita paintover, never a film/TV frame or another artist's work),
`prop_sheet.png` and `prop_sheet_names.txt` from `prop_sheet.py`, the builder script (for the hermitage:
`world/hermitage/build_hermitage.py`), `studio/bible.md`.

Each round:
1. Read both images. List at most 3 differences, biggest first: missing prop, wrong proportion, wrong colour
   family (gold key / blue shadow), material too shiny or too flat, scale between props.
2. For each, name the function in the builder script that makes it and the smallest change. Do not touch locked
   hero looks (`studio/cast/*/passport.md` locked) and do not add props the canon check does not allow.
3. Re-run the builder headless, re-run `prop_sheet.py`, write a 3-line round note to `sheets/<set>/rounds.md`.
Stop after 4 rounds or when no difference is bigger than "small". After the Unreal import, run
`ue_texture_srgb_fix.py` and check one close-up: a coloured texture that looks lime/washed out is the sRGB bug.
Never open a paid service; never generate an image to stand in for a missing prop without sai's go.
