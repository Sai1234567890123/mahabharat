"""REF-0163 Suryadev's celestial chariot (reel 9:16, photoreal 3D): the opening beat, a wide low-angle tracking view
of the sun god standing on a blazing golden chariot drawn by seven white horses charging left to right across dusty
umber cloud, in front of a colossal churning sun sphere under a dark slate-indigo sky. The Karna rig (gold armour,
Surya's son) stands in for Surya; horses are static kit meshes, staggered and pitched to suggest the gallop."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Suryadev's seven-horse chariot before the sun"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Suryadev standing on the chariot", src="start_beats", tags=["surya"], min=0.008),
    dict(item="Blazing golden chariot with a spoked wheel", src="start_beats / blender_tasks", tags=["chariot"], min=0.02),
    dict(item="Seven galloping horses", src="start_beats / animation_style", tags=["horses"], min=0.05),
    dict(item="Colossal churning sun sphere with prominences", src="start_beats / vfx_elements", tags=["sun"], min=0.12),
    dict(item="Dusty clouds and dust trails under the charge", src="start_beats / vfx_elements", tags=["dust"], min=0.06),
    dict(item="Low-angle heroic wide tracking shot", src="camera_angle / shot_scale", cam=dict(lens_max=35, z_max=1.5, pitch_min=3)),
    dict(item="Molten orange-gold backlight rimming horses and dust against a dark slate sky", src="lighting", visual=True),
    dict(item="Molten orange, radiant gold, white-amber, dusty umber, slate-indigo sky; glowing embers, solar majesty", src="palette / vfx_elements / atmosphere", visual=True),
]
VISUAL = {6: "partial: the giant sun backlights everything and the horses and wheel catch warm rim light, but the horses read pale lavender-white from the cool fill and the upper third is plain black rather than slate", 7: "partial: molten orange sun, gold wheel, umber dust and drifting embers read; the sun is a soft peach-orange disc with faint looped prominences, not churning molten plasma, and the static kit horses stand stiff instead of galloping"}


def build(k):
    import math
    import random
    import bpy
    import _s2
    import _agent4 as S
    from mathutils import Vector
    rnd = random.Random(163)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.015, 0.02, 0.045), horizon=(0.3, 0.12, 0.05), ground=(0.04, 0.025, 0.015), strength=1.0)
    cam = Vector((-1.1, -7.6, 0.8))
    # colossal sun: churning noise emission, soft corona, flare ribbons on the limb
    sc = Vector((0.5, 75, 13))
    sun = k.sphere("sun_core", 24.0, tuple(sc), S.noise_emission_mat("sun_m", (1.0, 0.22, 0.02), (1.0, 0.62, 0.18), strength=1.8, scale=3.0),
                   seg=64)
    sun.visible_shadow = False
    cor = k.sphere("corona", 30.0, tuple(sc + Vector((0, 4, 0))), k.glow_falloff("corona_m", (1.0, 0.42, 0.08), 1.4, 1.3), seg=48)
    cor.visible_shadow = False
    flare = k.emission("prom_m", (1.0, 0.3, 0.03), 1.0)
    prom = []
    for i in range(9):
        a = rnd.uniform(0.15, math.pi - 0.15) + (math.pi if i % 3 == 0 else 0)
        pts, ws = [], []
        for j in range(8):
            t = j / 7
            rr = 23.5 + 5.5 * math.sin(math.pi * t)
            aa = a + (t - 0.5) * 0.35
            pts.append((sc.x + math.cos(aa) * rr, sc.y - 2, sc.z + math.sin(aa) * rr))
            ws.append(1.4 * (1 - abs(t - 0.5)))
        prom.append(k.ribbon(f"prom{i}", pts, ws, flare, up=(0, 1, 0)))
    for o in prom:
        o.visible_shadow = False
    _s2.tag_all(k, [sun] + prom, "sun")
    k.sun(azimuth=178, elevation=9, color=(1.0, 0.55, 0.2), strength=7.0)
    k.light("AREA", (-6, -9, 3), color=(0.35, 0.3, 0.55), energy=400, size=6, target=(-1, 2, 2))     # cool slate fill
    k.light("AREA", (2, 9, 2.5), color=(1.0, 0.5, 0.15), energy=1200, size=8, target=(-1, 2, 2))    # orange rim kicker
    # golden chariot
    gold = k.mat("chariot_gold", (1.0, 0.66, 0.2), 0.25, metal=1.0)
    ch = [k.wheel((-3.0, 1.0, 1.25), r=1.25, m=gold, face=90, name="wheel_near"),
          k.wheel((-3.0, 3.2, 1.25), r=1.25, m=gold, face=90, name="wheel_far"),
          k.box("deck", (2.4, 2.6, 0.28), (-2.9, 2.1, 1.45), k.mat("deck_gold", (0.9, 0.55, 0.15), 0.55, metal=1.0)),
          k.box("rail_front", (0.18, 2.4, 0.9), (-1.8, 2.1, 1.95), gold),
          k.box("rail_side", (2.2, 0.12, 0.3), (-2.9, 0.85, 1.72), gold),
          k.cyl("pole", 0.07, 4.2, (-1.8, 2.1, 1.5), gold, rot=(0, 80, 0))]
    _s2.tag_all(k, ch, "chariot")
    # Surya (Karna rig), facing the charge and three-quarter to camera
    h = k.hero("karna", (-3.2, 1.7, 1.6), face=35, pose_name="stand", scale=1.12, tag_name="surya")
    S.no_hero_subsurf()
    hand = _s2.hand(h, "L")
    # seven white horses, staggered in depth and pitched up as if mid-leap
    white = k.mat("horse_white_m", (0.92, 0.88, 0.84), 0.45)
    H = []
    base = None
    for i in range(7):
        x = -0.1 + 0.3 * i + rnd.uniform(-0.2, 0.2)
        y = 1.2 + 0.65 * i
        z = 0.3 + rnd.uniform(0.0, 0.5)
        if base is None:
            base = k.kit("krk_horse_white", (x, y, z), face=90, scale=1.15, m=white)
            o = base
        else:
            o = k.instance(base, (x, y, z), face=90 + rnd.uniform(-6, 6), scale=1.15)
        o.rotation_euler[0] = math.radians(rnd.uniform(-14, -6))   # pitch the nose up (local X after Z turn)
        H.append(o)
    _s2.tag_all(k, H, "horses")
    for o in H:
        for c in o.children:
            k.tag(c, "horses")
    # glowing golden reins from Surya's hand to the leading horses
    rein_m = k.emission("rein_m", (1.0, 0.7, 0.25), 6.0)
    R = []
    for i, o in enumerate(H[:7:2]):
        p = Vector(o.location) + Vector((1.6, 0, 1.9))
        mid = hand.lerp(p, 0.5) + Vector((0, 0, -0.25))
        R.append(k.ribbon(f"rein{i}", [hand, mid, p], [0.03, 0.03, 0.03], rein_m, up=(0, 1, 0)))
    _s2.tag_all(k, R, "chariot")
    # dusty umber cloud bank the chariot rides on, plus dust plumes behind the wheels and hooves
    cl = _s2.solid_clouds(k, (0, 10, -1.6), (30, 12, 0.6), n=26, r=(3, 6), c1=(0.12, 0.06, 0.03), c2=(0.45, 0.24, 0.1),
                          seed=163, name="dust_bank", emit=0.35, squash=(1.6, 1.0, 0.45))
    pl = _s2.solid_clouds(k, (-5.6, 2.8, 0.2), (2.0, 1.2, 0.4), n=10, r=(0.6, 1.4), c1=(0.35, 0.18, 0.07), c2=(0.85, 0.5, 0.2),
                          seed=1630, name="dust_plume", emit=0.5, squash=(1.5, 1.0, 0.8))
    _s2.tag_all(k, [cl, pl], "dust")
    k.motes((0, 4, 2.5), (8, 5, 3), n=220, r=(0.01, 0.035), color=(1.0, 0.55, 0.15), strength=8, seed=163, name="embers")
    k.camera(tuple(cam), (-1.2, 3.0, 2.8), lens=28)
    k.post(bloom=0.8, bloom_threshold=1.0, vignette=0.35, contrast=10, saturation=1.1, tint=(1.0, 0.75, 0.5, 0.06))
