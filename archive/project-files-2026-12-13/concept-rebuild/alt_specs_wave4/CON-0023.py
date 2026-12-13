"""CON-0023 Golden Astra Eye-Leading Trail. Steep upward 24 mm over-the-shoulder behind Arjuna at full draw; a glowing
golden arrow trail arcs from his bow up into swirling slate storm mist. REF-0008 cell (7,3): orange-gold energy arcs
swirling through cold grey-blue mist (16:9 strip in a black 9:16 cell, score is rough)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Golden Astra Eye-Leading Trail"
TARGET_CELL = (7, 3)
CHECKLIST = [
    dict(item="Aiming hero seen over the shoulder in the foreground", src="description", tags=["hero"], min=0.08),
    dict(item="Glowing golden arrow/bowstring arc leading the eye upward", src="description / assets", tags=["arc"],
         min=0.01),
    dict(item="Swirling storm mist overhead", src="description / assets", tags=["clouds"], min=0.1, where="upper_half"),
    dict(item="Steep upward 24 mm OTS", src="camera", cam=dict(lens_max=26, pitch_min=15)),
    dict(item="Cold desaturated slate background vs bright gold foreground arc", src="lighting", visual=True),
    dict(item="Heroic defiance against impossible scale", src="story / palette", visual=True),
]
VISUAL = {4: "pass: cold slate storm sky and backlit dark hero vs a warm gold corkscrew trail leaving the bow",
          5: "partial: OTS defiance reads, but the trail is short and stays near him instead of leading far into the storm; the added bow sits loosely by his hand. The research's dark OTS hero mass costs score vs the cell's all-mist swirl (39.3 here vs 57.8 for a sky-only framing; research kept)"}


def build(k):
    import math
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.2, 0.25, 0.3), horizon=(0.45, 0.5, 0.55), ground=(0.12, 0.13, 0.15), strength=0.9)
    k.ground(c1=(0.1, 0.11, 0.12), c2=(0.2, 0.21, 0.22), scale=0.5)
    h = k.hero("arjuna", (0, 0, 0), face=-90, pose_name="bow_full_draw", scale=1.0, tag_name="hero")
    hand = max((h.rig.matrix_world @ h.pb[b].tail for b in ("DEF-hand.L", "DEF-hand.R")), key=lambda v: -v.y)
    k.tag(k.bow(tuple(hand), h=1.7, m=k.mat("gandiva", (0.25, 0.12, 0.05), rough=0.4)), "hero")
    # the golden trail: a widening ribbon that leaves the bow and corkscrews up into the storm
    gold = k.emission("astra_gold", (1.0, 0.45, 0.08), 4)
    halo_m = k.glow_falloff("astra_glow", (1.0, 0.55, 0.2), 4, 2.0)
    pts, pts2 = [], []
    for i in range(40):
        t = i / 39
        a = t * 2.6 * math.pi
        r = 0.4 + 4.5 * t
        base = hand + Vector((0.0, -26 * t, 22 * t ** 1.3))
        pts.append(base + Vector((math.cos(a) * r, 0, math.sin(a) * r * 0.6)))
        pts2.append(base + Vector((math.cos(a + 2.4) * r * 0.8, 0.3, math.sin(a + 2.4) * r * 0.5)))
    A = [k.ribbon("astra_arc", pts, [0.03 + 0.35 * (i / 39) for i in range(40)], gold, up=(0, 1, 0)),
         k.ribbon("astra_arc2", pts2, [0.02 + 0.2 * (i / 39) for i in range(40)], gold, up=(0, 1, 0)),
         k.ribbon("astra_arc_glow", pts, [0.3 + 1.6 * (i / 39) for i in range(40)], halo_m, up=(0, 1, 0))]
    for o in A:
        o.visible_shadow = False
        k.tag(o, "arc")
    k.light("POINT", (0.2, -1.2, 1.7), color=(1.0, 0.6, 0.2), energy=120, size=0.2)   # warm glow on his arms
    k.light("POINT", (0, -12, 9), color=(1.0, 0.6, 0.2), energy=8000, size=2)
    k.sun(azimuth=160, elevation=35, color=(0.7, 0.8, 0.95), strength=1.2)            # cold storm key
    cl = k.cloud_blobs((0, -24, 22), (30, 10, 6), 18, r=(6, 12), color=(0.4, 0.45, 0.5), density=0.6, seed=7,
                       name="storm_mist")
    for o in cl:
        k.tag(o, "clouds")
    k.camera((0.45, 1.0, 1.0), (-0.3, -10, 5.5), lens=24)
    k.post(mist=(6, 80, (0.4, 0.45, 0.5), 0.35), bloom=0.9, bloom_threshold=0.9, vignette=0.3, contrast=8,
           saturation=0.9)
