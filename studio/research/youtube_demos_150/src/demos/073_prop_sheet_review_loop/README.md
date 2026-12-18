Demonstrates the video's "one concept sheet -> agent builds the kit in Blender -> renders a matching showcase sheet -> reviews and fixes -> imports to Unreal" loop, on our S1E01 sc01 hermitage props (altar, diya, mats, palm-leaf bundles, vessels for shots S06, S08, S11).

# 073 prop sheet review loop (from study 073, Gorka Games "Opus 5.5 Just Took Over Blender")

In the video one ChatGPT image of a camping asset pack (every prop visible, black background) is the only spec.
Claude Code models each prop in Blender, renders a showcase that copies the sheet's layout, compares the two,
fixes up to three issues per round, then imports to Unreal and catches an import bug (a blue texture read as a
normal map, so not sRGB). We keep the loop but swap the AI image for our own sheet: `world/concepts_nb3` frames or
a Krita paintover, and our props are built by `world/hermitage/build_hermitage.py`, not invented by the agent.

## Files
- `prop_sheet.py` Blender 5.x. Copies every mesh in a collection (default: the props in `hermitage_set.blend`)
  onto a black studio floor in a grid, sorted by size, lights it with the bible's gold key `#FFC27A` and blue fill
  `#3E5A86`, and renders `prop_sheet.png` (1920x1080 EEVEE) plus `prop_sheet_names.txt` (tile order). Does not
  save the .blend.
- `ue_texture_srgb_fix.py` Unreal 5.9 editor Python. Walks a content folder and sets normal maps to
  `TC_NORMALMAP` + sRGB off, roughness/AO/height/mask maps to `TC_MASKS` + sRGB off, and base colour to sRGB on,
  by file-name suffix. This is the bug the agent found at 9:33 in the video.
- `review_loop.md` a Claude skill draft for the compare-and-fix rounds (max 4 rounds, 3 issues each, never
  regenerate locked looks).

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\073_prop_sheet_review_loop\prop_sheet.py -- --collection Props --out sheets\hermitage
```
`--collection` falls back to all meshes under 2.5 m if the name is not found. Takes 1 to 2 minutes on the GTX 1650.
In Unreal 5.9: Tools > Execute Python Script > `ue_texture_srgb_fix.py` (edit `ROOT` at the top first, default
`/Game/Hermitage`). It prints each texture it changed and saves only those.

## What the result should look like
`prop_sheet.png`: a black backdrop with every hermitage prop in rows (big ones at the back, small ones at the
front), gold rim from the upper left, blue in the shadows, like the concept sheet at 8:43 in the video. Put it next
to the concept frame and run the review loop; the fixes go back into `build_hermitage.py` by a P-lane PR, never by
hand edits to the .blend. No paid service, no network.
