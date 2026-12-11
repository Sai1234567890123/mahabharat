"""CON-0166 Look: Dwaraka festival night, a vast tapestry of painted paper parasols seen from above, warm lantern glow
blooming through them, Krishna and a companion tiny in the lower right beside floating lotus lanterns."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Tapestry of Painted Parasols, Krishna Tiny in the Lantern Glow"
TARGET_CELL = (1, 4)
CHECKLIST = [
    dict(item="Vast tapestry wall of painted paper parasols filling the frame", src="description", tags=["parasols"], min=0.55),
    dict(item="Two tiny figures (Krishna and companion) in the lower right", src="description", tags=["krishna", "arjuna"], min=0.0005, where="right"),
    dict(item="Glowing paper / lotus lanterns by the water", src="style lighting / vfx", tags=["lanterns"], min=0.01),
    dict(item="Drifting golden motes", src="vfx", tags=["motes"], min=0.0005),
    dict(item="Static high three-quarter look-down", src="style camera_angle", cam=dict(z_min=6, pitch_max=-25)),
    dict(item="Warm golden backlight blooming through translucent parasols, cool teal surroundings", src="lighting", visual=True),
    dict(item="Jewel palette: indigo, violet, vermilion, saffron, teal, ivory over umber", src="palette", visual=True),
    dict(item="Soft storybook painted finish", src="style", visual=True),
]
VISUAL = {5: "partial: warm saffron glow blooms through the parasols round the figures, surroundings dark teal-umber; glow core still hot white near the lanterns",
          6: "pass: indigo, violet, vermilion, saffron, teal and ivory parasols over umber ground",
          7: "partial: posterize + kuwahara give a soft painted look but parasols read as clean CG cones; rim/hub ribs barely visible"}
# preview 2 scored 38.5 (cell), preview 3 (fill 2500, emission 0.12) went too bright/saturated (28.9); lights reset
# toward preview 2 with the denser grid kept (not re-previewed)

JEWELS = [(0.12, 0.1, 0.45), (0.35, 0.12, 0.5), (0.75, 0.12, 0.06), (0.9, 0.45, 0.08), (0.05, 0.4, 0.38),
          (0.55, 0.06, 0.08), (0.2, 0.28, 0.12), (0.85, 0.75, 0.55)]


def build(k):
    import bpy
    rnd = random.Random(3)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.03, 0.03), horizon=(0.03, 0.06, 0.06), strength=1.0)
    k.ground(size=200, c1=(0.05, 0.035, 0.02), c2=(0.12, 0.08, 0.04), scale=1.0)
    mats = [k.mat(f"paper{i}", c, 0.6, emit=c, emit_strength=0.07) for i, c in enumerate(JEWELS)]
    glowm = [k.mat(f"paperglow{i}", c, 0.6, emit=c, emit_strength=0.8) for i, c in enumerate([(1.0, 0.7, 0.3), (1.0, 0.5, 0.15), (0.95, 0.8, 0.5), (0.9, 0.3, 0.1)])]
    rib = k.mat("rib", (0.08, 0.05, 0.03), 0.7)
    fig = (4.2, -4.6)
    glow_c = (3.5, -3.0)
    P = []
    for j in range(10):
        for i in range(13):
            x = -14 + i * 2.3 + (1.15 if j % 2 else 0) + rnd.uniform(-0.4, 0.4)
            y = -8.5 + j * 2.0 + rnd.uniform(-0.3, 0.3)
            if math.hypot(x - fig[0], y - fig[1]) < 2.0 or (y < -6.2 and x > 0):
                continue
            r = rnd.uniform(1.1, 1.6)
            near = math.hypot(x - glow_c[0], y - glow_c[1])
            m = rnd.choice(glowm) if near < 3.6 else rnd.choice(mats)
            z = rnd.uniform(0.6, 1.6)
            tilt = (rnd.uniform(-25, 25), rnd.uniform(-25, 25), rnd.uniform(0, 360))
            c = k.cyl(f"par{i}_{j}", r, r * 0.35, (x, y, z), m, seg=16, r2=0.04, rot=tilt, smooth=False)
            P.append(c)
            P.append(k.torus(f"rim{i}_{j}", r * 0.72, 0.025, (x, y, z + r * 0.1), rib, rot=tilt, seg=24, minor=4))
            P.append(k.cyl(f"hub{i}_{j}", r * 0.18, r * 0.36, (x, y, z), rib, seg=8, r2=0.02, rot=tilt))
            P.append(k.cyl(f"pole{i}_{j}", 0.03, z, (x, y, 0), rib, seg=5))
    par = k.join(P, "parasols")
    k.tag(par, "parasols")
    # river channel in the lower right with floating lotus lanterns
    wat = k.plane("water", 14, 4, (6, -7.6, 0.02), k.mat("water", (0.02, 0.06, 0.07), 0.05))
    L = []
    lm = k.emission("lantern", (1.0, 0.8, 0.45), 18)
    for i in range(9):
        p = (rnd.uniform(0.5, 12), rnd.uniform(-8.8, -6.6), 0.12)
        L.append(k.cyl(f"lotus{i}", 0.38, 0.3, p, lm, seg=8, r2=0.16))
        k.light("POINT", (p[0], p[1], 0.5), color=(1.0, 0.7, 0.35), energy=40, size=0.2)
    lan = k.join(L, "lanterns")
    k.tag(lan, "lanterns")
    for i, c in enumerate([(2.5, -3.0), (4.5, -2.4), (3.4, -1.6)]):
        k.light("POINT", (c[0], c[1], 0.3), color=(1.0, 0.72, 0.38), energy=600, size=1.5)
    k.light("AREA", (-3, 0, 12), color=(0.4, 0.6, 0.58), energy=700, size=20, target=(0, 0, 0))
    # two tiny figures
    k.hero("krishna", (fig[0] - 0.4, fig[1], 0), 20, "mudra")
    k.hero("arjuna", (fig[0] + 0.5, fig[1] + 0.2, 0), -15, "stand")
    import _agent3; _agent3.no_hero_subsurf()
    k.light("SPOT", (fig[0] - 1.5, fig[1] - 3.0, 4.0), color=(1.0, 0.85, 0.6), energy=600, size=0.3, target=(fig[0], fig[1], 0.9), spot=20)
    mo = k.motes((2, -2, 2.5), (9, 6, 1.5), n=180, r=(0.015, 0.035), color=(1.0, 0.8, 0.4), strength=20, seed=5)
    k.tag(mo, "motes")
    k.camera((-1.0, -16.5, 12.5), (0.8, -1.2, 0), lens=35)
    k.post(bloom=1.0, bloom_threshold=0.6, kuwahara=5, posterize=12, ink=0.3, vignette=0.35, saturation=1.15, contrast=8)
