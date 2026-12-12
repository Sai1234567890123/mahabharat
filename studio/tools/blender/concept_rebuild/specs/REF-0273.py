"""REF-0273 as a gurukul sparring beat (9:16): Karna and Arjuna, bare-chested in terracotta dhotis, trade blows waist-deep
in a sunlit kash-grass plain, the low golden sun sitting dead centre between them on a low horizon; plumes glow
translucent, a burst of golden dust kicks up at the clash, both fighters rim-lit as crisp dark silhouettes. Painterly
brushwork grade. (One Arjuna rig: one fighter is a baked copy of it in a second pose; no other film's designs.)"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Sparring in the kash grass: the clash against the low sun"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two dhoti-clad warriors clashing face to face", src="middle_beats / mahabharata_application", tags=["fighter_a", "fighter_b"], min=0.015),
    dict(item="Low golden sun centred behind the fighters", src="lighting / start_beats", tags=["sun"], min=0.004, where="center"),
    dict(item="Shimmering kash-grass field with feathery plumes", src="start_beats / vfx_elements", tags=["grass"], min=0.2),
    dict(item="Kicked-up golden dust burst at the clash", src="end_beats / vfx_elements", tags=["dust"], min=0.01),
    dict(item="Eye-level horizontal framing with a low horizon and luminous sky", src="camera_angle", cam=dict(z_max=1.7, pitch_min=-3, pitch_max=8)),
    dict(item="Warm low sun creating glowing rim edges on the fighters and translucent plumes", src="lighting", visual=True),
    dict(item="Painterly 2.5D look in ochre, burnt amber, cream-gold and umber silhouettes with terracotta dhoti accents", src="art_style / palette", visual=True),
]
VISUAL = {
    5: "partial: the low sun sits dead centre between the fighters with a warm halo, rim light catches their shoulders and the grass tips glow amber; the sky above is a flat dusty beige rather than luminous gold, and the fighters read lit-brown more than crisp silhouettes",
    6: "pass: soft kuwahara brushwork in ochre, burnt amber and umber with terracotta dhoti accents; the near grass is coarse blade shapes and the plumes are few",
}

CAM = (0.0, -4.6, 1.2)


def plume_mat(name):
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.78, 0.5, 1)
    b.inputs["Roughness"].default_value = 0.8
    b.inputs["Subsurface Weight"].default_value = 0.0
    b.inputs["Emission Color"].default_value = (1.0, 0.7, 0.35, 1)
    b.inputs["Emission Strength"].default_value = 0.35
    return m


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as a2
    import _agent3 as a3
    import _agent5 as a5
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    sun_dir = Vector((0.0, 1.0, 0.06)).normalized()
    k.world_sky(zenith=(0.55, 0.38, 0.26), horizon=(1.0, 0.62, 0.28), ground=(0.25, 0.16, 0.08), strength=1.25)
    k.sun(azimuth=180, elevation=4, color=(1.0, 0.62, 0.28), strength=3.0)
    k.ground(size=400, c1=(0.36, 0.24, 0.12), c2=(0.5, 0.34, 0.18), scale=0.4, bump=0.4)
    # fighter A (baked) and fighter B (live rig)
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="jab", tag_name="fighter_b")
    a3.no_hero_subsurf()
    a5.tint_hero(h, (0.75, 0.3, 0.12), fac=0.3, blend="COLOR")
    meshes = a5.bake_hero(h)
    fa = a5.place_baked(meshes, (-0.45, 0.0, 0.0), face=90, name="fighter_a")
    k.tag(list(fa.children), "fighter_a")
    h.reset()
    k.POSES["palm_thrust"](h)
    h.rig.location = (0.45, 0.12, 0.0)
    h.rig.rotation_euler = (0, 0, math.radians(-95))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    # terracotta dhoti wraps over both (simple flared skirts at the hips)
    terra = k.mat("dhoti_m", (0.55, 0.16, 0.07), rough=0.75)
    dh = [k.cyl("dhoti_a", 0.21, 0.55, (-0.45, 0.0, 0.42), terra, seg=16, r2=0.16),
          k.cyl("dhoti_b", 0.21, 0.55, (0.45, 0.12, 0.42), terra, seg=16, r2=0.16)]
    k.tag(dh[0], "fighter_a")
    k.tag(dh[1], "fighter_b")
    # the low sun dead centre on the horizon
    sun = k.sphere("sun_disc", 9.0, tuple(sun_dir * 300 + Vector((0, 0, 1.0))), k.emission("sun_m", (1.0, 0.8, 0.45), 5.0), seg=32)
    sg = k.disc("sun_glow", 30, tuple(sun_dir * 305 + Vector((0, 0, 1.0))), k.glow_falloff("sun_glow_m", (1.0, 0.6, 0.25), 1.2, 2.5), rot=(90, 0, 0))
    sg.visible_shadow = False
    k.tag([sun, sg], "sun")
    # kash grass: tall blades plus feathery cream plumes, opened up round the fighters' upper bodies
    blade = k.mat("blade_m", (0.45, 0.3, 0.12), rough=0.8)
    gr = [k.grass((0, 7), (12, 9), n=11000, h=(0.55, 1.05), m=blade, seed=1, name="grass_far", lean=0.2),
          k.grass((0, -1.2), (3.5, 0.7), n=1800, h=(0.45, 0.8), m=blade, seed=2, name="grass_near", lean=0.2)]
    pm = plume_mat("plume_m")
    import random
    rnd = random.Random(5)
    P = []
    for i in range(420):
        x, y = rnd.uniform(-7, 7), rnd.uniform(0.0, 14)
        if abs(x) < 1.0 and y < 1.0:
            continue
        hh = rnd.uniform(0.8, 1.25)
        lx = rnd.uniform(-0.15, 0.25)
        P.append(k.ribbon(f"plume{i}", [Vector((x, y, hh - 0.35)), Vector((x + lx * 0.6, y, hh - 0.1)), Vector((x + lx, y, hh + 0.08))],
                          [0.03, 0.1, 0.02], pm, up=(0, -1, 0)))
    gr.append(k.join(P, "plumes"))
    k.tag(gr, "grass")
    # golden dust kicked up at the clash
    dust_m = k.mat_noise("dust_m", (0.8, 0.55, 0.28), (1.0, 0.78, 0.45), scale=1.2, rough=1.0, bump=0.1)
    dust = [a5.blobs(k, "dust", (0.0, 0.5, 0.15), (0.9, 0.3, 0.1), 9, (0.08, 0.18), dust_m, seed=3)]
    for i, (x, z, w, hh) in enumerate([(0, 0.5, 4.0, 1.2), (0.3, 1.0, 2.6, 1.0)]):
        dust.append(k.plane(f"dustc{i}", w, hh, (x, 0.9 + i * 0.3, z),
                            a5.mist_card_mat(f"dustc_m{i}", color=(1.0, 0.72, 0.38), alpha=0.45, strength=1.0, scale=0.1), rot=(90, 0, 0)))
    k.tag(dust, "dust")
    # rim lights from behind on both fighters, faint warm bounce from the front
    for x in (-1.5, 1.5):
        k.light("SPOT", (x * 0.6, 4.0, 1.8), (1.0, 0.65, 0.3), 1800, 0.3, target=(x * 0.4, 0, 1.3), spot=25).visible_camera = False
    k.light("SPOT", (0, -6, 2.0), (1.0, 0.6, 0.35), 250, 2.0, target=(0, 0, 1.2), spot=30).visible_camera = False
    k.camera(CAM, (0.0, 0.0, 1.3), lens=40)
    k.post(mist=(12, 120, (1.0, 0.7, 0.4), 0.45), bloom=0.6, bloom_threshold=0.85, kuwahara=5, vignette=0.3, contrast=8,
           saturation=1.1)
