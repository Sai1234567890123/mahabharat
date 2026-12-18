"""Mood curve: does each scene get colder and darker as the story darkens? (study 034: five locations, each moodier)
Runs in Blender's Python (no extra packages):
  blender -b -P mood_curve.py -- --stills <folder> [--order S01,S02,...] [--out mood_curve]
Reads every PNG/JPG in the folder (e.g. world/hermitage/checks/ or the teaser key frames), measures mean luminance,
saturation and warmth (R minus B), writes <out>.csv and a small <out>.svg line chart, and flags any step where the
planned arc is broken (pass --arc colder to expect warmth to fall, or --arc warmer). Not run here."""
import bpy, sys, os, csv, argparse, colorsys

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--stills", required=True)
ap.add_argument("--order", default="")
ap.add_argument("--arc", default="", choices=["", "colder", "warmer"])
ap.add_argument("--out", default="mood_curve")
a = ap.parse_args(argv)

files = sorted(f for f in os.listdir(a.stills) if f.lower().endswith((".png", ".jpg", ".jpeg")))
if a.order:
    keys = a.order.split(",")
    files = [f for k in keys for f in files if f.startswith(k)]
rows = []
for f in files:
    im = bpy.data.images.load(os.path.join(a.stills, f))
    px = im.pixels[:]; n = len(px) // 4; step = max(1, n // 4000)
    L = S = W = 0.0; c = 0
    for i in range(0, n, step):
        r, g, b = px[i * 4], px[i * 4 + 1], px[i * 4 + 2]
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        L += 0.2126 * r + 0.7152 * g + 0.0722 * b; S += s; W += r - b; c += 1
    bpy.data.images.remove(im)
    rows.append((f, round(L / c, 3), round(S / c, 3), round(W / c, 3)))
    print(f"[034] {f}: lum {L/c:.3f} sat {S/c:.3f} warmth {W/c:+.3f}")

flags = []
for (f0, _, _, w0), (f1, _, _, w1) in zip(rows, rows[1:]):
    if a.arc == "colder" and w1 > w0 + 0.02: flags.append(f"{f1} is warmer than {f0}")
    if a.arc == "warmer" and w1 < w0 - 0.02: flags.append(f"{f1} is colder than {f0}")
with open(a.out + ".csv", "w", newline="") as fh:
    wr = csv.writer(fh); wr.writerow(["still", "luminance", "saturation", "warmth_r_minus_b"]); wr.writerows(rows)

# tiny SVG: three lines, one point per still
W_, H_, P = 640, 260, 30
def line(idx, colour, lo, hi):
    if not rows: return ""
    pts = []
    for i, r in enumerate(rows):
        x = P + i * (W_ - 2 * P) / max(1, len(rows) - 1)
        y = H_ - P - (r[idx] - lo) / (hi - lo) * (H_ - 2 * P)
        pts.append(f"{x:.0f},{y:.0f}")
    return f'<polyline fill="none" stroke="{colour}" stroke-width="2" points="{" ".join(pts)}"/>'
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_}" height="{H_}" font-family="sans-serif" font-size="11">',
       f'<rect width="{W_}" height="{H_}" fill="#fff"/>',
       line(1, "#444", 0, 1), line(2, "#3E5A86", 0, 1), line(3, "#C8862F", -0.5, 0.5),
       f'<text x="{P}" y="16">luminance (grey), saturation (blue), warmth R-B (gold); {len(rows)} stills</text>']
for i, r in enumerate(rows):
    x = P + i * (W_ - 2 * P) / max(1, len(rows) - 1)
    svg.append(f'<text x="{x:.0f}" y="{H_-8}" text-anchor="middle">{r[0][:3]}</text>')
svg.append("</svg>")
open(a.out + ".svg", "w").write("\n".join(svg))
print("[034] flags:", flags or "none")
