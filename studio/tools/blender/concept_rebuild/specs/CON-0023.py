"""CON-0023 Golden Astra Eye-Leading Trail: steep upward 24 mm over-the-shoulder behind Arjuna drawing Gandiva on a
sea cliff; his glowing golden astra trail arcs from the bow up into swirling slate storm mist. Cold desaturated slate
background vs bright gold foreground arc, dark water and jagged cliffs. Photoreal epic cinema."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Golden Astra Eye-Leading Trail"
CHECKLIST = [
    dict(item="Hero seen over the shoulder, drawing the bow", src="description", tags=["hero"], min=0.03),
    dict(item="Glowing golden bow/arrow trail arcing up into the sky", src="description / assets", tags=["trail"], min=0.01, where="upper_half"),
    dict(item="Swirling storm mist sky", src="description / assets / vfx", tags=["storm"], min=0.1),
    dict(item="Jagged cliffs over dark water", src="style atmosphere", tags=["cliffs"], min=0.03),
    dict(item="Steep upward 24 mm OTS", src="camera", cam=dict(lens_max=26, pitch_min=15)),
    dict(item="Cold desaturated slate background vs bright gold foreground arc", src="lighting", visual=True),
    dict(item="Apocalyptic, misty, mythic boss-climax mood", src="vfx / style", visual=True),
]
TARGET_CELL = None
VISUAL = {5: "pass: cold slate storm sky and dark crags vs a bright gold trail and warm rim on the archer", 6: "partial: misty slate storm reads, but the trail is one hook-shaped stroke rather than a swirling vortex, no water visible from this steep angle and the hero is a small OTS figure at frame bottom"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.08, 0.1), horizon=(0.22, 0.26, 0.3), ground=(0.04, 0.05, 0.06), strength=1.2)
    k.sun(azimuth=200, elevation=30, color=(0.7, 0.78, 0.85), strength=1.5)
    # dark water far below and jagged cliffs
    water = k.mat("water", (0.02, 0.03, 0.035), 0.08)
    k.tag(k.plane("water", 600, 600, (0, 0, -30), water), "cliffs")
    rock = k.mat_noise("rock", (0.05, 0.055, 0.06), (0.14, 0.15, 0.16), scale=1.5, rough=0.9, bump=0.8)
    C = []
    C.append(k.cyl("ledge", 7.0, 31, (0, 3, -31), rock, seg=9, r2=4.0))
    for i, (x, y, h, r) in enumerate(((-28, 70, 70, 9), (-14, 90, 55, 7), (30, 80, 80, 10), (16, 110, 50, 8), (-45, 120, 60, 12))):
        c = k.cyl(f"crag{i}", r, h, (x, y, -30), rock, seg=7, r2=r * 0.15)
        k.displace(c, strength=r * 0.25, size=r * 0.4, seed=i)
        c.modifiers["sub"].levels = c.modifiers["sub"].render_levels = 4
        c.rotation_euler = (math.radians(4 * (-1) ** i), math.radians(6 * (-1) ** i), 0)
        C.append(c)
    for o in C:
        k.tag(o, "cliffs")
    # hero on the ledge, back to camera, aiming up the storm
    h = k.hero("arjuna", (0, 0, 0), face=200, pose_name="bow_full_draw", tag_name="hero")
    h.rig.rotation_euler.x = math.radians(-12)
    bpy.context.view_layer.update()
    hand = A.bone_pt(h, ["hand_fk.L"]) or Vector((0.4, 0.6, 1.4))
    bowm = k.mat("gandiva", (0.25, 0.14, 0.05), 0.4, metal=0.5)
    # golden astra trail: arcs out of the bow and loops up into the storm
    gold = k.emission("trail_gold", (1.0, 0.72, 0.25), 25)
    soft = k.glow_falloff("trail_soft", (1.0, 0.6, 0.2), 6, 1.2)
    pts, ws, ws2 = [], [], []
    n = 40
    for i in range(n + 1):
        t = i / n
        a = t * 2.4 * math.pi
        r = 3 + 6 * t
        p = hand + Vector((math.sin(a) * r * 0.6 - 6 * t, 9 + 30 * t + math.cos(a) * r * 0.3, 3 + 40 * t ** 0.8 + math.sin(a) * r * 0.5))
        pts.append(p); ws.append(0.1 + 0.5 * t); ws2.append(0.5 + 2.5 * t)
    k.tag(k.ribbon("trail_core", pts, ws, gold, up=(0, 1, 0.3)), "trail")
    sft = k.ribbon("trail_glow", pts, ws2, soft, up=(0, 1, 0.3)); sft.visible_shadow = False
    k.tag(sft, "trail")
    k.tag(A.bolt(k, hand, hand + Vector((-0.8, 9, 2.5)), gold, width=0.04, jag=0.04, branches=0, name="arrow_streak"), "trail")
    k.motes(tuple(hand + Vector((-3, 15, 12))), (8, 15, 12), n=250, color=(1.0, 0.7, 0.3), strength=15, seed=3)
    k.light("POINT", tuple(hand + Vector((0, 1.0, 0.3))), color=(1.0, 0.65, 0.25), energy=300, size=0.5)
    k.light("AREA", (-3, 12, 25), color=(1.0, 0.7, 0.3), energy=3e4, size=10, target=(0, 0, 1.2))
    # swirling storm mist: slate cloud banks
    S = A.cloud_cards(k, (-5, 80, 50), (70, 25, 25), 22, r=(15, 30), c1=(0.1, 0.12, 0.14), c2=(0.26, 0.3, 0.33),
                      strength=0.8, seed=2)
    S += A.cloud_cards(k, (0, 60, 0), (60, 15, 6), 8, r=(10, 20), c1=(0.25, 0.28, 0.3), c2=(0.35, 0.38, 0.4),
                       strength=0.35, seed=5, name="sea_mist", squash=0.25)
    for o in S:
        k.tag(o, "storm")
    k.camera((0.9, -2.4, 0.9), (-3.0, 20.0, 12.0), lens=24, dof_target=(-3, 25, 15), fstop=8)
    k.post(mist=(40, 200, (0.3, 0.34, 0.37), 0.35), bloom=0.9, bloom_threshold=0.9, vignette=0.3, saturation=0.9, contrast=8)
