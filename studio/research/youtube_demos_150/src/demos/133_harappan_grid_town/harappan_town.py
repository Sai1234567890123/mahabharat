"""Study 133 (humanity's first civilisation, off-topic): a procedural Indus-style mud-brick town as an ancient
backdrop: N-S / E-W street grid, courtyard houses, a great bath with steps, covered drains, a citadel mound.
blender -b --factory-startup -P harappan_town.py -- --out <dir> [--blocks 6] [--seed 3]"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import scene_kit as K
A = K.args(); OUT = bpy.path.abspath(A.get("out", "//out")); os.makedirs(OUT, exist_ok=True)
K.clear(); random.seed(int(A.get("seed", 3))); n = int(A.get("blocks", 6))
BR, BR2, WA = K.mat("M_brick", (0.62, 0.38, 0.22), r=0.9), K.mat("M_brick_dark", (0.48, 0.28, 0.16), r=0.9), K.mat("M_water", (0.1, 0.25, 0.3), r=0.05)
K.box("Ground", (n * 9, n * 9, -0.05), (n * 30, n * 30, 0.1), K.mat("M_earth", (0.55, 0.42, 0.28)))
for i in range(n):
    for j in range(n):
        x0, y0 = i * 18, j * 18
        for h in range(random.randint(2, 4)):            # houses round a courtyard
            w, d, ht = random.uniform(4, 6), random.uniform(4, 6), random.uniform(2.6, 5.2)
            sx = x0 + (0 if h % 2 == 0 else 8); sy = y0 + (0 if h < 2 else 8)
            K.box(f"House_{i}{j}{h}", (sx + w / 2, sy + d / 2, ht / 2), (w, d, ht), random.choice([BR, BR2]))
        K.box(f"Drain_{i}{j}", (x0 + 7, y0 + 16.5, 0.08), (14, 0.6, 0.16), BR2)
cx = cy = n * 9                                           # citadel mound + great bath
K.box("Citadel_mound", (cx, -30, 3), (40, 24, 6), BR2)
K.box("GreatBath_rim", (cx, -30, 6.6), (14, 9, 1.2), BR); K.box("GreatBath_water", (cx, -30, 6.9), (11, 6, 0.4), WA)
for s in range(4): K.box(f"Bath_step_{s}", (cx - 6.5 + s * 0.4, -30, 6.2 + s * 0.3), (0.4, 3, 0.3), BR)
K.look((cx + 70, -110, 55), (cx, cy - 20, 0), lens=30); K.bible_light(sun_el=28)
K.render(os.path.join(OUT, "harappan_town.png"))
