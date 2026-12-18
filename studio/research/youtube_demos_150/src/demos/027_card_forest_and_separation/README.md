Demonstrates two free solo-artist shortcuts from study 027 on the S1E01 sc01 hermitage set: image-card trees for the far forest in the wides (S01, S03, S06) and a per-camera "subject brighter than background" check for all 12 shots (S02 and S10 in particular), with optional gold rim lights on the Vyasa and Ganesha mats.

# 027 card forest and separation (from study 027, blendereverything "Make your first Movie in blender")

The video recommends paid add-ons (Alpha Trees, Light Wrangler). We rebuild the two ideas that matter for us with plain
Blender Python, so nothing is bought.

## Files
- `card_forest.py`: adds a `CARD_FOREST` collection: 160 camera-facing tree cards on a ring 14 to 40 m from the
  altar, with a procedural canopy silhouette texture, tinted toward the bible blue shadow (#3E5A86) with distance.
  Trees behind the altar are thinned so the sky stays open for Brahma (S03, S05). `--rim` adds gold (#FFC27A) area rim
  lights behind both mats. Re-running replaces only its own objects.
- `separation_check.py`: renders each `CAM_S01..S12` at 320x180, measures mean luminance in a box around the
  shot's subject versus the rest of the frame, and writes `separation.csv` with a verdict per shot (ratio < 1.15 = fix).

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b world\hermitage\hermitage_set.blend -P youtube-study\demos\027_card_forest_and_separation\card_forest.py -- --rim --save world\hermitage\hermitage_set_cards.blend
%B% -b world\hermitage\hermitage_set_cards.blend -P youtube-study\demos\027_card_forest_and_separation\separation_check.py -- --out checks\separation
```
Both are free and offline; the check takes about a minute on the GTX 1650. The original set file is never overwritten.

## What the result should look like
- S01 wide: a soft blue-green tree line behind the hut and river, darker and bluer the further away, no hard
  shadows from the cards, and an open sky gap above the altar.
- `separation.csv`: twelve rows; close-ups S02/S08/S12 should pass easily; wides with a bright dawn sky (S01, S03)
  are the likely "FIX" rows. Fix with the `--rim` lights or by darkening the far cards, then re-run.

## Next
Paint two or three tree silhouettes in Krita (painted look, flat value, soft edge) and swap them for the
`IMG_tree_card_*` images; the material keeps the distance tint.
