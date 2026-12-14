"""REF-0404 (reel, end beats 069-100) as a Vrindavan monsoon frame: a peacock perched in profile on a mossy branch in
the forest near Vrindavan, iridescent royal-blue neck and crest, its long bronze-green train with eye-spots hanging
below the branch. Dark emerald foliage frames the bird; high-key white monsoon mist rolls behind, distant trees fading
into it. Telephoto, slight low angle, shallow depth of field. Natural light, no VFX. Bird built from primitives
(no bird rig), 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vrindavan monsoon: the peacock on the branch"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Peacock perched in profile on a branch, centred", src="end_beats / shot_scale", tags=["peacock"],
         min=0.03, where="center"),
    dict(item="Iridescent royal-blue neck and crest", src="palette", tags=["neck"], min=0.003),
    dict(item="Long bronze-green train with eye-spots hanging from the perch", src="palette / end_beats",
         tags=["train"], min=0.02),
    dict(item="Dark emerald and lime monsoon foliage around the bird", src="lighting / palette", tags=["foliage"],
         min=0.1),
    dict(item="Distant trees fading into rolling mist", src="end_beats / atmosphere", tags=["far_trees"], min=0.02),
    dict(item="Telephoto, slight low angle, shallow depth of field", src="camera_angle / art_style",
         cam=dict(lens_min=85, pitch_min=0, dof=True)),
    dict(item="Soft diffused overcast light: high-key white mist behind dark green foliage", src="lighting",
         visual=True),
    dict(item="Emerald/lime greens, slate-white fog, royal blue neck, bronze-green train", src="palette", visual=True),
]
VISUAL = {
    6: "pass: soft shadowless overcast light, pale near-white mist fills the background behind dark green foliage",
    7: "partial: emerald/lime greens, slate-white fog and a royal-blue neck read, but the body is flat plastic blue "
       "and the train reads olive-yellow rather than bronze-green; primitive bird, not photoreal",
}


def peacock(k, loc, s=1.0, name="peacock"):
    """profile peacock facing +X, feet at loc. Returns (body_parts, neck_parts, train_parts) as joined objects."""
    from mathutils import Vector
    import _agent4 as D
    L = Vector(loc)
    blue = k.mat("pea_blue", (0.01, 0.08, 0.55), 0.25, metal=0.3, emit=(0.0, 0.05, 0.35), emit_strength=0.4)
    teal = k.mat("pea_teal", (0.0, 0.3, 0.35), 0.3, metal=0.3)
    wing = k.mat_noise("pea_wing", (0.25, 0.2, 0.12), (0.45, 0.35, 0.2), scale=40, rough=0.6)
    bronze = k.mat_noise("pea_train", (0.03, 0.1, 0.03), (0.16, 0.15, 0.04), scale=30, rough=0.4, metal=0.3)
    eye_o = k.mat("pea_eye_gold", (0.6, 0.45, 0.08), 0.4, metal=0.4)
    eye_b = k.mat("pea_eye_blue", (0.02, 0.06, 0.4), 0.3, emit=(0.0, 0.06, 0.4), emit_strength=0.3)
    leg_m = k.mat("pea_leg", (0.3, 0.27, 0.24), 0.7)
    white = k.mat("pea_white", (0.9, 0.9, 0.88), 0.5)
    S = s
    body = k.sphere(name + "_body", 0.2 * S, tuple(L + Vector((0.0, 0, 0.24 * S))), blue, seg=24, scale=(1.25, 0.65, 0.8))
    body.rotation_euler = (0, math.radians(-15), 0)
    wings = k.sphere(name + "_wing", 0.18 * S, tuple(L + Vector((-0.06 * S, -0.02 * S, 0.24 * S))), wing, seg=20,
                     scale=(1.4, 0.75, 0.65))
    wings.rotation_euler = (0, math.radians(-8), 0)
    legs = [D.tube(k, [L + Vector((dx * S, dy * S, 0.17 * S)), L + Vector((dx * S + 0.02, dy * S, 0.0))], 0.012 * S,
                   0.01 * S, leg_m, name=f"{name}_leg{i}") for i, (dx, dy) in enumerate([(0.03, -0.04), (-0.01, 0.04)])]
    n0 = L + Vector((0.18 * S, 0, 0.34 * S))
    n1 = L + Vector((0.25 * S, 0, 0.55 * S))
    n2 = L + Vector((0.27 * S, 0, 0.7 * S))
    neck = D.tube(k, [n0, n1, n2], 0.075 * S, 0.035 * S, blue, name=name + "_neck", seg=14)
    head = k.sphere(name + "_head", 0.045 * S, tuple(n2 + Vector((0.02 * S, 0, 0.02 * S))), blue, seg=16,
                    scale=(1.3, 0.85, 0.9))
    beak = k.cyl(name + "_beak", 0.014 * S, 0.06 * S, (0, 0, 0), leg_m, seg=8, r2=0.002)
    beak.location = n2 + Vector((0.07 * S, 0, 0.015 * S))
    beak.rotation_euler = (0, math.radians(100), 0)
    patch = k.sphere(name + "_facepatch", 0.014 * S, tuple(n2 + Vector((0.035 * S, -0.035 * S, 0.03 * S))), white, seg=8,
                     scale=(1.6, 0.4, 0.6))
    crest = []
    ct = n2 + Vector((0.01 * S, 0, 0.06 * S))
    for i in range(6):
        a = math.radians(-25 + i * 10)
        tip = ct + Vector((math.sin(a) * 0.11 * S, (i - 2.5) * 0.008 * S, math.cos(a) * 0.11 * S))
        crest.append(D.tube(k, [ct, tip], 0.003 * S, 0.003 * S, teal, name=f"{name}_crest{i}", seg=5))
        crest.append(k.sphere(f"{name}_crestball{i}", 0.012 * S, tuple(tip), blue, seg=8))
    # train: long tapered feather ribbons hanging from the rump, swept back and down; eye-spots near the ends
    rump = L + Vector((-0.2 * S, 0, 0.22 * S))
    rnd = random.Random(4)
    T, E = [], []
    for i in range(26):
        sp = (i / 25 - 0.5)
        y = sp * 0.16 * S
        end = rump + Vector((-0.3 * S + sp * 0.22 * S + rnd.uniform(-0.04, 0.04), y, -1.45 * S + abs(sp) * 0.35 * S))
        mid = rump.lerp(end, 0.45) + Vector((-0.12 * S, 0, 0.05 * S))
        pts = [rump, mid, end]
        T.append(k.ribbon(f"{name}_tr{i}", pts, [0.02 * S, 0.05 * S, 0.035 * S], bronze, up=(0, 1, 0)))
        for j, f in enumerate((0.97, 0.78, 0.6)):
            if j > 0 and (i + j) % 2:
                continue
            c = mid.lerp(end, (f - 0.45) / 0.55) + Vector((0, -0.012 * S - 0.002 * i, 0))
            E.append(k.sphere(f"{name}_eo{i}_{j}", 0.032 * S, tuple(c), eye_o, seg=10, scale=(0.8, 0.25, 1.15)))
            E.append(k.sphere(f"{name}_eb{i}_{j}", 0.018 * S, tuple(c + Vector((0, -0.006, 0))), eye_b, seg=8,
                              scale=(0.8, 0.25, 1.1)))
    return (k.join([body, wings, beak, patch] + legs, name + "_bodyj"), k.join([neck, head] + crest, name + "_neckj"),
            k.join(T + E, name + "_trainj"))


def build(k):
    import bpy
    from mathutils import Vector
    rnd = random.Random(404)
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.78, 0.82, 0.84), horizon=(0.9, 0.92, 0.92), ground=(0.5, 0.55, 0.5), strength=1.3)
    k.sun(azimuth=-60, elevation=60, color=(0.95, 0.97, 1.0), strength=0.8, angle=25)
    bark = k.mat_noise("bark", (0.06, 0.05, 0.035), (0.14, 0.12, 0.08), scale=8, rough=0.9, bump=0.6)
    moss = k.mat_noise("moss", (0.05, 0.14, 0.04), (0.12, 0.25, 0.06), scale=12, rough=0.9)
    import _agent4 as D
    br = D.tube(k, [(-2.2, 0.1, 2.75), (-0.6, 0, 2.97), (0.4, 0, 3.0), (1.8, 0.2, 3.25)], 0.09, 0.05, bark,
                name="branch", seg=14)
    trunk = k.cyl("trunk", 0.32, 9, (-2.4, 0.5, -1), bark, seg=16, r2=0.22)
    k.tag(br, "branch")
    k.tag(trunk, "branch")
    k.tag(k.sphere("moss_pad", 0.12, (-0.7, 0.0, 3.02), moss, seg=12, scale=(2.2, 1.0, 0.45)), "branch")
    b, n, t = peacock(k, (0.15, 0.0, 3.03), s=1.0)
    k.tag(b, "peacock"); k.tag(n, "peacock"); k.tag(n, "neck"); k.tag(t, "train")
    # near foliage: dark emerald leaf cards framing the bird (out of focus), lime highlights
    dark_leaf = k.mat_noise("leaf_dark", (0.01, 0.06, 0.02), (0.04, 0.14, 0.04), scale=6, rough=0.6)
    lime_leaf = k.mat_noise("leaf_lime", (0.12, 0.3, 0.04), (0.25, 0.45, 0.08), scale=6, rough=0.6)
    F = []
    spots = [(-0.7, 1.4), (0.75, 1.5), (-0.55, 1.75), (0.6, 1.9), (0.0, 1.35), (-0.8, 4.0), (0.85, 4.1),
             (-0.75, 3.7), (0.8, 2.5), (-0.85, 2.6), (0.35, 1.5), (-0.3, 1.45)]
    for i, (x, z) in enumerate(spots):
        F.append(k.fern_card((x, rnd.uniform(-2.5, -1.0), z - 0.3), size=rnd.uniform(0.5, 0.85),
                             m=lime_leaf if i % 4 == 0 else dark_leaf, rot=(0, rnd.uniform(-25, 25), rnd.uniform(-30, 30)),
                             seed=i))
    for i in range(9):   # leafy masses behind the bird plane, dark against the mist
        x = rnd.choice([-1, 1]) * rnd.uniform(0.6, 1.6)
        F.append(k.sphere(f"bush{i}", rnd.uniform(0.35, 0.6), (x, rnd.uniform(1.5, 3.0), rnd.uniform(1.4, 4.4)),
                          dark_leaf, seg=16, scale=(1.0, 0.7, 0.8)))
    for o in F:
        k.tag(o, "foliage")
    # distant trees fading into the mist
    leaf_far = k.mat("leaf_far", (0.05, 0.12, 0.07), 0.9)
    bark_far = k.mat("bark_far", (0.05, 0.06, 0.05), 0.9)
    for i, (x, y) in enumerate([(-6, 22), (4, 28), (9, 40), (-10, 36), (0, 50), (-3, 18), (6, 16)]):
        tr = k.tree((x, y, -2), h=rnd.uniform(9, 14), trunk_r=0.4, canopy_r=rnd.uniform(3, 5), bark=bark_far,
                    leaf=leaf_far, seed=i, canopy_blobs=8)
        k.tag(tr[0] if isinstance(tr, tuple) else tr, "far_trees")
    k.tag(k.box("forest_floor", (200, 200, 0.2), (0, 40, -2.2), k.mat("floor_m", (0.06, 0.1, 0.05), 0.95)), "far_trees")
    k.camera((0.1, -8.0, 2.45), (0.1, 0.0, 2.85), lens=120, dof_target=(0.15, 0.0, 3.2), fstop=2.8)
    k.post(mist=(5, 30, (0.86, 0.88, 0.88), 0.85), bloom=0.15, vignette=0.15, contrast=6, saturation=1.1)
