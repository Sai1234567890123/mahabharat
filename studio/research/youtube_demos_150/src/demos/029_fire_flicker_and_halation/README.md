Demonstrates study 029's motivated-light and finishing tricks (a Noise F-modifier for flicker/wiggle, glow in soft light, halation and two-layer grain as in his DaVinci grade) rebuilt in Blender for S1E01 sc01 S11 `the_lamp` (crane up from the palm-leaf firelight) and S12 `title_lamp` (open diya), plus an 18-day plan for sc01.

# 029 fire flicker and halation (from study 029, tinynocky "I animated this in 18 days... in Blender")

## Files
- `fire_flicker_and_halation.py`: adds `FX_fire_light` (homa altar) and `FX_diya_light` (open diya) in bible gold,
  keys them once and adds two Noise F-modifiers each (fast flicker + slow breathing); adds a Z-scale noise wiggle to any
  mesh with "flame" in its name. Builds a `halation_grade` compositor (fog glow mixed in soft light, red-orange
  halation from blurred highlights, gold warmth, fine + coarse grain). Renders a frame range.
- `sc01_18day_plan.md`: his day-by-day challenge plan reshaped for sc01's 12 shots, with equal time per subject.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\029_fire_flicker_and_halation\fire_flicker_and_halation.py -- --cam CAM_S11_the_lamp --frames 1-48 --out renders\flicker\S11_
```
Use `--cam CAM_S12_title_lamp` for the diya. 48 EEVEE frames at 960x540: a few minutes on the GTX 1650. Free, offline,
the set file is not saved.

## What the result should look like
Two seconds of firelight that breathes: warm gold light on the palm leaves and faces rising and falling by about a
third, never strobing; flame tips stretching slightly. Highlights roll off softly with a thin orange fringe (halation)
around the fire and the diya, a light gold cast overall, and fine grain visible on flat shadow areas. If the flicker
feels busy, halve `strength` on the scale-3 noise.
