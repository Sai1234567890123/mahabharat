"""CON-0159 Storyboard-to-animatic plate / mandala transition (Sudarshana-chakra plate motif), top-down flat-lay.
TARGET_CELL is in the true 10 x 10 grid of the landscape sheet (see specs/_agent3.py: similarity.sheet_cells assumes
9:16 cells, so build.py's vs_target_cell crops the wrong strip for this spec)."""
import math
import random
TITLE = "Cobalt Mandala Plates, Top-Down Animatic (Sudarshana Chakra Motif)"
TARGET_CELL = (4, 6)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Round ceramic plates laid flat, overlapping / stacking, filling the frame", src="description / animation", tags=["plates"], min=0.35),
    dict(item="Central plate carries a spoked Sudarshana-chakra mandala", src="story purpose", tags=["chakra"], min=0.02, where="center"),
    dict(item="Cobalt / indigo ink rings and petal motifs on the plates", src="lighting/palette", tags=["ink"], min=0.04),
    dict(item="Soft lavender-grey wash ground between plates", src="palette", tags=["ground"], min=0.1),
    dict(item="Flat top-down orthographic-style overhead camera", src="camera", cam=dict(pitch_max=-80, lens_min=50)),
    dict(item="Clean flat even storyboard lighting, no hard shadows", src="lighting", visual=True),
    dict(item="Cobalt/indigo ink on lavender + white porcelain palette", src="palette", visual=True),
]
VISUAL = {5: "pass: even soft overhead key, only faint contact shading",
          6: "partial: cobalt ink on lavender-white reads; porcelain a touch grey, no gold/terracotta folk accents"}


def plate(k, c, r, ink, ink2, porcelain, rnd, name, chakra=False, tilt=0.0):
    x, y, z = c
    P = [k.cyl(name + "_body", r, 0.06, (x, y, z), porcelain, seg=64, r2=r * 0.97)]
    rim = [k.torus(name + "_rim", r * 0.97, r * 0.04, (x, y, z + 0.06), ink, seg=96, minor=6),
           k.torus(name + "_r2", r * 0.8, r * 0.022, (x, y, z + 0.062), ink2, seg=96, minor=6)]
    petals = []
    n = rnd.choice((8, 10, 12))
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(0, 0.2)
        rr = r * 0.88
        petals.append(k.sphere(f"{name}_pet{i}", r * 0.07, (x + math.cos(a) * rr, y + math.sin(a) * rr, z + 0.06), ink2, seg=10,
                               scale=(1.0, 0.45, 0.15)))
        petals[-1].rotation_euler = (0, 0, a)
    if chakra:   # spoked wheel with a flame-tooth rim: Sudarshana
        for i in range(16):
            a = 2 * math.pi * i / 16
            sp = k.box(f"{name}_spoke{i}", (r * 0.55, r * 0.018, 0.01), (x + math.cos(a) * r * 0.33, y + math.sin(a) * r * 0.33, z + 0.065), ink,
                       rot=(0, 0, math.degrees(a)))
            petals.append(sp)
            t = k.cyl(f"{name}_tooth{i}", r * 0.05, 0.01, (x + math.cos(a + 0.2) * r * 0.66, y + math.sin(a + 0.2) * r * 0.66, z + 0.062),
                      ink, seg=3)
            t.rotation_euler = (0, 0, a)
            petals.append(t)
        petals += [k.torus(name + "_hub", r * 0.1, r * 0.02, (x, y, z + 0.065), ink, seg=48, minor=6),
                   k.torus(name + "_ring", r * 0.6, r * 0.02, (x, y, z + 0.065), ink, seg=96, minor=6)]
    else:
        for i in range(rnd.choice((5, 6, 7))):
            a = 2 * math.pi * i / 6
            petals.append(k.sphere(f"{name}_in{i}", r * 0.16, (x + math.cos(a) * r * 0.3, y + math.sin(a) * r * 0.3, z + 0.06), ink, seg=12,
                                   scale=(1.0, 0.4, 0.1)))
            petals[-1].rotation_euler = (0, 0, a)
        petals.append(k.torus(name + "_c", r * 0.15, r * 0.015, (x, y, z + 0.062), ink, seg=48, minor=6))
    return P, rim + petals


def build(k):
    k.render_setup(samples=20, style="anime", exposure=0.3, look="AgX - Base Contrast")
    k.world_sky(zenith=(0.8, 0.8, 0.9), horizon=(0.8, 0.8, 0.9), strength=0.8)
    g = k.plane("wash", 80, 80, (0, 0, 0), k.mat_noise("lavender", (0.5, 0.48, 0.78), (0.56, 0.54, 0.84), scale=2.0, rough=1.0, bump=0.02))
    k.tag(g, "ground")
    porcelain = k.mat("porcelain", (0.74, 0.73, 0.9), 0.35, spec=0.3)
    ink = k.mat("cobalt", (0.05, 0.05, 0.38), 0.5)
    ink2 = k.mat("ink_blue", (0.12, 0.2, 0.6), 0.5)
    rnd = random.Random(14)
    layout = [((0, 0, 0.12), 3.1, True), ((-6.6, 0.6, 0.0), 3.0, False), ((6.4, 1.8, 0.0), 2.9, False),
              ((-3.6, -4.8, 0.06), 2.6, False), ((3.4, -4.4, 0.03), 2.5, False), ((-3.0, 4.9, 0.03), 2.4, False),
              ((3.9, 5.0, 0.06), 2.6, False), ((-9.6, -3.8, 0.0), 2.5, False), ((9.7, -2.8, 0.03), 2.6, False)]
    for i, (c, r, ch) in enumerate(layout):
        body, deco = plate(k, c, r, ink, ink2, porcelain, rnd, f"plate{i}", chakra=ch)
        for o in body:
            k.tag(o, "plates")
        for o in deco:
            k.tag(o, "chakra" if ch else "ink")
    # soft flat studio key from overhead, big area, plus fill
    k.light("AREA", (0, -3, 25), color=(1.0, 0.98, 0.95), energy=9000, size=30, target=(0, 0, 0))
    k.camera((0, 0, 34), (0, 0.0001, 0), lens=60)
    k.post(bloom=0.0, posterize=12, ink=0.9, ink_color=(0.1, 0.12, 0.45), vignette=0.1, saturation=1.05)
