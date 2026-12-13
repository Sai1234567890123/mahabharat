"""CON-0243 Colour-script / production-design manifesto: maximalist painted palace wall (Hastinapur sabha)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Maximalist Painted Palace Wall: Miniature Murals and Patterned Drapes"
TARGET_CELL = (3, 6)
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
VISUAL = {
    5: "partial: soft warm window key from upper left with a diya glow; reads more as gallery light than fresco bounce",
    6: "partial: deep maroon wall, ochre/vermilion/malachite/cyan paint and gold drapes; mural pigments too saturated and posterised vs the reel's muted miniatures",
    7: "partial: three crowded panels, patterned drapes, brass ware; paintings are abstract patch mosaics with toy figures, not real miniature compositions",
}

PAL = [(0.55, 0.32, 0.06), (0.6, 0.1, 0.04), (0.08, 0.3, 0.16), (0.7, 0.5, 0.12), (0.06, 0.25, 0.32), (0.75, 0.62, 0.42),
       (0.35, 0.2, 0.1), (0.8, 0.7, 0.5)]


def panel(k, a4, cx, cz, w, h, rnd, i, arched=False):
    """carved grey-gilt frame + painted miniature with a few raised figures"""
    fm = k.mat_noise(f"frame{i}", (0.08, 0.075, 0.06), (0.2, 0.18, 0.14), scale=30, rough=0.6, metal=0.3, bump=1.2)
    t = 0.09
    F = [k.box(f"fr{i}_t", (w + 2 * t, 0.06, t), (cx, -0.03, cz + h / 2 + t / 2), fm),
         k.box(f"fr{i}_b", (w + 2 * t, 0.06, t), (cx, -0.03, cz - h / 2 - t / 2), fm),
         k.box(f"fr{i}_l", (t, 0.06, h), (cx - w / 2 - t / 2, -0.03, cz), fm),
         k.box(f"fr{i}_r", (t, 0.06, h), (cx + w / 2 + t / 2, -0.03, cz), fm),
         k.box(f"fr{i}_in", (w + 0.03, 0.03, h + 0.03), (cx, -0.005, cz), k.mat("mat_board", (0.45, 0.4, 0.3), rough=0.9))]
    k.tag(k.join(F, f"frame{i}"), "murals")
    pal = PAL[:]
    rnd.shuffle(pal)
    paint = a4.mural_mat(f"paint{i}", pal[:6], scale=rnd.uniform(12, 18), seed=i * 3.1)
    P = [k.plane(f"paint{i}", w - 0.06, h - 0.06, (cx, -0.025, cz), paint, rot=(90, 0, 0))]
    figm = k.mat(f"fig{i}", rnd.choice(PAL), rough=0.7)
    for j in range(rnd.randint(2, 4)):
        s = h * rnd.uniform(0.25, 0.4)
        P += a4.figurine(k, (cx + rnd.uniform(-w / 3, w / 3), -0.04, cz - h / 2 + 0.05), s, figm, rnd, name=f"pf{i}_{j}")
    if arched:
        P.append(k.arch((cx - w * 0.38, -0.045, cz + h * 0.05), (cx + w * 0.38, -0.045, cz + h * 0.05), h * 0.3, 0.03,
                        m=k.mat(f"archm{i}", (0.75, 0.66, 0.5)), name=f"pa{i}", pointed=0.7))
    k.tag(k.join(P, f"mural{i}"), "murals")


def build(k):
    import _agent4 as a4
    rnd = random.Random(243)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.2, 0.12, 0.1), horizon=(0.3, 0.2, 0.15), strength=0.3)
    wall = k.mat_noise("maroon_wall", (0.05, 0.004, 0.007), (0.1, 0.01, 0.013), scale=3, rough=0.85, bump=0.4, detail=8)
    k.tag(k.box("wall", (14, 0.2, 8), (0, 0.1, 1.8), wall), "wall")
    panel(k, a4, -0.75, 1.75, 0.8, 1.15, rnd, 0)
    panel(k, a4, 0.62, 2.18, 0.68, 0.6, rnd, 1, arched=True)
    panel(k, a4, 0.62, 1.22, 0.68, 0.7, rnd, 2)
    # patterned jewel drapes gathered at both edges
    for sx in (-1, 1):
        dm = a4.mural_mat(f"drape{sx}", [(0.02, 0.1, 0.13), (0.25, 0.15, 0.02), (0.02, 0.09, 0.04), (0.2, 0.02, 0.02)],
                          scale=14, seed=sx)
        folds = []
        for j in range(7):
            x = sx * (1.62 + j * 0.06)
            pts = [(x, -0.15 - 0.05 * (j % 2), 3.6), (x + sx * 0.05, -0.2, 2.2), (x - sx * 0.03, -0.15, 0.4)]
            folds.append(k.ribbon(f"fold{sx}_{j}", pts, [0.14, 0.15, 0.16], dm, up=(0, 1, 0)))
        k.tag(k.join(folds, f"drape{sx}"), "drapes")
    # carved ledge with brass diya and kalash
    k.tag(k.box("ledge", (3.0, 0.3, 0.08), (0.0, -0.15, 0.55), k.mat("ledge_m", (0.12, 0.06, 0.04), rough=0.6)), "wall")
    brass = k.mat("brass", (0.8, 0.55, 0.2), rough=0.25, metal=1.0)
    L = [k.cyl("diya_base", 0.07, 0.12, (0.0, -0.15, 0.59), brass, r2=0.03),
         k.sphere("diya_bowl", 0.08, (0.0, -0.15, 0.73), brass, scale=(1, 1, 0.4)),
         k.cyl("kalash", 0.05, 0.08, (-1.2, -0.15, 0.59), brass, r2=0.11),
         k.sphere("kalash_b", 0.12, (-1.2, -0.15, 0.75), brass),
         k.cyl("kalash_n", 0.05, 0.1, (-1.2, -0.15, 0.85), brass)]
    k.tag(k.join(L, "lamps"), "lamps")
    k.tag(k.sphere("flame", 0.025, (0.0, -0.15, 0.8), k.emission("flame_m", (1.0, 0.55, 0.15), 30), scale=(1, 1, 2)), "lamps")
    k.light("POINT", (0.0, -0.25, 0.85), color=(1.0, 0.55, 0.2), energy=8, size=0.05)
    # warm daylight from upper left window + soft bounce
    k.light("AREA", (-3.5, -4, 4), color=(1.0, 0.85, 0.65), energy=600, size=4, target=(0, 0, 1.7))
    k.light("AREA", (2, -5, 0.5), color=(0.9, 0.55, 0.4), energy=150, size=5, target=(0, 0, 1.7))
    k.camera((0.0, -5.0, 1.75), (0.0, 0, 1.72), lens=50)
    k.post(vignette=0.35, contrast=12, saturation=1.1, bloom=0.3)
