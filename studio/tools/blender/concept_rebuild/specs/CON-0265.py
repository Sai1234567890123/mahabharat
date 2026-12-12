"""CON-0265 Duryodhana towering over the smoke-filled Kurukshetra plain before the climax: low-angle monumental framing
of the armoured king gripping a massive sword, dark crimson drapery, warm backlit sepia storm clouds and dark smoke
plumes behind him, crisp specular highlights on antique bronze armour. Photoreal mythic character concept."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Duryodhana above the Smoking Akshauhinis"
CHECKLIST = [
    dict(item="Full-body armoured antagonist towering in the frame", src="description / camera", tags=["duryodhana"], min=0.06),
    dict(item="Massive sword gripped in front of him", src="camera", tags=["sword"], min=0.004),
    dict(item="Dark crimson drapery", src="palette", tags=["drapery"], min=0.006),
    dict(item="Vast battlefield plain with arrayed armies below", src="description / story", tags=["army", "plain"], min=0.01),
    dict(item="Dark smoke plumes rising behind him", src="lighting / assets", tags=["smoke"], min=0.08),
    dict(item="Low-angle monumental framing looking up", src="camera", cam=dict(z_max=1.2, pitch_min=8)),
    dict(item="Warm backlit sepia storm clouds, crisp specular highlights on bronze armour", src="lighting", visual=True),
    dict(item="Antique bronze-gold, dark crimson, ash-sepia smoke, dusty ochre sky", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: warm sepia backlight with bronze highlights on the armour reads well; the storm clouds are a flat sepia sky and the smoke plumes are smooth cartoon blobs rather than billowing smoke",
          7: "pass: antique bronze-gold armour, dark crimson cape and sash, ash-sepia smoke and dusty ochre sky (Karna rig stands in for Duryodhana; the planted sword reads as a pale bar)"}


def build(k):
    import bpy
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(65)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.22, 0.14, 0.08), horizon=(0.75, 0.5, 0.26), ground=(0.2, 0.14, 0.08), strength=1.2,
                sun_dir=Vector((0.3, 0.9, 0.3)).normalized(), sun_color=(1.0, 0.7, 0.4), sun_glow=6.0, glow_size=0.06)
    k.sun(azimuth=160, elevation=20, color=(1.0, 0.7, 0.4), strength=4.5, angle=2.0)
    g = k.ground(c1=(0.22, 0.15, 0.08), c2=(0.38, 0.27, 0.15), scale=0.6, rough=0.95, bump=0.4)
    k.tag(g, "plain")
    # rocky rise he stands on
    rock = k.sphere("rise", 1.0, (0, 4.0, -1.2), k.mat_noise("rise_m", (0.12, 0.08, 0.05), (0.25, 0.17, 0.1), scale=4, rough=0.9),
                    seg=48, scale=(5, 4, 2))
    k.displace(rock, strength=0.3, size=0.8)
    k.tag(rock, "plain")
    # Duryodhana (Karna rig as the armoured stand-in), facing the camera
    D = Vector((0, 4.0, 0.75))
    h = k.hero("karna", tuple(D), face=-8, pose_name="braced", tag_name="duryodhana")
    k.light("AREA", tuple(D + Vector((2.5, 3.5, 3.0))), color=(1.0, 0.72, 0.4), energy=2500, size=2, target=tuple(D + Vector((0, 0, 1.2))))
    k.light("AREA", tuple(D + Vector((-2.5, 3.0, 2.5))), color=(1.0, 0.6, 0.3), energy=1800, size=2, target=tuple(D + Vector((0, 0, 1.2))))
    k.light("AREA", tuple(D + Vector((1.5, -4.0, 1.0))), color=(0.8, 0.65, 0.5), energy=250, size=3, target=tuple(D + Vector((0, 0, 1.2))))
    # massive sword planted point-down in front of him, hands on the pommel
    steel = k.mat("bronze_steel", (0.55, 0.42, 0.25), 0.22, metal=1.0)
    sw = k.sword(tuple(D + Vector((0.0, -0.5, 1.1))), length=1.1, m=steel, rot=(180, 0, 0), name="great_sword")
    k.tag(sw, "sword")
    # dark crimson drapery: a sash cape streaming off his shoulders
    crimson = k.mat("crimson_drape", (0.22, 0.01, 0.02), 0.6)
    hp = a4.head_point(h, 0.0)
    cape = k.ribbon("cape", [hp + Vector((0, 0.2, -0.1)), hp + Vector((-0.4, 0.5, -0.6)), hp + Vector((-0.9, 0.7, -1.1)),
                             hp + Vector((-1.6, 0.9, -1.4))], [0.55, 0.65, 0.7, 0.5], crimson, up=(0, 1, 0))
    sash = a4.drape(k, D.x - 0.2, D.x + 0.2, D.z + 0.95, 0.55, D.y - 0.2, crimson, folds=4, depth=0.03, name="sash")
    k.tag(cape, "drapery"); k.tag(sash, "drapery")
    # armies arrayed on the plain below
    k.soldier_line(-60, 60, 35, 120, kind="krk_kaurava_soldier", m=k.silhouette_mat("army", (0.12, 0.08, 0.05)), seed=2,
                   tag_name="army")
    k.soldier_line(-80, 80, 70, 90, kind="krk_kaurava_soldier", m=k.silhouette_mat("army2", (0.2, 0.14, 0.08)), seed=3,
                   tag_name="army")
    # dark smoke plumes rising behind him (lumpy columns)
    smoke = k.mat_noise("smoke_m", (0.04, 0.03, 0.025), (0.12, 0.09, 0.06), scale=2, rough=1.0, bump=0.2)
    for j, (x, y) in enumerate(((-30, 90), (25, 110), (-8, 140), (45, 80))):
        for i in range(6):
            r = 6 + i * 2.5
            s = k.sphere(f"plume{j}_{i}", r, (x + rnd.uniform(-3, 3) + i * 2, y, 4 + i * 9), smoke, seg=24)
            k.displace(s, strength=r * 0.25, size=r * 0.4, seed=j * 10 + i)
            s.visible_shadow = False
            k.tag(s, "smoke")
    k.motes(tuple(D + Vector((0, 2, 2))), (6, 4, 3), n=150, r=(0.01, 0.03), color=(1.0, 0.7, 0.35), strength=4, seed=7, name="ash")
    k.camera((0.45, 1.6, 1.05), tuple(D + Vector((0, 0, 1.2))), lens=24)
    k.post(mist=(20, 150, (0.6, 0.42, 0.24), 0.5), bloom=0.5, bloom_threshold=0.9, vignette=0.35, contrast=10, saturation=0.9)
