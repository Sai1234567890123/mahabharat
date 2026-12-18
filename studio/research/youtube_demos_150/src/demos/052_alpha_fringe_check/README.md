Demonstrates study 052's CorridorKey test idea (composite every cut-out over grey and random backgrounds so leftover background colour in semi-transparent edge pixels shows up) as a Blender-headless QA script for our transparent PNGs: NB3 asset isolations for TRELLIS.2 and the step 9 2D FX library frames, first target the S09 white-gold impact flash and `studio/cast/karna/model/trellis_in/karna_bow.png`.

# 052 Alpha fringe check (Corridor Crew, "It Took Me 30 Years to Solve this VFX Problem")

Niko's neural keyer only learned to unmix the green from hair and motion blur once every training sample was
re-composited on random colours and on neutral grey: any fringe that hides on one background "sticks out like a
sore thumb" on another. We do not shoot green screen, but we make many cut-outs: NB3 transparent-background asset
images for TRELLIS.2 (`world/concepts_nb3/NB3_WORLD_CONCEPT_PROMPTS.md`), 2D FX library frames with alpha (pipeline
step 9) and character layers for the comp (step 10). A white or green halo in any of them shows up as a seam on our
painted plates. This demo applies the same two-background test as an automatic check.

## Files
- `fringe_check.py` runs in Blender's bundled Python (uses numpy that ships with Blender, no installs):
  for each RGBA PNG in a folder it (1) composites over 50% grey, (2) over 3 random saturated colours, (3) measures
  the *fringe score* = mean colour saturation of edge pixels (0.05 < alpha < 0.95) on the grey composite, and
  whether the edge pixels' hue is pulled toward a key colour (green or white), (4) writes a 4-up preview PNG per
  file and `fringe_report.csv`. Also detects straight vs premultiplied alpha mistakes (dark halo test).
- `cutout_rules.md` the rules for clean cut-outs in our pipeline (from the video's unmix vs AI-roto point).

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P youtube-study\demos\052_alpha_fringe_check\fringe_check.py -- ^
  --dir mahabharat\studio\cast\karna\model\trellis_in --out out\052
```
Seconds per image. Free.

## What the result should look like
`out\052\fringe_report.csv` with one row per PNG: edge pixel count, fringe score, dominant fringe hue, a dark-halo
flag and PASS / CHECK. `out\052\<name>_4up.png` shows the cut-out on grey, red-ish, blue-ish and green-ish
backgrounds side by side; a clean NB3 isolation shows no rim on any of the four, while a "white background" NB3
image that was keyed shows a light rim on the dark tiles.
