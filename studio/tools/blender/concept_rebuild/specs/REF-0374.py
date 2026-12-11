"""REF-0374 Arrow-rain shatters on Karna's Kavach (vertical reel, live-action action look): a heroic low-angle medium-full of
Karna braced on the dusty Kurukshetra field, Vijaya bow in hand, his sun-crest Kavach blazing gold as an incoming volley
bursts into golden impact flares against it; dusty golden-hour sun with warm lens-flare streaks, cerulean twilight sky
above, battlefield fireballs and cavalry silhouettes behind."""
TITLE = "Arrow volley bursting on Karna's blazing Kavach"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna braced, medium-full, bow in hand", src="end_beats / shot_scale", tags=["karna"], min=0.06),
    dict(item="Glowing sun-crest Kavach on his chest", src="middle_beats / vfx", tags=["kavach"], min=0.002),
    dict(item="Incoming arrow volley", src="end_beats / mahabharata_application", tags=["arrows"], min=0.003),
    dict(item="Golden arrow-impact burst flares", src="vfx", tags=["impacts"], min=0.004),
    dict(item="Battlefield explosion fireballs and cavalry behind", src="end_beats / vfx", tags=["battle"], min=0.01),
    dict(item="Heroic low angle", src="camera_angle", cam=dict(z_max=1.2, pitch_min=4)),
    dict(item="Dusty golden-hour sun with warm lens flares vs cool twilight cerulean", src="lighting", visual=True),
    dict(item="Palette: dusty amber gold, saffron, cerulean, bronze armour, sun-gold flare; kinetic and defiant", src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: warm low golden-hour light on Karna, a horizontal warm flare streak and a cerulean-violet twilight sky band at the top; the dusty haze washes the mid-ground flat",
          7: "partial: dusty amber ground, saffron dhoti, bronze-gold armour and blazing sun-crest Kavach with gold impact sparks read as defiant; the arrows read as floating sticks (no motion blur) and the fireballs come out pale pink-peach instead of fiery orange"}


def build(k):
    import math, random
    from mathutils import Vector
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="photoreal", exposure=-0.4)
    k.world_sky(zenith=(0.03, 0.1, 0.35), horizon=(0.9, 0.5, 0.22), ground=(0.4, 0.3, 0.2), strength=0.9,
                sun_dir=Vector((0.55, 1.0, 0.2)).normalized(), sun_color=(1.0, 0.7, 0.35), sun_glow=8.0, glow_size=0.08)
    k.sun(azimuth=150, elevation=12, color=(1.0, 0.68, 0.35), strength=6.0, angle=1.5)
    k.ground(c1=(0.45, 0.33, 0.2), c2=(0.6, 0.46, 0.3), scale=0.4, bump=0.5)
    ka = k.hero("karna", (0, 0, 0), face=-10, pose_name="braced")
    A.slim(ka, 1)
    hd = A.bone_world(ka, "head")
    chest = hd - Vector((0, 0.05, 0.38))
    cam = Vector((0.5, -3.0, 0.6))
    kv = k.halo(tuple(chest + Vector((0, -0.16, 0))), 0.13, color=(1.0, 0.75, 0.25), strength=14, face_to=tuple(cam), rings=2, rays=12, name="kavach_sun")
    k.tag(kv, "kavach")
    k.light("POINT", tuple(chest + Vector((0, -0.4, 0))), (1.0, 0.7, 0.3), 25, 0.1)
    bw = k.bow(tuple(hd + Vector((-0.5, -0.15, -0.5))), h=1.7, m=k.mat("vijaya", (0.35, 0.18, 0.06), 0.4, metal=0.5), rot=(0, 0, 0), name="vijaya")
    k.tag(bw, "karna")
    # incoming volley from camera-left/back, impacts flaring around the chest
    rnd = random.Random(6)
    shaft = k.mat("arrow_shaft", (0.25, 0.18, 0.1), 0.5)
    tip = k.mat("arrow_tip", (0.6, 0.6, 0.62), 0.3, metal=1.0)
    fl = k.glow_falloff("impact_flare", (1.0, 0.75, 0.3), 10, 1.5)
    for i in range(14):
        tgt = chest + Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.3, 0.1), rnd.uniform(-0.5, 0.5)))
        d = Vector((-1.0, 0.6, 0.15)).normalized() + Vector((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1)))
        far = tgt - d * rnd.uniform(0.6, 3.5)
        a = k.arrow(tuple(far - d * 0.9), tuple(far), r=0.012, m=shaft, head_m=tip, name=f"arrow{i}")
        k.tag(a, "arrows")
        if i < 7:
            p = tgt + Vector((0, -0.15, 0))
            f = k.halo(tuple(p), rnd.uniform(0.035, 0.07), color=(1.0, 0.7, 0.25), strength=7, face_to=tuple(cam), rings=1, rays=8, name=f"impact{i}")
            k.tag(f, "impacts")
    # snapped shafts spinning away
    for i in range(5):
        p = chest + Vector((rnd.uniform(0.2, 0.9), rnd.uniform(-0.6, 0), rnd.uniform(-0.2, 0.6)))
        q = p + Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.2, 0.2), rnd.uniform(0.1, 0.4)))
        k.tag(k.arrow(tuple(p), tuple(q), r=0.01, m=shaft, head_m=tip, name=f"snap{i}"), "arrows")
    # battlefield behind: fireballs + cavalry silhouettes + dust
    fire = k.emission("fireball", (1.0, 0.3, 0.03), 6)
    B = []
    for i, (x, y, r) in enumerate(((-9, 40, 3.5), (6, 55, 4.5), (16, 38, 2.5))):
        B.append(A.blobs(k, f"fireball{i}", (x, y, r), (r, r * 0.6, r), 8, (r * 0.4, r * 0.7), fire, seed=i))
        k.light("POINT", (x, y - 3, r), (1.0, 0.45, 0.1), 40000, 3)
    sil = k.silhouette_mat()
    src = k.kit("krk_kaurava_cavalry", (-6, 30, 0), 80, m=sil)
    B.append(src)
    for j, (x, y) in enumerate(((-2, 33), (3, 29), (9, 34), (13, 31))):
        B.append(k.instance(src, (x, y, 0), 80 + rnd.uniform(-15, 15)))
    for o in B:
        k.tag(o, "battle")
    # warm anamorphic lens-flare streak across the low sun side
    st = k.plane("lens_streak", 14, 0.03, (2, 2, 1.6), k.emission("streak_m", (1.0, 0.75, 0.4), 8), rot=(90, 0, 0))
    st.visible_shadow = False
    k.light("SPOT", (2.5, 3, 2.5), (1.0, 0.7, 0.35), 800, 0.3, target=tuple(hd), spot=35)       # warm sun rim
    k.light("AREA", (-2, -3, 1.5), (0.5, 0.62, 0.9), 60, 2, target=tuple(hd))                 # cool twilight fill
    k.camera(tuple(cam), (0.1, 0, hd.z - 0.45), lens=30)
    k.post(mist=(20, 80, (0.8, 0.5, 0.28), 0.25), bloom=0.8, bloom_threshold=0.85, contrast=12, vignette=0.35, saturation=1.1, grain=0.02)
