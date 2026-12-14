"""CON-0146 Bhima vs Hidimba / Bakasura / Kirmira forest-ruin melee choreography & heavy-impact dust FX.
Photorealistic Elden Ring-style dark fantasy melee in sunlit overgrown temple ruins: iron-armored warrior clashing
with a hulking beastly juggernaut over a radial dust shockwave amidst crumbling sandstone columns & banyan roots."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Forest Ruin Boss Duel and Heavy Dust Shockwave"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Armored warrior lunging in lateral sword combat stance", src="original_shot_description / style", tags=["warrior"], min=0.025, where="left"),
    dict(item="Hulking dark-iron beastly juggernaut with crimson eye/blade glow", src="original_shot_description / palette", tags=["juggernaut"], min=0.05, where="right"),
    dict(item="Crumbling vine-draped sandstone ruin columns and forest trees", src="style / required_assets", tags=["ruins"], min=0.14),
    dict(item="Radial ground-impact dust shockwave and beige battlefield dust clouds", src="style vfx_elements", tags=["dust"], min=0.03),
    dict(item="Eye-level / lateral medium-wide fight choreography framing", src="camera_plan / style", cam=dict(lens_max=38, z_max=1.8)),
    dict(item="Harsh midday sunlight through ruins with dusty sandstone beige, dark iron, moss, and crimson glint", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    5: "partial: crisp sun and tree shadows on a sandstone courtyard between vine-draped columns, a grey-iron Bhima stand-in lunging with a crimson-edged blade and sparks into a 3 m horned dark-iron brute with a red eye, low dust and ground cracks; the brute's head and raised gada are cropped by the top edge, the background dust bank reads as a pale cream mass, the sky shows pale haze between dark jungle trunks rather than dappled canopy, and the brute is a scaled copy of the hero rig (no beast anatomy)",
}


def build(k):
    import random
    import bpy
    from mathutils import Matrix, Vector
    import _agent1 as a1
    import _agent2 as A
    import _agent5 as a5
    rnd = random.Random(146)

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.3, 0.5, 0.72), horizon=(0.66, 0.7, 0.68), ground=(0.24, 0.2, 0.14), strength=0.9)
    k.sun(azimuth=-150, elevation=55, color=(1.0, 0.92, 0.76), strength=4.6, angle=1.0)
    gob = k.plane("canopy_gobo", 90, 90, (-4.0, 12.0, 15.0), a5.gobo_mat("leaf_gobo", scale=0.45, cut=0.52))
    gob.visible_camera = False                           # dappled jungle light through the canopy

    k.ground(size=300, c1=(0.4, 0.33, 0.23), c2=(0.58, 0.48, 0.34), scale=0.45, rough=0.9, bump=0.45)

    # crumbling vine-draped sandstone ruins and a jungle wall behind
    sand = k.mat_noise("ruin_sandstone", (0.42, 0.35, 0.25), (0.62, 0.53, 0.38), scale=0.6, rough=0.85, bump=0.6)
    moss = k.mat_noise("ruin_olive", (0.08, 0.15, 0.05), (0.2, 0.3, 0.1), scale=0.9, rough=0.85, bump=0.35)
    leaf = k.mat_noise("jungle_leaf", (0.04, 0.09, 0.03), (0.12, 0.2, 0.07), scale=1.5, rough=0.8, bump=0.3)
    bark = k.mat("banyan_b", (0.16, 0.11, 0.07), rough=0.9)
    RU = [k.pillar((-4.6, 4.0, 0.0), h=5.2, r=0.55, m=sand, bands=4, name="rcol1"),
          k.pillar((4.8, 4.4, 0.0), h=3.6, r=0.55, m=sand, bands=3, name="rcol2"),     # broken off
          k.pillar((-2.4, 9.0, 0.0), h=6.5, r=0.5, m=sand, bands=5, name="rcol3"),
          k.pillar((2.6, 9.2, 0.0), h=6.5, r=0.5, m=sand, bands=5, name="rcol4"),
          k.arch((-2.4, 9.0, 6.6), (2.6, 9.2, 6.6), rise=1.8, thick=0.6, m=sand, name="ruin_arch", pointed=0.6),
          k.box("fallen_block", (2.4, 1.1, 0.9), (-5.2, 1.6, 0.45), sand, rot=(0, 6, 24)),
          k.box("fallen_drum", (1.2, 1.2, 0.8), (4.3, 2.2, 0.4), sand, rot=(0, 0, 15)),
          k.box("plinth_wall", (14.0, 0.8, 1.4), (0.0, 12.5, 0.7), sand)]
    for x in (-4.6, -2.4, 2.6):                          # hanging vines and moss
        top = 5.2 if x == -4.6 else 6.5
        for j in range(4):
            xx = x + rnd.uniform(-0.5, 0.5)
            pts = [(xx, (4.0 if x == -4.6 else 9.0) - 0.56, top - t * rnd.uniform(0.9, 1.3)) for t in range(5)]
            RU.append(k.ribbon(f"vine{x}_{j}", pts, [0.14, 0.12, 0.1, 0.07, 0.03], moss, up=(0, 1, 0)))
    for i, (x, y, hh, cr) in enumerate([(-8.0, 6.0, 12, 6.5), (8.2, 7.0, 12.5, 6.8), (-3.0, 18, 14, 7.5), (5.0, 19, 13, 7.0),
                                        (-12, 15, 13, 7), (13, 15, 13, 7)]):
        t, c = k.tree((x, y, 0.0), h=hh, trunk_r=0.8, canopy_r=cr, bark=bark, leaf=leaf, seed=10 + i, roots=14, name=f"jungle{i}")
        RU += [t, c]
    for o in RU:
        k.tag(o, "ruins")

    # one rig: bake the brute pose (scaled up, dark iron hide), then re-pose it as the iron-armoured Bhima
    iron = k.mat("warrior_iron", (0.3, 0.31, 0.33), rough=0.35, metal=0.85)
    h = k.hero("karna", (0, 0, 0), face=80, pose_name="arms_raised", scale=1.0, tag_name="warrior", silhouette=iron)
    bpy.context.view_layer.update()
    W = lambda b: (h.rig.matrix_world @ h.pb[b].matrix).translation.copy()
    hd, hl, hr = W("head"), W("hand_fk.L"), W("hand_fk.R")
    meshes = a5.bake_hero(h)
    S, BL, BF = 1.65, Vector((1.7, 0.6, 0.0)), 180.0
    T = Matrix.Translation(BL) @ Matrix.Rotation(math.radians(BF), 4, "Z") @ Matrix.Scale(S, 4)
    hide = k.mat_noise("juggernaut_hide", (0.035, 0.03, 0.03), (0.12, 0.09, 0.08), scale=3.0, rough=0.5, metal=0.4, bump=0.6)
    brute = a5.place_baked(meshes, tuple(BL), face=BF, name="juggernaut", scale=S, m=hide)
    JG = list(brute.children)
    head = T @ hd
    crim = k.emission("crimson_eye", (1.0, 0.08, 0.12), 3.0)
    for sd in (-1, 1):
        JG.append(k.sphere(f"jg_eye{sd}", 0.05, tuple(head + Vector((-0.2, sd * 0.07, 0.16))), crim, seg=10))
        horn = k.cyl(f"jg_horn{sd}", 0.08, 0.55, (0, 0, 0), k.mat("horn", (0.12, 0.1, 0.08), rough=0.5), seg=10, r2=0.0)
        horn.rotation_mode = "QUATERNION"
        horn.rotation_quaternion = Vector((0.15, sd * 0.7, 0.7)).to_track_quat("Z", "Y")
        horn.location = head + Vector((0.0, sd * 0.12, 0.3))
        JG.append(horn)
    g0 = (T @ hl + T @ hr) / 2
    JG.append(a5.gada(k, g0 - Vector((0, 0, 0.4)), g0 + Vector((0.5, 0, 1.3)), k.mat("jg_iron", (0.1, 0.1, 0.11), rough=0.35, metal=0.9),
                      r=0.38, name="jg_gada"))
    for o in JG:
        k.tag(o, "juggernaut")

    h.reset()
    h.rig.location = (-1.35, 0.3, 0.0)
    k.POSES["sword_draw"](h)
    h.move("torso", (0, 0, -0.12)); h.move("foot_ik.L", (0.0, -0.35, 0)); h.move("foot_ik.R", (0.0, 0.3, 0))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    sw, grip, tip = A.hold_sword(h, "R", length=1.15, m=k.mat("steel_b", (0.72, 0.74, 0.78), rough=0.2, metal=0.95), name="hero_blade")
    k.tag(sw, "warrior")

    # blade-lock sparks where the sword meets the gada shaft, crimson glint along the edge
    spark_m = k.emission("blade_spark", (1.0, 0.45, 0.15), 3.0)
    tipv = Vector(tip)
    SP = [k.ribbon("crimson_edge", [tuple(grip), tuple(tip)], [0.03, 0.012], crim, up=(0, 1, 0))]
    for i in range(10):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.3), rnd.uniform(-0.6, 1))).normalized()
        SP.append(k.ribbon(f"spark{i}", [tuple(tipv), tuple(tipv + d * rnd.uniform(0.15, 0.4))], [0.02, 0.0], spark_m, up=(0, 1, 0)))
    for o in SP:
        o.visible_shadow = False
        k.tag(o, "juggernaut" if o.name.startswith("crimson") else "warrior")

    # radial ground-impact dust burst and persistent beige battlefield dust
    DS = []
    for i in range(7):                 # low dust kicked out radially behind and beside the clash (never in front of the fighters)
        a = math.radians(10 + 160 * i / 6)
        DS.append(A.solid_clouds((0.2 + 2.8 * math.cos(a), 0.9 + 1.6 * math.sin(a), 0.05), (0.5, 0.3, 0.1), n=3, r=(0.2, 0.42),
                                 c1=(0.4, 0.33, 0.23), c2=(0.56, 0.48, 0.36), seed=146 + i, emit=0.06, name=f"burst{i}"))
    DS.append(A.solid_clouds((0.0, 7.0, 0.8), (7.0, 1.5, 0.6), n=10, r=(0.9, 1.8), c1=(0.5, 0.43, 0.31), c2=(0.64, 0.56, 0.42),
                             seed=147, emit=0.1, name="bg_dust"))
    DS.append(a1.cracks(k, (0.4, 0.5, 0.0), n=9, r=2.4, m=k.mat("crack_dark", (0.08, 0.06, 0.04), rough=1.0), z=0.012, seed=146, width=0.05))
    for o in DS:
        k.tag(o, "dust")

    k.light("POINT", (0.2, -0.8, 2.0), color=(1.0, 0.25, 0.2), energy=40, size=0.3).visible_camera = False
    k.light("AREA", (-2.0, -5.0, 2.5), color=(0.95, 0.88, 0.75), energy=250, size=3.0, target=(0.0, 0.5, 1.5)).visible_camera = False
    k.camera((-0.1, -5.4, 1.3), (0.15, 1.0, 2.0), lens=28)
    k.post(mist=(16, 90, (0.7, 0.64, 0.52), 0.25), bloom=0.4, contrast=10, saturation=1.05, vignette=0.22)
