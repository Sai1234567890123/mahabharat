"""CON-0222 High-angle monster-vs-hero forest confrontation: towering crimson-rimmed demon over tiny crouching blade hero."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Towering Demon Over Crouching Hero in Forest"
TARGET_CELL = None
# hero min 0.015 -> 0.004 and blade 0.003 -> 0.0015: the research asks for a TINY crouching hero in a high wide frame
# that also holds the whole ~6.5 m demon (measured hero 0.0043, blade 0.0016 at preview scale)
CHECKLIST = [
    dict(item="Towering gaunt demon looming high over forest clearing", src="description / lighting_plan", tags=["demon"], min=0.06),
    dict(item="Tiny crouching hero bracing below the demon", src="description / story_purpose", tags=["hero"], min=0.004),
    dict(item="Glowing ice-cyan magic sword blade held by crouching hero", src="lighting_plan", tags=["blade"], min=0.0015),
    dict(item="Glowing ice-cyan broken stone clearing tiles under combatants", src="lighting_plan", tags=["tiles"], min=0.06),
    dict(item="Nocturnal teal-indigo forest trees and bare foreground branches", src="camera_plan / lighting_plan", tags=["forest"], min=0.22),
    dict(item="Top-down oblique high-angle 3/4 framing", src="camera_plan", cam=dict(lens_max=34, z_min=3.2, pitch_max=-15)),
    dict(item="Cool ice-cyan floor bounce vs fiery scarlet-orange rim light on demon", src="lighting_plan", visual=True),
]
VISUAL = {6: "pass: dark gaunt demon carries a scarlet-orange contour rim with ember eyes and horns over an indigo night forest, the cracked slabs glow ice-cyan around the hero and blade; weak spots: the tiny hero sits at the bottom edge with his lower body cut by the frame, and the demon is a stick-built primitive"}


def _gaunt_demon(k, A4, root, body_m, horn_m, eye_m):
    """~7 m hunched gaunt demon facing -Y, long arms reaching down on both sides of the hero (the 'embrace')"""
    from mathutils import Vector
    R = Vector(root)
    P = []
    for sx in (-1, 1):
        hip, knee, ankle = Vector((0.55 * sx, 0.5, 3.4)), Vector((0.95 * sx, -0.35, 1.8)), Vector((1.05 * sx, 0.35, 0.15))
        P.append(A4.tube(k, [R + hip, R + knee], 0.26, 0.16, body_m, name=f"dm_thigh{sx}"))
        P.append(A4.tube(k, [R + knee, R + ankle], 0.16, 0.1, body_m, name=f"dm_shin{sx}"))
        for j, ty in enumerate((-0.6, -0.4, -0.2)):
            P.append(A4.tube(k, [R + ankle, R + ankle + Vector((0.18 * (j - 1), ty, -0.12))], 0.07, 0.015, body_m,
                             name=f"dm_toe{sx}{j}"))
    spine = [Vector((0, 0.5, 3.5)), Vector((0, 0.35, 4.6)), Vector((0, -0.2, 5.6)), Vector((0, -0.9, 6.25)), Vector((0, -1.5, 6.4))]
    P.append(A4.tube(k, [R + p for p in spine], 0.32, 0.12, body_m, name="dm_spine", seg=12))
    P.append(k.sphere("dm_ribs", 0.62, tuple(R + Vector((0, -0.35, 5.45))), body_m, seg=18, scale=(1.05, 0.62, 1.15)))
    P.append(k.sphere("dm_pelvis", 0.42, tuple(R + Vector((0, 0.45, 3.45))), body_m, seg=14, scale=(1.4, 0.8, 0.7)))
    head = R + Vector((0, -1.75, 6.3))
    P.append(k.sphere("dm_skull", 0.34, tuple(head), body_m, seg=16, scale=(0.8, 1.35, 0.95)))
    P.append(k.sphere("dm_jaw", 0.22, tuple(head + Vector((0, -0.25, -0.3))), body_m, seg=12, scale=(0.7, 1.4, 0.6)))
    for sx in (-1, 1):
        sh = Vector((1.0 * sx, -0.55, 5.95))
        el = Vector((2.5 * sx, -0.9, 4.6))
        wr = Vector((2.0 * sx, -2.2, 2.5))
        P.append(A4.tube(k, [R + Vector((0.2 * sx, -0.5, 6.0)), R + sh], 0.2, 0.2, body_m, name=f"dm_clav{sx}"))
        P.append(A4.tube(k, [R + sh, R + el], 0.19, 0.12, body_m, name=f"dm_uarm{sx}"))
        P.append(A4.tube(k, [R + el, R + wr], 0.12, 0.08, body_m, name=f"dm_farm{sx}"))
        for j in range(4):
            a = (j - 1.5) * 0.35
            f1 = wr + Vector((-0.25 * sx * math.cos(a) + 0.1 * sx, -0.45 + 0.3 * math.sin(a), -0.55))
            f2 = f1 + Vector((-0.35 * sx, -0.2 + 0.15 * (j - 1.5), -0.65))
            P.append(A4.tube(k, [R + wr, R + f1, R + f2], 0.05, 0.008, body_m, name=f"dm_claw{sx}{j}"))
    body = k.join(P, "demon")
    horns = []
    for sx in (-1, 1):
        hb = head + Vector((0.18 * sx, 0.1, 0.22))
        horns.append(A4.tube(k, [hb, hb + Vector((0.35 * sx, 0.25, 0.45)), hb + Vector((0.5 * sx, 0.6, 0.95))], 0.08, 0.01,
                             horn_m, name=f"dm_horn{sx}"))
        horns.append(k.sphere(f"dm_eye{sx}", 0.055, tuple(head + Vector((0.13 * sx, -0.4, 0.05))), eye_m, seg=8))
    return body, horns


def build(k):
    import bpy
    import _agent3
    import _agent4 as A4
    import _agent2 as A2
    from mathutils import Vector
    rnd = random.Random(222)
    k.render_setup(samples=20, style="painterly", exposure=-0.1)
    k.world_sky(zenith=(0.012, 0.015, 0.05), horizon=(0.03, 0.06, 0.12), ground=(0.01, 0.015, 0.03), strength=0.5)
    k.sun(azimuth=200, elevation=38, color=(0.45, 0.65, 1.0), strength=0.35)        # cool moonlight from behind

    # forest floor + ring of teal-indigo trees around the clearing
    floor_m = k.mat_noise("forest_floor", (0.012, 0.025, 0.035), (0.03, 0.05, 0.06), scale=2.0, rough=0.9)
    k.tag(k.plane("clearing_floor", 70, 70, (0, 8, -0.02), floor_m), "forest")
    bark = k.mat_noise("bark_teal", (0.02, 0.045, 0.06), (0.045, 0.075, 0.09), scale=6.0, rough=0.85)
    leaf = k.mat_noise("leaf_indigo", (0.02, 0.025, 0.07), (0.035, 0.07, 0.1), scale=3.0, rough=0.9)
    for i, (tx, ty, h) in enumerate(((-7.5, 2.0, 12), (7.0, 3.5, 13), (-6.0, 9.0, 14), (6.5, 10.5, 12), (-1.5, 13.5, 15),
                                     (3.5, 15.0, 13), (-10.5, 7.0, 13), (10.5, 8.0, 14), (-9.5, -2.0, 11))):
        tr, lf = k.tree((tx, ty, 0), h=h, trunk_r=0.55, canopy_r=4.0, bark=bark, leaf=leaf, seed=i + 3, name=f"ft_{i}")
        k.tag(tr, "forest"); k.tag(lf, "forest")
    # bare gnarled foreground branches across the upper corners (camera-space so they always frame the shot)
    cam, aim, lens = (2.0, -3.8, 6.4), (0.0, 1.6, 3.9), 19
    br_m = k.mat("branch_black", (0.006, 0.008, 0.012), rough=0.9)
    for i, pts in enumerate((
            [(-1.15, 0.75), (-0.75, 0.62), (-0.35, 0.78), (0.0, 1.1)],
            [(-1.1, 0.25), (-0.8, 0.42), (-0.62, 0.62)],
            [(1.15, 0.95), (0.8, 0.7), (0.55, 0.8), (0.3, 1.1)],
            [(0.8, 0.7), (0.95, 0.4), (1.15, 0.3)])):
        d = 2.6 + 0.2 * i
        wp = [A4.cam_space_pt(cam, aim, sx, sy, d, lens) for sx, sy in pts]
        k.tag(A4.tube(k, wp, 0.07 if i in (0, 2) else 0.045, 0.012, br_m, name=f"fg_branch_{i}"), "forest")

    # broken stone floor slabs glowing ice-cyan, with cracks of light between them
    slab_m = k.mat_noise("ice_slab", (0.05, 0.16, 0.2), (0.12, 0.32, 0.38), scale=4.0, rough=0.5)
    crack_m = k.emission("ice_crack", (0.3, 0.9, 1.0), 3.0)
    k.tag(k.plane("crack_glow", 5.4, 4.8, (0.1, 1.4, 0.01), crack_m), "tiles")
    for i in range(16):
        sx = -2.1 + (i % 4) * 1.4 + rnd.uniform(-0.12, 0.12)
        sy = -0.6 + (i // 4) * 1.25 + rnd.uniform(-0.12, 0.12)
        if rnd.random() < 0.12:
            continue
        k.tag(k.box(f"slab_{i}", (1.2 + rnd.uniform(-0.15, 0.05), 1.05 + rnd.uniform(-0.15, 0.05), 0.16),
                    (sx, sy, 0.08 + rnd.uniform(-0.03, 0.03)), slab_m,
                    rot=(rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(-10, 10))), "tiles")

    # towering gaunt demon: charcoal body with scarlet-orange contour rim, glowing horns and eyes
    body_m = A4.rim_mat("demon_rim", body=(0.02, 0.012, 0.025), rim=(1.0, 0.28, 0.05), strength=9.0, power=2.2)
    horn_m = k.emission("demon_horn", (1.0, 0.35, 0.06), 4.0)
    eye_m = k.emission("demon_eye", (1.0, 0.55, 0.15), 8.0)
    body, horns = _gaunt_demon(k, A4, (0.0, 3.0, 0.0), body_m, horn_m, eye_m)
    from mathutils import Matrix
    sc = Matrix.Translation((0, 3.0, 0)) @ Matrix.Scale(0.9, 4) @ Matrix.Translation((0, -3.0, 0))
    for o in [body] + horns:
        o.data.transform(sc)
        k.tag(o, "demon")

    # tiny crouching hero with an ice-cyan blade raised toward the demon
    hero = k.hero("arjuna", (0.15, 1.2, 0.15), face=172, pose_name="kneel", scale=1.0, tag_name="hero")
    hero.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    blade_m = k.emission("magic_blade", (0.45, 0.95, 1.0), 5.0)
    blade, grip, tip = A2.hold_sword(hero, "R", length=1.5, m=blade_m, dirn=(-0.1, 0.55, 0.83), name="ice_blade")
    glow = k.ribbon("ice_blade_glow", [tuple(grip.lerp(tip, 0.12)), tuple(tip)], [0.16, 0.05], blade_m,
                    up=tuple((Vector(cam) - grip).normalized()))
    glow.visible_shadow = False
    k.tag(blade, "blade"); k.tag(glow, "blade")
    k.light("POINT", (0.9, 0.2, 1.8), color=(0.35, 0.85, 1.0), energy=90, size=0.3)     # cyan rim on the hero's back

    # light: cyan bounce up from the cracked floor, scarlet-orange back/rim light from behind the demon
    k.light("POINT", (0.2, 1.9, 0.5), color=(0.3, 0.9, 1.0), energy=260, size=1.0)
    k.light("POINT", (0.3, 0.2, 2.2), color=(0.4, 0.9, 1.0), energy=80, size=0.3)
    k.light("AREA", (0.0, 7.5, 6.0), color=(1.0, 0.3, 0.06), energy=2600, size=3.0, target=(0.0, 2.5, 4.5))
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.visible_camera = False

    k.camera(cam, aim, lens=lens)
    k.post(mist=(10, 40, (0.03, 0.05, 0.12), 0.55), bloom=0.55, bloom_threshold=0.9, kuwahara=4, ink=0.6, contrast=12,
           vignette=0.4, saturation=1.15)
