"""REF-0092 as a Mahabharata Kurukshetra dawn frame (9:16): the reel's closing pull-back restaged as an exhausted
Arjuna, renewed by Surya's beam piercing the grey battle smoke, standing alone by a wrecked chariot's wheels and torn
war banners and drawing Gandiva with a blazing golden arrow; golden fire-wrap flames lick his torso. Low empowerment
tilt. (Our rig and kit bow/wreck/banner; no Rama, Agastya or Ravana designs, no text.)"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Surya's beam through the battle smoke: Arjuna draws the blazing arrow"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna at full bow-draw, renewed and resolute", src="end_beats / mahabharata_application", tags=["hero"], min=0.04),
    dict(item="Blazing golden arrow nocked on the bow", src="end_beats / vfx_elements", tags=["arrow"], min=0.002),
    dict(item="Piercing golden sunbeam breaking through the storm clouds onto the hero", src="middle_beats / lighting", tags=["beam"], min=0.02),
    dict(item="Dense layered grey battle smoke", src="vfx_elements / start_beats", tags=["smoke"], min=0.12),
    dict(item="Chariot wheels and war banners beside him", src="end_beats", tags=["wreck"], min=0.03),
    dict(item="Low empowerment tilt looking up at the hero", src="camera_angle", cam=dict(z_max=1.4, pitch_min=3)),
    dict(item="Ashy overcast grey cut by a warm golden beam and fiery rim/fire-wrap on the torso", src="lighting / vfx_elements", visual=True),
    dict(item="Stylized 3D feature look in ash grey, saffron and radiant solar gold", src="art_style / palette", visual=True),
]
VISUAL = {
    6: "partial: flat overcast grey sky and smoke with a warm gold shaft and a fiery glow behind Arjuna's waist; the beam reads as a pale flat wedge, the sun disc is hidden in the cloud, and the fire-wrap sits behind the torso rather than racing over it",
    7: "partial: clean stylized 3D with saffron banner, gold arrow and bronze-gold hero on ash grey; the storm cloud is a heavy dark-grey lumpy mass and the smoke layers are thin rather than dense",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent2 as a2
    import _agent5 as a5
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.2, 0.21, 0.23), horizon=(0.42, 0.42, 0.42), ground=(0.12, 0.11, 0.1), strength=0.8)
    sun_d = Vector((-0.45, 0.6, 0.66)).normalized()
    k.sun(azimuth=215, elevation=40, color=(1.0, 0.72, 0.35), strength=3.0)
    k.ground(size=400, c1=(0.16, 0.14, 0.12), c2=(0.26, 0.22, 0.18), scale=0.4, bump=0.4)
    # hero at full draw, firing to screen right
    h = k.hero("arjuna", (0.0, 0.0, 0.0), face=0, pose_name="bow_full_draw", tag_name="hero")
    a2.tint_hero(h, (1.0, 0.55, 0.15), fac=0.2, blend="COLOR")
    grip, spt = a1.drawn_bow(k, h, tag_name="hero")
    tip = grip + (grip - spt).normalized() * 0.45
    arr = k.arrow(tuple(spt), tuple(tip), r=0.014, m=k.emission("arrow_m", (1.0, 0.75, 0.25), 3.0),
                  head_m=k.emission("arrow_tip", (1.0, 0.9, 0.6), 8.0))
    ag = k.ribbon("arrow_glow", [spt, tip + (tip - spt).normalized() * 0.15], [0.05, 0.12],
                  k.glow_falloff("arrow_glow_m", (1.0, 0.65, 0.15), 1.5, 1.4), up=(0, 1, 0))
    k.tag([arr, ag], "arrow")
    # fire-wrap flames licking up the torso (thin ribbons, see-through)
    hp = a2.head_pos(h)
    fl = []
    for i, (dx, a0, a1_) in enumerate([(-0.18, -80, 20), (0.16, 200, 100), (0.0, -70, 70)]):
        pts = a2.arc_points((hp.x + dx, hp.y + 0.12, hp.z - 0.55), 0.45, a0, a1_, n=20, plane="XZ", wobble=0.04, seed=i)
        fl += a2.flame_ribbon(pts, 0.16, layers=((1.0, 0.95, 0.7, 1.6, 0.35), (1.0, 0.65, 0.15, 1.4, 0.7),
                                                 (1.0, 0.35, 0.05, 1.2, 1.0)), name=f"wrap{i}")
    k.tag(fl, "firewrap")
    # wrecked chariot wheels and torn banners behind
    wood = k.mat("wheel_m", (0.22, 0.13, 0.07), rough=0.85)
    w1 = k.wheel((-1.9, 1.6, 1.25), r=1.25, spokes=12, m=wood, face=70, name="wheel_a")
    w2 = k.wheel((0, 0, 0), r=1.25, spokes=12, m=wood, name="wheel_b")
    w2.location = (2.3, 3.2, 0.35)
    w2.rotation_euler = (0, math.radians(75), math.radians(20))
    wr = k.kit("krk_chariot_wreck", (-2.6, 4.5, 0), 30)
    b1 = k.kit("krk_ape_banner", (2.4, 6.5, 0), 10, 0.9)
    saffron = k.mat("banner_m", (0.85, 0.35, 0.05), rough=0.8)
    flags = []
    for i, (x, y, hh) in enumerate([(-3.2, 3.0, 5.0), (3.4, 5.5, 6.0)]):
        flags.append(k.cyl(f"pole{i}", 0.05, hh, (x, y, 0), wood, seg=8))
        flags.append(k.ribbon(f"flag{i}", [Vector((x, y, hh - 0.1)), Vector((x + 0.8, y, hh - 0.4)), Vector((x + 1.6, y, hh - 0.2))],
                              [0.9, 0.75, 0.45], saffron, up=(0, 0, 1)))
    k.tag([w1, w2, wr, b1] + flags, "wreck")
    # sun breaking through the storm clouds and the beam onto the hero
    sc = Vector((0, 0, 1.6)) + sun_d * 120
    sun = k.sphere("sun", 4.0, tuple(sc), k.emission("sun_m", (1.0, 0.9, 0.65), 6.0), seg=24)
    beam_m = k.glow_falloff("beam_m", (1.0, 0.72, 0.3), 1.3, 1.2)
    beam = []
    for i, (w0, w1_, off) in enumerate([(4.0, 1.0, 0.0), (1.8, 0.45, 0.0)]):
        r = k.ribbon(f"beam{i}", [sc + Vector((0, 2, 0)), Vector((hp.x, hp.y + 0.6 + i * 0.2, hp.z))], [w0, w1_], beam_m,
                     up=(0, 1, 0))
        r.visible_shadow = False
        beam.append(r)
    k.tag(beam + [sun], "beam")
    sm = k.mat_noise("storm_m", (0.26, 0.27, 0.29), (0.44, 0.44, 0.45), scale=0.1, rough=1.0, bump=0.2)
    storm = a2.cloud_bank((0, 80, 48), (70, 10, 14), n=26, r=(10, 18), m=sm, seed=4, name="storm", disp=3.0)
    # layered battle smoke cards
    smoke = []
    for i, (x, y, z, w, hh, al) in enumerate([(-2.5, 6, 1.6, 12, 4.0, 0.7), (3.0, 9, 2.4, 16, 5.0, 0.7), (0, 16, 3.5, 34, 8, 0.8),
                                               (-1.5, -1.2, 0.4, 6, 1.2, 0.45), (0, 30, 6, 60, 14, 0.85), (2.5, 2.5, 1.2, 5, 2.6, 0.55), (-3.0, 1.5, 2.2, 4, 3.0, 0.5)]):
        mm = a5.mist_card_mat(f"smoke_m{i}", color=(0.55, 0.54, 0.53), alpha=al, strength=0.5, scale=0.07)
        smoke.append(k.plane(f"smoke{i}", w, hh, (x, y, z), mm, rot=(90, 0, 0)))
    k.tag([storm] + smoke, "smoke")
    # warm key from the beam side, cool fill
    k.light("SPOT", tuple(Vector((hp.x, hp.y, hp.z)) + sun_d * 8), (1.0, 0.7, 0.3), 4000, 0.4, target=(0, 0, 1.3), spot=30)
    pl = k.light("POINT", (hp.x, hp.y + 0.3, hp.z - 0.6), (1.0, 0.5, 0.12), 120, 0.3)
    pl.visible_camera = False
    pl.visible_glossy = False
    k.camera((0.6, -4.6, 0.6), (0.15, 0.0, 1.9), lens=30)
    k.post(bloom=0.5, bloom_threshold=0.9, vignette=0.3, contrast=8, saturation=1.05)
