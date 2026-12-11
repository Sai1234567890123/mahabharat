"""CON-0248 Indrakila aerial: cliff-top shrine on a sheer granite crag above misty valley plains, golden god-rays."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Indrakila: Cliff-top Shrine above the Misty Valley"
TARGET_CELL = (8, 2)
CHECKLIST = [
    dict(item="Sheer charcoal granite crag dominating one side", src="description", tags=["crag"], min=0.08),
    dict(item="Small white cliff-top shrine, dwarfed by the landscape", src="description", tags=["shrine"], min=0.0005),
    dict(item="Endless valley plains with forest below", src="description", tags=["valley"], min=0.15),
    dict(item="Golden cloud deck with crepuscular rays", src="lighting", tags=["clouds"], min=0.01, where="top"),
    dict(item="High-altitude aerial looking down", src="camera", cam=dict(z_min=120, pitch_max=-8, lens_max=40)),
    dict(item="Slate-blue valley mist vs warm amber light", src="palette", visual=True),
    dict(item="Painterly atmospheric perspective, serene isolation", src="style", visual=True),
]
VISUAL = {
    5: "partial: slate-blue haze over dark valley reads, but the mist pass washes the cloud deck to cream; no strong amber breaks or god-rays (fake light_rays read as sticks, removed)",
    6: "partial: lonely shrine on a dark crag above layered hazy plains; forest ridges read as rounded blobs, not painterly enough. Reel cells are rotated 90 deg, so vs_target_cell is only a loose guide",
}


def build(k):
    rnd = random.Random(248)
    k.render_setup(samples=20, style="painterly", exposure=0.2)
    k.world_sky(zenith=(0.35, 0.42, 0.5), horizon=(1.0, 0.72, 0.4), strength=1.0)
    granite = k.mat_noise("granite", (0.03, 0.028, 0.026), (0.14, 0.12, 0.1), scale=3, rough=0.9, bump=1.0)
    forest = k.mat_noise("forest", (0.01, 0.04, 0.02), (0.04, 0.09, 0.05), scale=2, rough=0.9, bump=0.5)
    white = k.mat("shrine_white", (0.9, 0.88, 0.82), rough=0.6)
    # the crag: stacked displaced rock columns
    P = []
    for i in range(7):
        x, y = rnd.uniform(-25, 25), rnd.uniform(-20, 20)
        h = rnd.uniform(120, 165)
        P.append(k.cyl(f"crag{i}", rnd.uniform(28, 42), h, (x, y, -5), granite, seg=9, r2=rnd.uniform(14, 22), smooth=False))
    crag = k.join(P, "crag")
    k.displace(crag, 9.0, 14.0, seed=2)
    crag.location = (-70, 0, 0)
    k.tag(crag, "crag")
    cap = k.sphere("crag_top", 20, (-70, 0, 148), forest, seg=24, scale=(1.2, 1.0, 0.4))
    k.displace(cap, 6.0, 5.0, seed=4)
    k.tag(cap, "crag")
    # shrine: small whitewashed shikhara and walled courtyard on the summit
    sh = [k.spire((0, 0, 0), h=11, r=2.2, m=white, tiers=7, name="shrine_spire"),
          k.box("shrine_court", (14, 10, 2.2), (4, 2, 1.1), white),
          k.box("shrine_hall", (5, 5, 4), (7, 0, 2), white)]
    shrine = k.join(sh, "shrine")
    shrine.location = (-62, -6, 152)
    k.tag(shrine, "shrine")
    # valley floor with forest, river and distant ranges
    v = k.ground(size=6000, c1=(0.01, 0.03, 0.02), c2=(0.03, 0.06, 0.045), scale=0.02)
    k.tag(v, "valley")
    river = k.ribbon("river", [(-400, 200, 0.5), (-50, 500, 0.5), (200, 900, 0.5), (600, 1600, 0.5), (900, 2600, 0.5)],
                     [14, 22, 30, 45, 60], k.mat("river", (0.25, 0.3, 0.34), rough=0.15))
    k.tag(river, "valley")
    for j, (yy, hh) in enumerate([(500, 35), (900, 60), (1500, 110)]):   # layered forested ridges fading into haze
        rd = k.mountains((rnd.uniform(-200, 200), yy, 0), 2400, hh, depth=60, m=forest, seed=10 + j, peaks=40)
        k.tag(rd, "valley")
    rng = k.mountains((300, 3200, 0), 5000, 500, depth=300, m=k.mat("far_rng", (0.18, 0.22, 0.28), rough=0.9), seed=3)
    k.tag(rng, "valley")
    # golden cloud deck and sun shafts
    cm = k.mat("cloud", (1.0, 0.82, 0.6), rough=1.0, emit=(1.0, 0.68, 0.35), emit_strength=2.5)
    for j in range(26):
        c = k.sphere(f"cl{j}", rnd.uniform(150, 320), (rnd.uniform(-1500, 2000), rnd.uniform(1600, 2600), rnd.uniform(380, 650)),
                     cm, seg=16, scale=(1.8, 1.0, 0.35))
        k.displace(c, 40, 120, seed=j)
        k.tag(c, "clouds")
    k.sun(azimuth=150, elevation=6, color=(1.0, 0.68, 0.35), strength=4.0, angle=2.0)
    k.camera((0, -170, 205), (-45, 400, 70), lens=30)
    k.post(mist=(120, 2400, (0.36, 0.45, 0.52), 0.85), kuwahara=5, bloom=0.4, vignette=0.2, contrast=8)
