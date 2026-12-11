"""CON-0248 Indrakila establishing aerial: a lone white cliff-top shrine on a sheer granite precipice, endless
mist-veiled valley plains far below, golden-hour crepuscular rays breaking through the cloud deck, birds."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Indrakila Peak Shrine above the Misty Valley (Aerial)"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sheer charcoal granite precipice / peak dominating the frame", src="camera / palette", tags=["crag"], min=0.06),
    dict(item="Tiny white cliff-top shrine dwarfed on the summit", src="description", tags=["shrine"], min=0.0003),
    dict(item="Endless forested valley plains far below", src="description / palette", tags=["valley"], min=0.15),
    dict(item="Heavy cloud deck with golden breaks", src="lighting", tags=["clouds"], min=0.05),
    dict(item="Golden crepuscular god-rays", src="lighting / vfx", tags=["rays"], min=0.01),
    dict(item="Soaring bird silhouettes", src="style vfx", tags=["birds"], min=0.0002),
    dict(item="High-altitude three-quarter aerial looking slightly down", src="camera / style camera_angle", cam=dict(z_min=150, pitch_max=-5, pitch_min=-35)),
    dict(item="Slate-blue valley mist vs warm amber-gold sun, charcoal cliff, cream cloud, white temple accents", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: charcoal crag, white shrine, green valley with slate mist and warm sun present; clouds read as flat pale puffs and the god-ray cards as a beige wedge top-left, valley terrain faceted"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(12)
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    k.world_sky(zenith=(0.2, 0.3, 0.5), horizon=(1.0, 0.72, 0.42), strength=1.2, sun_dir=(-0.85, 0.5, 0.12),
                sun_color=(1.0, 0.7, 0.35), sun_glow=3.0, glow_size=0.2)
    k.sun(azimuth=-120, elevation=9, color=(1.0, 0.68, 0.36), strength=4.5, angle=1.0)
    # valley plains: big subdivided displaced terrain, emerald forest
    forest = k.mat_noise("forest", (0.015, 0.05, 0.025), (0.06, 0.12, 0.05), scale=0.02, rough=0.95, bump=0.6)
    val = k.plane("valley", 6000, 6000, (0, 1500, 0), forest)
    k.displace(val, strength=40, size=300)
    val.modifiers["sub"].levels = val.modifiers["sub"].render_levels = 7
    val.modifiers["sub"].subdivision_type = "SIMPLE"
    k.tag(val, "valley")
    # river glint winding through the plain
    k.tag(k.ribbon("river", [(-900, 600, 45), (-400, 900, 45), (100, 1300, 45), (600, 2400, 45), (1400, 3200, 45)],
                   [25, 30, 35, 40, 50], k.mat("riverm", (0.5, 0.45, 0.4), rough=0.05, spec=1.0)), "valley")
    # far ridges
    slate = k.mat("ridge", (0.08, 0.1, 0.14), 0.9)
    for i, (y, h) in enumerate(((1800, 380), (2600, 520), (3600, 700))):
        k.tag(k.mountains((rnd.uniform(-300, 300), y), 5000, h, depth=200, m=slate, seed=i, peaks=11, name=f"mountains{i}"), "mountains")
    # the precipice: tapered fluted granite tower with a flat summit
    gran = k.mat_noise("granite", (0.03, 0.03, 0.035), (0.14, 0.13, 0.13), scale=0.15, rough=0.8, bump=1.0)
    crag = [k.cyl("crag_main", 70, 230, (0, 0, -20), gran, seg=12, r2=28, smooth=False)]
    for i in range(7):
        a = 2 * math.pi * i / 7 + rnd.uniform(-0.3, 0.3)
        crag.append(k.cyl(f"crag_flute{i}", rnd.uniform(25, 40), rnd.uniform(120, 200), (math.cos(a) * 55, math.sin(a) * 55, -20), gran,
                          seg=8, r2=rnd.uniform(5, 12), smooth=False))
    c = k.join(crag, "crag")
    k.displace(c, strength=12, size=20, seed=4)
    k.tag(c, "crag")
    top = k.box("summit", (60, 50, 10), (0, 0, 205), gran)
    k.displace(top, strength=3, size=6)
    k.tag(top, "crag")
    # the shrine: white stepped plinth, mandapa, small shikhara
    white = k.mat("whitewash", (0.9, 0.88, 0.82), 0.6)
    sh = [k.box("sh_plinth", (14, 10, 2), (0, 0, 211), white), k.box("sh_hall", (8, 7, 4), (-2, 0, 214), white),
          k.spire((4, 0, 212), h=14, r=3.2, m=white, tiers=7, name="sh_spire")]
    for o in sh:
        k.tag(o, "shrine")
    k.tag(k.cyl("flagpole", 0.2, 8, (4, 0, 226), k.mat("pole", (0.2, 0.1, 0.05))), "shrine")
    # cloud deck below the summit, lit warm on top
    cloud = k.mat_noise("cloud_cream", (0.42, 0.4, 0.42), (0.75, 0.66, 0.55), scale=0.02, rough=1.0, bump=0.3)
    cl = []
    for i in range(40):
        x, y = rnd.uniform(-1600, 1600), rnd.uniform(250, 2800)
        r = rnd.uniform(40, 110)
        o = k.sphere(f"cloud{i}", r, (x, y, rnd.uniform(60, 110)), cloud, seg=16, scale=(1.5, 1.1, 0.3))
        k.displace(o, strength=r * 0.3, size=r * 0.4, seed=i)
        cl.append(o)
    for o in cl:
        k.tag(o, "clouds")
    # crepuscular rays from the low sun through the cloud breaks
    sun_far = Vector((-0.85, 0.5, 0.12)) * 3000
    for o in k.light_rays(sun_far, (150, 700, 0), n=12, length=3200, spread=6.0, width=(40, 160), color=(1.0, 0.72, 0.35),
                          strength=0.6, seed=3, name="rays"):
        k.tag(o, "rays")
    # birds: small dark chevrons soaring off the cliff
    bird_m = k.mat("bird", (0.02, 0.02, 0.02), 0.9)
    for i in range(9):
        p = Vector((rnd.uniform(-120, -20), rnd.uniform(-180, -80), rnd.uniform(215, 250)))
        sz = rnd.uniform(2.5, 4)
        k.tag(k.ribbon(f"bird{i}", [p + Vector((-sz, 0, sz * 0.35)), p, p + Vector((sz, 0, sz * 0.35))], [sz * 0.25, sz * 0.35, sz * 0.25],
                       bird_m, up=(0, 1, 0)), "birds")
    k.camera((-190, -300, 300), (10, 60, 140), lens=30, clip_end=12000)
    k.post(mist=(250, 1800, (0.42, 0.5, 0.62), 0.75), bloom=0.5, bloom_threshold=1.0, vignette=0.25, contrast=8, saturation=1.05)
