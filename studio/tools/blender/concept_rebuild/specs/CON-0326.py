"""CON-0326 Aerial astra exchange blocking (2D anime/comic): low angle looking up at Arjuna and Karna hovering in a hazy
sky, Arjuna's astra crackling as jagged cyan lightning, Karna answering with an orange fire plume, a toxic-green glow
of disintegrating particles where they meet, dust and smoke billowing from the field below."""
import math
import random
TITLE = "Arjuna and Karna trade astras in the hazy sky"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna hovering in the sky", src="description / story", tags=["arjuna"], min=0.02),
    dict(item="Karna hovering opposite him", src="story", tags=["karna"], min=0.02),
    dict(item="Jagged cyan lightning bolts", src="vfx", tags=["lightning"], min=0.008),
    dict(item="Orange fire plume and green disintegration glow at the clash", src="vfx", tags=["fire"], min=0.02),
    dict(item="Billowing dust/smoke over the field below", src="description", tags=["dust"], min=0.05),
    dict(item="Low angle looking up at the flyers", src="camera", cam=dict(pitch_min=10)),
    dict(item="Flat cel shadows sharply backlit by orange fire, cyan lightning and toxic green", src="lighting", visual=True),
    dict(item="Palette: mustard sky, slate blue, crimson cape, cyan lightning, fiery orange, toxic green", src="palette", visual=True),
]
VISUAL = {6: "pass: flat cel shading, the clash lit by fiery orange, cyan bolts and toxic-green flash, ink outlines",
          7: "partial: mustard/slate hazy sky, crimson-robed Karna, cyan lightning, orange plume, green glow; the sky posterizes into blotchy bands; Arjuna is a kit archer figure (not the rigged hero); after the wave-5 closer camera both flyers are larger and clear of the plume but their heads touch the top edge (Arjuna's is cropped)"}
# Retry (wave 4): heroes moved inward to x = -1.9 / +2.0; Arjuna is now a kit archer figure (one rigged hero per scene).
# Both now sit inside the frame but GATE FAIL: Arjuna 1.8 %, Karna 1.9 % (< 2 %); the orange plume now overlaps Karna's
# upper body. Next fix: camera closer (y -0.6) and plume spheres capped at x <= 1.0 so it stops short of Karna.
# Wave 5: applied (camera y -0.6, look-at lowered to keep the ~29 deg up-angle and the dust in frame, lens 22, plume x <= 1.0).


def bolt(k, p0, p1, n, jag, m, seed, name):
    rnd = random.Random(seed)
    pts, ws = [], []
    for i in range(n + 1):
        t = i / n
        p = [p0[j] + (p1[j] - p0[j]) * t for j in range(3)]
        if 0 < i < n:
            p = [p[0] + rnd.uniform(-jag, jag), p[1] + rnd.uniform(-jag, jag) * 0.3, p[2] + rnd.uniform(-jag, jag)]
        pts.append(tuple(p)); ws.append(0.12 * (1 - 0.5 * t) + 0.02)
    return k.ribbon(name, pts, ws, m, up=(0, 1, 0))


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="anime", exposure=-0.2)
    k.world_sky(zenith=(0.25, 0.3, 0.4), horizon=(0.85, 0.7, 0.3), ground=(0.4, 0.32, 0.18), strength=1.0)
    k.sun(azimuth=150, elevation=35, color=(1.0, 0.85, 0.6), strength=2.5, angle=1.0)
    k.ground(300, c1=(0.4, 0.3, 0.16), c2=(0.55, 0.42, 0.24), scale=0.5)
    cam = (0.0, -0.6, 2.7)
    # wave-4 retry: heroes moved inward; ONE rigged hero per scene (memory), so Arjuna is a kit Pandava archer
    # figure leaning into the flight, Karna is the rigged hero
    ar = k.kit("krk_pandava_archer", (-1.9, 2.2, 4.0), -60, scale=1.05)
    ar.rotation_euler = (math.radians(10), math.radians(-28), math.radians(-60))
    k.tag(ar, "arjuna")
    ka = k.hero("karna", (2.0, 2.6, 4.5), 70, "levitate")
    A.slim(ka, 0)
    # cyan lightning from Arjuna's side, orange fire plume from Karna's, green glow where they meet
    cy = k.emission("cyan_m", (0.3, 0.95, 1.0), 14)
    for i in range(4):
        o = bolt(k, (-1.3, 2.1, 5.3 + i * 0.15), (0.2, 2.2, 5.6 + (i - 1.5) * 0.4), 9, 0.35, cy, i, f"bolt{i}")
        o.visible_shadow = False
        k.tag(o, "lightning")
    fire = k.glow_falloff("fire_m", (1.0, 0.42, 0.06), 9.0, 1.2)
    for i in range(6):
        s = k.sphere(f"plume{i}", 0.45 + i * 0.08, (1.0 - i * 0.22, 2.4, 5.5 + math.sin(i) * 0.25), fire, seg=12)
        s.visible_shadow = False
        k.tag(s, "fire")
    g = k.halo((0.2, 2.2, 5.6), 0.9, (0.45, 1.0, 0.2), 10, face_to=cam, rings=2, rays=14, name="green_flash")
    k.tag(g, "fire")
    k.tag(k.motes((0.2, 2.2, 5.6), (1.5, 0.8, 1.2), 80, (0.015, 0.04), (0.45, 1.0, 0.2), 10, seed=4, name="green_bits"), "fire")
    k.light("POINT", (0.2, 1.8, 5.6), (1.0, 0.6, 0.2), 1500, 1.0)
    k.light("POINT", (-1.0, 1.6, 5.4), (0.3, 0.9, 1.0), 600, 0.5)
    # dust / smoke billowing over the field (opaque toon blobs, cheap)
    dm = k.mat("dust_m", (0.55, 0.42, 0.26), 0.95)
    for i in range(16):
        r = random.Random(i)
        k.tag(k.sphere(f"dust{i}", r.uniform(2.0, 3.0), (-12 + i * 1.6, r.uniform(9, 12), r.uniform(1.5, 3.0)), dm, seg=12,
                       scale=(1.4, 1.0, 0.8)), "dust")
    k.camera(cam, (0.1, 2.3, 4.3), lens=22)
    k.post(bloom=0.6, bloom_threshold=0.9, posterize=9, ink=0.9, contrast=10, saturation=1.15, vignette=0.2)
