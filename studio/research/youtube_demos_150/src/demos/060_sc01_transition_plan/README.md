Demonstrates study 060's transition vocabulary as a filled transition plan for all 12 shots of S1E01 sc01 plus a Blender VSE script that builds the edit (fades, gold dissolve, superimposed montage, J-cuts, smash cut, fire-to-lamp match dissolve).

# 060 sc01 transition plan (from StudioBinder, Ultimate Guide to Scene Transitions)

## Files
- `transition_plan.json` one entry per shot S01 to S12: `in` (transition into the shot), `frames`, `why`, and
  `audio_lead` (J-cut frames for VO). Durations come from `sc01/shots.json` (72 s at 24 fps).
- `vse_transitions.py` Blender 5.x script. Reads the plan and a folder of per-shot clips (`S01.mp4` ... or PNG
  sequences `S01/####.png`), lays them in the VSE on channel 1/2 alternating, adds GAMMA_CROSS or color strips for
  fades, a gold colour strip for the S03 dissolve-through-gold, and shifts VO WAVs (`S04_vo.wav` etc.) earlier by
  `audio_lead`. Writes `sc01_transitions.blend`; with `--render` also renders `sc01_transitions.mp4`.
  Missing clips are replaced by labelled colour strips so the timing can be judged anyway.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --factory-startup ^
  -P youtube-study\demos\060_sc01_transition_plan\vse_transitions.py -- ^
  --plan youtube-study\demos\060_sc01_transition_plan\transition_plan.json ^
  --clips studio\episodes\s1e01_the_scribe\sc01\layout --out edit\sc01_transitions.blend --render
```
## What the result should look like
A 72 s cut: opens from black on the dawn hermitage, Brahma arrives through a warm gold flash-dissolve, three
cosmic flashes overlap briefly, voices start under the end of the previous shot, the tusk snap is a hard cut, and
the fire swells and dissolves into the lamp flame held at frame centre, then fades to black after the title.
