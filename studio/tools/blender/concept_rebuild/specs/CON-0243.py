"""CON-0243 Colour-script / production-design manifesto: maximalist painted palace wall (Hastinapur sabha)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Maximalist Painted Palace Wall: Miniature Murals and Patterned Drapes"
CHECKLIST = [
    dict(item="Framed Ajanta / Pahari style mural panels crowd the wall", src="description / story", tags=["murals"], min=0.12),
    dict(item="Deep maroon painted palace wall behind the hang", src="style palette", tags=["wall"], min=0.15),
    dict(item="Patterned jewel-toned drapes framing the wall", src="story", tags=["drapes"], min=0.01),
    dict(item="Brass lamp / layered ornament practicals", src="story / lighting", tags=["lamps"], min=0.003),
    dict(item="Eye-level macro mural crop, flat to the wall", src="style camera", cam=dict(pitch_min=-8, pitch_max=8, lens_min=35)),
    dict(item="Warm natural daylight with soft fresco bounce", src="lighting", visual=True),
    dict(item="Ochre, vermilion, malachite, maroon, turmeric gold palette", src="lighting / style palette", visual=True),
    dict(item="Dense, celebratory maximalist abundance (never minimal)", src="vfx / story", visual=True),
]
TARGET_CELL = (3, 6)
VISUAL = {5: "partial: warm key and a brass diya glow, but frame is dim; daylight reads more like lamplight",
          6: "partial: maroon wall, ochre/malachite/cerulean paint and grey-gilt frames; vermilion and turmeric gold weak",
          7: "partial: macro crop of a salon hang (matches the reel's gallery beat) but the miniatures are flat blobs, not dense painted scenes"}

PAL = [(0.55, 0.32, 0.06), (0.6, 0.1, 0.04), (0.08, 0.3, 0.16), (0.7, 0.5, 0.12), (0.06, 0.25, 0.32), (0.75, 0.62, 0.42)]


def mural(k, name, w, h, loc, rnd):
    """painted miniature: noisy ground + bands + a few flat figure blobs, inside a carved grey-gilt frame"""
    x, y, z = loc
    c1, c2 = rnd.sample(PAL, 2)
    P = [k.box(name + "_bg", (w, 0.04, h), (x, y, z), k.mat_noise(name + "_paint", c1, c2, scale=rnd.uniform(6, 14), rough=0.8, bump=0.1, detail=12))]
    for i in range(rnd.randint(3, 6)):
        c = rnd.choice(PAL)
        fx = x + rnd.uniform(-0.35, 0.35) * w
        fz = z + rnd.uniform(-0.35, 0.3) * h
        fm_ = k.mat(f"{name}_fm{i}", c, rough=0.7)
        bh = h * rnd.uniform(0.12, 0.2)
        P.append(k.sphere(f"{name}_fig{i}", 1.0, (fx, y - 0.03, fz), fm_, seg=12, scale=(w * rnd.uniform(0.05, 0.09), 0.01, bh)))
        P.append(k.sphere(f"{name}_hd{i}", w * 0.035, (fx, y - 0.035, fz + bh * 1.1), k.mat("skin_paint", (0.45, 0.25, 0.12), rough=0.7), seg=10,
                          scale=(1, 0.2, 1.2)))
    if rnd.random() < 0.5:   # cusped arch window inside the miniature
        P.append(k.arch((x - w * 0.35, y - 0.04, z + h * 0.15), (x + w * 0.35, y - 0.04, z + h * 0.15), h * 0.2, 0.04,
                        m=k.mat(name + "_am", (0.85, 0.75, 0.55), rough=0.6), name=name + "_arch", pointed=0.5))
    murals = k.join(P, name)
    fm = k.mat_noise(name + "_frame", (0.1, 0.09, 0.07), (0.3, 0.26, 0.18), scale=30, rough=0.6, metal=0.2, bump=0.8)
    t = 0.16
    F = [k.box(name + "_ft", (w + 2 * t, 0.12, t), (x, y + 0.02, z + h / 2 + t / 2), fm),
         k.box(name + "_fb", (w + 2 * t, 0.12, t), (x, y + 0.02, z - h / 2 - t / 2), fm),
         k.box(name + "_fl", (t, 0.12, h), (x - w / 2 - t / 2, y + 0.02, z), fm),
         k.box(name + "_fr", (t, 0.12, h), (x + w / 2 + t / 2, y + 0.02, z), fm)]
    return murals, k.join(F, name + "_frm")


def build(k):
    rnd = random.Random(43)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.3, 0.2, 0.15), horizon=(0.4, 0.3, 0.2), strength=0.2)
    wall = k.box("wall", (16, 0.3, 9), (0, 0.2, 3.5), k.mat_noise("maroon_lime", (0.2, 0.012, 0.02), (0.28, 0.02, 0.03), scale=3, rough=0.9, bump=0.15))
    k.tag(wall, "wall")
    dado = k.box("dado", (16, 0.4, 0.8), (0, 0.0, -0.6), k.mat_noise("dado", (0.3, 0.2, 0.1), (0.5, 0.36, 0.16), scale=12, rough=0.6, bump=0.6))
    k.tag(dado, "wall")
    # salon hang of miniature murals
    # macro mural crop: tall miniature left, two stacked miniatures right (cell layout)
    hang = [(-0.95, 2.5, 1.4, 2.6), (0.95, 3.35, 1.2, 1.2), (0.97, 1.65, 1.3, 1.2), (-3.0, 2.5, 1.3, 2.0), (3.0, 2.5, 1.2, 1.8)]
    for i, (x, z, w, h) in enumerate(hang):
        m, f = mural(k, f"mural{i}", w, h, (x, -0.0, z), rnd)
        k.tag(m, "murals"); k.tag(f, "murals")
    # gilt cornice band with bead garland
    gm = k.mat("gilt", (0.75, 0.5, 0.15), rough=0.3, metal=1.0)
    k.tag(k.box("cornice", (16, 0.5, 0.2), (0, -0.05, 5.0), gm), "wall")
    beads = [k.sphere(f"bd{j}", 0.07, (-8 + j * 0.2, -0.32, 4.85), gm, seg=8) for j in range(80)]
    k.tag(k.join(beads, "garland"), "wall")
    # patterned drapes at both edges: folded ribbons in jewel tones
    dcols = [((0.5, 0.02, 0.03), (0.75, 0.42, 0.05)), ((0.02, 0.28, 0.25), (0.6, 0.45, 0.08)), ((0.55, 0.15, 0.02), (0.25, 0.02, 0.15))]
    for side in (-1, 1):
        for j in range(2):
            ca, cb = dcols[(j + (side > 0)) % 3]
            dm = k.mat_noise(f"drape{side}{j}", ca, cb, scale=25, rough=0.65, bump=0.3, detail=2)
            x0 = side * (2.05 + j * 0.3)
            pts = [(x0 + side * 0.05 * math.sin(t), -0.6 - j * 0.15 - 0.15 * math.sin(t * 2.2 + j), 5.4 - t * 0.85) for t in range(9)]
            k.tag(k.ribbon(f"drape{side}_{j}", pts, [0.55] * 9, dm, up=(0, 1, 0)), "drapes")
        continue
        sw = [(side * 4.4 + side * -1.0 * math.sin(t / 8 * math.pi), -0.9, 5.2 - t * 0.12 - 0.6 * math.sin(t / 8 * math.pi)) for t in range(9)]
        k.tag(k.ribbon(f"swag{side}", sw, [0.35] * 9, k.mat_noise(f"swagm{side}", (0.7, 0.45, 0.04), (0.5, 0.05, 0.05), scale=30, rough=0.5), up=(0, 1, 0)), "drapes")
    # brass diya stands
    bm = k.mat("brass", (0.8, 0.55, 0.2), rough=0.25, metal=1.0)
    fl = k.emission("flame", (1.0, 0.6, 0.2), 40)
    for x in (0.02,):      # small brass diya on a wall bracket between the frames
        L = [k.cyl(f"brk{x}", 0.08, 0.06, (x, -0.1, 1.45), bm, r2=0.12),
             k.cyl(f"bowl{x}", 0.07, 0.06, (x, -0.15, 1.51), bm, r2=0.11),
             k.sphere(f"fl{x}", 0.025, (x, -0.15, 1.6), fl, scale=(1, 1, 2))]
        k.tag(k.join(L, f"lamp{x}"), "lamps")
        k.light("POINT", (x, -0.25, 1.65), color=(1.0, 0.6, 0.25), energy=8, size=0.05)
    k.tag(k.box("floor", (20, 6, 0.2), (0, -2.5, -1.1), k.mat_noise("floor", (0.25, 0.08, 0.04), (0.4, 0.2, 0.08), scale=6, rough=0.4)), "wall")
    # warm daylight from a high window on the left, soft bounce from the front
    k.light("AREA", (-6, -6, 7), color=(1.0, 0.82, 0.6), energy=500, size=4, target=(0, 0, 2.5))
    k.light("AREA", (2, -9, 2.5), color=(1.0, 0.75, 0.55), energy=150, size=8, target=(0, 0, 2.5))
    k.camera((0.0, -5.6, 2.5), (0.0, 0, 2.5), lens=50)
    k.post(vignette=0.3, contrast=10, saturation=1.1, bloom=0.3)
