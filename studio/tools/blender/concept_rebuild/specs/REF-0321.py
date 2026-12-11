"""REF-0321 end beat as a Mahabharata frame (9:16): Hanuman (cameo, as Bhima's divine brother) soars over the moonlit
Himalaya carrying the whole uprooted Sanjeevani mountain overhead against a huge full moon. Snow-capped rock chunk with
pines, dangling roots and falling rock debris; a golden comet trail behind him; mist-shrouded peaks and cloud layers
below. Extreme low-angle hero silhouette, cool slate-blue moonlight with silver rims and warm saffron-gold aura.
(No Hanuman rig exists: the figure is built from primitives.)"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Hanuman Lifts the Sanjeevani Mountain"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hanuman in flight holding the mountain overhead", src="end_beats", tags=["hanuman"], min=0.015),
    dict(item="Uprooted snow-capped mountain chunk with pines and roots", src="end_beats / blender_tasks", tags=["mountain"], min=0.06),
    dict(item="Huge full moon behind", src="middle_beats / end_beats", tags=["moon"], min=0.02),
    dict(item="Mist-shrouded Himalayan peaks and cloud layers below", src="atmosphere / blender_tasks", tags=["peaks"], min=0.08),
    dict(item="Golden comet flight trail", src="vfx", tags=["trail"], min=0.01),
    dict(item="Falling rock and root debris", src="vfx / blender_tasks", tags=["debris"], min=0.003),
    dict(item="Extreme low-angle hero silhouette", src="camera_angle", cam=dict(pitch_min=10)),
    dict(item="Indigo night blue, silver moonlight, warm saffron gold, snow white", src="palette / lighting", visual=True),
]
VISUAL = {7: "partial: indigo night sky, big silver full moon, blue-grey mist peaks, saffron-gold aura and comet trail read; the uprooted chunk reads as a dark rock cloud with only a little snow on top, the trail is three stiff cream fingers rather than a comet streak, and the faceted kit mountains look blocky"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(321)
    k.render_setup(samples=20, style="photoreal", exposure=0.4)
    k.world_sky(zenith=(0.006, 0.01, 0.04), horizon=(0.03, 0.05, 0.12), ground=(0.01, 0.015, 0.03), strength=1.0, stars=0.8)
    k.sun(azimuth=185, elevation=28, color=(0.7, 0.8, 1.0), strength=3.5)
    k.light("AREA", (2, -14, 6), color=(0.7, 0.8, 1.0), energy=5000, size=6, target=(0, 0, 14))
    cam = Vector((0, -30, 4.5))
    # full moon on the line from the camera through the mountain
    d = (Vector((9, 0, 23)) - cam).normalized()
    k.tag(k.sphere("moon", 18, tuple(cam + d * 170), k.emission("moon_m", (0.9, 0.93, 1.0), 4.0), seg=48), "moon")
    mh = k.sphere("moon_halo", 1.0, tuple(cam + d * 168), a4.soft_glow("moon_halo_m", (0.6, 0.7, 1.0), 0.8, 2.0), seg=32,
                  scale=(30, 1, 30))
    mh.rotation_euler = d.to_track_quat("Y", "Z").to_euler()
    mh.visible_shadow = False
    k.tag(mh, "moon")
    # Hanuman: primitive figure, arms up, legs trailing, scaled up (he has grown giant)
    fur = k.mat_noise("hanu_fur", (0.25, 0.09, 0.03), (0.45, 0.18, 0.06), scale=30, rough=0.75, bump=0.3)
    dhoti = k.mat("hanu_dhoti", (0.85, 0.4, 0.05), 0.6)
    gold = k.mat("hanu_gold", (0.8, 0.55, 0.18), 0.25, metal=1.0)
    J = dict(pelvis=(0, 0, 0.95), chest=(0, 0, 1.45), head=(0, -0.02, 1.76), sL=(0.26, 0, 1.52), eL=(0.4, 0, 1.95), hL=(0.32, 0, 2.35),
             sR=(-0.26, 0, 1.52), eR=(-0.4, 0, 1.95), hR=(-0.32, 0, 2.35), pL=(0.12, 0, 0.9), kL=(0.16, 0.3, 0.55), fL=(0.1, 0.6, 0.25),
             pR=(-0.12, 0, 0.9), kR=(-0.18, -0.12, 0.45), fR=(-0.14, 0.22, 0.05))
    body = a4.figure(k, J, fur, cloth=dhoti, armor=gold, name="hanu_body", s=1.0, head_r=0.13, muscle=1.35)
    tail = a4.tube(k, [(0, 0.12, 0.95), (0.25, 0.5, 0.7), (0.5, 0.9, 0.9), (0.6, 1.1, 1.3)], 0.05, 0.025, fur, name="tail")
    crown = k.cyl("crown", 0.1, 0.22, (0, -0.02, 1.86), gold, seg=12, r2=0.03)
    hanu = k.join([body, tail, crown], "hanuman")
    S = 3.6
    hanu.scale = (S, S, S)
    hanu.location = (0, 0, 8.0)
    k.tag(hanu, "hanuman")
    top = 8.0 + 2.35 * S
    # the uprooted mountain: displaced snow-capped rock chunk, pines, roots hanging below
    rock = k.mat_noise("mt_rock", (0.025, 0.025, 0.03), (0.08, 0.075, 0.08), scale=2, rough=0.9, bump=0.8)
    snow = k.mat("snow", (0.85, 0.88, 0.95), 0.5)
    import bmesh
    base = k.sphere("mt_base", 1.0, (0, 0, 0), rock, seg=48, scale=(5.5, 4.5, 2.4))
    base.data.transform(base.matrix_basis); base.matrix_basis.identity()
    base.location = (0.5, 0.5, top + 1.6)
    k.displace(base, 0.9, 1.6, seed=3)
    peak = k.cyl("mt_peak", 4.2, 5.0, (0, 0, 0), snow, seg=24, r2=0.3)
    peak.location = (0.8, 0.8, top + 2.6)
    k.displace(peak, 0.6, 1.2, seed=4)
    M = [base, peak]
    pine = k.mat("pine", (0.02, 0.05, 0.035), 0.8)
    for i in range(30):
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(2.2, 5.0)
        x, y = 0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r * 0.8
        M.append(k.cyl(f"pine{i}", 0.35, rnd.uniform(1.2, 2.0), (x, y, top + 2.6 - 0.12 * r), pine, seg=8, r2=0.0))
    for i in range(16):
        x0, y0 = rnd.uniform(-3.5, 4.5), rnd.uniform(-2.5, 3.5)
        M.append(a4.tube(k, [(x0, y0, top + 0.4), (x0 + rnd.uniform(-0.6, 0.6), y0, top - 1.0),
                             (x0 + rnd.uniform(-1, 1), y0 + rnd.uniform(-0.5, 0.5), top - rnd.uniform(1.8, 3.2))], 0.12, 0.03,
                         k.mat("root", (0.12, 0.07, 0.04), 0.9), name=f"root{i}", seg=6))
    for o in M:
        k.tag(o, "mountain")
    # falling rocks / dirt below the chunk
    for i in range(40):
        c = k.box(f"deb{i}", [rnd.uniform(0.1, 0.45)] * 3, (rnd.uniform(-5, 6), rnd.uniform(-3, 4), top - rnd.uniform(1, 9)), rock,
                  rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90)))
        k.tag(c, "debris")
    # golden comet trail streaming behind and below him
    tm = k.glow_falloff("trail_m", (1.0, 0.65, 0.2), 1.4, 0.7)
    for j in range(3):
        pts = [(1.2 * (j - 1) * t - 7.0 * t, 1.5 + 12.0 * t, 9.5 - 6.0 * t + 1.6 * math.sin(t * 2.0 + j)) for t in [i / 10 for i in range(11)]]
        tr = k.ribbon(f"trail{j}", pts, [1.1 - 0.09 * i for i in range(11)], tm, up=(0, 1, 0))
        tr.visible_shadow = False
        k.tag(tr, "trail")
    k.tag(k.halo((0, 1.0, 12.5), 3.4, color=(1.0, 0.7, 0.3), strength=0.8, face_to=cam, rings=1, name="aura"), "trail")
    # Himalayan peaks below with mist bands
    k.tag(k.mountains((0, 90, -8), 260, 55, depth=60, m=k.mat_noise("himal", (0.2, 0.24, 0.32), (0.75, 0.8, 0.9), scale=0.5,
                                                                    rough=0.7, bump=0.5), seed=5, peaks=9), "peaks")
    for i in range(6):
        mm = k.disc(f"mist{i}", rnd.uniform(25, 40), (rnd.uniform(-60, 60), rnd.uniform(50, 80), rnd.uniform(-2, 10)),
                    a4.soft_glow(f"mist{i}_m", (0.45, 0.55, 0.75), 0.5, 1.4, noise=0.6), rot=(90, 0, 0))
        mm.visible_shadow = False
        k.tag(mm, "peaks")
    # silver rim from the moon side + warm gold under-light from the trail
    k.light("SPOT", (6, 25, 25), color=(0.75, 0.85, 1.0), energy=60000, size=2, target=(0, 0, 11), spot=25)
    k.light("POINT", (0, 2, 7), color=(1.0, 0.6, 0.2), energy=800, size=1.0)
    k.camera(tuple(cam), (0.8, 0, 13.5), lens=30)
    k.post(mist=(80, 200, (0.1, 0.14, 0.28), 0.3), bloom=0.5, bloom_threshold=0.9, vignette=0.35, contrast=10, saturation=1.05)
