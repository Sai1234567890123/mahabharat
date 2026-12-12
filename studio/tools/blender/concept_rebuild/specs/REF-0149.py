"""REF-0149 Kiratarjuniya: Arjuna vs Shiva (reel rebuild, original Mahabharata scene): low heroic angle in a misty
ruined stone courtyard under a stormy night sky; Arjuna (rig) at full draw of Gandiva on the left; Shiva as the
fierce Kirata (primitive, no Shiva rig) in a one-leg Tandava stance on the right with circular halo crown, crescent
moon, serpent and a trishul whose cyan beam splits the sky; lightning, red and green energy trails, embers; a
stark black-and-white ink strip on the left edge as the impact-frame strobe."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Kiratarjuniya: Gandiva against the Trishul"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna drawing Gandiva against Shiva", src="mahabharata_application", tags=["arjuna"], min=0.03),
    dict(item="Shiva / cosmic warrior with halo crown, crescent, serpent and trishul", src="blender_tasks / end_beats", tags=["shiva"], min=0.03),
    dict(item="Glowing cyan trishul beam and lightning bolts", src="vfx_elements / end_beats", tags=["beam"], min=0.01),
    dict(item="Red and green energy trails with molten embers", src="vfx_elements / middle_beats", tags=["trails"], min=0.006),
    dict(item="Misty ruined stone courtyard", src="start_beats / lighting", tags=["ruins"], min=0.08),
    dict(item="Dynamic low-angle heroic tilt", src="camera_angle", cam=dict(z_max=1.0, pitch_min=2)),
    dict(item="Neon crimson, electric green, deep cyan, molten orange against stormy night", src="palette / lighting / atmosphere", visual=True),
    dict(item="Stark black-and-white ink impact-frame contrast", src="art_style / vfx_elements", visual=True),
]
VISUAL = {6: "pass: neon crimson halo and trail, electric green trail, cyan trishul beam and lightning, molten orange embers over a dark stormy courtyard; Shiva's skin reads pale pink-grey instead of ash-blue under the crimson and cyan lights", 7: "partial: a hard black-and-white strip with a bright seam runs down the left edge, but Arjuna stands mostly inside it and reads as a dark silhouette; no full negative/ink impact frame"}
CAM = (0.1, -4.6, 0.6)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1, _agent2 as A2, _agent3 as A3, _agent4 as A4
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.015, 0.04), horizon=(0.06, 0.08, 0.14), ground=(0.01, 0.01, 0.02), strength=1.0)
    k.sun(azimuth=160, elevation=25, color=(0.5, 0.7, 1.0), strength=1.0)
    stone = k.mat_noise("ruin_stone", (0.16, 0.16, 0.17), (0.3, 0.29, 0.28), scale=1.5, rough=0.9, bump=0.5)
    k.ground(size=200, c1=(0.1, 0.1, 0.11), c2=(0.18, 0.17, 0.17), scale=0.8, loc=(0, 0, -0.01))
    # ruined courtyard: broken pillars, fallen blocks, back wall
    for i, (x, y, h) in enumerate([(-4.2, 3, 5.5), (-2.6, 5, 3.2), (2.8, 5, 4.6), (4.4, 3, 2.2), (-5.5, 7, 6.5), (5.6, 8, 5.8), (0, 9, 4.0)]):
        k.tag(k.pillar((x, y, 0), h=h, r=0.4, m=stone, bands=3, name=f"rp{i}"), "ruins")
    k.tag(k.box("backwall", (16, 1.0, 3.5), (0, 11, 1.75), stone), "ruins")
    for o in A3.rocks(k, (0, 2.5, 0), (5, 2), 7, r=(0.3, 0.7), m=stone, seed=4, name="block"):
        k.tag(o, "ruins")
    k.tag(A2.haze_card("mist", (0, 4, 0.8), (18, 2.0), color=(0.6, 0.75, 0.9), alpha=0.25, rot=(90, 0, 0), strength=0.6), "mist")
    k.tag(A2.solid_clouds((0, 60, 30), (50, 8, 10), n=14, r=(8, 15), c1=(0.06, 0.07, 0.1), c2=(0.12, 0.13, 0.18), seed=2), "sky")
    # Arjuna at full draw, firing toward Shiva (+X)
    h = k.hero("arjuna", (-1.35, -0.2, 0), face=0, pose_name="bow_full_draw", scale=1.0, tag_name="arjuna")
    A3.no_hero_subsurf()
    grip, sp = _agent1.drawn_bow(k, h, tag_name="arjuna")
    tip = grip + (grip - sp).normalized() * 0.5
    k.tag(k.arrow(tuple(sp), tuple(tip), r=0.012, m=k.mat("shaft", (0.4, 0.28, 0.14)), head_m=k.emission("tip_m", (1, 0.5, 0.1), 15)), "arjuna")
    # Shiva as the Kirata: primitive, ash-blue skin, tiger-skin, Tandava stance
    s = 1.2
    skin = k.mat("shiva_skin", (0.2, 0.35, 0.55), 0.5)
    tiger = k.mat_noise("tiger_skin", (0.7, 0.4, 0.08), (0.12, 0.06, 0.02), scale=12, rough=0.7, bump=0.2)
    J = dict(pelvis=(0, 0, 1.0), chest=(0, 0, 1.4), head=(0, 0, 1.72), sR=(-0.22, 0, 1.48), eR=(-0.45, 0, 1.68), hR=(-0.5, -0.02, 1.95),
             sL=(0.22, 0, 1.48), eL=(0.48, -0.1, 1.48), hL=(0.76, -0.15, 1.52), pL=(0.1, 0, 0.95), kL=(0.32, -0.35, 1.0),
             fL=(0.42, -0.3, 0.55), pR=(-0.1, 0, 0.95), kR=(-0.2, 0, 0.5), fR=(-0.25, 0, 0.05))
    P = [A4.figure(k, J, skin, cloth=tiger, name="shiva_fig", s=s)]
    P.append(k.cyl("jata", 0.12 * s, 0.3 * s, (0, 0.02, 1.8 * s), k.mat("jata_m", (0.05, 0.03, 0.02), 0.8), seg=12, r2=0.06 * s))
    P.append(A4.trishul(k, (-0.5 * s, -0.02, 0.15), 2.7 * s, k.mat("trishul_m", (0.8, 0.82, 0.85), 0.25, metal=1.0), name="trishul"))
    P.append(k.torus("serpent", 0.1 * s, 0.025 * s, (0, -0.01, 1.58 * s), k.mat("serpent_m", (0.05, 0.25, 0.1), 0.4), rot=(15, 0, 0), seg=24, minor=6))
    shiva = k.join(P, "shiva")
    shiva.location = (1.7, 0.6, 0)
    shiva.rotation_euler = (0, 0, math.radians(-40))
    k.tag(shiva, "shiva")
    bpy.context.view_layer.update()
    M = shiva.matrix_world
    hw = M @ Vector((0, 0.15, 1.8 * s))
    k.tag(A3.sigil(k, tuple(hw), 0.75, k.emission("shiva_halo", (1.0, 0.25, 0.1), 3.0), face_to=CAM, spokes=16, name="shiva_halo"), "shiva")
    moon = k.torus("crescent", 0.11, 0.022, tuple(M @ Vector((0.08, -0.05, 2.0 * s))), k.emission("moon_m", (0.9, 0.95, 1.0), 4.0), rot=(90, 0, 30), seg=32, minor=6)
    k.tag(moon, "shiva")
    # trishul beam to the sky and lightning
    ttop = M @ Vector((-0.5 * s, -0.02, 0.15 + 2.7 * s))
    k.tag(A4.tube(k, [ttop, ttop + Vector((0.4, 2.0, 18))], 0.08, 0.5, k.emission("beam_m", (0.2, 0.95, 1.0), 4.0), name="tri_beam"), "beam")
    for i, (a, b) in enumerate([((3.5, 12, 18), tuple(ttop)), ((-5, 14, 20), (-3.0, 8, 4))]):
        k.tag(A2.bolt(a, b, n=16, amp=0.8, width=0.14, color=(0.7, 0.9, 1.0), strength=12, seed=i, name=f"bolt{i}"), "beam")
    # red and green energy trails swirling between them, embers
    red = A2.arc_points((0.2, 0.8, 1.9), 1.5, 200, 340, n=24, plane="XZ", wobble=0.08, seed=1)
    grn = A2.arc_points((0.0, 0.5, 1.6), 2.0, 20, 160, n=24, plane="XZ", wobble=0.08, seed=2)
    for nm, pts, col in (("trail_r", red, (1.0, 0.08, 0.05)), ("trail_g", grn, (0.1, 1.0, 0.3))):
        w = [0.02 + 0.1 * math.sin(math.pi * i / (len(pts) - 1)) for i in range(len(pts))]
        k.tag(k.ribbon(nm, pts, w, k.emission(nm + "_m", col, 5.0), up=(0, 1, 0)), "trails")
    _agent1.embers(k, (0.3, 0.5, 1.2), (3.0, 1.2, 1.5), n=160, color=(1.0, 0.45, 0.1), strength=10, seed=5, name="embers",
                   length=(0.04, 0.12), width=(0.01, 0.02))
    for o in bpy.data.objects:
        if o.name.startswith("embers"):
            k.tag(o, "trails")
    # light: crimson ember glow from below, cyan rim from behind, cool key
    k.light("SPOT", (0, -3, 0.3), color=(1.0, 0.2, 0.05), energy=1500, target=(0, 0.5, 1.6), spot=60)
    k.light("SPOT", (1, 6, 4), color=(0.2, 0.9, 1.0), energy=2000, target=(0, 0.5, 1.5), spot=50)
    k.light("SPOT", (-4, -5, 5), color=(0.7, 0.8, 1.0), energy=2500, target=(-1.35, -0.2, 1.3), spot=40)
    k.camera(CAM, (0.1, 0.5, 1.8), lens=24, roll=-6)
    nt = k.post(bloom=0.6, vignette=0.35, saturation=1.25, contrast=16)
    A2.bw_wipe(nt, split=0.2, tilt=0.15, edge=0.004, contrast=1.8)
