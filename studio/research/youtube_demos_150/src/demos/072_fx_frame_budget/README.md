Demonstrates study 072's production planning (acts with a day budget, count drawings first, loop wherever possible, ones only for impacts) as a free script that turns the S1E01 sc01 shot cards into a hand-drawn 2D FX drawing budget; the sample output targets S09 (tusk snap) and S11 (lamp radiance).

# 072 FX frame budget (from Shrimpy, "I Spent 30 Days ANIMATING this FIGHT SCENE!!")

An illustrator animates a 2D fight in 30 days: one day of storyboard, three acts of eight days, five days of FX and
finishing. Act 1 went fast because running and breathing were 4 to 7 frame loops; act 2 (hand-to-hand, no loops) had
three times the drawings and nearly broke the schedule. He caught up with a one-stroke fill tool, an automatic rim-light
plugin instead of drawn highlights, a sound designer working from the rough, and reusable smears, impact frames and
speed lines. Totals he gives: 396 frames, about 115 hours.

## Files
- `fx_frame_budget.py` plain Python 3 (no Blender). Reads `shots.json`, finds FX words per shot, applies our grade rule
  (S bespoke, A library plus ones-only touch-ups, B/C library) and his loop logic, writes `fx_budget.md`.
- `fx_budget.md` the output for S1E01 sc01, generated here on 2026-12-12 from the repo's `shots.json`.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
python youtube-study\demos\072_fx_frame_budget\fx_frame_budget.py --shots studio\episodes\s1e01_the_scribe\sc01\shots.json --hours-per-week 10
```
Change `--loop`, `--hours-per-drawing` after the first real FX shot is drawn and timed.

## What the result should look like
A table per shot. Current run: 62 new drawings, about 8 hours, almost all in S11 (lamp radiance, 36 drawings) and S09
(flash, impact, snap on ones). Everything else comes from the FX library, which is why building the library first (step 9)
pays off.

## Limits
Keyword matching is rough: "palm-leaf" counts as leaves in S08. Read the table, then adjust by hand. The hour rate for FX
is a guess, lower than his 0.29 h per full character frame.
