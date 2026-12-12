"""REF-0083 as a Mahabharata look-dev frame (9:16): the reel's cliff-ridge beat restaged as Arjuna standing silhouetted
with Gandiva on a jagged ridge above Kurukshetra at dusk, a Garuda-like bird gliding across the fiery sunset, low
golden mist at the cliff foot. Low heroic camera looking up. (Our rig, kit bow, primitive rocks and bird.)"""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Dusk ridge: Arjuna silhouetted against the fiery sunset"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone bow-bearing warrior silhouetted on the ridge", src="start_beats / middle_beats", tags=["hero"], min=0.02),
    dict(item="Dark jagged cliff ridge under the warrior", src="middle_beats / blender_tasks", tags=["cliff"], min=0.15),
    dict(item="Giant winged bird silhouette gliding across the sunset", src="start_beats / blender_tasks", tags=["bird"], min=0.004),
    dict(item="Glowing sun disc in the sky", src="middle_beats / palette", tags=["sun"], min=0.002),
    dict(item="Low-lying golden mist layers at the cliff foot", src="atmosphere / vfx_elements", tags=["mist"], min=0.03),
    dict(item="Low-angle heroic camera looking up at the ridge", src="camera_angle", cam=dict(z_max=2.0, pitch_min=8)),
    dict(item="Fiery golden-hour backlight: crushed black silhouettes against burnt orange and crimson clouds", src="lighting / palette", visual=True),
    dict(item="Cinematic stylized-realistic 3D look with glowing cloud bloom", src="art_style", visual=True),
]
VISUAL = {
    6: "pass: crushed black hero, cliff and bird against a blazing amber sun, burnt-orange sky and crimson cloud bands; golden mist glows at the foot",
    7: "partial: clean cinematic silhouette look with strong sun bloom, but the cliff reads as one rounded black mass (not jagged), the cliff top hides the hero's legs and the bird is half behind the ridge",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent2 as a2
    k.render_setup(samples=20, style="3d", exposure=0.0)
    sun_d = Vector((-0.07, 0.65, 0.76)).normalized()
    k.world_sky(zenith=(0.22, 0.04, 0.03), horizon=(1.0, 0.42, 0.1), ground=(0.08, 0.03, 0.02), strength=1.0,
                sun_dir=tuple(sun_d), sun_color=(1.0, 0.6, 0.2), sun_glow=3.0, glow_size=0.012)
    k.sun(azimuth=185, elevation=12, color=(1.0, 0.55, 0.2), strength=4.0)
    blk = k.emission("sil_m", (0.012, 0.008, 0.008), 1.0)
    g = k.ground(size=600, c1=(0.05, 0.03, 0.02), c2=(0.09, 0.05, 0.03), scale=0.1, bump=0.2, loc=(0, 0, -0.05))
    # cliff ridge
    rock = k.mat_noise("rock", (0.03, 0.02, 0.018), (0.09, 0.05, 0.035), scale=1.2, rough=0.9, bump=0.6)
    cl = a2.cliff_wall((0, 3.0, -0.5), size=(26, 6, 12), m=rock, seed=2, strength=1.2, noise=2.5)
    ledge = a1.boulder(k, (0.2, -0.6, 5.6), (1.8, 1.6, 1.2), rock, seed=4, name="ledge")
    rnd = random.Random(7)
    sp = []
    for i in range(20):
        x = -12 + i * 1.25 + rnd.uniform(-0.3, 0.3)
        if abs(x - 0.2) < 1.6:
            continue
        hgt = rnd.uniform(1.5, 4.5) * (1.0 if abs(x) > 4 else 0.7)
        c = k.cyl(f"crag{i}", rnd.uniform(0.5, 1.1), hgt, (x, 3.2 + rnd.uniform(-0.8, 1.2), 4.9), rock, seg=rnd.choice((3, 4, 5)), r2=0.0, smooth=False)
        c.rotation_euler = (math.radians(rnd.uniform(-12, 12)), math.radians(rnd.uniform(-15, 15)), rnd.uniform(0, 3))
        sp.append(c)
    crags = k.join(sp, "crags")
    k.tag([cl, ledge, crags], "cliff")
    # hero
    h = k.hero("arjuna", (0.2, -0.6, 6.75), face=-10, pose_name="stand", tag_name="hero", silhouette=blk)
    bpy.context.view_layer.update()
    pl, _ = a2.hand_pos(h, "L")
    bw = k.bow((pl.x - 0.31, pl.y, pl.z), 1.75, m=blk)
    quiver = k.cyl("quiver", 0.09, 0.75, (0.0, 0.0, 0.0), blk, seg=10)
    hp = a2.head_pos(h)
    quiver.location = (hp.x + 0.12, hp.y + 0.18, hp.z - 0.95)
    quiver.rotation_euler = (0, math.radians(-22), 0)
    k.tag([bw, quiver], "hero")
    # sun disc and clouds
    dist = 250
    sc = Vector((0, 0, 1)) + sun_d * dist
    sun = k.sphere("sun", 8.0, tuple(sc), k.emission("sun_m", (1.0, 0.78, 0.4), 6.0), seg=32)
    k.tag(sun, "sun")
    corona = k.disc("corona", 15.0, tuple(sc + Vector((0, 15, 0))), k.glow_falloff("corona_m", (1.0, 0.5, 0.12), 1.4, 1.5), rot=(90, 0, 0))
    k.tag(corona, "sun_glow")
    low = a2.solid_clouds((0, 300, 150), (220, 25, 18), n=16, r=(14, 30), c1=(0.32, 0.06, 0.03), c2=(0.75, 0.25, 0.07),
                          seed=3, name="clouds_low", emit=0.9)
    high = a2.solid_clouds((20, 300, 260), (260, 25, 30), n=14, r=(18, 40), c1=(0.2, 0.03, 0.03), c2=(0.5, 0.1, 0.05),
                           seed=5, name="clouds_high", emit=0.7)
    k.tag([low, high], "clouds")
    # bird silhouette gliding across the sunset
    bd = a1.bird(k, (6.0, 40.0, 40.0), 9.0, blk, face=-70, flap=0.12, pitch=-15, bank=-25, name="bird", feathers=5)
    k.tag(bd, "bird")
    # low golden mist layers
    import _agent5 as a5
    ms = []
    for i, (x, y, z, w, hh) in enumerate([(-3, -1.5, 3.4, 16, 2.4), (4, -2.0, 3.8, 14, 2.0), (0, -2.5, 2.6, 18, 2.2),
                                          (0, 30, 7.0, 120, 6.0)]):
        mm = a5.mist_card_mat(f"mist_m{i}", color=(1.0, 0.6, 0.28), alpha=0.6, strength=1.1, scale=0.06)
        ms.append(k.plane(f"mist{i}", w, hh, (x, y, z), mm, rot=(90, 0, 0)))
    k.tag(ms, "mist")
    mo = a2.embers((0, -3, 3), (8, 4, 3), n=160, color=(1.0, 0.7, 0.3), strength=8, seed=2, name="motes")
    k.tag(mo, "motes")
    k.camera((0.7, -7.5, 1.3), (0.2, 0.0, 7.5), lens=60)
    k.post(bloom=0.7, bloom_threshold=0.85, vignette=0.3, contrast=8, saturation=1.1)
