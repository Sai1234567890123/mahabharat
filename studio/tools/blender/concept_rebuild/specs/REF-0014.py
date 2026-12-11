"""REF-0014 (reel 9:16) Naimisharanya sacred banyan at night: low angle under the gnarled spreading tree on its mound,
a meditating rishi at the roots; concentric magenta, cyan and crimson tapasya rings rise up the trunk and ripple
outward over the misty grass, the only light in a near-black indigo night, bouncing colour onto bark and fog."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Naimisharanya Banyan Tapasya Rings"
CHECKLIST = [
    dict(item="Gnarled spreading banyan on a mound, centred", src="start_beats / composition", tags=["tree"], min=0.12),
    dict(item="Glowing rings climbing the trunk and branches", src="start_beats / vfx_elements", tags=["rings"], min=0.01),
    dict(item="Concentric ground-ripple light rings expanding over the grass", src="middle_beats / vfx_elements", tags=["ripples"], min=0.01, where="lower_third"),
    dict(item="Coloured volumetric mist around roots and canopy", src="atmosphere / vfx_elements", tags=["mist"], min=0.05),
    dict(item="Meditating rishi at the roots (tapasya)", src="mahabharata_application", tags=["rishi"], min=0.002),
    dict(item="Low angle under the canopy", src="camera_angle", cam=dict(pitch_min=5, lens_max=28)),
    dict(item="Near-black indigo night lit only by magenta/cyan/crimson emissive rings", src="lighting / palette", visual=True),
    dict(item="Mystical ritual awakening, misty canopy glow", src="atmosphere", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "pass: near-black indigo night lit only by magenta, crimson, cyan and violet rings and ripples bouncing colour onto bark", 7: "partial: rings rising up a gnarled banyan and mist glow read as a ritual awakening, but the mist is soft glow cards (no volume), the canopy is lumpy blobs, and the meditating rishi is a tiny primitive silhouette at the roots"}


def gnarled_limbs(k, base, m, n=8, seed=0, name="limb"):
    """twisting tapered branches: random-walk chains of cylinders with knuckle spheres, spreading out and up"""
    import math
    import random
    from mathutils import Vector
    rnd = random.Random(seed)
    P = []
    for b in range(n):
        a = 2 * math.pi * b / n + rnd.uniform(-0.3, 0.3)
        d = Vector((math.cos(a), math.sin(a) * 0.6, rnd.uniform(0.5, 1.1))).normalized()
        p = Vector(base) + Vector((0, 0, rnd.uniform(-1.5, 0.5)))
        r = rnd.uniform(0.35, 0.55)
        for j in range(6):
            L = rnd.uniform(1.0, 1.6)
            d = (d + Vector((rnd.uniform(-0.45, 0.45), rnd.uniform(-0.3, 0.3), rnd.uniform(-0.35, 0.2)))).normalized()
            c = k.cyl(f"{name}{b}_{j}", r, L, (0, 0, 0), m, seg=8, r2=r * 0.75)
            c.location = p
            c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            P.append(c)
            P.append(k.sphere(f"{name}{b}_k{j}", r * 1.05, tuple(p), m, seg=8))
            p = p + d * L
            r *= 0.75
            if j in (2, 4) and rnd.random() < 0.7:     # hanging aerial root
                hr = k.cyl(f"{name}{b}_root{j}", 0.05, max(0.5, p.z - 0.2), (p.x, p.y, 0.2), m, seg=6, r2=0.03)
                P.append(hr)
    return k.join(P, name)


def build(k):
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.008, 0.006, 0.03), horizon=(0.09, 0.04, 0.16), ground=(0.01, 0.005, 0.02), strength=0.8, stars=0.3)
    grass_m = k.mat("night_grass", (0.03, 0.04, 0.03), 0.9)
    k.ground(c1=(0.02, 0.02, 0.03), c2=(0.05, 0.04, 0.05), scale=0.4, bump=0.3)
    mound = k.sphere("mound", 7, (0, 10, -4.2), k.mat_noise("mound_m", (0.03, 0.025, 0.03), (0.07, 0.05, 0.06), scale=2, rough=0.9),
                     seg=24, scale=(1, 1, 0.75))
    G = k.grass((0, 12), (14, 6), n=3000, h=(0.3, 0.8), m=grass_m, seed=2)
    bark = k.mat_noise("bark", (0.14, 0.1, 0.08), (0.32, 0.24, 0.18), scale=6, rough=0.85, bump=0.8)
    leaf = k.mat_noise("leaf", (0.05, 0.06, 0.05), (0.14, 0.15, 0.12), scale=4, rough=0.9)
    T = k.tree((0, 10, 0.8), h=13, trunk_r=1.3, canopy_r=9, bark=bark, leaf=leaf, seed=4, roots=0, canopy_blobs=9, flat=0.35)
    L = gnarled_limbs(k, (0, 10, 8.0), bark, n=9, seed=3)
    for o in (T[0], T[1], mound, L):
        k.tag(o, "tree")
    cols = [(1.0, 0.1, 0.7), (0.1, 0.85, 1.0), (1.0, 0.08, 0.12), (0.7, 0.2, 1.0)]
    R = []
    for i, (z, r) in enumerate(((2.0, 1.9), (4.5, 1.6), (7.0, 1.9), (9.5, 3.5))):
        c = cols[i % 4]
        R.append(k.torus(f"ring{i}", r, 0.07, (0, 10, z), k.emission(f"ring_m{i}", c, 25), rot=(4 * (-1) ** i, 0, 0),
                         seg=96, minor=8))
        R.append(k.torus(f"ring{i}_g", r, 0.35, (0, 10, z), k.glow_falloff(f"ring_g{i}", c, 3, 1.5), seg=96, minor=10,
                         scale=(1, 1, 0.4)))
        k.light("POINT", (0, 10 - r, z), color=c, energy=400, size=0.5)
    for o in R:
        o.visible_shadow = False
        k.tag(o, "rings")
    Rp = []
    for i, (rad, c) in enumerate(((5.0, cols[1]), (8.0, cols[0]), (11.5, cols[2]))):
        Rp += k.shock_rings((0, 10, 0.15 + 0.6 * (i == 0)), (rad,), color=c, strength=14, thick=0.06, name=f"ripple{i}")
    for o in Rp:
        k.tag(o, "ripples")
    k.light("POINT", (0, 3, 1.0), color=(1.0, 0.1, 0.6), energy=600, size=2)
    M = A.cloud_cards(k, (0, 9, 1.5), (10, 6, 1.0), 16, r=(2.5, 5), c1=(0.35, 0.03, 0.2), c2=(0.12, 0.05, 0.35),
                      strength=0.35, seed=5, squash=0.45, power=2.5, name="mist")
    M += A.cloud_cards(k, (0, 10, 11), (9, 4, 2), 8, r=(3, 5), c1=(0.1, 0.25, 0.4), c2=(0.3, 0.05, 0.3),
                       strength=0.25, seed=6, squash=0.4, power=3.0, name="canopy_mist")
    for o in M:
        k.tag(o, "mist")
    sil = k.silhouette_mat("rishi_sil", (0.01, 0.008, 0.012))
    rs = [k.cyl("rishi_lap", 0.38, 0.22, (0, 0, 0), sil, seg=14, r2=0.3), k.cyl("rishi_torso", 0.2, 0.55, (0, 0, 0.2), sil, seg=10, r2=0.15),
          k.sphere("rishi_head", 0.11, (0, 0, 0.85), sil, seg=10), k.cyl("rishi_jata", 0.07, 0.14, (0, 0, 0.93), sil, seg=8, r2=0.02)]
    rishi = k.join(rs, "rishi")
    rishi.location = (0, 5.4, 0.0)
    rishi.scale = (1.3, 1.3, 1.3)
    k.tag(rishi, "rishi")
    k.camera((0.0, -7.0, 1.6), (0, 10, 6.5), lens=22)
    k.light("POINT", (0, 15, 9), color=(0.5, 0.2, 1.0), energy=3000, size=3)
    k.post(mist=(10, 40, (0.08, 0.02, 0.1), 0.3), bloom=0.8, bloom_threshold=1.0, vignette=0.35, saturation=1.15, contrast=8)
