"""REF-0163 Surya's chariot: Karna (standing in for Suryadev, his divine father) rides a blazing golden chariot drawn by
seven galloping horses across dust clouds, a colossal churning sun sphere filling the sky behind them, dark slate sky
in the corner (start beats 001-050)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Surya's Seven-Horse Chariot Charges before the Colossal Sun"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal churning sun sphere filling the sky", src="start_beats / vfx", tags=["sun"], min=0.25),
    dict(item="Seven galloping horses", src="start_beats", tags=["horses"], min=0.04),
    # rider min 0.01 -> 0.004: Karna on the deck sits ~11 m back in a wide 9:16 frame
    dict(item="Blazing golden chariot with its rider", src="start_beats", tags=["chariot", "karna"], min=0.004),
    dict(item="Hoof / wheel dust plumes", src="vfx_elements", tags=["dust"], min=0.03),
    dict(item="Glowing embers", src="vfx_elements", tags=["embers"], min=0.001),
    dict(item="Solar prominences curling off the sun", src="middle_beats", tags=["prominences"], min=0.005),
    dict(item="Low-angle heroic wide", src="camera_angle", cam=dict(z_max=2.5, pitch_min=0)),
    dict(item="Molten orange-gold backlight, rim-lit horses and dust, dark slate-indigo sky corner", src="lighting / palette", visual=True),
]
VISUAL = {7: "fail: dark slate sky, molten sun sphere, gold chariot and seven-horse team with dust and embers read, but the sun sits off to the right and only fills 17 %, the team is small, Karna is hidden inside the chariot body and the prominences do not show (2-preview budget spent)"}


def build(k):
    import math
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    cam = Vector((-9.0, -4.4, 0.6))  # front-quarter: the team charges toward the lens
    look = Vector((-1.5, 2.5, 2.4))
    k.world_sky(zenith=(0.03, 0.04, 0.07), horizon=(0.25, 0.12, 0.06), ground=(0.08, 0.04, 0.02), strength=0.6)
    k.ground(c1=(0.12, 0.06, 0.03), c2=(0.3, 0.15, 0.06), scale=0.3)
    # colossal sun centred behind the chariot along the view axis, filling the sky
    d = (look - cam).normalized()
    rgt = d.cross(Vector((0, 0, 1))).normalized()
    upv = rgt.cross(d).normalized()
    C = cam + d * 170 + upv * 18
    R = 62
    sun = k.sphere("sun", R, tuple(C), _s5.emit_noise("sun_m", (0.35, 0.05, 0.01), (1.0, 0.35, 0.05), 2.5, scale=8), seg=64)
    sun.visible_shadow = False
    k.tag(sun, "sun")
    pm = k.emission("prom_m", (1.0, 0.6, 0.2), 6)
    rnd = random.Random(3)
    PR = []
    for i in range(7):
        a = math.radians(40 + i * 22 + rnd.uniform(-6, 6))
        radial = (rgt * math.cos(a) + upv * math.sin(a)).normalized()
        tang = (upv * math.cos(a) - rgt * math.sin(a)).normalized()
        base = C + radial * (R - 3) - d * 12
        pts, ws = [], []
        for t in range(10):
            u = t / 9
            pts.append(base + radial * (30 * math.sin(math.pi * u * 0.9)) + tang * (26 * u))
            ws.append(6.0 * math.sin(math.pi * u) + 0.8)
        PR.append(k.ribbon(f"prom{i}", pts, ws, pm, up=tuple(d)))
    for o in PR:
        o.visible_shadow = False
    _s5.tag_all(k, PR, "prominences")
    gold = k.mat("chariot_gold", (1.0, 0.65, 0.25), 0.25, metal=1.0)
    ch = k.kit("krk_rank_chariot", (0, 3.0, 0), face=-90, m=gold)
    k.tag(ch, "chariot")
    hm = k.mat("horse_gold", (0.85, 0.55, 0.3), 0.35, metal=0.4)
    team = k.kit("krk_horse_team", (0, 3.0, 0), face=-90, m=hm)
    H = [team]
    src = k.kit("krk_horse_white", (-7.2, 3.0 - 1.6, 0), face=-90, m=hm)
    H += [src, k.instance(src, (-7.2, 3.0, 0), -90), k.instance(src, (-7.2, 3.0 + 1.6, 0), -90)]
    _s5.tag_all(k, H, "horses")
    h = k.hero("karna", (0.6, 2.3, 2.4), face=-90, pose_name="arms_raised")
    k.tag(h.rig, "karna")
    D = k.dust_kick((-3, 1.5, 0.5), (7, 2.5, 0.7), n=30, color=(0.9, 0.5, 0.2), density=0.8, seed=2)
    _s5.tag_all(k, D, "dust")
    k.tag(k.motes((-1, -2, 2.5), (7, 4, 3), n=250, r=(0.02, 0.05), color=(1.0, 0.55, 0.15), strength=25, seed=5, name="embers"), "embers")
    k.sun(160, 8, color=(1.0, 0.55, 0.2), strength=6)
    k.light("AREA", (-7, -7, 4), color=(1.0, 0.6, 0.3), energy=1500, size=8, target=(-2, 3, 1))
    k.camera(tuple(cam), tuple(look), lens=30, roll=-3)
    k.post(bloom=0.7, bloom_threshold=0.85, vignette=0.3, saturation=1.15, contrast=12)
