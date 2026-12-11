"""CON-0006 Divya-Drishti Tactical Storm Reveal (Kurukshetra): Sanjaya's celestial sight through a brass mandala lens."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Divya-Drishti Tactical Storm Reveal"
CHECKLIST = [
    dict(item="Centered circular brass / mandala astrolabe vignette", src="camera / assets", tags=["mandala_frame"], min=0.35),
    dict(item="Colossal forms looming in the dust", src="description / vfx", tags=["colossi"], min=0.02, where="center"),
    dict(item="Smoke-choked night dust", src="description", tags=["smoke"], min=0.05),
    dict(item="Height fog", src="assets", tags=["haze"], min=0.05),
    dict(item="Emerald-gold atmospheric haze", src="lighting", visual=True),
    dict(item="Obscured storm silhouettes (not lit detail)", src="animation / vfx", visual=True),
]
TARGET_CELL = (8, 3)
VISUAL = {4: "pass: emerald haze with a gold-white core glow behind the giant; brass rim now catches a warm glint",
          5: "partial: elephants, chariot and giant read as dark looming shapes through fog, but the elephant howdahs are still lit grey detail, not pure silhouette"}


def mandala_frame(k, cam_loc, dist=0.5, r_in=0.125, name="mandala"):
    """brass astrolabe eyepiece in the XZ plane just in front of a camera that looks along +Y"""
    import random
    from mathutils import Vector
    rnd = random.Random(2)
    c = Vector(cam_loc) + Vector((0, dist, 0))
    black = k.mat(name + "_black", (0.004, 0.004, 0.003), rough=0.9)
    brass = k.mat(name + "_brass", (0.72, 0.5, 0.18), rough=0.3, metal=1.0)
    brass_dim = k.mat(name + "_brass_dim", (0.35, 0.24, 0.08), rough=0.45, metal=1.0)
    P = []
    n = 96
    ring = [(c.x + math.cos(2 * math.pi * i / n) * (r_in + 0.25), c.y, c.z + math.sin(2 * math.pi * i / n) * (r_in + 0.25))
            for i in range(n + 1)]
    P.append(k.ribbon(name + "_matte", ring, [0.5] * (n + 1), black, up=(0, 1, 0)))
    band = [(c.x + math.cos(2 * math.pi * i / n) * (r_in + 0.018), c.y - 0.002, c.z + math.sin(2 * math.pi * i / n) * (r_in + 0.018))
            for i in range(n + 1)]
    P.append(k.ribbon(name + "_band", band, [0.036] * (n + 1), brass_dim, up=(0, 1, 0)))
    P.append(k.torus(name + "_rim_in", r_in, 0.004, tuple(c - Vector((0, 0.004, 0))), brass, rot=(90, 0, 0), seg=96, minor=6))
    P.append(k.torus(name + "_rim_out", r_in + 0.036, 0.005, tuple(c - Vector((0, 0.004, 0))), brass, rot=(90, 0, 0), seg=96, minor=6))
    for i in range(72):                                  # degree ticks on the band
        a = 2 * math.pi * i / 72
        L = 0.016 if i % 6 == 0 else 0.008
        p0 = c + Vector((math.cos(a) * (r_in + 0.004), -0.006, math.sin(a) * (r_in + 0.004)))
        p1 = c + Vector((math.cos(a) * (r_in + 0.004 + L), -0.006, math.sin(a) * (r_in + 0.004 + L)))
        P.append(k.ribbon(name + f"_tick{i}", [p0, p1], [0.0012, 0.0012], brass, up=(0, 1, 0)))
    for i in range(8):                                   # lotus petals around the rim (mandala)
        a = 2 * math.pi * (i + 0.5) / 8
        P.append(k.sphere(name + f"_petal{i}", 0.012, tuple(c + Vector((math.cos(a) * (r_in + 0.05), -0.008, math.sin(a) * (r_in + 0.05)))),
                          brass, seg=10, scale=(0.6, 0.3, 1.4)))
    # thin cross-hair rete (astrolabe) inside the lens
    for a in (0, 90):
        d = Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
        P.append(k.ribbon(name + f"_hair{a}", [c - d * r_in, c + d * r_in], [0.0008, 0.0008], brass, up=(0, 1, 0)))
    arc = [(c.x + math.cos(math.radians(200 + 40 * i / 20)) * r_in * 0.82, c.y - 0.001, c.z + math.sin(math.radians(200 + 40 * i / 20)) * r_in * 0.82)
           for i in range(21)]
    P.append(k.ribbon(name + "_arc", arc, [0.003] * 21, k.emission(name + "_arc_m", (1.0, 0.75, 0.3), 3.0), up=(0, 1, 0)))
    o = k.join(P, name)
    o.visible_shadow = False
    return o


def build(k):
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.003, 0.01, 0.006), horizon=(0.05, 0.12, 0.06), ground=(0.02, 0.03, 0.02), strength=1.0,
                sun_dir=Vector((0.1, 1.0, 0.08)).normalized(), sun_color=(0.9, 0.75, 0.3), sun_glow=2.0, glow_size=0.03)
    k.ground(c1=(0.03, 0.04, 0.025), c2=(0.07, 0.07, 0.04), scale=0.5)
    cam_loc = (0.0, -12.0, 2.5)
    # colossal forms: war elephants and a giant warrior, dark, deep in the dust
    sil = k.silhouette_mat("colossus_sil", (0.01, 0.014, 0.01))
    e1 = k.kit("krk_war_elephant", (-6, 48, 0), face=60, scale=2.6, m=sil)
    e2 = k.instance(e1, (12, 70, 0), face=-40, scale=3.2)
    giant = k.kit("krk_kaurava_soldier", (2, 44, 0), face=10, scale=6.0, m=sil)
    ch = k.kit("krk_rank_chariot", (-16, 62, 0), face=30, scale=2.0, m=sil)
    for o in (e1, e2, giant, ch):
        k.tag(o, "colossi")
    # emerald-gold height fog lit from behind by a gold source deep in the field
    fog = k.volume_box((90, 80, 14), (0, 50, 7), density=0.0045, color=(0.75, 0.95, 0.5), anisotropy=0.55, name="heightfog")
    k.tag(fog, "haze")
    k.light("SPOT", (4, 110, 18), color=(1.0, 0.78, 0.3), energy=1.2e6, size=4, target=(0, 30, 3), spot=40)
    k.light("AREA", (-30, 40, 30), color=(0.2, 0.9, 0.4), energy=4.0e4, size=30, target=(0, 50, 0))
    # smoke-choked dust: dark rolling banks in front of / between the colossi
    smoke = k.cloud_blobs((0, 34, 3), (26, 16, 3), 34, r=(3, 7), color=(0.05, 0.07, 0.04), density=0.8, seed=11, name="smoke")
    for o in smoke:
        k.tag(o, "smoke")
    k.tag(k.motes((0, 30, 5), (18, 16, 5), n=300, r=(0.02, 0.05), color=(0.6, 1.0, 0.5), strength=4.0, seed=3), "motes")
    k.camera(cam_loc, (0.0, 60.0, 8.0), lens=35)
    # the eyepiece is built around the origin looking along +Y, then parented to the camera (local -Z forward, +Y up)
    import bpy
    from mathutils import Matrix
    cam = bpy.context.scene.camera
    fr = mandala_frame(k, (0.0, 0.0, 0.0), dist=0.5)
    fr.parent = cam
    fr.matrix_parent_inverse = Matrix.Identity(4)
    fr.location = (0, 0, 0)
    fr.rotation_euler = (-math.pi / 2, 0, 0)
    k.tag(fr, "mandala_frame")
    lamp = k.light("POINT", (0.25, 0.2, -0.25), color=(1.0, 0.7, 0.35), energy=0.6, size=0.05)   # warm glint on the brass
    lamp.parent = cam
    lamp.matrix_parent_inverse = Matrix.Identity(4)
    lamp.location = (0.25, 0.2, -0.25)
    k.post(mist=(20, 120, (0.12, 0.28, 0.12), 0.4), bloom=0.6, bloom_threshold=0.8, vignette=0.2, contrast=8, saturation=1.2)
