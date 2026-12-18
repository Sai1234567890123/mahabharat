Demonstrates anime-style colour design ("colour models" per lighting condition): for each character part a highlight, lit and shadow colour per beat of the S1E01 sc01 colour script (blue dawn, gold visitation, Ganesha arrives, the work, the lamp), so painted 2D overlays and texture paint-overs in S01 to S12 stay consistent.

Source: study 026 (PewDiePie at WIT Studio, "I Spent 24 Hours Drawing at an Anime Studio"). The colour designer showed one character coloured separately for twilight, sunset, night and day, and drawings marked with blue lines for shadow and red lines for highlight. Every frame is then painted from those set colours. We have the beats and light colours (`studio/episodes/s1e01_the_scribe/sc01/colour_script.md`) but no per-character colour sets.

## Files
- `colour_models.py`: plain Python 3. Base part colours (proposals from the passport text; no hex codes exist there yet) x beat key/shadow from the colour script -> `sc01_colour_models.json` and `sc01_colour_models.svg` (swatch sheet: highlight / lit / shadow per part).
- `sc01_colour_models.json`, `sc01_colour_models.svg`: the output of a test run here (5 beats, 45 part models).
- `line_marking.md`: the blue/red line convention for our 2D FX and paint-over frames.

## Run (any machine with Python 3, free)
```powershell
cd C:\Users\dharm\MahabharatBuild
python youtube-study\demos\026_colour_models_by_beat\colour_models.py --out-dir studio\episodes\s1e01_the_scribe\sc01\colour_models
```
Open the SVG in a browser. sai picks or edits the base colours in `PARTS`; re-run. The colours are a starting point for painting and for checking renders with a picker, not a replacement for the 3D lights. Rule kept: no glow on skin; highlights are lit colour, not emission.
