"""CON-0251 Vishwaroopa tableau (Gita ch. 11): Krishna at the centre of one vast cosmic silhouette built of tier on tier
of small crowned deities, sages and kings, a golden halo blazing behind his crown, Arjuna's miniature chariot at his
feet, against deep indigo space; sculptural chiaroscuro in burnished gold, blue and ochre skin, vermilion."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Vishwaroopa: the Cosmic Form above Kurukshetra"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna at the centre of the tableau", src="description / story", tags=["krishna"], min=0.02, where="center"),
    dict(item="Hundreds of deities, kings and sages packed into one unified cosmic silhouette around him", src="description / story", tags=["host"], min=0.25),
    dict(item="Warm golden halo radiating behind Krishna's crown", src="lighting", tags=["halo"], min=0.008),
    dict(item="Arjuna's tiny chariot inside the tableau for scale", src="description / assets (krk_chariot_rig)", tags=["chariot"], min=0.002),
    dict(item="Deep indigo cosmic backdrop", src="palette", tags=["cosmos"], min=0.05),
    dict(item="Frontal wide-medium tableau framing", src="description / camera", cam=dict(z_max=4.0, pitch_min=-10, pitch_max=10)),
    dict(item="Golden halo key with rich sculptural chiaroscuro across crowns and blue/ochre skin", src="lighting", visual=True),
    dict(item="Burnished gold, pale blue-white, deep indigo, vermilion crimson, obsidian darks", src="palette", visual=True),
]
VISUAL = {6: "partial: golden halo blazes behind the crown and a warm key models Krishna and the front ranks; the host is lit fairly evenly so the sculptural chiaroscuro is weak", 7: "partial: burnished gold, blue, ochre, vermilion and pale white figures present; the indigo backdrop reads near-black, and the host reads as regimented rows of small figurines rather than one fused cosmic body"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(251)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.005, 0.006, 0.03), horizon=(0.02, 0.02, 0.08), strength=1.0, stars=0.6)
    # cosmic backdrop: deep indigo nebula wall far behind
    neb = k.mat_noise("nebula", (0.008, 0.01, 0.05), (0.06, 0.04, 0.16), scale=0.15, rough=1.0, bump=0.0)
    k.tag(k.plane("cosmos", 80, 50, (0, 14, 10), neb, rot=(90, 0, 0)), "cosmos")
    # materials of the host
    gold = k.mat("burnished_gold", (0.9, 0.6, 0.2), rough=0.3, metal=1.0)
    blue = k.mat_noise("blue_skin", (0.05, 0.12, 0.35), (0.12, 0.25, 0.55), scale=6, rough=0.5, bump=0.1)
    ochre = k.mat_noise("ochre_skin", (0.4, 0.2, 0.07), (0.6, 0.35, 0.12), scale=6, rough=0.5, bump=0.1)
    verm = k.mat("vermilion", (0.6, 0.05, 0.03), rough=0.5)
    pale = k.mat("pale_blue_white", (0.7, 0.78, 0.9), rough=0.4)
    mats = [gold, gold, blue, ochre, verm, pale, blue, gold]
    # the host: rows of figures filling a tall rounded (flame-shaped) silhouette behind Krishna
    host = []
    rows = 13
    for r in range(rows):
        z = 0.2 + r * 0.55
        frac = r / (rows - 1)
        half = 5.6 * math.sin(math.pi * (0.18 + 0.82 * frac)) ** 0.8 * (1.0 - 0.55 * frac ** 3) + 0.4
        y = 1.8 + 0.25 * (r % 2) + frac * 0.6
        s = 0.62 - 0.12 * frac
        x = -half + rnd.uniform(0, 0.3)
        parts = []
        i = 0
        while x < half:
            if abs(x) > 0.75 or z > 3.4:
                m = rnd.choice(mats)
                P = a4.figurine(k, (x, y, z), s, m, rnd, name=f"deity{r}_{i}")
                parts.append(k.join(P, f"deity{r}_{i}"))
            x += s * rnd.uniform(0.55, 0.75)
            i += 1
        if parts:
            host.append(k.join(parts, f"host_row{r}"))
    # a few larger figures woven in (Ganesha low left, a seated sage high right)
    host.append(a4.ganesha(k, (-3.2, 1.4, 0.2), 1.3, gold, name="ganesha_host"))
    host.append(a4.ganesha(k, (3.2, 1.4, 0.2), 1.3, ochre, name="ganesha_host_r"))
    for o in host:
        k.tag(o, "host")
    # Krishna, larger, at the centre front
    kr = k.hero("krishna", (0, -0.6, 0), 0, "mudra", scale=2.1)
    import bpy
    bpy.context.view_layer.update()
    head = a4.head_point(kr, 0.6)
    cam = Vector((0, -11.5, 2.6))
    ha = [k.halo(head + Vector((0, 1.0, 0.1)), 0.85, color=(1.0, 0.72, 0.3), strength=7, face_to=cam, rings=2, rays=18, name="crown_halo"),
          k.sphere("halo_glow", 0.8, head + Vector((0, 1.7, 0.1)), k.glow_falloff("halo_glow_m", (1.0, 0.62, 0.2), 2.0, 2.0), seg=32)]
    for o in ha:
        k.tag(o, "halo")
    # Arjuna's chariot in miniature, at Krishna's feet
    ch = k.kit("krk_rank_chariot", (2.0, -1.6, 0.0), face=-30, scale=0.22)
    k.tag(ch, "chariot")
    # a gold plinth cloud for the host to stand on
    k.tag(k.box("plinth", (14, 4, 0.2), (0, 1.6, 0.1), k.mat("obsidian", (0.01, 0.01, 0.015), rough=0.2)), "host")
    # lights: halo key from behind/above Krishna's crown, cool rim, warm low fill
    k.light("POINT", tuple(head + Vector((0, 0.8, 0.3))), color=(1.0, 0.7, 0.3), energy=900, size=0.3)
    k.light("SPOT", (0, -6, 9), color=(1.0, 0.8, 0.55), energy=6000, size=1.0, target=(0, 1.5, 3), spot=60)
    k.light("AREA", (-7, 4, 6), color=(0.4, 0.55, 1.0), energy=1200, size=4, target=(0, 1.5, 3))
    k.camera(tuple(cam), (0, 1.5, 3.5), lens=30)
    k.post(bloom=0.6, bloom_threshold=1.0, vignette=0.35, contrast=12, saturation=1.1)
