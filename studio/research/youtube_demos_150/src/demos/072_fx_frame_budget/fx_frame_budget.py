"""Study 072 demo: plan hand-drawn 2D FX for an episode the way Shrimpy planned his 30-day fight:
split the work into acts with a day budget, count drawings before drawing, and loop wherever possible.

His numbers (video, 12:03): 396 frames, about 115 hours, of which 4 to 7 frame loops made act 1 fast and
no-loop hand-to-hand made act 2 take three times as many drawings.

Reads studio/episodes/<ep>/sc01/shots.json (our shot cards), finds FX words in each shot's action/motion/camera
(fire, smoke, flash, light, dust...), and estimates drawings per shot:
  loopable FX (fire, smoke, incense, leaves, water) -> one loop of LOOP drawings, reused for the whole shot
  one-off FX (flash, impact, burst, snap, vanish, appear, radiance) -> drawn for its length, on ones or twos
Grade sets what is hand-drawn (pipeline step 4/9): S = bespoke, A = library plus touch-up, B/C = library only.

  python3 fx_frame_budget.py --shots <repo>/studio/episodes/s1e01_the_scribe/sc01/shots.json --hours-per-week 10
No Blender, no network. Writes fx_budget.md next to this script (or --out).
"""
import argparse
import json
import math
import pathlib
import re

ap = argparse.ArgumentParser()
ap.add_argument("--shots", required=True)
ap.add_argument("--out", default=str(pathlib.Path(__file__).with_name("fx_budget.md")))
ap.add_argument("--fps", type=int, default=24)
ap.add_argument("--loop", type=int, default=6, help="drawings in one FX loop (he used 4-7)")
ap.add_argument("--hours-per-drawing", type=float, default=0.15, help="FX drawing incl. clean-up; his character frames ran ~0.29 h")
ap.add_argument("--hours-per-week", type=float, default=10)
a = ap.parse_args()

LOOPABLE = ["fire", "flame", "smoke", "incense", "leaves", "river", "mist", "drone", "glow", "lamp"]
ONE_OFF = {"flash": (2, 1), "impact": (2, 1), "snap": (4, 1), "burst": (6, 1), "vanish": (12, 2), "appear": (12, 2),
           "manifest": (12, 2), "radiance": (24, 2), "swells": (24, 2), "cosmic": (36, 2), "light": (12, 2)}  # (frames, ones=1/twos=2)

data = json.loads(pathlib.Path(a.shots).read_text(encoding="utf-8"))
rows, total_draw, total_hours = [], 0, 0.0
for s in data["shots"]:
    text = " ".join([s.get("action", ""), s.get("camera", ""), " ".join(s.get("motion", []))]).lower()
    grade = s.get("grade", "C")
    loops = sorted({w for w in LOOPABLE if re.search(rf"\b{w}", text)})
    ones = sorted({w for w in ONE_OFF if re.search(rf"\b{w}", text)})
    drawings, notes = 0, []
    if loops:
        drawings += a.loop if grade in "SA" else 0
        notes.append(f"loop {'/'.join(loops)}: {a.loop} drawings" if grade in "SA" else f"loop {'/'.join(loops)}: library")
    for w in ones:
        frames, step = ONE_OFF[w]
        n = math.ceil(frames / step)
        if grade == "S" or (grade == "A" and step == 1):
            drawings += n; notes.append(f"{w}: {n} on {'ones' if step == 1 else 'twos'}")
        else:
            notes.append(f"{w}: library")
    hours = drawings * a.hours_per_drawing * (1.0 if grade == "S" else 0.6)
    total_draw += drawings; total_hours += hours
    rows.append(f"| {s['id']} | {grade} | {s.get('dur', 0)} s | {'; '.join(notes) or 'none'} | {drawings} | {hours:.1f} |")

weeks = total_hours / a.hours_per_week if a.hours_per_week else 0
md = [f"# FX drawing budget: {data.get('title', '')}", "",
      f"Assumptions: loop = {a.loop} drawings, {a.hours_per_drawing} h per FX drawing (A shots x0.6), {a.fps} fps.",
      "Library = reuse from `studio/fx/` (step 9), no new drawing.", "",
      "| Shot | Grade | Length | FX found | New drawings | Hours |", "|---|---|---|---|---|---|", *rows, "",
      f"**Total: {total_draw} new drawings, about {total_hours:.1f} hours, {weeks:.1f} weeks at {a.hours_per_week} h/week.**", "",
      "Plan like the video: one act at a time, the hardest (no-loop) shots first while energy is high, and send the",
      "rough FX timing to sound (step 12) before the clean-up pass so both run in parallel."]
pathlib.Path(a.out).write_text("\n".join(md) + "\n", encoding="utf-8")
print("\n".join(md))
