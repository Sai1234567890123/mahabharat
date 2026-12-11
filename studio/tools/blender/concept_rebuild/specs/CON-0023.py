"""CON-0023 Golden Astra Eye-Leading Trail: steep upward 24 mm over-the-shoulder shot behind an aiming hero whose
glowing golden bowstring/arrow arc leads the eye up into swirling cold storm mist. Photoreal AI Epic Cinema."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Golden Astra Eye-Leading Trail"
CHECKLIST = [
    dict(item="Leaping/aiming hero in OTS foreground", src="description / assets", tags=["hero"], min=0.05, where="left"),
    dict(item="Glowing golden bow and upward arrow arc leading the eye", src="description / assets", tags=["arc"], min=0.01),
    dict(item="Swirling cold storm clouds and mist above", src="description / vfx", tags=["storm"], min=0.08),
    dict(item="Dark stormy ground framing the lower edge", src="set", tags=["ground"], min=0.01),
    dict(item="Steep upward 24 mm OTS camera", src="camera", cam=dict(lens_max=28, pitch_min=15)),
    dict(item="Cold desaturated slate storm vs bright gold foreground arc", src="lighting / palette", visual=True),
    dict(item="Apocalyptic mythic boss climax, heroic defiance", src="story / vfx", visual=True),
]
TARGET_CELL = (0, 2)
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def aim_up(h):
    """Hero aiming bow steeply upward along his left (+X) axis."""
    import moves
    moves.bow_draw(h, 1.5)
    h.turn("chest", "Y", 18, keep=True)
    h.turn("head", "X", -22, keep=True)
    moves.arm(h, "L", (0.85, -0.05, 0.55), (0.85, -0.02, 0.60), (0.85, 0.0, 0.62))
    moves.arm(h, "R", (0.8, 0.25, -0.15), (-0.85, -0.25, -0.25), (-0.85, -0.2, -0.25))


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.POSES["aim_up"] = aim_up
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(
        zenith=(0.035, 0.055, 0.075),
        horizon=(0.11, 0.16, 0.19),
        ground=(0.02, 0.03, 0.04),
        strength=0.9,
        sun_dir=Vector((0.2, 0.9, 0.45)).normalized(),
        sun_color=(0.55, 0.72, 0.85),
        sun_glow=1.2,
        glow_size=0.25,
    )
    k.sun(azimuth=155, elevation=28, color=(0.55, 0.72, 0.88), strength=2.2)
    k.ground(c1=(0.03, 0.04, 0.05), c2=(0.06, 0.08, 0.09), scale=0.6, rough=0.85)

    # Aiming hero facing +X (face=90 -> his left +X points along +Y away from camera)
    k.hero("arjuna", (-0.25, 0.0, 0.22), face=90, pose_name="aim_up", tag_name="hero")

    # Glowing golden bow + sweeping upward arrow/bowstring energy arc leading into the storm
    gold_em = k.emission("astra_gold", (1.0, 0.68, 0.18), 24.0)
    gold_soft = k.glow_falloff("astra_glow", (1.0, 0.65, 0.15), 8.0, 1.4)
    b = k.bow((-0.25, 0.65, 1.95), h=1.85, m=gold_em, rot=(0, -32, 90), string_m=gold_em, name="gandiva_bow", draw=0.45)
    b.visible_shadow = False
    k.tag(b, "arc")

    arr = k.arrow((-0.25, 0.45, 1.75), (-0.15, 2.5, 3.05), r=0.022, m=gold_em, head_m=gold_em, name="astra_arrow")
    arr.visible_shadow = False
    k.tag(arr, "arc")

    # Eye-leading curved golden trail ribbon sweeping upward into the storm vortex
    pts, ws = [], []
    for i in range(28):
        t = i / 27.0
        x = -0.25 + 0.85 * math.sin(t * math.pi * 0.85)
        y = 0.55 + t * 14.0
        z = 1.80 + t * 9.5 + 0.55 * math.sin(t * math.pi)
        pts.append((x, y, z))
        ws.append(0.16 * (1.0 - 0.75 * t) + 0.025)
    trail = k.ribbon("astra_trail", pts, ws, gold_em, up=(0, 0, 1))
    trail.visible_shadow = False
    k.tag(trail, "arc")

    ring_arc = k.torus("bow_charge_ring", 0.58, 0.03, (-0.25, 0.68, 1.95), gold_soft, rot=(58, 0, 0), seg=48, minor=8)
    ring_arc.visible_shadow = False
    k.tag(ring_arc, "arc")

    # Warm foreground rim light from the golden bow onto hero shoulder/back
    k.light("POINT", (-0.1, 0.5, 2.0), color=(1.0, 0.68, 0.22), energy=220, size=0.35)
    k.light("AREA", (1.8, -1.0, 2.2), color=(0.45, 0.65, 0.85), energy=160, size=2.5, target=(-0.25, 0.0, 1.4))

    # Swirling cold desaturated slate storm clouds + mist wisps
    cloud_m = k.mat_noise("storm_cloud", (0.045, 0.065, 0.08), (0.11, 0.15, 0.18), scale=0.35, rough=1.0, bump=0.4)
    rnd = random.Random(23)
    for i in range(18):
        ang = rnd.uniform(-1.3, 1.3)
        dist = rnd.uniform(14, 34)
        p = (math.sin(ang) * dist * 0.7, dist, rnd.uniform(5.5, 19.0))
        s = k.sphere(f"storm_cl{i}", 1.0, p, cloud_m, seg=16, scale=(rnd.uniform(4.0, 8.5), 3.0, rnd.uniform(2.2, 4.5)))
        k.displace(s, 1.4, 3.0, seed=i + 23)
        s.visible_shadow = False
        k.tag(s, "storm")

    mist_m = k.glow_falloff("storm_mist_m", (0.28, 0.38, 0.44), 0.7, 2.0)
    for i, (x, y, z, sx, sz) in enumerate(((-2.5, 6, 3.2, 5.5, 1.6), (2.2, 9, 4.8, 6.5, 2.0), (0.0, 13, 7.5, 9.0, 2.5))):
        mcard = k.sphere(f"storm_mist{i}", 1.0, (x, y, z), mist_m, seg=16, scale=(sx, 1.4, sz))
        mcard.visible_shadow = False
        k.tag(mcard, "storm")

    sp = a1.embers(k, (-0.2, 0.8, 1.8), (1.0, 1.2, 1.2), n=65, color=(1.0, 0.72, 0.25), strength=14.0, seed=23,
                   name="astra_sparks", length=(0.08, 0.28), width=(0.008, 0.018), dir=(0.1, 0.7, 0.6))
    k.tag(sp, "arc")

    k.camera((0.65, -1.65, 0.70), (-0.10, 6.0, 4.2), lens=24, roll=-6)
    k.post(mist=(6, 45, (0.10, 0.15, 0.19), 0.42), bloom=0.85, bloom_threshold=0.85, vignette=0.4, contrast=10, saturation=0.95)
