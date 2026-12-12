"""REF-0035 Vanaparva forest sanctuary: elevated three-quarter look down across an emerald duckweed pond with yellow
petals toward a weathered wooden boat moored by submerged stone blocks and mossy carved arches, dappled golden
light through the canopy, foliage framing the foreground (photoreal Cycles nature/ruin lookdev)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Vanaparva Hidden Ghat: Boat on the Duckweed Pond"
TARGET_CELL = (3, 0)
CHECKLIST = [
    dict(item="Weathered wooden boat moored mid-frame", src="end_beats", tags=["boat"], min=0.03),
    dict(item="Emerald duckweed pond dotted with yellow petals", src="start_beats / palette", tags=["pond"], min=0.3),
    dict(item="Mossy carved stone arches and columns behind", src="middle_beats", tags=["ruins"], min=0.06, where="upper_half"),
    dict(item="Foreground foliage framing", src="shot_scale", tags=["foliage"], min=0.06),
    dict(item="Elevated three-quarter top-down angle across the water", src="camera_angle", cam=dict(pitch_max=-25)),
    dict(item="Dappled golden canopy light and god rays on chartreuse algae", src="lighting / vfx", visual=True),
    dict(item="Serene humid golden-green morning mist", src="atmosphere / palette", visual=True),
]
VISUAL = {5: "partial: warm sun dapples through an off-camera canopy onto teal water and duckweed, but no visible god-ray shafts and a hot specular patch bottom-right", 6: "partial: emerald/teal pond, mossy stone arches, golden haze read; foliage blobs look toy-like and the frame is less misty than the reel"}


def build(k):
    import _s4 as s
    from mathutils import Vector
    rnd = random.Random(4)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.2, 0.32, 0.22), horizon=(0.5, 0.55, 0.38), strength=0.5)
    # pond: dark teal water under a chartreuse duckweed noise
    pond_m = k.mat_noise("duckweed", (0.006, 0.07, 0.065), (0.09, 0.2, 0.03), scale=30.0, rough=0.25, bump=0.15, detail=8)
    pond = k.plane("pond", 40, 40, (0, 4, 0), pond_m)
    k.tag(pond, "pond")
    petals = k.motes((0, 2, 0.02), (6, 8, 0.0), n=500, r=(0.03, 0.06), color=(1.0, 0.85, 0.15), strength=0.6, seed=3, name="petals")
    petals.scale = (1, 1, 0.15)
    k.tag(petals, "pond")
    weed = k.motes((0, 3, 0.01), (7, 9, 0.0), n=2500, r=(0.05, 0.14), color=(0.3, 0.5, 0.05), strength=0.25, seed=8, name="weed")
    weed.scale = (1, 1, 0.1)
    k.tag(weed, "pond")
    # boat: tapered hull + thwarts
    wood = k.mat_noise("oak", (0.22, 0.12, 0.05), (0.42, 0.26, 0.12), scale=12, rough=0.8, bump=0.4)
    hull = k.sphere("hull", 1.0, (0, 0, 0), wood, seg=24, scale=(2.4, 0.75, 0.42))
    inner = k.sphere("hull_in", 1.0, (0, 0, 0.12), k.mat("hull_in", (0.12, 0.07, 0.03), rough=0.9), seg=24, scale=(2.2, 0.62, 0.32))
    parts = [hull, inner]
    for i, x in enumerate((-1.2, -0.2, 0.8)):
        parts.append(k.box(f"thwart{i}", (0.18, 1.3, 0.06), (x, 0, 0.3), wood))
    parts.append(k.box("oar", (2.4, 0.08, 0.04), (0.2, 0.75, 0.32), wood, rot=(0, 0, 12)))
    boat = k.join(parts, "boat")
    boat.location = (0.4, 1.5, 0.05)
    boat.rotation_euler = (0, 0, math.radians(-28))
    k.tag(boat, "boat")
    # ruins: mossy arches, columns, submerged blocks
    stone = s.mossy_stone(k, stone=(0.45, 0.44, 0.4), moss=(0.2, 0.32, 0.08))
    ru = []
    for i, x in enumerate((-4.5, -1.0, 2.5)):
        ru.append(k.pillar((x, 10, -0.5), h=6, r=0.55, m=stone, name=f"col{i}"))
    ru.append(k.arch((-4.5, 10, 6.0), (-1.0, 10, 6.0), 1.8, 0.8, stone, name="arch0", pointed=1.0))
    ru.append(k.arch((-1.0, 10, 6.0), (2.5, 10, 6.0), 1.8, 0.8, stone, name="arch1", pointed=1.0))
    ru.append(k.box("wall", (14, 1.2, 10), (-1, 12, 4), stone))
    ru.append(s.rocks(k, "steps", (3.5, 7.5, 0.2), (2.2, 1.5, 0.4), 10, (0.6, 1.2), stone, seed=2, squash=(1.4, 1.0, 0.5)))
    for i in range(6):
        ru.append(k.box(f"block{i}", (rnd.uniform(0.8, 1.6), rnd.uniform(0.8, 1.4), 0.6), (rnd.uniform(-3, 3.5), rnd.uniform(3, 7), 0.05),
                        stone, rot=(0, 0, rnd.uniform(0, 40))))
    for o in ru:
        k.tag(o, "ruins")
    # vines hanging from the arches
    vine_m = k.mat("vine", (0.08, 0.2, 0.03), rough=0.8)
    vines = [k.cyl(f"vine{i}", 0.03, rnd.uniform(2, 4.5), (rnd.uniform(-5, 3), 9.6, rnd.uniform(3.5, 5.5)), vine_m, seg=5, rot=(180, 0, 0))
             for i in range(24)]
    for o in vines:
        k.tag(o, "ruins")
    # foliage framing: dark bushes bottom-left, sunlit leaves right
    leaf_dark = k.mat_noise("leaf_dark", (0.02, 0.06, 0.01), (0.08, 0.18, 0.03), scale=6, rough=0.7, bump=0.6)
    leaf_lit = k.mat_noise("leaf_lit", (0.12, 0.25, 0.03), (0.4, 0.5, 0.08), scale=6, rough=0.7, bump=0.6)
    f1 = s.blobs(k, "bush_l", (-3.4, -2.2, 0.6), (1.8, 2.0, 0.9), 55, (0.25, 0.6), leaf_dark, seed=5)
    f2 = s.blobs(k, "bush_r", (4.2, 3.0, 1.5), (1.2, 3.2, 1.6), 50, (0.25, 0.6), leaf_lit, seed=6)
    f3 = s.blobs(k, "bush_tl", (-5.5, 8.0, 3.5), (1.4, 2.2, 2.2), 40, (0.3, 0.7), leaf_lit, seed=7)
    for o in (f1, f2, f3):
        k.displace(o, 0.35, 0.12, 1)
        k.tag(o, "foliage")
    # light: warm sun through the canopy (from behind-right), cool sky fill, cheap god rays
    k.sun(azimuth=150, elevation=55, color=(1.0, 0.82, 0.5), strength=6.0, angle=1.0)
    k.light("AREA", (0, -4, 8), (0.6, 0.85, 0.6), 400, size=10, target=(0, 3, 0))
    canopy = s.blobs(k, "canopy", (0, 6, 16), (14, 12, 1.0), 60, (1.0, 2.6), leaf_dark, seed=9)   # out of frame: dapples the sun
    canopy.visible_camera = False
    k.camera((-0.5, -6.5, 7.5), (0.3, 3.2, 0.3), lens=28)
    k.post(mist=(6, 25, (0.75, 0.82, 0.55), 0.35), bloom=0.5, bloom_threshold=0.9, vignette=0.3, saturation=1.1)
