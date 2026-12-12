"""REF-0086 as a Mahabharata astra deadlock (9:16): the reel's sustained over-the-shoulder standoff restaged as Arjuna,
crimson-caped, seen from behind his right shoulder as his astra meets Karna's mid-air above the storm; the rival is a
dark silhouette across the blinding white clash, forked violet lightning radiating over churning grey cloud.
Cel-shaded anime post with thick letterbox bars. (Our rig; the rival is a primitive silhouette.)"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Astra deadlock over the shoulder"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Red-caped warrior in the foreground, seen over his shoulder", src="middle_beats / mahabharata_application", tags=["hero"], min=0.06),
    dict(item="Rival titan silhouetted across the clash", src="start_beats / atmosphere", tags=["rival"], min=0.003),
    dict(item="Blinding central white impact starburst", src="lighting / vfx_elements", tags=["clash"], min=0.01),
    dict(item="Jagged forked violet-white lightning radiating from the clash", src="end_beats / vfx_elements", tags=["lightning"], min=0.008),
    dict(item="Churning storm clouds and grey mist", src="end_beats / atmosphere", tags=["clouds"], min=0.12),
    dict(item="Thick black letterbox bars", src="art_style", tags=["bars"], min=0.1),
    dict(item="Slight low over-the-shoulder camera", src="camera_angle", cam=dict(z_max=1.9, pitch_min=2)),
    dict(item="Cel-shaded comic look in storm purple, electric violet, white core and crimson cape", src="art_style / palette", visual=True),
]
VISUAL = {
    7: "partial: ink-lined cel look with letterbox bars, storm-purple sky, white starburst core and crimson cape read; but the lightning and burst spikes come out grey rather than electric violet-white, the backlit clouds are washed pale lavender, the cape is a flat panel and the hero sits cramped at the left edge",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as a2
    import _agent5 as a5
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.14, 0.06, 0.28), horizon=(0.55, 0.4, 0.75), ground=(0.06, 0.04, 0.08), strength=1.0)
    k.sun(azimuth=200, elevation=20, color=(0.6, 0.5, 1.0), strength=1.0)
    rock = k.mat_noise("plateau", (0.08, 0.07, 0.1), (0.16, 0.14, 0.18), scale=0.6, rough=0.95, bump=0.4)
    k.ground(size=300, c1=(0.08, 0.07, 0.1), c2=(0.15, 0.13, 0.17), scale=0.5, bump=0.3, loc=(0, 0, 0))
    # hero from behind with a crimson cape
    h = k.hero("arjuna", (0.0, 0.0, 0.0), face=180, pose_name="palm_thrust", tag_name="hero")
    bpy.context.view_layer.update()
    hp = a2.head_pos(h)
    crimson = k.mat("cape_m", (0.8, 0.04, 0.04), rough=0.7)
    cape = a5.drape(k, "cape", 0.58, 1.25, (hp.x, hp.y - 0.17, 0.22), 180, crimson, folds=5, depth=0.09)
    cape.rotation_euler[0] = math.radians(8)
    tail = k.ribbon("cape_tail", [Vector((hp.x - 0.3, hp.y - 0.25, 0.3)), Vector((hp.x - 0.9, hp.y - 0.3, 0.6)),
                                  Vector((hp.x - 1.4, hp.y - 0.2, 1.0))], [0.32, 0.28, 0.12], crimson, up=(0, 1, 0))
    k.tag([cape, tail], "hero")
    blk = k.emission("rival_m", (0.01, 0.005, 0.02), 1.0)
    fill = k.light("SPOT", (2.5, -5.0, 3.0), (0.75, 0.55, 1.0), 900, 0.5, target=(0, 0, 1.3), spot=35)
    # rival titan (5 m) silhouetted on a crag across the clash
    k.tag(k.box("rival_crag", (4, 4, 2), (-4.5, 20.0, 0.0), blk), "rival")
    rv, _ = a5.shadow_figure(k, "rival", (-4.5, 20.0, 1.0), 6.5, blk, face_to=(0, 0))
    k.tag(rv, "rival")
    bk = k.light("POINT", (-4.5, 32.0, 7.0), (0.7, 0.45, 1.0), 40000, 2.0)
    bk.visible_camera = False
    bk.visible_glossy = False
    # astra beams meeting at the clash point
    clash = Vector((-0.5, 12.0, 2.3))
    pr, _ = a2.hand_pos(h, "R")
    beam_m = k.emission("beam_m", (0.85, 0.75, 1.0), 2.6)
    b1 = k.ribbon("beam_a", [pr, clash], [0.06, 0.25], beam_m, up=(0, 0, 1))
    b2 = k.ribbon("beam_b", [Vector((-4.0, 19.4, 5.8)), clash], [0.08, 0.3], beam_m, up=(0, 0, 1))
    core = k.sphere("clash_core", 0.9, tuple(clash), k.emission("core_m", (1, 1, 1), 3.0), seg=24)
    halo = k.sphere("clash_glow", 2.4, tuple(clash), k.glow_falloff("glow_m", (0.75, 0.6, 1.0), 1.5, 1.2), seg=24)
    burst = a5.starburst(k, "burst", tuple(clash), (0.9, -2.8, 1.35), 22, 1.0, 6.5, 0.35,
                         k.emission("burst_m", (1, 0.97, 1), 2.8), seed=3)
    k.tag([core, burst, b1, b2], "clash")
    k.tag(halo, "clash_glow")
    bl = k.light("POINT", tuple(clash), (0.8, 0.7, 1.0), 6000, 1.0)
    bl.visible_camera = False
    bl.visible_glossy = False
    # lightning radiating from the clash
    bolts = []
    for i, (dx, dz) in enumerate([(-9, 7), (8, 9), (-7, -1.5), (9, 1), (-3, 11), (4, -1.8), (11, 5)]):
        bolts.append(a2.bolt(tuple(clash), tuple(clash + Vector((dx, 3.0, dz))), n=14, amp=0.7, width=0.16,
                             color=(0.78, 0.55, 1.0), strength=2.8, seed=10 + i, name=f"bolt{i}", branches=3))
    k.tag(bolts, "lightning")
    # storm clouds and mist
    cl = a2.solid_clouds((0, 45, 14), (40, 10, 10), n=22, r=(5, 11), c1=(0.16, 0.13, 0.22), c2=(0.36, 0.33, 0.42),
                         seed=4, name="storm", emit=0.8)
    lowc = a2.solid_clouds((0, 34, -3), (30, 6, 1.5), n=16, r=(3, 6), c1=(0.28, 0.26, 0.32), c2=(0.48, 0.46, 0.52),
                           seed=6, name="mist_bank", emit=0.5)
    k.tag([cl, lowc], "clouds")
    # letterbox bars parented to the camera
    lens = 30
    cam = k.camera((1.1, -2.6, 1.45), (-0.8, 12.0, 3.3), lens=lens)
    d = 0.5
    H = d * 18.0 / lens
    W = H * 9 / 16
    bar_m = k.emission("bar_m", (0.0, 0.0, 0.0), 1.0)
    bars = []
    for sgn in (1, -1):
        b = k.plane(f"bar{sgn}", W * 2.4, H * 0.28, (0, sgn * H * 0.86, -d), bar_m)
        b.parent = cam
        b.visible_shadow = False
        bars.append(b)
    k.tag(bars, "bars")
    k.post(posterize=10, ink=0.9, bloom=0.3, saturation=1.15, contrast=10, vignette=0.2)
