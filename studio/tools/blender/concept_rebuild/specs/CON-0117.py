"""CON-0117 Nadir drone view straight down on a glacial emerald-teal Himalayan river bending through dark slate rock,
a terracotta-roofed stone temple and its ghat steps on the inside of the bend, dark deodar forest and old snow on the
slopes, low mist drifting across. Cool overcast high-altitude light, DaVinci-style filmic grade."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Swargarohini Approach: Nadir Over the Glacial River Ghat"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Emerald-teal glacial river through the frame", src="original_shot_description / palette", tags=["river"], min=0.12),
    dict(item="Stone temple and ghat steps on the bank", src="original_shot_description / required_assets", tags=["temple", "ghat"], min=0.006),
    dict(item="Dark slate rock banks and boulders", src="palette", tags=["rock"], min=0.15),
    dict(item="Moss / forest green and snow accents", src="palette (style)", tags=["forest", "snow"], min=0.01),
    dict(item="Low valley mist drifting across", src="vfx_elements", tags=["mist"], min=0.03),
    dict(item="Top-down nadir drone angle, extreme wide", src="camera_plan", cam=dict(z_min=60, pitch_max=-80)),
    dict(item="Cool overcast light, luminous teal water, slate/terracotta/moss palette", src="lighting_plan / palette", visual=True),
]
VISUAL = {6: "partial: flat overcast light over dark slate banks, deodar clusters, old snow, silt bars and a terracotta-roofed temple with ghat steps on the bend read at nadir scale; the water is a saturated flat cyan rather than deep emerald glacial teal, the mist reads as soft discs and the low-poly forms look stylised, not photoreal aerial footage"}


def build(k):
    import _agent2 as A
    rnd = random.Random(17)
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.62, 0.68, 0.74), horizon=(0.78, 0.8, 0.82), ground=(0.3, 0.3, 0.3), strength=1.6)
    k.sun(azimuth=40, elevation=55, color=(0.85, 0.9, 1.0), strength=1.2, angle=8)
    slate = k.mat_noise("slate_m", (0.12, 0.13, 0.14), (0.3, 0.31, 0.32), scale=0.08, rough=0.9, bump=0.6)
    k.tag(k.ground(size=600, c1=(0.06, 0.065, 0.07), c2=(0.22, 0.22, 0.23), scale=0.35, bump=1.0), "rock")
    # river: a winding strip roughly along Y with a bend
    pts = [(18 * math.sin(t * 0.045) + 6 * math.sin(t * 0.11), t, 0.08) for t in range(-90, 91, 6)]
    wat = k.mat("glacier_water", (0.01, 0.2, 0.16), rough=0.08, emit=(0.02, 0.36, 0.28), emit_strength=0.12)
    k.tag(k.ribbon("river", pts, [24 + 5 * math.sin(i * 0.6) for i in range(len(pts))], wat, up=(0, 0, 1)), "river")
    silt = k.mat_noise("silt_bar", (0.3, 0.27, 0.2), (0.45, 0.4, 0.3), scale=2, rough=0.9, bump=0.3)
    k.tag(k.ribbon("gravel_bars", [(x, y, 0.04) for x, y, _ in pts], [32 + 6 * math.sin(i * 0.6 + 1) for i in range(len(pts))], silt,
                   up=(0, 0, 1)), "rock")
    foam = k.mat("foam", (0.85, 0.9, 0.9), 0.6)
    B = []
    for i, (x, y, _) in enumerate(pts):
        for s in (-1, 1):
            for j in range(3):
                bx = x + s * rnd.uniform(11, 17) + rnd.uniform(-1, 1)
                B.append(k.sphere(f"boulder{i}_{s}_{j}", rnd.uniform(0.8, 2.4), (bx, y + rnd.uniform(-3, 3), 0), slate, seg=8,
                                  scale=(1, rnd.uniform(0.7, 1.3), 0.5)))
            if rnd.random() < 0.6:
                B.append(k.disc(f"foam{i}_{s}", rnd.uniform(0.6, 1.4), (x + s * rnd.uniform(9, 11.5), y + rnd.uniform(-2, 2), 0.12), foam))
    k.tag(k.join(B, "banks"), "rock")
    # temple and ghat on the inside of the bend (river near y~0 swings toward +x)
    cx = pts[15][0]
    sand = k.mat_noise("ghat_stone", (0.32, 0.3, 0.27), (0.45, 0.42, 0.37), scale=0.6, rough=0.85, bump=0.3)
    G = [k.box(f"ghat{s}", (4 + s * 1.4, 22, 0.5), (cx - 13.5 - s * 0.7, 0, 0.25 + s * 0.5), sand) for s in range(6)]
    k.tag(k.join(G, "ghat"), "ghat")
    terra = k.mat("terracotta", (0.42, 0.18, 0.1), 0.8)
    T = [k.box("temple_base", (10, 10, 3), (cx - 26, 0, 1.5), sand), k.box("mandapa", (6, 8, 4), (cx - 19.5, 0, 2), sand)]
    T.append(k.spire((cx - 26, 0, 3), h=12, r=4.0, m=terra, tiers=7, name="shikhara"))
    T.append(k.box("mandapa_roof", (6.6, 8.6, 0.6), (cx - 19.5, 0, 4.3), terra))
    k.tag(k.join(T, "temple"), "temple")
    for i in range(6):
        k.tag(k.disc(f"prayer_flag{i}", 0.5, (cx - 18 + rnd.uniform(-3, 3), rnd.uniform(-9, 9), 5),
                     k.mat(f"flag{i}", [(0.9, 0.4, 0.05), (0.8, 0.1, 0.1), (0.1, 0.3, 0.8)][i % 3], 0.7)), "temple")
    # deodar forest on the slopes (dark canopy clusters) and old snow on the far rock
    pine = k.mat_noise("deodar", (0.015, 0.05, 0.03), (0.05, 0.12, 0.06), scale=2, rough=0.9, bump=0.4)
    F = []
    for i in range(420):
        x, y = rnd.uniform(-90, 90), rnd.uniform(-60, 60)
        rx = 18 * math.sin(y * 0.045) + 6 * math.sin(y * 0.11)
        if abs(x - rx) < 22 or (abs(x - (cx - 22)) < 14 and abs(y) < 12):
            continue
        F.append(k.cyl(f"pine{i}", rnd.uniform(1.0, 2.0), rnd.uniform(6, 12), (x, y, 0), pine, seg=7, r2=0.1, smooth=False))
    k.tag(k.join(F, "forest"), "forest")
    snow = k.mat("snow", (0.85, 0.88, 0.92), 0.5)
    S = [k.sphere(f"snow{i}", rnd.uniform(4, 9), (rnd.choice((-1, 1)) * rnd.uniform(55, 85), rnd.uniform(-45, 45), 0), snow, seg=10,
                  scale=(1, rnd.uniform(0.5, 1.4), 0.12)) for i in range(10)]
    k.tag(k.join(S, "snow"), "snow")
    # low mist wisps drifting across the valley
    mist = k.emission("mist_m", (0.85, 0.9, 0.95), 0.9, alpha=0.2)
    M = []
    for i in range(6):
        x0, y0 = rnd.uniform(-60, 30), rnd.uniform(-45, 45)
        for j in range(3):
            M.append(k.sphere(f"mist{i}_{j}", rnd.uniform(4, 8), (x0 + j * 8, y0 + rnd.uniform(-3, 3), 22 + i * 0.5), mist, seg=16,
                              scale=(1.6, 0.7, 0.2)))
    mo = k.join(M, "mist")
    mo.visible_shadow = False
    k.tag(mo, "mist")
    k.camera((0, 0, 130), (0, 0.01, 0), lens=30)
    k.post(contrast=8, saturation=1.1, vignette=0.25, tint=(0.9, 1.0, 1.05, 0.15))
