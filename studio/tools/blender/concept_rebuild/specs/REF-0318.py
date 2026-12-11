"""REF-0318 as a Mahabharata frame (9:16): Krishna's Vishwaroopa at Kurukshetra, the full wide reveal. Arjuna kneels small
in the foreground, seen from behind; before him rises a towering gilded pyramid of crowned heads (sages, warriors, gods)
in stacked radial tiers, dozens of golden arms fanning out on both sides, the cerulean-blue face and torso of Krishna at
its heart, a blinding white-gold halo flaring behind the topmost crown. Warm gold key and rim carving the relief out of a
pitch-black void with drifting smoky teal and golden embers. 3D lookdev."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Vishwaroopa: the Pyramid of Faces"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna kneeling small before the form", src="start_beats / blender_tasks", tags=["arjuna"], min=0.008),
    dict(item="Towering pyramid of stacked crowned heads (sages, warriors, gods)", src="middle_beats / blender_tasks",
         tags=["heads"], min=0.08),
    dict(item="Dozens of golden arms fanning out", src="middle_beats", tags=["arms"], min=0.03),
    dict(item="Cerulean-blue Krishna face and torso at the heart", src="middle_beats / palette", tags=["krishna"], min=0.008,
         where="center"),
    dict(item="Radiant white-gold crown halo flare", src="end_beats / vfx", tags=["halo"], min=0.01),
    dict(item="Smoky teal void with floating golden embers", src="vfx", tags=["smoke"], min=0.04),
    dict(item="Wide monumental low angle", src="camera_angle", cam=dict(z_max=2.5, pitch_min=5)),
    dict(item="Warm gold key/rim carving metallic relief against pitch black and smoky teal; burnished gold, cerulean, ivory/crimson",
         src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: warm gold key and rim on burnished-gold heads and a dense fan of gilded arms against a pitch-black void, cerulean Krishna at the heart, ivory faces with crimson tilaks, embers and a white-gold crown flare; the heads are smooth egg primitives with no sculpted features, the halo rays read as jagged white spikes, the teal smoke is barely visible and the floor glow under the pedestal is a flat yellow pool"}


def head(k, loc, s, face_m, crown_m, tilak_m, kind, name, face_to):
    """one gilded idol head: face, crown (mukuta / jata / helmet), tilak; kind 0 god, 1 sage (beard), 2 warrior"""
    P = [k.sphere(name + "_f", 0.5 * s, (0, 0, 0), face_m, seg=16, scale=(0.85, 0.8, 1.05))]
    if kind == 0:
        P.append(k.cyl(name + "_mk", 0.38 * s, 0.85 * s, (0, 0.05 * s, 0.35 * s), crown_m, seg=12, r2=0.06 * s))
        P.append(k.torus(name + "_band", 0.4 * s, 0.06 * s, (0, 0, 0.35 * s), crown_m, seg=24, minor=6))
    elif kind == 1:
        P.append(k.sphere(name + "_jata", 0.28 * s, (0, 0.1 * s, 0.55 * s), crown_m, seg=10))
        P.append(k.cyl(name + "_beard", 0.3 * s, 0.55 * s, (0, -0.15 * s, -0.85 * s), crown_m, seg=10, r2=0.05 * s))
    else:
        P.append(k.sphere(name + "_helm", 0.5 * s, (0, 0.05 * s, 0.2 * s), crown_m, seg=12, scale=(0.95, 0.9, 0.8)))
        P.append(k.cyl(name + "_spike", 0.08 * s, 0.5 * s, (0, 0.05 * s, 0.55 * s), crown_m, seg=6, r2=0.01 * s))
    P.append(k.sphere(name + "_tilak", 0.06 * s, (0, -0.42 * s, 0.18 * s), tilak_m, seg=6, scale=(0.6, 0.4, 1.6)))
    o = k.join(P, name)
    o.location = loc
    d = Vector(face_to) - Vector(loc)
    o.rotation_euler = (0, 0, math.atan2(d.x, -d.y))
    return o


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(318)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.002, 0.006, 0.007), horizon=(0.006, 0.018, 0.02), ground=(0.002, 0.003, 0.003), strength=0.6)
    gold = k.mat("burnished_gold", (0.66, 0.36, 0.03), rough=0.32, metal=1.0)
    ivory = k.mat("painted_ivory", (0.75, 0.62, 0.45), rough=0.45)
    goldface = k.mat("gilt_face", (0.6, 0.38, 0.08), rough=0.3, metal=0.85)
    blue = k.mat("krishna_blue", (0.03, 0.18, 0.55), rough=0.4)
    crimson = k.emission("tilak_red", (0.8, 0.02, 0.02), 1.5)
    k.ground(c1=(0.006, 0.008, 0.008), c2=(0.015, 0.02, 0.02), scale=0.5, rough=0.9)
    cam = Vector((0.6, -9.0, 1.4))
    # pyramid of heads: tiers narrowing upward, centred on x=0 at y=12
    H = []
    tiers = [(2.0, 9, 3.4), (5.0, 8, 3.1), (7.8, 7, 2.8), (10.4, 6, 2.6), (12.8, 5, 2.3), (15.0, 4, 2.1), (17.0, 3, 1.9)]
    for t, (z, n, s) in enumerate(tiers):
        span = (n - 1) * s * 0.95
        for i in range(n):
            x = -span / 2 + i * s * 0.95
            if t == 2 and abs(x) < 1.6:            # Krishna's own face sits here
                continue
            y = 12 + abs(x) * 0.35 + rnd.uniform(-0.3, 0.3)
            fm = ivory if (i + t) % 3 == 0 else goldface
            H.append(head(k, (x, y, z), s * rnd.uniform(0.9, 1.05), fm, gold, crimson, (i + t) % 3, f"head{t}_{i}", cam))
    # a crowd of smaller heads behind filling the silhouette
    for i in range(40):
        x = rnd.uniform(-10, 10)
        z = rnd.uniform(3, 18 - abs(x) * 0.9)
        H.append(head(k, (x, 15.5 + rnd.uniform(0, 2), z), rnd.uniform(1.3, 1.9), goldface, gold, crimson, i % 3, f"bhead{i}", cam))
    # golden torso / pedestal mass under the pyramid
    H.append(k.cyl("pedestal", 9.0, 2.2, (0, 13, 0), gold, seg=32, r2=7.5))
    for o in H:
        k.tag(o, "heads")
    # Krishna: cerulean face, torso, gilded mukuta and peacock-feather at the heart
    K = [head(k, (0, 11.4, 8.4), 2.4, blue, gold, crimson, 0, "krishna_head", cam),
         k.sphere("krishna_chest", 1.9, (0, 12.0, 5.4), blue, seg=24, scale=(1.2, 0.7, 1.1)),
         k.torus("krishna_hara", 1.3, 0.14, (0, 10.8, 5.8), gold, rot=(70, 0, 0), seg=32, minor=8)]
    K.append(k.sphere("krishna_feather", 0.45, (0.5, 11.5, 10.6), k.emission("peacock", (0.0, 0.5, 0.4), 2.0), seg=10,
                      scale=(0.6, 0.3, 1.4)))
    for o in K:
        k.tag(o, "krishna")
    # arms: dozens of golden arms fanning on both sides of the pyramid
    A = []
    for sx in (-1, 1):
        for j in range(16):
            a = math.radians(-35 + j * 9.5)
            sh = Vector((sx * 2.6, 12.6, 5.0 + j * 0.45))
            el = sh + Vector((sx * math.cos(a) * 4.5, -0.5, math.sin(a) * 4.5))
            hd = el + Vector((sx * math.cos(a + 0.4) * 4.0, -0.8, math.sin(a + 0.4) * 4.0 + 0.6))
            A.append(a4.tube(k, [sh, el, hd], 0.42, 0.26, gold, name=f"arm{sx}_{j}", seg=8))
            A.append(k.sphere(f"hand{sx}_{j}", 0.38, tuple(hd), gold, seg=8, scale=(0.6, 0.4, 1.0)))
    for o in A:
        k.tag(o, "arms")
    # white-gold halo flare behind the top crown
    k.tag(k.halo((0, 18.5, 19.2), 5.5, color=(1.0, 0.88, 0.6), strength=1.6, face_to=tuple(cam), rings=2, name="halo", rays=16),
          "halo")
    k.light("POINT", (0, 17.5, 19.5), color=(1.0, 0.85, 0.55), energy=2500, size=3)
    # warm gold key low left, rim from behind right
    k.light("AREA", (-9, 2, 3), color=(1.0, 0.7, 0.3), energy=5000, size=6, target=(0, 12, 9))
    k.light("SPOT", (9, 24, 14), color=(1.0, 0.75, 0.35), energy=9000, size=2, target=(0, 12, 8), spot=60)
    k.light("POINT", (0, 6, 4), color=(0.2, 0.7, 0.7), energy=600, size=4)
    k.light("POINT", (2, -1, 12), color=(1.0, 0.72, 0.35), energy=6000, size=4)     # gold fill on the faces
    # smoky teal void and golden embers
    for i in range(7):
        d = k.disc(f"smoke{i}", rnd.uniform(8, 14), (rnd.uniform(-10, 10), 20 + i * 1.5, rnd.uniform(2, 20)),
                   a4.soft_glow(f"smoke{i}_m", (0.05, 0.3, 0.32), 1.0, 1.3, noise=0.7), rot=(90, 0, rnd.uniform(-20, 20)))
        d.visible_shadow = False
        k.tag(d, "smoke")
    k.tag(k.motes((0, 8, 8), (12, 6, 9), n=220, r=(0.02, 0.06), color=(1.0, 0.75, 0.3), strength=8, seed=4, name="embers"), "smoke")
    # Arjuna kneeling in the foreground, seen from behind (faces +Y toward the form)
    k.hero("arjuna", (-0.8, -2.0, 0), face=180, pose_name="kneel", tag_name="arjuna")
    k.light("POINT", (-0.8, 0.5, 2.6), color=(1.0, 0.7, 0.35), energy=150, size=1.0)
    k.camera(tuple(cam), (0, 12, 8.5), lens=22)
    k.post(bloom=0.4, bloom_threshold=1.0, vignette=0.4, contrast=10, saturation=1.1)
