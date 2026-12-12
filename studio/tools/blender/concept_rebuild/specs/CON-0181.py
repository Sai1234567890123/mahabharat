"""CON-0181 STAGING: knockback battle template. A crowned golden warrior (Karna rig, given a vanara tail and crown as the
Hanuman/Bhima stand-in) plants a wide power stance centre-right with his gada, while an armoured demon general with a
shield is blasted backward through dark war-smoke upper-left. Ember horizon, slate-blue storm sky, silhouetted
skirmishes in deep ground. Semi-painterly stylised 3D."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "STAGING: Knockback on the Ember Horizon"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crowned vanara warrior planted in a wide power stance centre-right", src="description / animation", tags=["warrior"],
         min=0.05, where="right"),
    dict(item="Armoured demon general with shield blasted backward upper-left", src="description / animation", tags=["general"],
         min=0.015, where="left"),
    dict(item="Billowing war-smoke columns", src="vfx", tags=["smoke"], min=0.08),
    dict(item="Flying ash / debris and embers", src="vfx / assets", tags=["embers"], min=0.002),
    dict(item="Silhouetted skirmishes in deep ground", src="vfx", tags=["skirmish"], min=0.005),
    dict(item="Low eye-level wide action framing", src="camera", cam=dict(z_max=1.4, lens_max=32)),
    dict(item="Warm amber firelight rising from the horizon rim-lighting fur, crown and wristlets vs slate-blue storm clouds",
         src="lighting", visual=True),
    dict(item="Golden-ochre / brass / crimson sash vs charcoal smoke, semi-painterly finish", src="palette / style", visual=True),
]
VISUAL = {6: "pass: amber horizon glow and warm key rim the golden armour, crown and sash; slate sky is more warm-grey than blue above the smoke", 7: "partial: brass/ochre warrior, crimson sash, charcoal smoke columns, ember horizon and kuwahara paint read; no vanara rig exists, so the vanara is the Karna rig + primitive tail (reads as a stick) and a crown, i.e. a Bhima/Hanuman stand-in; the general is a tumbling dark kit soldier with a bronze shield"}


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent2 as A
    import _agent5 as F
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.11, 0.17), horizon=(0.9, 0.42, 0.12), ground=(0.1, 0.06, 0.04), strength=1.2,
                sun_dir=Vector((0.3, 1.0, 0.05)).normalized(), sun_color=(1.0, 0.5, 0.15), sun_glow=4.0, glow_size=0.25)
    k.sun(azimuth=170, elevation=6, color=(1.0, 0.55, 0.2), strength=4.0, angle=4)
    k.ground(c1=(0.18, 0.11, 0.06), c2=(0.3, 0.19, 0.1), scale=0.5, bump=0.5)
    # hero: wide power stance, gada in the right fist, left fist forward
    loc = (1.4, 5.0, 0)
    h = k.hero("karna", loc, face=-25, pose_name="stand")
    h.move("torso", (0, 0, -0.22)); h.move("foot_ik.L", (0.35, -0.1, 0)); h.move("foot_ik.R", (-0.35, 0.15, 0))
    h.turn("chest", "Z", 15, keep=True)
    arm(h, "L", (0.5, -0.5, -0.2), (0.2, -1.0, 0.1), (0.1, -1.0, 0.05))
    arm(h, "R", (0.6, 0.1, -0.5), (0.4, -0.3, 0.8), (0.3, -0.2, 0.9))
    h.fingers("L", 90); h.fingers("R", 90)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.tag(h.rig, "warrior")
    gold = k.mat("brass", (0.8, 0.55, 0.18), 0.3, metal=1.0)
    fur = k.mat("ochre_fur", (0.55, 0.32, 0.1), 0.8)
    hr, hd = A.hand_pos(h, "R")
    g = k.kit("krk_gada", (0, 0, 0), 0, 1.0)
    g.location = hr + Vector((0, 0, -0.1)); g.rotation_euler = (math.radians(-15), math.radians(20), 0)
    k.tag(g, "warrior")
    # vanara tail curling up behind, crown spike
    base = Vector(loc) + Vector((0.1, 0.25, 0.95))
    tail = k.ribbon("tail", [base, base + Vector((0.25, 0.35, -0.2)), base + Vector((0.55, 0.5, 0.05)), base + Vector((0.6, 0.45, 0.5)),
                             base + Vector((0.45, 0.35, 0.75))], [0.06, 0.055, 0.05, 0.04, 0.02], fur, up=(0, 1, 0))
    sol = tail.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.07
    k.tag(tail, "warrior")
    sash = k.mat("crimson_sash", (0.55, 0.03, 0.03), 0.6)
    k.tag(k.ribbon("sash", [Vector(loc) + Vector(v) for v in ((-0.1, 0.1, 1.05), (-0.5, 0.4, 1.0), (-0.9, 0.6, 1.15), (-1.3, 0.7, 1.05))],
                   [0.14, 0.15, 0.12, 0.04], sash, up=(0, 1, 0.3)), "warrior")
    # demon general blasted back: dark soldier tumbling, shield disc, upper-left inside smoke
    dark = k.mat("demon_armor", (0.05, 0.04, 0.045), 0.35, metal=0.6)
    gen = k.kit("krk_kaurava_soldier", (-2.4, 9.0, 2.7), 160, 1.3, dark)
    gen.rotation_euler = (math.radians(-55), math.radians(30), math.radians(160))
    k.tag(gen, "general")
    sh = k.cyl("shield", 0.55, 0.08, (-1.8, 8.3, 3.8), k.mat("shield_bronze", (0.3, 0.2, 0.1), 0.35, metal=0.9), seg=24,
               rot=(70, 0, -25))
    k.tag(sh, "general")
    k.smear((-0.6, 7.5, 2.4), 2.2, 110, 175, width=0.12, color=(1.0, 0.6, 0.2), strength=6, plane_rot=(90, 0, -15), name="knock_arc")
    # war smoke columns and the dark plume the general flies through
    sm = k.mat_noise("smoke_m", (0.1, 0.085, 0.08), (0.24, 0.2, 0.18), scale=1.5, rough=1.0, bump=0.4)
    for i, (c, s) in enumerate((((-5.0, 14.5, 3.0), (1.6, 1.0, 1.6)), ((-11, 32, 7), (2.5, 2.5, 7)), ((10, 36, 6), (2.5, 2.5, 6)),
                                ((-1, 45, 9), (4, 3, 9)), ((15, 50, 8), (4, 3, 8)))):
        o = F.blobs(k, f"smoke{i}", c, s, 14, (0.9 + i * 0.3, 1.8 + i * 0.45), sm, seed=i)
        k.tag(o, "smoke")
    # ember horizon strip and drifting embers / ash
    ember = k.emission("ember_band", (1.0, 0.4, 0.08), 6)
    k.box("ember_horizon", (300, 2, 1.2), (0, 120, 0.4), ember)
    for o in (A.embers((0, 12, 3), (10, 8, 3), n=260, seed=2), A.embers((-3, 10, 3), (3, 2, 2), n=80, color=(0.05, 0.04, 0.04),
                                                                           strength=0, seed=5, name="ash")):
        k.tag(o, "embers")
    # silhouetted skirmish in deep ground
    sil = k.silhouette_mat()
    rnd = random.Random(7)
    for x0 in (-16, -4, 8, 18):
        for o in k.soldier_line(x0, x0 + 7, 34 + rnd.uniform(-4, 4), 6, kind="krk_kaurava_soldier", m=sil, seed=int(x0) + 50,
                                face=rnd.uniform(-90, 90), tag_name="skirmish"):
            pass
    k.kit("krk_war_elephant", (-14, 75, 0), 70, 1.0, sil).name = "elephant_sil"
    # rim lights: amber from the horizon behind, cool sky fill
    k.light("SPOT", (-2, 13, 4.5), color=(1.0, 0.5, 0.15), energy=1500, size=1.0, target=(-2.4, 9, 3.2), spot=30)
    k.light("SPOT", (4, 14, 1.2), color=(1.0, 0.5, 0.15), energy=2500, size=1.0, target=(1.4, 5, 1.2), spot=35)
    k.light("AREA", (-3, -2, 6), color=(0.45, 0.55, 0.8), energy=300, size=5, target=(1.4, 5, 1.0))
    k.camera((0.1, -0.1, 1.0), (-0.6, 8.0, 2.0), lens=28)
    k.light("AREA", (3.0, 1.5, 2.2), color=(1.0, 0.62, 0.3), energy=350, size=2.0, target=(1.4, 5, 1.1))
    k.post(mist=(15, 70, (0.55, 0.3, 0.15), 0.5), bloom=0.6, kuwahara=4, vignette=0.3, saturation=1.1, contrast=8)
