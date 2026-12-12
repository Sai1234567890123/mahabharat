"""CON-0242 Hyper-ornate carved temple/palace facade study: stacked deity tiers and makara arches (Hastinapur)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Carved Sandstone Facade: Stacked Deity Tiers"
CHECKLIST = [
    dict(item="Stacked tiers of deity figures in niches fill the frame", src="description / camera", tags=["deities"], min=0.12),
    dict(item="Makara / torana arches crowning the niches", src="camera", tags=["arches"], min=0.04),
    dict(item="Layered cornice mouldings, garlands and wall fabric (zero sky)", src="description", tags=["facade"], min=0.4),
    dict(item="Flat-to-slightly-low perpendicular elevation, frame filled", src="camera", cam=dict(pitch_min=0, pitch_max=15, lens_min=35)),
    dict(item="Harsh raking side sunlight carving razor micro-shadows", src="lighting", visual=True),
    dict(item="Warm cream sandstone, pale ochre, olive moss flecks, charcoal crevices", src="lighting palette", visual=True),
    dict(item="Dense hypnotic ornament, 100% sculptural texture", src="vfx / story", visual=True),
]
TARGET_CELL = (7, 3)
VISUAL = {
    4: "partial: warm sun rakes from the left with soft micro-shadows; shadows too soft and even to read as harsh",
    5: "pass: warm cream sandstone and pale ochre dominate like the reel cell; moss flecks faint, crevices brown not charcoal",
    6: "partial: tiered niches fill the frame but figures read as repeated simple dolls, far less ornament than the reel",
}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=1.0)
    k.world_sky(zenith=(0.35, 0.4, 0.5), horizon=(0.5, 0.45, 0.38), strength=0.25)
    stone = k.mat_noise("cream_sandstone", (0.42, 0.33, 0.18), (0.72, 0.6, 0.38), scale=9, rough=0.85, bump=0.9, detail=10)
    moss = k.mat_noise("moss_stone", (0.22, 0.22, 0.1), (0.55, 0.48, 0.3), scale=5, rough=0.9, bump=1.0)
    rnd = random.Random(9)
    fac = [k.box("wall", (24, 1.0, 16), (0, 0.6, 4), moss)]
    dei, arc = [], []
    tiers = [(-0.6, 1.9), (1.9, 1.3), (3.7, 1.7), (6.0, 1.2), (7.8, 1.5)]       # (base z, figure scale)
    for ti, (z, s) in enumerate(tiers):
        # cornice: projecting slab + drip moulding + bead garland
        fac.append(k.box(f"cornice{ti}", (24, 0.9, 0.22), (0, -0.25, z), stone))
        fac.append(k.box(f"drip{ti}", (24, 0.6, 0.12), (0, -0.15, z - 0.17), stone))
        fac.append(k.box(f"band{ti}", (24, 0.5, 0.1), (0, -0.05, z + 0.17), stone))
        beads = [k.sphere(f"bead{ti}_{j}", 0.06, (-12 + j * 0.16, -0.62, z - 0.05), stone, seg=6) for j in range(150)]
        fac.append(k.join(beads, f"garland{ti}"))
        # niches with deities, pilasters between, makara arch on top
        step = s * 0.95
        x = -11.0 + (ti % 2) * step * 0.5
        parts, ap = [], []
        while x < 11.0:
            fac.append(k.box(f"niche{ti}_{int(x * 10)}", (step * 0.8, 0.3, s * 1.15), (x, 0.0, z + 0.11 + s * 0.575),
                             k.mat_noise("niche_back", (0.3, 0.24, 0.12), (0.55, 0.45, 0.26), scale=6, rough=0.9, bump=0.8)))
            fs = s * rnd.uniform(0.95, 1.05)
            parts += a4.figurine(k, (x, -0.25, z + 0.11), fs, stone, rnd, name=f"d{ti}_{int(x * 10)}")
            for sx in (-1, 1):
                fac.append(k.pillar((x + sx * step * 0.47, -0.2, z + 0.11), h=s * 1.15, r=s * 0.045, m=stone, bands=3,
                                    name=f"pil{ti}_{int(x * 10)}_{sx}"))
            ap.append(k.arch((x - step * 0.42, -0.3, z + 0.11 + s * 1.15), (x + step * 0.42, -0.3, z + 0.11 + s * 1.15),
                             s * 0.35, s * 0.08, m=stone, name=f"mk{ti}_{int(x * 10)}", pointed=0.6))
            ap.append(k.sphere(f"kirti{ti}_{int(x * 10)}", s * 0.09, (x, -0.35, z + 0.11 + s * 1.58), stone, seg=10,
                               scale=(1, 0.6, 1.2)))
            x += step
        dei.append(k.join(parts, f"deities{ti}"))
        arc.append(k.join(ap, f"arches{ti}"))
    for o in fac:
        k.tag(o, "facade")
    for o in dei:
        k.tag(o, "deities")
    for o in arc:
        k.tag(o, "arches")
    # harsh raking sun from the left, grazing along the wall; weak cool skylight fill
    k.sun(azimuth=-55, elevation=40, color=(1.0, 0.86, 0.6), strength=9.0, angle=0.5)
    k.light("AREA", (0, -14, 6), color=(0.55, 0.62, 0.8), energy=900, size=14, target=(0, 0, 4))
    k.camera((0.3, -18, 2.4), (0.3, 0, 4.2), lens=50)
    k.post(vignette=0.15, contrast=10, saturation=1.1, tint=(1.0, 0.9, 0.6, 0.15))
