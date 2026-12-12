"""REF-0122 Sudarshana summoning on a misty hilltop: Krishna, tiny against the sky, arms raised on a flowered ridge while
colossal golden mandala rings of rune-light open above him; pale mint-teal fog fills the dead-forest valley below,
charcoal slate crags behind. Low-angle awe framing, extreme scale contrast (the reel's mandala beat, our staging)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Sudarshana Rising: Mandala Over the Misty Ridge"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tiny lone figure summoning on the hill", src="middle beats (037-045) / shot_scale", tags=["krishna"], min=0.0015),
    dict(item="Colossal golden mandala rune rings above him", src="vfx_elements / mahabharata_application", tags=["mandala"], min=0.06),
    dict(item="Hill / ridge he stands on", src="middle beats (037-045)", tags=["hill"], min=0.08),
    dict(item="Dense pale mint-teal fog layers", src="atmosphere / lighting", tags=["fog"], min=0.05),
    dict(item="Dead-forest and slate crag silhouettes for scale", src="middle beats (046-055) / palette", tags=["forest", "crags"], min=0.01),
    dict(item="Low-angle awe looking up", src="camera_angle", cam=dict(z_max=1.5, pitch_min=5)),
    dict(item="Dual-tone mint-teal fog vs luminous amber-gold rune light, charcoal slate", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: huge amber-gold rune mandala fills the sky over a dark ridge with Krishna now clearly readable on the crest, arms raised under the core glow (50 mm from the valley floor, figure at 1.5x divine scale); charcoal dead trees frame it and slate crags sit behind, but the mint fog reads as pale flat pools on the lower slope rather than rolling layers"}


def mandala(center, R, face_to, n_rings=4, color=(1.0, 0.75, 0.25), seed=0, name="mandala"):
    """flat golden rune circle: concentric rings, tick runes between them, spokes and a petal star, facing face_to"""
    import bpy
    from mathutils import Vector
    import kit as k
    rnd = random.Random(seed)
    em = k.emission(name + "_m", color, 6)
    P = []
    for i in range(n_rings):
        r = R * (0.3 + 0.7 * i / max(1, n_rings - 1))
        P.append(k.torus(f"{name}_ring{i}", r, R * 0.008 * (2 if i == n_rings - 1 else 1), (0, 0, 0), em, rot=(90, 0, 0), seg=128, minor=5))
        if i:
            r0 = R * (0.3 + 0.7 * (i - 1) / max(1, n_rings - 1))
            m = int(24 + 12 * i)
            for j in range(m):
                a = 2 * math.pi * (j + rnd.random() * 0.3) / m
                rr = (r0 + r) / 2
                L = (r - r0) * rnd.uniform(0.25, 0.6)
                P.append(k.ribbon(f"{name}_rune{i}_{j}", [(math.cos(a) * (rr - L / 2), 0, math.sin(a) * (rr - L / 2)),
                                                         (math.cos(a) * (rr + L / 2), 0, math.sin(a) * (rr + L / 2))],
                                  [R * 0.006, R * 0.006], em, up=(0, 1, 0)))
    for j in range(12):
        a = 2 * math.pi * j / 12
        P.append(k.ribbon(f"{name}_spoke{j}", [(math.cos(a) * R * 0.08, 0, math.sin(a) * R * 0.08), (math.cos(a) * R * 0.3, 0, math.sin(a) * R * 0.3)],
                          [R * 0.004, R * 0.004], em, up=(0, 1, 0)))
        b = a + math.pi / 12
        P.append(k.ribbon(f"{name}_petal{j}", [(math.cos(a) * R * 0.3, 0, math.sin(a) * R * 0.3), (math.cos(b) * R * 0.52, 0, math.sin(b) * R * 0.52),
                                               (math.cos(a + math.pi / 6) * R * 0.3, 0, math.sin(a + math.pi / 6) * R * 0.3)],
                          [R * 0.005] * 3, em, up=(0, 1, 0)))
    o = k.join(P, name)
    c = Vector(center)
    o.location = c
    o.rotation_euler = (Vector(face_to) - c).to_track_quat("-Y", "Z").to_euler()
    o.visible_shadow = False
    return o


def build(k):
    import _agent2 as A
    rnd = random.Random(22)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.08, 0.16, 0.17), horizon=(0.55, 0.78, 0.72), ground=(0.2, 0.3, 0.28), strength=1.0)
    k.sun(azimuth=170, elevation=20, color=(0.7, 0.95, 0.9), strength=1.2, angle=4)
    k.ground(size=600, c1=(0.08, 0.12, 0.11), c2=(0.16, 0.22, 0.2), scale=0.3, bump=0.4)
    # the ridge: a broad displaced mound, flowered top
    hm = k.mat_noise("hill_m", (0.12, 0.16, 0.12), (0.25, 0.3, 0.22), scale=1.5, rough=0.95, bump=0.5)
    hill = k.sphere("hill", 30, (0, 40, -22), hm, seg=48, scale=(1.4, 1, 1))
    k.tag(hill, "hill")
    flowers = k.mat("flower_m", (0.85, 0.85, 0.7), 0.6)
    k.tag(k.grass((0, 38), (4, 3), n=1500, h=(0.2, 0.5), m=flowers, seed=4, name="flowers"), "hill")
    for o in bpy_objs(k, "flowers"):
        o.location.z = 7.6
    # Krishna (one rigged hero) arms raised at the crest
    k.hero("krishna", (0, 38, 7.9), face=0, pose_name="arms_raised", scale=1.5)   # divine-scale form so he reads at 44 m
    # colossal mandala above, opening in three tilted layers
    cam = (0.5, -4, 1.4)   # far valley floor; 50 mm lens compresses ridge, Krishna and mandala
    k.tag(mandala((0, 47, 22), 10, cam, n_rings=5, seed=1, name="mandala_big"), "mandala")
    k.tag(mandala((0, 43, 17), 4.5, cam, n_rings=3, color=(1.0, 0.85, 0.4), seed=2, name="mandala_small"), "mandala")
    k.tag(k.halo((0, 42, 14.5), 1.1, color=(1.0, 0.8, 0.4), strength=1.5, face_to=cam, rays=12, name="core_glow"), "mandala")
    k.light("POINT", (0, 38, 12), color=(1.0, 0.75, 0.3), energy=8000, size=2)
    # slate crags behind and dead-forest silhouettes on the flanks
    crag = k.mat_noise("crag_m", (0.08, 0.1, 0.11), (0.18, 0.2, 0.21), scale=0.3, rough=0.9, bump=0.6)
    k.tag(k.mountains((0, 160), 260, 70, depth=20, m=crag, seed=5, name="crags"), "crags")
    dead = k.mat("dead_m", (0.05, 0.07, 0.07), 0.9)
    T = []
    for i in range(40):
        side = rnd.choice((-1, 1))
        x, y = side * rnd.uniform(4.5, 10), rnd.uniform(14, 34)
        hh = rnd.uniform(9, 18)
        T.append(k.cyl(f"dead{i}", rnd.uniform(0.2, 0.4), hh, (x, y, 0), dead, seg=6, r2=0.03))
        for j in range(3):
            T.append(k.cyl(f"dead{i}_b{j}", 0.08, hh * 0.35, (x, y, hh * rnd.uniform(0.45, 0.8)), dead, seg=5, r2=0.01,
                           rot=(rnd.uniform(-50, 50), rnd.uniform(-50, 50), 0)))
    k.tag(k.join(T, "deadwood"), "forest")
    # mint-teal fog layers (cheap emissive haze cards, no volume)
    fm = k.glow_falloff("fog_m", (0.6, 0.88, 0.8), 1.0, 1.5)
    F = []
    for i in range(16):   # mist banks hugging the slope below the crest, plus the valleys either side
        x, y = rnd.uniform(-14, 14), rnd.uniform(12, 24)
        zs = math.sqrt(max(0.0, 900 - (y - 40) ** 2 - (x / 1.4) ** 2)) - 22
        F.append(k.sphere(f"fog{i}", rnd.uniform(2.5, 4.5), (x, y, max(zs, 0) + 0.3), fm, seg=20, scale=(2.0, 1.0, 0.3)))
    for i in range(8):
        F.append(k.sphere(f"fogv{i}", rnd.uniform(6, 10), (rnd.choice((-1, 1)) * rnd.uniform(30, 45), rnd.uniform(30, 70), 0.5), fm,
                          seg=20, scale=(2.0, 1.0, 0.35)))
    fo = k.join(F, "fog")
    fo.visible_shadow = False
    k.tag(fo, "fog")
    k.tag(A.embers((0, 44, 20), (8, 4, 8), n=160, color=(1.0, 0.8, 0.35), strength=15, seed=3), "sparks")
    k.camera(cam, (0, 40, 13), lens=50)
    k.post(mist=(45, 250, (0.55, 0.8, 0.74), 0.25), bloom=0.6, contrast=10, saturation=1.1, vignette=0.3)


def bpy_objs(k, name):
    import bpy
    return [o for o in bpy.data.objects if o.name == name]
