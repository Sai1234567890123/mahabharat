"""REF-0074 War-elephant charge blueprint (Bhima vs Bhagadatta's Supratika): low heroic angle on a terracotta-dust
battlefield at sunset; Bhima (Arjuna rig as stand-in, no Bhima rig) hoists an uprooted tree trunk overhead as an
armoured war elephant charges out of the dust; golden slash arc, drifting embers, black smoke columns under a
slate storm sky with a burnt-orange horizon. Painted semi-real 3D."""
TITLE = "Bhima lifts a tree trunk against the charging war elephant"
TARGET_CELL = (2, 4)
CHECKLIST = [
    dict(item="Hero lifting a giant tree trunk (Bhima stand-in)", src="start_beats / mahabharata_application", tags=["bhima"], min=0.04),
    dict(item="Armoured war elephant charging", src="start_beats / shot_scale", tags=["elephant"], min=0.05),
    dict(item="Giant tree trunk weapon with splinters", src="start_beats / vfx_elements", tags=["trunk"], min=0.02),
    dict(item="Golden slash ribbon and drifting embers", src="vfx_elements", tags=["slash"], min=0.004),
    dict(item="Thick terracotta battle dust and black smoke", src="lighting / vfx_elements", tags=["dust"], min=0.05),
    dict(item="Low heroic angle emphasising elephant scale", src="camera_angle", cam=dict(z_max=1.2, pitch_min=3)),
    dict(item="Warm golden-amber sunset rim light cutting through thick dust", src="lighting", visual=True),
    dict(item="Burnished gold, terracotta dust, charcoal armour, crimson embers, warm ochre sky", src="palette", visual=True),
]
VISUAL = {6: "partial: low warm sun rims the elephant and dust, embers glow, but the dust haze flattens the frame; no deep slate storm sky above", 7: "partial: terracotta ground, gold slash, crimson embers, charcoal elephant read; sky is grey-mauve instead of ochre/slate, smoke columns barely show. vs_target_cell is rough: the sheet is 16:9 and the 9:16 cell slices across 4 frames"}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.1, 0.18, 0.28), horizon=(0.6, 0.32, 0.14), ground=(0.25, 0.13, 0.06), strength=1.0)
    k.ground(c1=(0.3, 0.15, 0.07), c2=(0.5, 0.28, 0.13), scale=0.5)
    cam = (0.0, -6.5, 0.6)
    k.sun(170, 9, color=(1.0, 0.6, 0.28), strength=4.5)
    k.light("AREA", (-3, -7, 3), color=(0.65, 0.7, 0.85), energy=500, size=5, target=(-0.6, -2.4, 1.5))
    k.light("AREA", (3, -2, 1), color=(1.0, 0.5, 0.2), energy=300, size=3, target=(-0.6, -2.4, 1.5))
    # elephant charging toward camera-left
    el = k.kit("krk_war_elephant", (2.6, 5.5, 0), face=-30, scale=1.4)
    k.tag(el, "elephant")
    # Bhima with trunk overhead
    h = k.hero("arjuna", (-0.6, -2.4, 0), -10, "arms_raised", scale=1.1)
    k.tag(h.rig, "bhima")
    lh, rh = S.hand_pos(h, "L"), S.hand_pos(h, "R")
    mid = S.bone_pos(h, "head", tail=True) + Vector((0, 0, 0.3))
    bark = k.mat_noise("bark", (0.09, 0.05, 0.03), (0.28, 0.17, 0.09), scale=5, rough=0.9, bump=0.8)
    d = Vector((1, 0.15, 0.2)).normalized()
    tr = k.cyl("trunk", 0.28, 6.0, (0, 0, 0), bark, seg=14, r2=0.2)
    tr.location = mid - d * 2.6
    tr.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    T = [tr]
    rnd = random.Random(2)
    for i in range(5):        # broken roots / branches at the ends
        p = mid - d * 2.2 + Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2)))
        q = p + Vector((rnd.uniform(-1.2, -0.3), rnd.uniform(-0.5, 0.5), rnd.uniform(-0.8, 0.6)))
        T.append(k.ribbon(f"root{i}", [p, q], [0.08, 0.01], bark, up=(0, 1, 0)))
    for i in range(4):
        p = mid + d * (2.2 + rnd.uniform(0, 1.5))
        T.append(k.ribbon(f"branch{i}", [p, p + Vector((rnd.uniform(0, 1), rnd.uniform(-0.5, 0.5), rnd.uniform(0.2, 1.0)))],
                          [0.06, 0.01], bark, up=(0, 1, 0)))
    S.tag_all(k, T, "trunk")
    # golden slash arc + embers
    sl = [k.smear((-0.4, -2.8, 2.0), 1.4, 200, 330, width=0.16, color=(1.0, 0.78, 0.3), strength=10, plane_rot=(80, -15, 0)),
          S.embers(k, (0.5, 2, 2.5), (5, 5, 3), n=260, color=(1.0, 0.35, 0.08), strength=25, seed=4, streak=0.18,
                   dirn=(0.4, 0, 1))]
    S.tag_all(k, sl, "slash")
    # dust banks + black smoke columns (cheap solid blobs, no volume)
    dm = k.mat_noise("dustm", (0.45, 0.22, 0.09), (0.75, 0.42, 0.18), scale=0.6, rough=1.0, bump=0.2)
    sm = k.mat_noise("smoke", (0.03, 0.025, 0.025), (0.16, 0.11, 0.08), scale=0.5, rough=1.0, bump=0.3)
    D = []
    for i in range(16):
        D.append(k.sphere(f"dust{i}", rnd.uniform(1.5, 3.5), (rnd.uniform(-14, 14), rnd.uniform(10, 22), rnd.uniform(-0.5, 1.0)),
                          dm, seg=14, scale=(1.6, 1, 0.6)))
    for i in range(7):
        x = rnd.choice((-1, 1)) * rnd.uniform(4, 16)
        for j in range(4):
            D.append(k.sphere(f"smk{i}_{j}", rnd.uniform(2, 3.2) + j * 0.6, (x + j * 0.8, rnd.uniform(20, 32), 2 + j * 3.5),
                              sm, seg=14, scale=(1.2, 1, 0.9)))
    D.append(S.haze(k, "dust_glow", (1, 16, 1.5), 30, 4, cam, (1.0, 0.55, 0.22), 0.8, 1.4))
    S.tag_all(k, D, "dust")
    # distant army silhouettes
    sil = k.mat("armysil", (0.08, 0.04, 0.025), rough=0.9)
    k.tag(S.crowd(k, -14, 14, 15, 19, 40, sil, seed=3, arms="up", name="army"), "army")
    k.camera(cam, (0.0, 3, 3.3), lens=24)
    k.post(mist=(12, 70, (0.75, 0.42, 0.2), 0.3), bloom=0.6, kuwahara=4, contrast=12, saturation=1.15, vignette=0.35)
