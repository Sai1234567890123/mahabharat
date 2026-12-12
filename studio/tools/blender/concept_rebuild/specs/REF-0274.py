"""REF-0274 as a Vana Parva forest-exile lookdev frame (9:16): slightly high tracking view over foaming emerald rapids in a
misty jungle ruin; a crimson-clad Arjuna leaps across the river between mossy boulders, towering moss-covered stone
monoliths and a broken pillared arch rise behind into cyan-white haze, sun shafts slant through the canopy and dappled
light picks him out against the painted-looking depth. (Arjuna rig tinted crimson with a cloak ribbon; kit-style
primitives; no other film's characters.)"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Vana Parva rapids: the crimson leap through the misty ruins"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crimson-clad hero leaping across the river", src="middle_beats / palette / mahabharata_application", tags=["hero"], min=0.02),
    dict(item="Foaming emerald river rapids with white splash", src="middle_beats / vfx_elements", tags=["river"], min=0.12),
    dict(item="Towering mossy stone monoliths and ruins", src="middle_beats / atmosphere", tags=["ruins"], min=0.12),
    dict(item="Layered cyan-white forest mist giving depth", src="lighting / vfx_elements", tags=["mist"], min=0.1),
    dict(item="Sunlit god-rays slanting through the canopy", src="vfx_elements", tags=["rays"], min=0.02),
    dict(item="Lush jungle foliage framing the frame", src="atmosphere / palette", tags=["foliage"], min=0.06),
    dict(item="High-angle river tracking view", src="camera_angle", cam=dict(z_min=2.5, pitch_max=-5)),
    dict(item="Painterly gouache depth: emerald, misty cyan, slate grey and chartreuse with a crimson accent, crisp sun on the hero", src="art_style / palette / lighting", visual=True),
]
VISUAL = {
    7: "partial: painterly emerald/cyan-mist/slate depth with chartreuse ferns and the crimson cloak accent reads; but the thin sun shafts read as pale poles and the dash pose looks crouched on the water more than mid-leap",
}

CAM = (1.0, -5.2, 3.0)


def build(k):
    import bpy
    import random
    from mathutils import Vector
    import _agent1 as a1
    import _agent2 as a2
    import _agent3 as a3
    import _agent4 as a4
    import _agent5 as a5
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.65, 0.78), horizon=(0.75, 0.9, 0.92), ground=(0.1, 0.16, 0.1), strength=1.0)
    k.sun(azimuth=210, elevation=48, color=(1.0, 0.93, 0.78), strength=3.0)
    k.ground(size=300, c1=(0.08, 0.16, 0.06), c2=(0.16, 0.26, 0.08), scale=0.5, bump=0.5)
    # emerald river with foam
    water = k.mat("river_m", (0.02, 0.22, 0.16), rough=0.18)
    river = [k.plane("river", 5.5, 40, (0.0, 14, 0.06), water)]
    river[0].rotation_euler[2] = math.radians(-6)
    foam_m = k.mat("foam_m", (0.85, 0.95, 0.95), rough=0.6, emit=(0.8, 0.95, 1.0), emit_strength=0.25)
    river.append(a5.blobs(k, "foam", (0.0, 4.0, 0.1), (2.3, 8.0, 0.05), 150, (0.05, 0.16), foam_m, seed=4, squash=(1.6, 1.0, 0.5)))
    rnd = random.Random(7)
    fl = []
    for i in range(40):
        x, y = rnd.uniform(-2.4, 2.4), rnd.uniform(-4, 22)
        fl.append(k.ribbon(f"foamline{i}", [Vector((x, y, 0.08)), Vector((x + rnd.uniform(-0.3, 0.3), y + 1.2, 0.08)),
                                            Vector((x + rnd.uniform(-0.4, 0.4), y + 2.6, 0.08))], [0.02, 0.06, 0.01], foam_m))
    river.append(k.join(fl, "foamlines"))
    k.tag(river, "river")
    moss = k.mat_noise("moss_rock", (0.12, 0.2, 0.1), (0.3, 0.34, 0.3), scale=1.2, rough=0.9, bump=0.5)
    rk = [a5.rocks(k, (-2.6, 0.3, 0), (0.6, 1.2, 0), 3, r=(0.6, 1.0), m=moss, seed=1, name="rock_l"),
          a5.rocks(k, (2.6, 0.8, 0), (0.6, 1.2, 0), 3, r=(0.6, 1.0), m=moss, seed=2, name="rock_r"),
          a5.rocks(k, (0.4, 6.0, 0), (2.0, 4.0, 0), 6, r=(0.3, 0.6), m=moss, seed=3, name="rock_mid")]
    k.tag(rk, "river")
    # crimson hero mid-leap
    h = k.hero("arjuna", (0.0, 0.4, 1.4), face=90, pose_name="dash", tag_name="hero")
    a3.no_hero_subsurf()
    a5.tint_hero(h, (0.75, 0.04, 0.03), fac=0.55, blend="COLOR")
    hp = a2.head_pos(h)
    crimson = k.mat("cloak_m", (0.7, 0.03, 0.03), rough=0.6)
    cloak = k.ribbon("cloak", [Vector((hp.x - 0.05, hp.y + 0.05, hp.z - 0.2)), Vector((hp.x - 0.6, hp.y + 0.15, hp.z - 0.3)),
                               Vector((hp.x - 1.1, hp.y + 0.2, hp.z - 0.15))], [0.35, 0.5, 0.3], crimson, up=(0, 1, 0))
    k.tag([h.rig, cloak], "hero")
    k.light("SPOT", (-3.0, -3.0, 6.0), (1.0, 0.92, 0.75), 2500, 0.4, target=(0, 0.4, 2.0), spot=20).visible_camera = False
    # monoliths and ruined arch
    slate = k.mat_noise("slate_m", (0.18, 0.22, 0.2), (0.34, 0.4, 0.36), scale=0.6, rough=0.9, bump=0.6)
    ru = [a4.rock_mass(k, "mono_l", (-7.5, 16, 8), (3.0, 3.0, 11), slate, disp=0.9, size=1.5, seed=1),
          a4.rock_mass(k, "mono_r", (8.0, 20, 10), (3.5, 3.2, 13), slate, disp=0.9, size=1.5, seed=2),
          a4.rock_mass(k, "mono_c", (-1.0, 34, 12), (4.0, 3.5, 15), slate, disp=1.0, size=2.0, seed=3)]
    stone = k.mat_noise("ruin_m", (0.32, 0.36, 0.3), (0.45, 0.48, 0.4), scale=2.0, rough=0.85, bump=0.4)
    ru += [k.pillar((-4.0, 11, 0), h=5.0, r=0.4, m=stone, name="pil_l"), k.pillar((3.6, 12, 0), h=3.2, r=0.4, m=stone, name="pil_r"),
           k.arch((-4.0, 11, 6.2), (0.2, 11.5, 6.2), 1.6, 0.6, stone, name="arch")]
    k.tag(ru, "ruins")
    # foliage framing: trees at the sides, ferns in the foreground
    leaf = k.mat_noise("leaf_m", (0.08, 0.3, 0.06), (0.4, 0.6, 0.12), scale=2.0, rough=0.8)
    bark = k.mat("bark_m", (0.12, 0.09, 0.06), rough=0.9)
    fo = [k.tree((-4.2, 2.0, 0), h=13, trunk_r=0.6, canopy_r=5, bark=bark, leaf=leaf, seed=3, name="tree_l")[0],
          k.tree((4.6, 4.0, 0), h=14, trunk_r=0.6, canopy_r=5, bark=bark, leaf=leaf, seed=4, name="tree_r")[0]]
    fern = k.mat("fern_m", (0.15, 0.42, 0.08), rough=0.7)
    for i, (x, y, sz, rz) in enumerate([(-2.6, -2.4, 2.8, 20), (3.0, -2.0, 3.0, -25), (-3.4, -0.5, 2.6, 40), (3.6, 1.5, 2.8, -10), (-1.9, -3.2, 2.0, 70), (2.2, -3.0, 2.2, -60)]):
        fo.append(k.fern_card((x, y, 0), size=sz, m=fern, rot=(0, 0, rz), seed=i, name=f"fern{i}"))
    # hanging canopy clumps in the top corners and big near-camera ferns at the bottom corners
    for i, (x, y, z, r) in enumerate([(-3.4, 1.5, 6.4, 1.9), (3.9, 2.5, 6.8, 2.0), (-2.6, 4.5, 7.6, 1.6), (4.6, 0.2, 5.6, 1.4)]):
        fo.append(k.sphere(f"canopy{i}", r, (x, y, z), leaf, seg=16, scale=(1.3, 1.0, 0.7)))
    for i, (x, y, sz, rz) in enumerate([(-1.7, -3.9, 1.8, 15), (2.9, -3.6, 2.0, -20)]):
        fo.append(k.fern_card((x, y, 0.6), size=sz, m=fern, rot=(0, 0, rz), seed=10 + i, name=f"nfern{i}"))
    k.tag(fo, "foliage")
    # mist layers and slanting sun shafts
    mist = []
    for i, (x, y, z, w, hh, al) in enumerate([(0, 9, 2.5, 22, 5, 0.35), (0, 15, 4, 30, 8, 0.45), (0, 24, 6, 50, 12, 0.7), (-1, 4, 1.0, 12, 2.2, 0.35)]):
        mm = a5.mist_card_mat(f"mist_m{i}", color=(0.75, 0.92, 0.95), alpha=al, strength=1.0, scale=0.08)
        mist.append(k.plane(f"mist{i}", w, hh, (x, y, z), mm, rot=(90, 0, 0)))
    k.tag(mist, "mist")
    rm = k.glow_falloff("ray_m", (1.0, 0.95, 0.75), 0.7, 1.6)
    rays = []
    for i, (x0, w0, w1) in enumerate([(-6, 0.6, 0.2), (-3.5, 0.4, 0.15), (-8, 0.8, 0.25)]):
        r = k.ribbon(f"ray{i}", [Vector((x0, 12 + i * 2, 16)), Vector((x0 + 6, 6 + i * 2, 0.5))], [w0 * 0.5, w1], rm, up=(0, 1, 0))
        r.visible_shadow = False
        rays.append(r)
    k.tag(rays, "rays")
    k.camera(CAM, (0.0, 2.5, 1.7), lens=26)
    k.post(mist=(10, 70, (0.7, 0.88, 0.9), 0.35), bloom=0.4, bloom_threshold=0.9, kuwahara=6, vignette=0.25, contrast=8, saturation=1.15)
