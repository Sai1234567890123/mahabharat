"""CON-0325 Vana Parva divine-forest lookdev: a sunken circular mandala temple basin brimming with glowing golden
water in midnight-blue moonlit woods, a white stag with ember-flaming antlers on the rim, a vertical golden energy
geyser rising from the pool, mossy stones, floating fireflies (stylised 3D feature look)."""
import math
TITLE = "White stag with flaming antlers at the golden mandala pool"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sunken circular mandala temple basin with embossed medallions", src="required_assets / camera", tags=["mandala"], min=0.12),
    dict(item="Glowing golden pool / liquid", src="lighting / vfx", tags=["pool"], min=0.04),
    dict(item="White stag with glowing ember antlers", src="description / vfx", tags=["stag"], min=0.015),
    dict(item="Vertical golden energy geyser from the pool", src="vfx", tags=["geyser"], min=0.01),
    dict(item="Moonlit mossy forest around the basin", src="lighting / assets", tags=["forest"], min=0.12),
    dict(item="Floating fireflies / spirit motes", src="vfx", tags=["fireflies"], min=0.001),
    dict(item="Dark blue moonlight against warm emissive amber-gold pool bounce", src="lighting", visual=True),
    dict(item="Palette: mossy emerald, midnight sapphire, amber fire, celestial gold, moonlit cream", src="palette", visual=True),
]
VISUAL = {6: "pass: midnight-blue moonlit woods against the warm amber-gold pool bounce on the mossy stone rings",
          7: "partial: sapphire night, celestial gold pool and geyser, mossy green canopy read; the white 'stag' now stands side-on on the left rim and reads, but it is the kit white horse (saddle cloth visible) and only one ember antler shows clearly"}
