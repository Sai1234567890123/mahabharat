"""Study 140 (has AI solved reverse engineering?, off-topic): reverse-engineer a reference image into a blockout.
Reads a picture, finds the horizon row (largest vertical brightness change), the 5 main colours (k-means), and
the dark masses along the bottom; builds a ground, a sky colour, mass boxes at those columns, and a camera pitched
so the horizon sits where it is in the picture. Renders it beside the reference.
blender -b --factory-startup -P image_to_blockout.py -- --image ref.png --out <dir>"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import scene_kit as K
A = K.args(); OUT = bpy.path.abspath(A.get("out", "//out")); os.makedirs(OUT, exist_ok=True)
import numpy as np
K.clear(); im = bpy.data.images.load(A["image"]); w, h = im.size
px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1, :, :3]
lum = px @ [0.2126, 0.7152, 0.0722]; rows = lum.mean(1); hz = int(np.argmax(np.abs(np.diff(rows[h // 6: 5 * h // 6]))) + h // 6)
X = px.reshape(-1, 3)[::17]; C = X[np.random.default_rng(1).choice(len(X), 5, replace=False)]
for _ in range(12):
    lab = np.argmin(((X[:, None] - C[None]) ** 2).sum(-1), 1); C = np.array([X[lab == k].mean(0) if (lab == k).any() else C[k] for k in range(5)])
sky = tuple(px[: max(hz - 5, 1)].reshape(-1, 3).mean(0)); gnd = tuple(px[hz + 5:].reshape(-1, 3).mean(0))
K.box("Ground", (0, 50, -0.05), (400, 400, 0.1), K.mat("M_ground", gnd))
cols = lum[: hz].mean(0); dark = []
for c in np.argsort(cols):                                 # darkest columns, at least w/10 apart
    if all(abs(int(c) - d) > w // 10 for d in dark): dark.append(int(c))
    if len(dark) == 6: break
for i, cx in enumerate(sorted(dark)):
    x = (cx / w - 0.5) * 60; c = tuple(C[np.argmin(C @ [0.2126, 0.7152, 0.0722])])
    hgt = 6 + 14 * float(1 - cols[cx] / max(cols.max(), 1e-3)); K.box(f"Mass_{i}", (x, 45, hgt / 2), (6, 6, hgt), K.mat(f"M_mass{i}", c))
pitch = (0.5 - hz / h) * 40                               # horizon above centre = camera looking down
cam = K.look((0, -10, 1.7), (0, 40, 1.7 - math.tan(math.radians(pitch)) * 50), lens=28)
K.bible_light(sky=sky)
K.render(os.path.join(OUT, "blockout.png"))
open(os.path.join(OUT, "analysis.txt"), "w").write(f"horizon_row {hz}/{h}\npitch_deg {pitch:.1f}\npalette {np.round(C, 3).tolist()}\n")
