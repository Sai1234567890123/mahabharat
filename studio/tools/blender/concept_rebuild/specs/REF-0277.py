"""REF-0277 as the Day 9 Bhishma-vadha beat (9:16): low heroic angle on blue-skinned Krishna in a saffron dhoti
hoisting a broken chariot wheel overhead like the Sudarshana chakra beside Bhishma's wrecked chariot; golden energy
trails whirl round the spokes, a radial golden flare blazes behind the hub, forked white lightning splits slate storm
clouds, a dust burst kicks up at his feet and the army ranks stand tiny on the horizon. (Krishna rig tinted blue with
an added saffron dhoti; kit wreck and soldiers; no other film's designs.)"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Krishna lifts the chariot wheel: the vow broken before Bhishma"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Blue-skinned Krishna in a saffron dhoti heaving the wheel overhead", src="start_beats / middle_beats / palette", tags=["krishna"], min=0.04),
    dict(item="Wooden spoked chariot wheel held above his head like the Sudarshana", src="middle_beats / mahabharata_application", tags=["wheel"], min=0.04),
    dict(item="Spinning golden chakra energy trails and radial flare round the wheel", src="vfx_elements / end_beats", tags=["energy"], min=0.03),
    dict(item="Forked white lightning in dark storm clouds behind him", src="middle_beats / vfx_elements", tags=["lightning"], min=0.004),
    dict(item="Dust explosion at his feet beside Bhishma's fallen wooden chariot", src="start_beats / vfx_elements", tags=["dust", "wreck"], min=0.015),
    dict(item="Low heroic angle looking up at Krishna and the blazing wheel", src="camera_angle", cam=dict(z_max=1.0, pitch_min=8)),
    dict(item="Warm low sunset key and golden self-emission overhead against cold storm-blue lightning and slate clouds", src="lighting / palette", visual=True),
    dict(item="Stylized mythic 3D concept painting: chiaroscuro storm sky, golden dust, cobalt, saffron, charred brown", src="art_style / atmosphere", visual=True),
]
VISUAL = {
    6: "partial: warm low key and a blazing gold wheel with energy trails over a dark storm band and cold white forked lightning; the upper sky is a flat dull grey, and Krishna is underlit with his chest half-hidden behind the glow",
    7: "partial: wooden spokes, gold energy rings, saffron dhoti and charred wreck read in a stylized 3D look; Krishna reads dark rather than cobalt (the tint covers the whole baked texture), the storm clouds are lumps rather than boiling chiaroscuro, and the dust is smooth ochre blobs",
}

CAM = (0.6, -3.3, 0.35)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as a2
    import _agent3 as a3
    import _agent5 as a5
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.07, 0.085, 0.11), horizon=(0.3, 0.27, 0.25), ground=(0.08, 0.07, 0.06), strength=0.7)
    k.sun(azimuth=-60, elevation=9, color=(1.0, 0.6, 0.28), strength=3.5)
    k.ground(size=400, c1=(0.14, 0.1, 0.07), c2=(0.26, 0.19, 0.12), scale=0.5, bump=0.5)
    a5.rocks(k, (0.5, 1.5, 0), (5, 3, 0), 9, r=(0.15, 0.45), m=k.mat_noise("rock_m", (0.2, 0.16, 0.12), (0.32, 0.26, 0.2), scale=3),
             seed=3, name="rock")
    # Krishna heaving the wheel overhead
    h = k.hero("krishna", (0.0, 0.0, 0.0), face=0, pose_name="crown_lift", tag_name="krishna")
    a3.no_hero_subsurf()
    a5.tint_hero(h, (0.05, 0.2, 0.85), fac=0.55, blend="COLOR")
    bpy.context.view_layer.update()
    hl, _ = a2.hand_pos(h, "L")
    hr, _ = a2.hand_pos(h, "R")
    hp = a2.head_pos(h)
    saffron = k.mat("dhoti_m", (0.95, 0.5, 0.06), rough=0.7)
    hip_z = hp.z - 0.72
    dh = [k.cyl("dhoti", 0.23, hip_z - 0.5, (0, 0.02, 0.5), saffron, seg=20, r2=0.17),
          k.ribbon("sash", [Vector((0.15, 0.0, hip_z)), Vector((0.5, 0.15, hip_z - 0.15)), Vector((0.9, 0.35, hip_z - 0.05))],
                   [0.18, 0.15, 0.08], saffron, up=(0, 0, 1))]
    k.tag(dh, "krishna")
    # the wheel, held by its rim
    R = 0.85
    top = (hl + hr) / 2
    wc = Vector((top.x, top.y + 0.1, top.z + R * 1.0))
    wood = k.mat_noise("wheel_wood", (0.16, 0.09, 0.05), (0.3, 0.18, 0.09), scale=6, rough=0.85)
    wh = k.wheel(tuple(wc), r=R, spokes=12, m=wood, face=90, name="wheel")
    wh.rotation_euler[1] = math.radians(8)
    k.tag(wh, "wheel")
    # golden energy: spiral trails round the rim, thin vortex rings, radial flare behind the hub
    gold_e = k.emission("gold_e", (1.0, 0.7, 0.2), 2.4)
    en = []
    for i in range(3):
        pts = a2.arc_points(tuple(wc + Vector((0, -0.15 - 0.05 * i, 0))), R * (1.12 + 0.14 * i), i * 120, i * 120 + 250, n=40,
                            plane="XZ", wobble=0.03, seed=i)
        en.append(k.ribbon(f"trail{i}", pts, [0.02 + 0.12 * math.sin(math.pi * t / (len(pts) - 1)) for t in range(len(pts))], gold_e, up=(0, 1, 0)))
    for j, rr in enumerate((1.6, 2.4, 3.4)):
        en.append(k.torus(f"vortex{j}", rr, 0.025 - j * 0.004, tuple(wc + Vector((0, 0.4 + j * 0.3, 0))),
                          k.emission(f"vortex_m{j}", (1.0, 0.72, 0.28), 2.0 - j * 0.4), rot=(90, 0, 0), seg=96, minor=6))
    flare = a5.starburst(k, "flare", tuple(wc + Vector((0, 0.3, 0))), CAM, 20, 0.3, 1.9, 0.07,
                         k.glow_falloff("flare_m", (1.0, 0.75, 0.3), 1.0, 1.4), seed=2)
    core = k.sphere("hub_glow", 0.2, tuple(wc + Vector((0, 0.12, 0))), k.glow_falloff("core_m", (1.0, 0.85, 0.5), 1.5, 1.6), seg=24)
    en += [flare, core]
    for o in en:
        o.visible_shadow = False
    k.tag(en, "energy")
    k.light("POINT", tuple(wc + Vector((0, -0.6, 0))), (1.0, 0.7, 0.3), 450, 0.3).visible_camera = False
    rim = k.light("SPOT", (-1.5, 3.5, 4.0), (0.45, 0.6, 1.0), 1500, 0.3, target=(0, 0, 1.4), spot=35)
    rim.visible_camera = False
    # storm clouds and forked lightning
    sm = k.mat_noise("storm_m", (0.05, 0.065, 0.09), (0.2, 0.23, 0.28), scale=0.12, rough=1.0, bump=0.3)
    storm = a2.cloud_bank((0, 70, 34), (60, 10, 16), n=26, r=(9, 16), m=sm, seed=6, name="storm", disp=3.0)
    k.tag(storm, "sky")
    bl = [a2.bolt((-14, 50, 40), (-9, 46, 12), n=16, amp=1.6, width=0.9, color=(0.85, 0.9, 1.0), strength=6, seed=1, name="bolt_a"),
          a2.bolt((16, 55, 44), (11, 52, 18), n=14, amp=1.4, width=0.8, color=(0.8, 0.85, 1.0), strength=6, seed=4, name="bolt_b")]
    k.tag(bl, "lightning")
    # Bhishma's fallen chariot and the dust burst at Krishna's feet
    wr = k.kit("krk_chariot_wreck", (-2.6, 2.2, 0), 35)
    k.tag(wr, "wreck")
    dust_m = k.mat_noise("dust_m", (0.55, 0.38, 0.2), (0.78, 0.58, 0.32), scale=1.5, rough=1.0, bump=0.2)
    dust = [a5.blobs(k, "dust", (0, 0.7, 0.05), (1.5, 0.35, 0.05), 16, (0.12, 0.3), dust_m, seed=2),
            a5.blobs(k, "dust_b", (1.9, 1.4, 0.2), (0.6, 0.4, 0.15), 7, (0.2, 0.38), dust_m, seed=5)]
    k.tag(dust, "dust")
    # army ranks on the horizon
    sil = k.silhouette_mat()
    k.soldier_line(-30, 30, 60, 28, kind="krk_kaurava_soldier", m=sil, seed=1, tag_name="army")
    k.soldier_line(-36, 36, 75, 30, kind="krk_pandava_archer", m=sil, seed=2, tag_name="army")
    k.camera(CAM, (0.0, 0.0, 2.1), lens=24)
    k.post(mist=(25, 90, (0.3, 0.26, 0.22), 0.35), bloom=0.5, bloom_threshold=0.9, vignette=0.35, contrast=10, saturation=1.1)
