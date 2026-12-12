"""REF-0372 Karna's earnest monologue close-up (vertical reel, live-action look): a locked-off eye-level head-and-shoulders
close-up of Karna facing slightly camera-left, a soft warm frontal key on copper skin and a red tilak, against soft
slate-blue evening sky and heavy warm orange out-of-focus foliage bokeh. (Original Karna portrait matching the reel's
framing and light, not a copy of the series' actor.)"""
TITLE = "Karna's earnest monologue close-up against orange bokeh"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna head-and-upper-shoulders close-up", src="shot_scale", tags=["karna"], min=0.18, where="center"),
    dict(item="Red tilak on the brow", src="palette", tags=["tilak"], min=0.0003),
    dict(item="Warm orange out-of-focus foliage bokeh", src="lighting / vfx", tags=["bokeh"], min=0.01),
    dict(item="Slate-blue sky backdrop", src="lighting / palette", tags=["sky"], min=0.15),
    dict(item="Eye-level intimate close-up, shallow depth of field", src="camera_angle / vfx", cam=dict(lens_min=60, pitch_min=-6, pitch_max=6, dof=True)),
    dict(item="Soft warm frontal key vs cool teal-blue sky and fiery orange bokeh", src="lighting", visual=True),
    dict(item="Palette: copper/peach skin, dark chestnut hair, red tilak, slate-blue and orange", src="palette", visual=True),
]
VISUAL = {5: "partial: soft warm frontal key on his face against a cool slate-blue sky; the bokeh discs read pale cream-peach rather than fiery orange",
          6: "partial: copper skin, dark hair, red tilak, slate-blue background read; Karna wears our gold mukut and kavach (no bare chestnut hair line as in the reel), and he looks slightly camera-left as asked"}


def build(k):
    import random
    from mathutils import Vector
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.2, 0.3, 0.42), horizon=(0.35, 0.42, 0.5), ground=(0.1, 0.1, 0.1), strength=0.8)
    ka = k.hero("karna", (0, 0, 0), face=-20, pose_name="stand")
    A.slim(ka, 2)
    hd = A.bone_world(ka, "head")
    ht = A.bone_world(ka, "head", tail=True)
    cam = Vector((hd.x - 0.05, hd.y - 1.7, hd.z + 0.06))
    # slate-blue sky card far behind (gradient), orange foliage bokeh in front of it
    sky = A.gradient_emit("sky_slate", (0.28, 0.36, 0.45), (0.14, 0.22, 0.36), strength=1.0, axis="Y", lo=-6, hi=6)
    s = k.plane("sky_card", 14, 14, (hd.x, hd.y + 9, hd.z), sky, rot=(90, 0, 0))
    k.tag(s, "sky")
    rnd = random.Random(4)
    B = []
    for i in range(110):
        col = rnd.choice(((1.0, 0.45, 0.08), (1.0, 0.6, 0.15), (0.95, 0.3, 0.05)))
        p = (hd.x + rnd.uniform(-2.6, 2.6), hd.y + rnd.uniform(5, 7), hd.z + rnd.uniform(-1.5, 1.0))
        B.append(k.sphere(f"bokeh{i}", rnd.uniform(0.05, 0.14), p, k.emission(f"bk{i}", col, rnd.uniform(8, 16)), seg=8))
    for o in B:
        k.tag(o, "bokeh")
    leaf = k.mat("dark_foliage", (0.05, 0.07, 0.04), 0.8)
    A.blobs(k, "foliage_mass", (hd.x + 1.8, hd.y + 6.5, hd.z - 1.5), (1.5, 0.6, 1.2), 10, (0.5, 1.0), leaf, seed=2)
    # red tilak on the brow (vertical stroke)
    import math
    fwd = Vector((math.sin(math.radians(-20)), -math.cos(math.radians(-20)), 0))
    tp = hd + (ht - hd) * 0.55 + fwd * 0.1
    tl = k.plane("tilak", 0.012, 0.045, tuple(tp), k.emission("tilak_red", (0.75, 0.02, 0.02), 1.5))
    tl.rotation_euler = (fwd.to_track_quat("Z", "Y")).to_euler()
    k.tag(tl, "tilak")
    # soft warm frontal key, gentle cool rim from the sky side
    k.light("AREA", tuple(cam + Vector((-0.4, 0.2, 0.35))), (1.0, 0.78, 0.55), 90, 1.2, target=tuple(hd))
    k.light("AREA", (hd.x + 1.0, hd.y + 1.0, hd.z + 0.4), (0.5, 0.65, 0.9), 40, 1.0, target=tuple(hd))
    k.camera(tuple(cam), (hd.x, hd.y, hd.z + 0.02), lens=105, dof_target=tuple(hd + fwd * 0.1), fstop=1.4)
    k.post(bloom=0.5, bloom_threshold=0.9, contrast=8, saturation=1.1, vignette=0.3, grain=0.02)
