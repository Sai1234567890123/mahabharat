Demonstrates study 070's frame-by-frame lessons (onion skin, a fixed size guide, ones versus twos, one tool only) as a Blender Grease Pencil scaffold for the S1E01 sc01 S09 tusk-snap impact: a 2-frame white-gold flash on ones and a dust puff on twos, ready to redraw by hand.

# 070 Grease Pencil FX on twos (from viyaura, "I Tested Every FREE Animation App")

A non-animator draws a short walk across six free iPad apps, two frames per app, then stitches them together.
The proportions drift from app to app, two apps crash and are full of ads, and one deleted layer loses all the work.
She ends by redrawing the whole walk in one app and it looks consistent. Our 2D FX go through Grease Pencil or
Krita, so the transferable part is the working setup, not the apps.

## Files
- `gp_impact_fx.py` Blender 5.x (Grease Pencil v3 API, falls back to the 4.3 name). Builds `FX_S09_impact` with
  layers GUIDE (locked size circle and cross), FLASH (frames 1 and 2, white starburst then gold ring), DUST
  (frames 3, 5, 7, 9, 11, expanding puffs on twos), onion skin one key either side. Saves a copy only.
- `tool_choice_checklist.md` the pre-session checklist.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
blender -b -P youtube-study\demos\070_gp_fx_on_twos\gp_impact_fx.py -- --out youtube-study\demos\070_gp_fx_on_twos\out
```
With a layout file for S09, add `--camera <S09 camera name> --at <tusk tip x,y,z>` so the strokes face the camera.
Open `out\gp_impact_fx.blend`, select `FX_S09_impact`, Draw mode, and redraw each key over the scaffold.

## What the result should look like
Scrubbing frames 1 to 14: frame 1 a white 12-ray burst inside the blue guide circle, frame 2 a gold ring, frame 3
empty flash with the first small pale-gold dust puffs, puffs spreading and thinning every second frame until frame 13
is empty. In the viewport the previous and next keys show as onion ghosts.

## Limits
Syntax-checked only. Grease Pencil v3 Python names changed between 4.3 and 5.x; if a property is missing the script
skips onion settings, but `add_strokes` and `frames.new` are needed. Placeholder strokes, not final art.
