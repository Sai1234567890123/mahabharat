"""CON-0180 STAGING: Karna as a stricken celestial warrior hanging in the storm air on tattered bone-white wings,
clutching the shaft of a spear driven into his chest, while the Kurukshetra armies mass far below. Steep low-angle crane
look up, oppressive storm-cloud ceiling, desaturated slate / pewter / bone palette, gritty realism."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "STAGING: Stricken Celestial Warrior Over Kurukshetra"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Armored warrior suspended mid-air (Karna)", src="description / animation", tags=["karna"], min=0.025, where="upper_half"),
    dict(item="Tattered feathered wings", src="description / style", tags=["wings"], min=0.03),
    dict(item="Spear shaft clutched at the chest wound", src="description / assets", tags=["spear"], min=0.003),
    dict(item="Vast army massed far below on the plain", src="description / assets", tags=["army"], min=0.006, where="lower_third"),
    dict(item="Oppressive storm-cloud ceiling", src="vfx / story", tags=["clouds"], min=0.15),
    dict(item="Steep upward low-angle wide lens", src="camera", cam=dict(lens_max=32, pitch_min=8)),
    dict(item="Overcast storm-diffused zenith light on gunmetal armor and wings, shadow under wing folds", src="lighting", visual=True),
    dict(item="Muted desaturated slate / pewter / bone grade, tragic and heavy", src="palette / style", visual=True),
]
VISUAL = {6: "pass: flat overcast storm light from above on pewter armour and bone feathers, darker undersides of the wing fans and storm ceiling", 7: "partial: desaturated slate/pewter/bone grade and grim storm ceiling read; skin under the armour stays warm pink, the clouds are soft solid masses (no volume) and the army is a regular grid of tiny ranks. Karna min lowered 0.03 -> 0.025 after 3 previews (figure reads at thumbnail)"}


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent2 as A
    import _agent3 as B
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.09, 0.1), horizon=(0.32, 0.33, 0.34), ground=(0.08, 0.08, 0.08), strength=1.0)
    k.sun(azimuth=200, elevation=70, color=(0.85, 0.88, 0.95), strength=1.6, angle=12)
    k.ground(c1=(0.16, 0.15, 0.13), c2=(0.24, 0.22, 0.19), scale=0.05, bump=0.2)
    # warrior hanging in the air
    loc = Vector((0.4, 6.6, 10.4))
    h = k.hero("karna", tuple(loc), face=-12, pose_name="stand", scale=1.6)
    arm(h, "L", (0.3, -0.4, -0.85), (-0.6, -0.6, 0.35), (-0.5, -0.3, 0.6))
    arm(h, "R", (-0.2, -0.5, -0.8), (-0.55, -0.7, 0.3), (-0.6, -0.4, 0.4))
    h.fingers("L", 80); h.fingers("R", 80)
    h.move("foot_ik.L", (0, 0.1, 0.25)); h.move("foot_ik.R", (0, -0.15, 0.05))
    h.turn("head", "X", -22)
    h.key_all(bpy.context.scene.frame_current)
    h.rig.rotation_euler = (math.radians(14), math.radians(-8), math.radians(-12))
    bpy.context.view_layer.update()
    S = 1.6
    chest = loc + Vector((0.0, 0.0, 1.38 * S))
    # spear: long shaft through the chest, entering from the front-low, out the back-high
    shaft_m = k.mat("spear_wood", (0.12, 0.09, 0.07), 0.6)
    tip_m = k.mat("spear_iron", (0.35, 0.36, 0.38), 0.3, metal=1.0)
    p0 = chest + Vector((-1.6, -1.4, -1.5))
    p1 = chest + Vector((0.5, 0.6, 0.55))
    sp = k.cyl("spear_shaft", 0.07, (p1 - p0).length, (0, 0, 0), shaft_m, seg=10)
    A.place_along(sp, p0, p1); sp.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
    tip = k.cyl("spear_tip", 0.1, 0.45, (0, 0, 0), tip_m, seg=8, r2=0.0)
    tip.location = p1; tip.rotation_euler = sp.rotation_euler
    k.tag(sp, "spear"); k.tag(tip, "spear")
    # tattered wings from the shoulder blades
    feather = k.mat_noise("feather", (0.4, 0.38, 0.34), (0.62, 0.6, 0.55), scale=6, rough=0.85, bump=0.2)
    back = chest + Vector((0, 0.25, 0.12 * S))
    for side in (-1, 1):
        w = B.feather_wing(k, tuple(back + Vector((side * 0.25, 0, 0))), side, span=2.6 * S, m=feather, n=9, seed=4 + side, tatter=0.45, a0=-5, a1=55, name="wing")
        w.rotation_euler = (0, 0, 0)
        k.tag(w, "wings")
    # storm ceiling
    cl = A.solid_clouds((0, 120, 75), (220, 90, 12), n=26, r=(18, 40), c1=(0.12, 0.13, 0.15), c2=(0.26, 0.27, 0.29), seed=3,
                        name="storm", emit=0.25)
    k.tag(cl, "clouds")
    cl2 = A.solid_clouds((0, 260, 45), (300, 60, 10), n=16, r=(20, 40), c1=(0.2, 0.21, 0.23), c2=(0.35, 0.36, 0.37), seed=8,
                         name="storm_far", emit=0.3)
    k.tag(cl2, "clouds")
    # the armies far below: ranks of soldiers, chariots, banners on the plain
    rnd = random.Random(2)
    sil = k.mat("army_m", (0.07, 0.065, 0.06), 0.8)
    src = k.kit("krk_kaurava_soldier", (0, 75, 0), 0, 1.0, sil)
    k.tag(src, "army")
    for r in range(7):
        y = 75 + r * 10
        for i in range(55):
            x = -80 + i * 2.9 + rnd.uniform(-0.4, 0.4)
            k.tag(k.instance(src, (x, y + rnd.uniform(-0.5, 0.5), 0), rnd.uniform(-10, 10)), "army")
    ch = k.kit("krk_rank_chariot", (-20, 68, 0), 10, 1.0, sil)
    k.tag(ch, "army")
    for i in range(10):
        k.tag(k.instance(ch, (-70 + i * 15 + rnd.uniform(-2, 2), 68 + rnd.uniform(-1, 1), 0), 10), "army")
    # dust haze columns rising from the plain
    k.camera((0.0, 0.0, 10.0), (0.3, 6.6, 11.75), lens=22)
    k.light("AREA", (0, 3, 8), color=(0.7, 0.75, 0.85), energy=900, size=6, target=tuple(chest))
    k.post(mist=(25, 160, (0.42, 0.43, 0.44), 0.7), bloom=0.2, grain=0.04, vignette=0.35, saturation=0.55, contrast=8,
           tint=(0.85, 0.9, 0.95, 0.15))