# Retry (wave 4): stag moved onto the left rim of the basin, inside the frame, antlers rebuilt from its pose. It now reads
# (white body, ember antlers against the dark woods) but covers 0.6 % < 1.5 %: GATE FAIL. Next fix: face ~100 for a true
# side view and scale 1.5 (or lens 38 with the look-at shifted left) so the stag reaches ~1.5 %.
# Wave 5: applied (face 115 = side view drinking toward the pool, scale 1.5, antlers scaled with it).


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.02, 0.06), horizon=(0.04, 0.08, 0.18), ground=(0.02, 0.03, 0.04), strength=1.2, stars=0.4)
    k.sun(azimuth=-60, elevation=40, color=(0.55, 0.7, 1.0), strength=1.5, angle=1.0)
    k.ground(200, c1=(0.03, 0.08, 0.04), c2=(0.06, 0.14, 0.06), scale=1.0)
    stone = k.mat_noise("moss_stone", (0.06, 0.12, 0.07), (0.22, 0.25, 0.2), scale=3, rough=0.9, bump=0.5)
    gold = k.mat("medal_gold", (0.9, 0.62, 0.2), 0.3, metal=1.0)
    # stepped circular basin
    parts = []
    for i, (R, z) in enumerate(((6.9, 0.55), (6.0, 0.35), (5.1, 0.15))):
        parts.append(k.torus(f"step{i}", R, 0.5, (0, 0, z), stone, seg=96, minor=8, scale=(1, 1, 0.45)))
    for i in range(12):
        a = 2 * math.pi * i / 12
        parts.append(k.cyl(f"medal{i}", 0.35, 0.08, (math.cos(a) * 6.9, math.sin(a) * 6.9, 0.8), gold, seg=24))
        parts.append(k.cyl(f"post{i}", 0.25, 1.4, (math.cos(a) * 7.3, math.sin(a) * 7.3, 0), stone, seg=8))
    bas = k.join(parts, "basin")
    k.tag(bas, "mandala")
    pool = k.cyl("pool", 5.2, 0.1, (0, 0, 0.02), k.emission("pool_m", (1.0, 0.62, 0.18), 1.2), seg=64)
    k.tag(pool, "pool")
    k.light("POINT", (0, 0, 1.0), (1.0, 0.7, 0.3), 2500, 3.0)
    # geyser: a tall tapered glowing column + rings
    gy = k.cyl("geyser", 0.6, 9, (0, 0, -0.4), k.glow_falloff("geyser_m", (1.0, 0.78, 0.35), 6.0, 1.5), seg=24, r2=0.15)
    gy.visible_shadow = False
    k.tag(gy, "geyser")
    for o in k.shock_rings((0, 0, 0.0), [1.4, 2.4], color=(1.0, 0.75, 0.3), strength=8, thick=0.04):
        k.tag(o, "geyser")
    # white stag on the rim: white horse body, slimmer, with branching ember antlers
    # white stag on the left rim (wave-4 retry: was placed off frame), 3/4 side view, branching ember antlers
    sx, sy, sz, face, S = -6.4, 0.2, 0.75, 115, 1.5   # wave 5: side view (face ~ camera bearing + 80) and scale 1.5
    stag = k.kit("krk_horse_white", (sx, sy, sz), face, scale=S)
    k.tag(stag, "stag")
    ember = k.emission("antler_m", (1.0, 0.45, 0.1), 12.0)
    a = math.radians(face)
    fx, fy = math.sin(a), -math.cos(a)          # forward (kit front is -Y)
    hx, hy = sx + fx * 1.45 * S, sy + fy * 1.45 * S
    zb = sz + 2.0 * S
    for s in (-1, 1):
        px, py = -fy * s, fx * s                 # sideways
        base = (hx + px * 0.12 * S, hy + py * 0.12 * S, zb)
        mid = (hx + px * 0.35 * S, hy + py * 0.35 * S, zb + 0.45 * S)
        tip = (hx + (px * 0.65 - fx * 0.1) * S, hy + (py * 0.65 - fy * 0.1) * S, zb + 0.9 * S)
        k.tag(k.ribbon(f"antler{s}", [base, mid, tip], [0.06 * S, 0.04 * S, 0.012 * S], ember, up=(fx, fy, 0)), "stag")
        k.tag(k.ribbon(f"tine{s}", [mid, (mid[0] + fx * 0.25 * S, mid[1] + fy * 0.25 * S, mid[2] + 0.45 * S)], [0.035 * S, 0.01 * S], ember,
                       up=(-fy, fx, 0)), "stag")
    k.tag(k.motes((hx, hy, 2.5), (0.5, 0.3, 0.4), 30, (0.01, 0.025), (1.0, 0.5, 0.15), 10, seed=8, name="antler_embers"), "stag")
    # forest ring: dark trunks + mossy canopy blobs
    bark = k.mat("bark", (0.04, 0.035, 0.03), 0.9)
    leaf = k.mat("canopy", (0.05, 0.2, 0.09), 0.8)
    for i in range(10):
        a = 2 * math.pi * (i + 0.3) / 10
        if math.sin(a) < -0.75:
            continue
        R = 10.5 + (i % 3) * 1.5
        t = k.tree((math.cos(a) * R, math.sin(a) * R + 3, 0), h=9, trunk_r=0.6, canopy_r=5, bark=bark, leaf=leaf, seed=i,
                   name=f"tree{i}")
        for o in (t if isinstance(t, (tuple, list)) else [t]):
            if o is not None:
                k.tag(o, "forest")
    k.tag(k.motes((0, 2, 3), (12, 10, 3), 110, (0.025, 0.045), (0.9, 1.0, 0.5), 8.0, seed=3, name="fireflies"), "fireflies")
    cam = (3.5, -14.5, 6.5)
    k.camera(cam, (-0.8, 0, 2.6), lens=30)
    k.post(mist=(15, 50, (0.03, 0.07, 0.16), 0.4), bloom=0.7, bloom_threshold=0.8, contrast=10, saturation=1.15, vignette=0.3)
