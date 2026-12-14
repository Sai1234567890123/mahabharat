"""CON-0221 TV-anime PV dark-fantasy showcase: crowned Karna in a sharp guard stance, magenta astra vortex and shattering obsidian debris
over a ruined Kurukshetra horizon."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Dark-Fantasy Anime PV Vortex & Debris"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Ornate crowned warrior in sharp-edged anime PV combat stance", src="description / lighting_plan", tags=["character"], min=0.06, where="center"),
    dict(item="Coiled spectral purple/magenta spiral energy vortex and hand trails", src="style (vfx_elements)", tags=["vortex"], min=0.03),
    dict(item="Shattering polygonal rock debris and dark void obsidian floor", src="style (vfx_elements/palette)", tags=["debris"], min=0.14),
    dict(item="Dynamic low-angle perspective-warped PV framing", src="camera_plan / style", cam=dict(lens_max=36, z_max=1.3, pitch_min=4)),
    dict(item="Pitch-black shadows accented by piercing hot magenta, crimson, and gold bloom", src="lighting_plan / style", visual=True),
    dict(item="High-contrast LAM / Yostar Pictures dark-fantasy anime PV compositing", src="style / palette", visual=True),
]
VISUAL = {4: "pass: near-black void and shadow pools with a crimson horizon band, hot magenta/violet coil, gold key on the crowned face and armour, orange sparks; no blown-out areas", 5: "partial: posterized cel + ink composite with a clear crowned Karna in a wide guard, faceted obsidian shards and broken spires; the gold key makes the chest ornament a bright patch and the hand trail reads as a thin violet hook rather than a full spectral trail"}


def _p_pv_guard(h):
    """wide low guard: sword hand low and out, off hand thrust forward-out casting the astra, chin up"""
    from moves import arm
    h.move("torso", (0, 0.02, -0.2))
    h.move("foot_ik.L", (0.32, -0.15, 0)); h.move("foot_ik.R", (-0.3, 0.2, 0))
    h.turn("chest", "Z", -10, keep=True)
    arm(h, "R", (0.55, -0.15, -0.8), (0.55, -0.35, -0.65), (0.5, -0.4, -0.6))
    arm(h, "L", (0.75, -0.45, 0.05), (0.7, -0.6, 0.15), (0.6, -0.7, 0.2))
    h.fingers("R", 85); h.fingers("L", 20, spread=20)
    h.turn("head", "X", -6)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2
    import _agent3
    rnd = random.Random(221)
    k.render_setup(samples=20, style="anime", exposure=0.1)
    # near-black void with a low crimson-violet horizon band (the dark-fantasy spatial reveal)
    k.world_sky(zenith=(0.008, 0.003, 0.02), horizon=(0.45, 0.05, 0.14), ground=(0.005, 0.003, 0.01), strength=0.7)

    # obsidian floor with faint magenta sheen + broken battlefield spires on the horizon
    obs = k.mat("pv_obsidian", (0.03, 0.022, 0.045), rough=0.3, metal=0.35)
    k.tag(k.plane("pv_floor", 50, 50, (0, 14, 0), obs), "debris")
    spire_m = k.mat("pv_spire", (0.02, 0.012, 0.03), rough=0.8)
    for i in range(9):
        x = -16 + i * 4 + rnd.uniform(-1.2, 1.2)
        h = rnd.uniform(3.0, 9.0)
        sp = k.cyl(f"spire_{i}", rnd.uniform(0.6, 1.4), h, (x, rnd.uniform(16, 24), 0), spire_m, seg=5, r2=0.05,
                   rot=(rnd.uniform(-12, 12), rnd.uniform(-12, 12), rnd.uniform(0, 90)), smooth=False)
        k.tag(sp, "debris")
    k.tag(k.kit("krk_chariot_wreck", (-5.5, 9.0, 0), face=35, m=spire_m), "debris")

    # shattering polygonal debris: faceted shards hanging in the air around the warrior, lit by the rims
    shard_m = k.mat("pv_shard", (0.10, 0.07, 0.14), rough=0.35, metal=0.2)
    edge_m = k.mat("pv_shard_hot", (0.15, 0.04, 0.1), rough=0.4, emit=(1.0, 0.2, 0.55), emit_strength=0.6)
    for i in range(26):
        dx = rnd.uniform(-3.2, 3.2)
        dy = rnd.uniform(-0.2, 3.8)
        dz = rnd.uniform(0.2, 3.2)
        if abs(dx) < 1.0 and dz < 2.4 and dy < 1.6:
            dx += 1.3 if dx >= 0 else -1.3
        rk = k.cyl(f"shard_{i}", rnd.uniform(0.08, 0.22), rnd.uniform(0.25, 0.6), (dx, dy, dz),
                   edge_m if i % 6 == 0 else shard_m, seg=4, r2=0.01,
                   rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180)), smooth=False)
        k.tag(rk, "debris")

    # crowned warrior in a sharp guard stance, face to camera
    k.POSES["pv_guard"] = _p_pv_guard
    ch = k.hero("karna", (0.0, 0.8, 0.0), face=-12, pose_name="pv_guard", tag_name="character")
    ch.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    blade = k.mat("pv_blade", (0.6, 0.6, 0.7), rough=0.25, metal=0.9)
    sw, grip, tip = _agent2.hold_sword(ch, "R", length=1.0, m=blade, name="pv_sword")
    k.tag(sw, "character")
    hand_l = (ch.rig.matrix_world @ ch.pb["hand_fk.L"].matrix).translation

    # coiled magenta/violet spiral vortex BEHIND the warrior + spectral trail spiralling off the casting hand
    mag_m = k.emission("spiral_mag", (1.0, 0.12, 0.62), 2.2)
    purp_m = k.emission("spiral_purp", (0.55, 0.12, 1.0), 2.0)
    gold_m = k.emission("spiral_gold", (1.0, 0.55, 0.12), 2.0)
    vfx = []
    # tornado coil: two helices rising and widening around a vertical axis behind him (seen from the side, never face-on)
    for j, (m, ph) in enumerate(((mag_m, 0.0), (purp_m, math.pi))):
        pts, ws = [], []
        for i in range(80):
            t = i / 79.0
            a = ph + t * 6.0 * math.pi
            r = 0.5 + t * 1.3
            pts.append((math.cos(a) * r * 1.4, 2.8 + math.sin(a) * r * 0.9, 0.1 + t * 3.6))
            ws.append(0.015 + 0.07 * math.sin(math.pi * t))
        vfx.append(k.ribbon(f"vortex_{j}", pts, ws, m, up=(0, 0, 1)))
    trail = []
    for i in range(30):
        t = i / 29.0
        a = t * 2.6 * math.pi
        trail.append(Vector(hand_l) + Vector((0.15 + t * 0.9, -0.1 + t * 0.4, 0.0)) +
                     Vector((0, math.cos(a) * 0.25 * t, math.sin(a) * 0.35 * t)))
    vfx.append(k.ribbon("hand_trail", [tuple(p) for p in trail], [0.035 * (1 - i / 30) + 0.008 for i in range(30)], purp_m,
                        up=(0, -1, 0)))
    vfx.append(k.smear((0.15, 0.9, 0.9), 1.05, 200, 330, width=0.14, color=(1.0, 0.5, 0.12), strength=2.0,
                       plane_rot=(80, 0, 10), name="blade_trail"))
    vfx.append(k.motes((0.0, 1.6, 1.6), (3.0, 1.6, 1.6), n=140, r=(0.008, 0.02), color=(1.0, 0.5, 0.18), strength=6.0, seed=21))
    for o in vfx:
        o.visible_shadow = False
        k.tag(o, "vortex")

    # lights: gold key on the face from front-left, hot magenta rim from back-right, crimson rim from back-left
    k.light("SPOT", (-1.2, -2.0, 2.3), color=(1.0, 0.72, 0.38), energy=1000, size=0.4, target=(0.0, 0.8, 1.6), spot=35)
    k.light("SPOT", (2.2, 2.6, 2.4), color=(1.0, 0.15, 0.62), energy=1800, size=0.4, target=(0.0, 0.8, 1.4), spot=45)
    k.light("SPOT", (-2.4, 2.4, 2.0), color=(0.9, 0.05, 0.1), energy=1200, size=0.4, target=(0.0, 0.8, 1.2), spot=45)
    k.light("POINT", (0.0, 3.0, 1.6), color=(0.8, 0.2, 1.0), energy=250, size=0.5)

    k.camera((0.5, -2.7, 0.85), (0.0, 0.8, 1.45), lens=32, roll=6)
    k.post(mist=(6, 30, (0.22, 0.02, 0.09), 0.5), bloom=0.6, bloom_threshold=0.85, posterize=10, ink=0.85,
           ink_color=(0.01, 0.005, 0.02), contrast=14, vignette=0.4)
