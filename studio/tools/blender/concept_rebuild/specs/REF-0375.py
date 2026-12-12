"""REF-0375 Karna's challenge in the Rangabhoomi (vertical reel, high-key daylight drama): a slight low-angle medium-full of
Karna striding across the pale limestone arena floor, arm thrust out in an accusing challenge, terracotta dhoti and
banners, the tiered royal stands packed with spectators behind him, cool slate-blue shaded trees at the arena edge and a
stoic archer (Arjuna's side) small across the sand."""
TITLE = "Karna's challenge across the sunlit Rangabhoomi"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna striding/gesturing, medium-full", src="start_beats / middle_beats / shot_scale", tags=["karna"], min=0.06),
    dict(item="Pale limestone arena floor", src="lighting / palette", tags=["arena_floor"], min=0.1, where="lower_third"),
    dict(item="Tiered stadium stands with spectators", src="blender_tasks / end_beats", tags=["stands"], min=0.08),
    dict(item="Terracotta banners", src="palette", tags=["banners"], min=0.006),
    dict(item="Cool slate-blue shaded foliage", src="lighting / end_beats", tags=["foliage"], min=0.02),
    dict(item="Slight low-angle pacing shot", src="camera_angle", cam=dict(z_max=1.3, pitch_min=0, pitch_max=12)),
    dict(item="Crisp high-key outdoor daylight on pale stone vs cool blue foliage shadows", src="lighting", visual=True),
    dict(item="Palette: limestone beige, terracotta orange, slate-blue, silver, warm skin; tense defiance", src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: crisp high-key sun on pale limestone and Karna, cool slate-blue shaded canopies framing him; the arena floor still reads very pale and flat",
          7: "partial: limestone beige, terracotta dhoti and banners, slate-blue foliage, warm skin; tense accusing point reads but it is one beat (no shot-reverse-shot) and the rival archer is cut by the left edge"}


def build(k):
    import math, random
    from mathutils import Vector
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k)
    k.render_setup(samples=20, style="photoreal", exposure=-0.3)
    k.world_sky(zenith=(0.25, 0.45, 0.8), horizon=(0.7, 0.8, 0.9), ground=(0.6, 0.55, 0.45), strength=1.3)
    k.sun(azimuth=-35, elevation=50, color=(1.0, 0.95, 0.85), strength=5.5, angle=1.5)
    fl = k.ground(c1=(0.5, 0.42, 0.32), c2=(0.72, 0.64, 0.5), scale=1.5, bump=0.6)
    k.tag(fl, "arena_floor")
    rk = random.Random(11)
    pave = k.mat_noise("arena_pave", (0.6, 0.53, 0.42), (0.48, 0.42, 0.33), scale=3, rough=0.85)
    for i in range(16):        # worn paving slabs and footprints of dust across the sand
        k.tag(k.box(f"slab{i}", (rk.uniform(1.2, 2.5), rk.uniform(1.0, 2.0), 0.04), (rk.uniform(-4, 4), rk.uniform(-2, 10), 0.02), pave,
                    rot=(0, 0, rk.uniform(-8, 8))), "arena_floor")
    lime = k.mat_noise("arena_lime", (0.75, 0.68, 0.55), (0.62, 0.56, 0.45), scale=1, rough=0.8)
    S = []
    for t in range(7):
        S.append(k.box(f"tier{t}", (70, 2.2, 1.4), (0, 24 + t * 2.2, 0.7 + t * 1.4), lime))
    S.append(k.box("parapet", (70, 0.6, 1.2), (0, 22.7, 0.6), lime))
    for i in range(9):
        S.append(k.cyl(f"canopy_post{i}", 0.3, 5, (-28 + i * 7, 38.5, 12.3), lime, seg=10))
    S.append(k.box("canopy", (64, 3, 0.5), (0, 38.5, 15), k.mat("canopy_m", (0.85, 0.5, 0.25), 0.8)))
    crowd_m = k.mat("crowd_cloth", (0.55, 0.3, 0.18), 0.8)
    for t in range(1, 7):
        for r in k.soldier_line(-30, 30, 24 + t * 2.2, 26, kind="krk_pandava_archer" if t % 2 else "krk_kaurava_soldier", m=crowd_m,
                                seed=t, face=0, jitter=0.6, tag_name="stands"):
            r.location.z = 1.4 * (t + 1) - 0.1
    for o in S:
        k.tag(o, "stands")
    terr = A.stripe_mat("terracotta_banner", (0.78, 0.3, 0.1), (0.9, 0.55, 0.2), n=3, axis="X")
    for i in range(6):
        k.box(f"bpole{i}", (0.12, 0.12, 7), (-20 + i * 8, 21.5, 3.5), lime)
        b = A.drape(k, f"banner{i}", 1.6, 3.6, (-19.1 + i * 8, 21.6, 4.6), 0, terr, folds=4, depth=0.08)
        k.tag(b, "banners")
    leaf = k.mat_noise("slate_leaf", (0.12, 0.17, 0.22), (0.2, 0.27, 0.3), scale=5, rough=0.8)
    bark = k.mat("bark", (0.2, 0.16, 0.13), 0.9)
    for i, (x, y) in enumerate(((-6.5, 16), (6.0, 19))):
        t, c = k.tree((x, y, 0), h=10, trunk_r=0.5, canopy_r=4.5, bark=bark, leaf=leaf, seed=i, canopy_blobs=10)
        k.tag(t, "foliage"); k.tag(c, "foliage")
    # Karna striding, accusing point across the arena
    ka = k.hero("karna", (0, 0, 0), face=-35, pose_name="pointing")
    A.slim(ka, 1)
    hd = A.bone_world(ka, "head")
    src = k.kit("krk_pandava_archer", (-6, 12, 0), 160)
    k.tag(src, "rival")
    k.light("AREA", (2, -4, 3), (1.0, 0.92, 0.8), 150, 3, target=tuple(hd))
    k.camera((0.8, -3.6, 0.7), (0.2, 4, 1.55), lens=30)
    k.post(bloom=0.3, bloom_threshold=1.0, contrast=10, saturation=1.05, vignette=0.2)
