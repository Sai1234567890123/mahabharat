"""REF-0301 middle beat rebuilt as an original Kurukshetra astra clash (9:16, painterly anime): Arjuna and Karna as
stark silhouettes leaping at each other in mid-air above a ruined, desolate camp lane at dusk, their fire-astras
meeting in an orange burst with red/black speedlines, a grey-white dust explosion billowing off the ground."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Fire-Astra Clash over the Ruined Camp Lane at Dusk"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two duelists in a kinetic mid-air slash clash, stark dark silhouettes", src="middle_beats / lighting", tags=["duelists"], min=0.02),
    dict(item="Fire-astra burst where the strikes meet (intense orange-yellow)", src="mahabharata_application / palette", tags=["clash"], min=0.02),
    dict(item="Red and black speedlines radiating from the clash", src="middle_beats", tags=["speedlines"], min=0.01),
    dict(item="Billowing grey-white dust explosion off the ground", src="middle_beats", tags=["dust"], min=0.04),
    dict(item="Wide desolate street of gritty ruins, silhouetted at dusk", src="middle_beats / art_style", tags=["ruins"], min=0.08),
    dict(item="Low-angle Dutch-tilted hero view", src="camera_angle", cam=dict(z_max=2.5, pitch_min=5)),
    dict(item="Harsh orange fire key against deep indigo shadow; charcoal, twilight slate-blue, fiery orange, crimson, ochre", src="lighting / palette", visual=True),
    dict(item="Painterly 2D anime look: cel shading, textured surfaces, bold graphic VFX shapes", src="art_style", visual=True),
]
VISUAL = {6: "pass: blazing orange burst against a deep indigo zenith, crimson/black speedlines, sunset ochre below", 7: "partial: posterized cel bands and ink lines read as graphic anime; with the camera ~5.5 m away (lens 30) both duelists now read mid-leap flanking the burst (duelists 0.043), but they are gold-lit by the burst rather than stark silhouettes, the giant burst dominates, and the ruined lane is hidden behind the dust (gate fail: ruins 0.044 < 0.08); next fix: lower the dust and pull the side walls in to x +-3.5 so the lane shows"}


def build(k):
    from mathutils import Vector
    rnd = random.Random(301)
    k.render_setup(samples=16, style="anime", exposure=0.2)
    k.world_sky(zenith=(0.05, 0.06, 0.2), horizon=(1.0, 0.45, 0.12), strength=1.4, sun_dir=(0, 1, 0.05),
                sun_color=(1.0, 0.55, 0.2), sun_glow=3.0, glow_size=0.3)
    k.sun(azimuth=180, elevation=6, color=(1.0, 0.55, 0.22), strength=3.0, angle=2)
    # the lane: packed earth and broken paving
    k.tag(k.ground(size=300, c1=(0.07, 0.06, 0.08), c2=(0.2, 0.15, 0.13), scale=0.4, bump=0.5), "ruins")
    stone = k.mat_noise("ruin_stone", (0.05, 0.05, 0.08), (0.16, 0.13, 0.14), scale=1.5, rough=0.9, bump=0.6)
    ru = []
    for side in (-1, 1):
        for i in range(10):
            y = -4 + i * 6 + rnd.uniform(-1, 1)
            h = rnd.uniform(3, 9) * (1.0 - i * 0.04)
            x = side * rnd.uniform(6.5, 8.5)
            o = k.box(f"wall{side}_{i}", (rnd.uniform(2, 4), rnd.uniform(3, 5), h), (x, y, h / 2), stone,
                      rot=(rnd.uniform(-3, 3), rnd.uniform(-4, 4), rnd.uniform(-8, 8)))
            k.displace(o, strength=0.3, size=0.8, seed=i + (side > 0) * 20)
            ru.append(o)
            if i % 2 == 0:
                ru.append(k.pillar((x - side * 1.8, y + 2.5, 0), h=rnd.uniform(4, 8), r=0.4, m=stone, bands=4, name=f"pil{side}_{i}"))
    # broken arch over the far end of the lane
    ru.append(k.arch((-5, 46, 7), (5, 46, 7), 5, 1.2, m=stone, name="far_arch"))
    for x in (-5, 5):
        ru.append(k.box(f"arch_pier{x}", (1.4, 1.4, 7), (x, 46, 3.5), stone))
    # rubble
    for i in range(40):
        ru.append(k.box(f"rubble{i}", (rnd.uniform(0.3, 1.2),) * 2 + (rnd.uniform(0.2, 0.6),),
                        (rnd.uniform(-6, 6), rnd.uniform(0, 40), 0.1), stone, rot=(rnd.uniform(0, 30), rnd.uniform(0, 30), rnd.uniform(0, 90))))
    for o in ru:
        k.tag(o, "ruins")
    # the duelists, mid-leap toward each other above the lane, as stark silhouettes
    sil = k.silhouette_mat("duel_sil", (0.01, 0.008, 0.012))
    ar = k.hero("arjuna", (-1.3, 2.2, 2.4), -60, "sword_draw", tag_name="duelists", silhouette=sil)
    ar.rig.rotation_euler[1] = math.radians(-18)
    # the opponent (Karna) as a kit warrior silhouette mid-leap: one rigged hero per scene keeps RAM in budget
    ka = k.kit("krk_pandava_archer", (1.3, 2.2, 2.2), face=60, scale=1.15, m=sil)
    ka.rotation_euler[1] = math.radians(22)
    k.tag(ka, "duelists")
    # clash: fire burst between them, slash smears, shock rings
    C = Vector((0, 3.6, 3.9))
    cam = Vector((0.3, -2.9, 1.0))
    cl = [k.sphere("clash_core", 0.5, C, k.emission("clash_core_m", (1.0, 0.85, 0.45), 40)),
          k.sphere("clash_glow", 1.6, C, k.glow_falloff("clash_glow_m", (1.0, 0.45, 0.08), 6.0, 1.6), seg=32),
          k.halo(C, 1.5, color=(1.0, 0.6, 0.15), strength=14, face_to=cam, rings=0, rays=14, name="clash_halo"),
          k.smear(C + Vector((-1.0, 0.3, 0.5)), 1.5, 20, 160, width=0.45, color=(1.0, 0.55, 0.15), strength=10, name="slash_ar"),
          k.smear(C + Vector((1.0, 0.3, -0.3)), 1.4, 200, 330, width=0.4, color=(1.0, 0.25, 0.08), strength=10, name="slash_ka")]
    for o in cl:
        if o is not None:
            k.tag(o, "clash")
    # speedlines: thin red and black streaks radiating out from the clash
    red = k.emission("speed_red", (0.9, 0.05, 0.03), 6)
    blk = k.mat("speed_black", (0.005, 0.005, 0.005), 1.0)
    sp = []
    for i in range(46):
        a = 2 * math.pi * i / 46 + rnd.uniform(-0.05, 0.05)
        d = Vector((math.cos(a), 0, math.sin(a)))
        r0 = rnd.uniform(2.6, 3.6)
        r1 = r0 + rnd.uniform(2.5, 5)
        p0, p1 = C + d * r0 + Vector((0, 1.5, 0)), C + d * r1 + Vector((0, 1.5, 0))
        sp.append(k.ribbon(f"speed{i}", [p0, (p0 + p1) / 2, p1], [0.03, 0.08, 0.01], red if i % 3 else blk, up=(0, 1, 0)))
    for o in sp:
        k.tag(o, "speedlines")
    # dust explosion billowing off the lane under the clash
    dust_m = k.mat_noise("dust_cloud", (0.5, 0.5, 0.52), (0.85, 0.84, 0.82), scale=1.2, rough=1.0, bump=0.2)
    du = []
    for i in range(30):
        p = (rnd.uniform(-8, 8), 9 + rnd.uniform(-2, 6), rnd.uniform(0.0, 2.5))
        o = k.sphere(f"dust{i}", rnd.uniform(1.4, 2.8), p, dust_m, seg=20, scale=(1.4, 1.0, 1.0))
        k.displace(o, strength=0.5, size=0.5, seed=i)
        du.append(o)
    for o in du:
        k.tag(o, "dust")
    # fire key from the clash and indigo fill
    k.light("POINT", tuple(C), color=(1.0, 0.5, 0.15), energy=3000, size=1.0)
    k.light("AREA", (-8, -4, 8), color=(0.25, 0.3, 0.8), energy=2500, size=8, target=(0, 10, 2))
    k.camera(tuple(cam), (0, 2.6, 3.2), lens=30, roll=11)
    k.post(posterize=9, ink=0.9, bloom=0.7, bloom_threshold=1.0, kuwahara=3, vignette=0.3, saturation=1.2, contrast=12)
