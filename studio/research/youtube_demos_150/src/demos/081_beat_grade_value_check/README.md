Demonstrates the video's "build every scene first, then one colour pass across all of them, a gradient fog object for depth, and a greyscale value check" workflow on our hermitage set, driven by the S1E01 sc01 colour script beats (S01, S03, S06, S08, S11), so all six beats are graded and checked side by side before any character work.

# 081 beat grade + value check (from study 081, Zha Art "I Spent 80 Hours Making an Anime Cinematic... In Blender!")

Zha Art builds all six scenes before animating, then grades them together (everything warmer and more orange for a
sunset), adds a gradient fog object so the far layers fade, a glare node, and checks each frame in greyscale to see
where the eye goes. Only then are the characters matched to the scene (orange highlights, darker shadows, hand-drawn
face light). We have the colour script (`studio/episodes/s1e01_the_scribe/sc01/colour_script.md`) with light
strengths per beat but no way to see all beats at once in the set.

## Files
- `beat_grade.py` Blender 5.x. Opens `hermitage_set.blend`, adds a `FOG_card` (a large plane behind the set with a
  vertical gradient emission material in the bible ambient `#7F93B8`, alpha by camera distance), then for each beat
  sets the four set lights (`Sun_DawnGoldRim`, `Fill_BlueDawnSky`, `Key_HomaFire`, `Key_DiyaFlame`) to the colour
  script's multipliers, renders the beat's set camera at 640x268, writes a colour still and a greyscale (luminance)
  copy, and tiles all beats into `beat_sheet.png` (colour row over greyscale row). Never saves the set.
- `value_notes.md` what to look for in the greyscale row, per beat, from the video's 5:38 check.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\081_beat_grade_value_check\beat_grade.py -- --out grade\sc01_beats
```
`--fog 0.35` sets fog strength (0 turns it off); `--engine CYCLES` for CPU-only machines. Six stills take about 2 minutes
in EEVEE on the GTX 1650. No network, no paid service.

## What the result should look like
`beat_sheet.png` (3840x536): six colour frames left to right going from blue dawn to gold visitation to firelight
to one lamp, the far banyan and hut softened by blue-grey fog; under each, the same frame in greyscale where the
brightest patch sits on the subject of that beat (the mat, Brahma's seat, the scribe board, the lamp).
