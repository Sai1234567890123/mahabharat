"""REF-0299 Patala sanctum: limestone cavern with an open skylight, a blazing vertical sunbeam through mist onto
concentric carved stone rings in the water floor, warm torch-lit pillars and hanging palms."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import _agent4 as a4

TITLE = "Patala Sanctum: Skylight Beam on the Water Mandala"
TARGET_CELL = (2, 6)
CHECKLIST = [
    dict(item="Stratified limestone cavern walls enclosing the frame", src="art_style", tags=["cave"], min=0.3),
    dict(item="Blazing vertical sunbeam from the roof skylight", src="middle_beats", tags=["beam"], min=0.02, where="center"),
    dict(item="Concentric carved stone rings in the water floor", src="middle_beats", tags=["rings"], min=0.03),
    dict(item="Torch-lit carved pillars", src="lighting", tags=["pillars"], min=0.02),
    dict(item="Hanging cavern palms / foliage", src="palette", tags=["palms"], min=0.01),
    dict(item="Low reverent camera across the water rings", src="camera_angle", cam=dict(z_max=4.0, pitch_min=-15, lens_max=30)),
    dict(item="Cool blue-teal skylight vs warm amber torchlight", src="lighting", visual=True),
    dict(item="Dense floor mist, volumetric god-ray, mysterious sacred mood", src="vfx_elements", visual=True),
]
VISUAL = {
    6: "partial: cool blue-white skylight shaft vs amber torch pillars reads; reel is warmer gold overall with a thin hard beam",
    7: "partial: floor mist and soft volumetric shaft give the sacred mood, rings read through the low mist",
}


def cave_shell(k, r, h, m, hole=3.0, seg=72, rings=40, amp=1.8, seed=0):
    """inward-facing displaced cylinder wall + domed roof with an open skylight hole"""
    import bmesh
    from mathutils import noise, Vector
    bm = bmesh.new()
    rows = []
    prof = []
    for j in range(rings + 1):   # wall then dome profile (radius, z)
        t = j / rings
        if t < 0.6:
            prof.append((r, h * t / 0.6))
        else:
            u = (t - 0.6) / 0.4
            prof.append((r - (r - hole) * math.sin(u * math.pi / 2), h + h * 0.35 * math.sin(u * math.pi / 2)))
    for j, (rr, z) in enumerate(prof):
        row = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            p = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
            n = noise.fractal(p / 6.0 + Vector((seed, 0, 0)), 1.0, 2.0, 5) * amp + math.sin(z * 1.3) * amp * 0.15
            s = 1 + n / max(rr, 1)
            row.append(bm.verts.new((p.x * s, p.y * s, z)))
        rows.append(row)
    for j in range(rings):
        for i in range(seg):
            i2 = (i + 1) % seg
            bm.faces.new((rows[j][i], rows[j + 1][i], rows[j + 1][i2], rows[j][i2]))
    return k.mesh_obj("cave", bm, m, smooth=True)


def build(k):
    rnd = random.Random(299)
    k.render_setup(samples=20, style="photoreal", exposure=0.4)
    k.world_sky(zenith=(0.5, 0.7, 0.9), horizon=(0.7, 0.8, 0.9), strength=1.5)
    lime = k.mat_noise("limestone", (0.08, 0.065, 0.045), (0.38, 0.3, 0.2), scale=0.4, rough=0.85, bump=1.5, detail=12)
    cave = cave_shell(k, 16, 20, lime, hole=3.0)
    k.tag(cave, "cave")
    # water floor with concentric carved rings
    k.plane("water", 40, 40, (0, 0, 0.0), k.mat("pool", (0.02, 0.05, 0.06), rough=0.05))
    stone = k.mat_noise("carved", (0.15, 0.13, 0.1), (0.45, 0.38, 0.28), scale=6, rough=0.7, bump=1.0)
    R = []
    for j, rr in enumerate([1.2, 2.4, 3.6, 4.8, 6.2]):
        R.append(k.torus(f"ring{j}", rr, 0.22, (0, 3, 0.05), stone, seg=96, minor=8, scale=(1, 1, 0.45)))
        for i in range(int(rr * 6)):
            a = 2 * math.pi * i / int(rr * 6)
            R.append(k.box(f"ringc{j}_{i}", (0.18, 0.18, 0.12), (math.cos(a) * rr, 3 + math.sin(a) * rr, 0.16), stone))
    R.append(k.cyl("ring_center", 0.6, 0.3, (0, 3, 0), stone, seg=24))
    k.tag(k.join(R, "rings"), "rings")
    # sunbeam: real volumetric shaft from the skylight, plus a faint glow core
    k.sun(azimuth=0, elevation=88, color=(0.85, 0.93, 1.0), strength=12.0, angle=0.5)
    beam = k.cyl("beam_core", 1.3, 27, (0, 3, 0), a4.soft_glow("beam_m", (0.85, 0.92, 1.0), 2.0, 2.0), seg=32)
    beam.visible_shadow = False
    k.tag(beam, "beam")
    k.volume_box((30, 30, 26), (0, 0, 13), density=0.012, color=(0.75, 0.85, 0.9))
    k.volume_box((30, 30, 1.6), (0, 0, 0.8), density=0.12, color=(0.8, 0.88, 0.92), name="floor_mist")
    # torch-lit pillars
    for j, (x, y) in enumerate([(-6, 8), (6, 8), (-8, 0), (8, 0), (-4, -3), (4, -3)]):
        p = k.pillar((x, y, 0), h=6.0, r=0.45, m=stone, bands=5, name=f"tp{j}")
        k.tag(p, "pillars")
        f = k.sphere(f"flame{j}", 0.22, (x, y - 0.4, 6.3), k.emission(f"flame_m{j}", (1.0, 0.45, 0.1), 40), seg=12, scale=(1, 1, 1.6))
        k.tag(f, "pillars")
        k.light("POINT", (x, y - 0.6, 6.3), color=(1.0, 0.5, 0.15), energy=500, size=0.3)
    # palms and hanging greenery around the rim
    leaf = k.mat("palm_leaf", (0.03, 0.08, 0.02), rough=0.7)
    for j in range(7):
        a = math.radians(40 + j * 22)
        loc = (math.cos(a) * 12, math.sin(a) * 12 + 2, rnd.uniform(0, 3))
        k.tag(a4.palm(k, loc, h=rnd.uniform(6, 9), m=leaf, lean=rnd.uniform(-12, 12), seed=j, name=f"palm{j}"), "palms")
    k.camera((0.5, -9.5, 2.8), (0, 3, 5.0), lens=22)
    k.post(bloom=0.6, vignette=0.4, contrast=12, saturation=1.05)
