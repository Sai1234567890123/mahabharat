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
          7: "partial: sapphire night, celestial gold pool and geyser, mossy green canopy read; the white stag fell out of frame (lower left) so no ember antlers show"}
# GATE FAIL after 3 previews: stag 0 % (placed below/left of frame). Next fix: put the stag on the far rim, e.g.
# kit at (-4.5, 2.5, 0.6) face 200 and recompute the antler base from that, so it stands against the pool glow.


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
    stag = k.kit("krk_horse_white", (-2.6, -8.6, 0.0), -65, scale=0.85)
    k.tag(stag, "stag")
    ember = k.emission("antler_m", (1.0, 0.45, 0.1), 12.0)
    import bpy
    bpy.context.view_layer.update()
    # antlers near the head: head of a horse faces local -Y, ~1.9 m forward-up at scale 0.75
    a = math.radians(-65)
    hx, hy = -2.6 + math.sin(a) * 1.25, -8.6 - math.cos(a) * 1.25
    for s in (-1, 1):
        base = (hx + s * 0.12, hy, 2.2)
        tip = (hx + s * 0.6, hy + 0.1, 3.05)
        k.tag(k.ribbon(f"antler{s}", [base, ((base[0] + tip[0]) / 2, hy, 2.65), tip], [0.05, 0.035, 0.01], ember), "stag")
        k.tag(k.ribbon(f"tine{s}", [((base[0] + tip[0]) / 2, hy, 2.65), (hx + s * 0.25, hy - 0.2, 3.1)], [0.03, 0.01], ember), "stag")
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
