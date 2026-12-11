"""CON-0266 Gita Upadesha / Vishwaroopam blocking diagram: wide low-angle over-the-chariot silhouette shot from behind
Arjuna and his war-horses looking up at a colossal multi-armed bronze-gold Vishvarupa filling the sky, parted cumulus
clouds lit by a cyan-coral chest portal and prismatic rainbow light shafts."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Vishwaroopam Over the Chariot: Mortal Silhouette vs. Sky-Filling Deity"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark foreground chariot and horse team silhouettes", src="original_shot_description / story_purpose", tags=["chariot"], min=0.06, where="bottom"),
    dict(item="Arjuna in dark silhouette aboard the chariot looking upward", src="story_purpose", tags=["arjuna"], min=0.012),
    dict(item="Colossal multi-armed bronze-gold Vishvarupa filling the upper sky", src="original_shot_description / lighting_plan", tags=["vishvarupa"], min=0.09, where="upper_half"),
    dict(item="Iridescent cyan-and-coral energy portal glowing at Vishvarupa's chest", src="lighting_plan", tags=["portal"], min=0.01),
    dict(item="Prismatic rainbow light shafts piercing parted cumulus clouds", src="lighting_plan / vfx_elements", tags=["rays"], min=0.015),
    dict(item="Low-angle reverse shot behind the foreground chariot looking skyward", src="camera_plan", cam=dict(z_max=1.8, pitch_min=10, lens_max=28)),
    dict(item="Obsidian foreground silhouettes against dusty ochre ground, cyan-coral portal, rose-peach clouds, and bronze-gold arms", src="lighting_plan / style", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(266)
    k.render_setup(samples=18, style="painterly", exposure=0.05)
    k.world_sky(zenith=(0.08, 0.15, 0.3), horizon=(0.68, 0.48, 0.38), ground=(0.14, 0.1, 0.06), strength=1.1,
                sun_dir=(0, 0.9, 0.42), sun_color=(1.0, 0.78, 0.55), sun_glow=1.2, glow_size=0.4)
    k.sun(azimuth=180, elevation=26, color=(1.0, 0.78, 0.55), strength=3.2, angle=8)
    k.ground(size=400, c1=(0.14, 0.1, 0.06), c2=(0.28, 0.2, 0.12), scale=0.35, bump=0.5)
    # dark foreground chariot + horse team + kneeling Arjuna facing +Y toward Vishvarupa
    fg_sil = k.silhouette_mat("fg_obsidian", (0.015, 0.012, 0.012))
    ch = k.kit("krk_arjuna_chariot", (0.0, 2.8, 0.0), face=180, scale=1.0, m=fg_sil)
    tm = k.kit("krk_horse_team", (0.0, 6.2, 0.0), face=180, scale=1.0, m=fg_sil)
    for o in (ch, tm):
        k.tag(o, "chariot")
    k.hero("arjuna", (-0.45, 2.35, 1.05), 180, "kneel", scale=1.0, tag_name="arjuna", silhouette=fg_sil)
    # colossal sky-filling bronze-gold Vishvarupa centered at y=58, z=8..44
    cam = Vector((0.85, -3.5, 1.15))
    vx, vy = 0.0, 58.0
    bronze_m = k.mat_noise("vishva_bronze", (0.45, 0.28, 0.1), (0.85, 0.58, 0.22), scale=0.4, rough=0.32, metal=0.88, bump=0.3)
    gold_em = k.mat("vishva_crown", (1.0, 0.72, 0.22), rough=0.2, metal=0.9, emit=(1.0, 0.65, 0.15), emit_strength=1.4)
    vv = [
        k.cyl("v_waist", 4.5, 12.0, (vx, vy, 5.0), bronze_m, seg=24, r2=6.8),
        k.sphere("v_chest", 7.2, (vx, vy, 19.5), bronze_m, seg=28, scale=(1.25, 0.72, 1.05)),
        k.sphere("v_head", 3.1, (vx, vy - 0.5, 29.5), bronze_m, seg=24, scale=(0.9, 0.9, 1.15)),
        k.cyl("v_mukut", 2.4, 7.5, (vx, vy - 0.4, 32.0), gold_em, seg=16, r2=0.4),
    ]
    # 10 radiating bronze-gold divine arms fanning across the upper sky
    for side in (-1, 1):
        for i in range(5):
            ang = math.radians(-30 + i * 26)
            sh = Vector((vx + side * 6.5, vy, 21.0 + (i - 2) * 0.8))
            el = sh + Vector((side * math.cos(ang) * 8.5, -1.5, math.sin(ang) * 7.5 + 1.5))
            hd = el + Vector((side * math.cos(ang + 0.25) * 9.5, -2.5, math.sin(ang + 0.25) * 8.5 + 2.5))
            vv.append(a4.tube(k, [sh, el, hd], 1.1, 0.65, bronze_m, name=f"v_arm_{side}_{i}", seg=10))
            vv.append(k.sphere(f"v_hand_{side}_{i}", 0.95, hd, gold_em, seg=12))
    # parted cumulus clouds framing Vishvarupa
    cloud_m = k.mat_noise("cumulus", (0.28, 0.34, 0.46), (0.88, 0.64, 0.56), scale=0.12, rough=0.95, bump=0.4)
    for i, (cx, cz, cr) in enumerate([(-20, 14, 9), (-16, 24, 10), (19, 15, 9), (16, 25, 10), (-26, 8, 8), (25, 9, 8)]):
        cl = k.sphere(f"cloud{i}", cr, (cx, vy - 6, cz), cloud_m, seg=18, scale=(1.5, 0.8, 0.9))
        k.displace(cl, strength=2.2, size=3.0, seed=i + 20)
        vv.append(cl)
    for o in vv:
        k.tag(o, "vishvarupa")
    # iridescent cyan-and-coral chest energy portal + concentric shockwave ripples
    ppos = Vector((vx, vy - 5.5, 20.5))
    po = [
        k.disc("portal_core", 3.4, ppos, k.glow_falloff("p_cyan", (0.35, 0.95, 1.0), 14.0, 1.1), rot=(90, 0, 0), seg=64),
        k.disc("portal_coral", 6.5, ppos + Vector((0, 0.5, 0)), k.glow_falloff("p_coral", (1.0, 0.45, 0.42), 5.0, 1.6), rot=(90, 0, 0), seg=64),
        k.halo(ppos + Vector((0, -0.2, 0)), 4.6, color=(0.4, 0.92, 1.0), strength=10.0, face_to=cam, rings=3, name="p_rings"),
    ]
    for o in po:
        o.visible_shadow = False
        k.tag(o, "portal")
    # prismatic rainbow light shafts shooting out through the clouds
    rainbow = [(0.3, 0.9, 1.0), (1.0, 0.45, 0.45), (1.0, 0.82, 0.32), (0.6, 0.45, 1.0)]
    rays = []
    for idx, col in enumerate(rainbow):
        rays += k.light_rays(ppos, (vx + (idx - 1.5) * 9.0, 15.0, 6.0 + idx * 3.0), n=4, length=54, spread=22,
                             width=(1.2, 3.8), color=col, strength=1.4, seed=10 + idx, name=f"rainbow_{idx}")
    for o in rays:
        k.tag(o, "rays")
    k.light("POINT", tuple(ppos + Vector((0, -4, 0))), color=(0.55, 0.88, 1.0), energy=120000, size=3.0)
    k.light("AREA", (0, 28, 36), color=(1.0, 0.72, 0.52), energy=80000, size=18.0, target=(vx, vy, 22))
    k.camera(tuple(cam), (0.0, 32.0, 14.5), lens=22)
    k.post(kuwahara=5, mist=(22, 140, (0.36, 0.38, 0.48), 0.32), bloom=0.7, bloom_threshold=1.0,
           vignette=0.35, contrast=10, saturation=1.18)
