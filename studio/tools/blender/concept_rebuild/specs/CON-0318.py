"""CON-0318 Aarti in dense fog: steep drone down-angle over riverfront ghat steps dissolved in amber pre-dawn fog,
only a straight diagonal line of eight glowing aarti flames (and faint silhouette worshippers) piercing the mist."""
import math
TITLE = "Pre-dawn ghat aarti: a line of flames through amber fog"
CHECKLIST = [
    dict(item="A straight line of 7-9 glowing aarti flames through the mist", src="camera / description", tags=["flames"], min=0.002, where="center"),
    dict(item="Ghat steps nearly dissolved in the fog", src="camera", tags=["ghat"], min=0.2),
    dict(item="Thick volumetric fog over everything", src="lighting / vfx", tags=["fog"], min=0.6),
    dict(item="Worshippers read only as dark silhouettes by the flames", src="style", tags=["crowd"], min=0.001),
    dict(item="Steep high-altitude drone down-angle", src="camera", cam=dict(pitch_max=-35, z_min=20)),
    dict(item="Warm amber/burnt-ochre fog pierced only by pinpoint orange flame blooms", src="lighting", visual=True),
    dict(item="Palette: smoky burnt umber, saffron-amber fog gradient, incandescent orange-gold points", src="palette", visual=True),
]
TARGET_CELL = (3, 6)
VISUAL = {5: "pass: thick amber volumetric fog, a diagonal of eight orange flame points with a warm haze bloom behind the priests; ghat steps, chhatri umbrellas and boats dissolve into the mist",
          6: "partial: burnt-umber corners, saffron-amber fog gradient, orange-gold points; the worshipper silhouettes read only as faint stippling at preview size, fog a touch lighter than the reel's smoky panels"}


def build(k):
    import random
    from mathutils import Vector
    rnd = random.Random(318)
    k.render_setup(samples=20, style="photoreal", exposure=-0.6)
    k.world_sky(zenith=(0.16, 0.07, 0.025), horizon=(0.32, 0.15, 0.05), ground=(0.1, 0.05, 0.02), strength=0.5)
    # ghat: broad stone steps descending toward the river (-Y), each tread with a lip so they read as steps
    stone = k.mat_noise("ghat_stone", (0.09, 0.05, 0.025), (0.24, 0.14, 0.07), scale=1.2, rough=0.9, bump=0.6)
    lip = k.mat("ghat_lip", (0.35, 0.2, 0.09), 0.8)
    parts = []
    for i in range(14):
        y = 14 - i * 2.0; h = 0.5 * (14 - i)
        parts.append(k.box(f"step{i}", (70, 2.0, h), (0, y, h / 2 - 3.0), stone))
        parts.append(k.box(f"lip{i}", (70, 0.12, 0.08), (0, y - 1.0, h - 3.0), lip))
    gh = k.join(parts, "ghat")
    k.tag(gh, "ghat")
    # wooden aarti platforms (chowkis) + ghat umbrellas (chhatris) and a shrine block at the top
    wood = k.mat("chowki", (0.12, 0.06, 0.025), 0.7)
    umb = k.mat("chhatri", (0.2, 0.08, 0.03), 0.8)
    props = []
    for i in range(8):
        x = -12.25 + i * 3.5
        props.append(k.box(f"chowki{i}", (2.2, 1.6, 0.5), (x, 0.0, 0.75), wood))
    for j in range(9):
        x = -26 + j * 6.5 + rnd.uniform(-1, 1); y = 8 + rnd.uniform(0, 3); z = 0.5 * (14 - (14 - y) / 2) - 3
        props.append(k.cyl(f"pole{j}", 0.06, 3.0, (x, y, z + 1.5), umb, seg=6))
        props.append(k.cyl(f"umb{j}", 2.2, 0.9, (x, y, z + 3.2), umb, seg=16, r2=0.05))
    props.append(k.box("shrine", (8, 4, 6), (-18, 13, 6.0), stone))
    props.append(k.cyl("shrine_dome", 3.0, 4.0, (-18, 13, 10.5), stone, seg=16, r2=0.3))
    for o in props:
        k.tag(o, "ghat")
    # river below with moored boats
    water = k.plane("river", 160, 80, (0, -50, -2.9), k.mat("river", (0.03, 0.017, 0.008), 0.12))
    k.tag(water, "ghat")
    for b in range(6):
        bx = -30 + b * 11 + rnd.uniform(-2, 2)
        bt = k.sphere(f"boat{b}", 1.0, (bx, -19 - rnd.uniform(0, 4), -2.8), wood, seg=12, scale=(1.1, 4.2, 0.35))
        bt.rotation_euler.z = math.radians(rnd.uniform(-15, 15))
        k.tag(bt, "ghat")
    # line of 8 aarti flames held up by the priests on the platforms
    flame_m = k.emission("flame", (1.0, 0.32, 0.05), 60.0)
    halo_m = k.glow_falloff("flame_halo", (1.0, 0.3, 0.05), 2.0, 3.0)
    cam = Vector((24.0, -34.0, 34.0))
    lamps = []
    for i in range(8):
        p = Vector((-12.25 + i * 3.5, -0.3, 2.9))
        lamps.append(k.sphere(f"flame{i}", 0.18, p, flame_m, seg=12, scale=(1.3, 1.3, 1.6)))
        k.light("POINT", tuple(p + Vector((0, -0.2, 0.2))), (1.0, 0.4, 0.1), 500, 0.2)
        d = k.disc(f"flame_halo{i}", 0.45, (0, 0, 0), halo_m)
        d.location = p
        d.rotation_euler = (cam - p).to_track_quat("Z", "Y").to_euler()
        d.visible_shadow = False
        lamps.append(d)
    for o in lamps:
        k.tag(o, "flames")
    # priests (one per platform) and seated/standing worshippers on the upper steps: pure silhouettes
    sil = k.silhouette_mat()
    src = k.kit("krk_pandava_archer", (-12.25, 0.3, 1.0), 180, 1.0, m=sil)
    crowd = [src] + [k.instance(src, (-12.25 + i * 3.5, 0.3, 1.0), 180, 1.0) for i in range(1, 8)]
    for r in range(3):
        for c in range(22):
            x = -30 + c * 2.8 + rnd.uniform(-0.8, 0.8); y = 3.0 + r * 2.0 + rnd.uniform(-0.3, 0.3)
            z = 0.5 * (14 - (14 - y) // 2) - 3.0
            crowd.append(k.instance(src, (x, y, z), 180 + rnd.uniform(-25, 25), rnd.uniform(0.85, 1.0)))
    for c in crowd:
        k.tag(c, "crowd")
    # dense amber fog (real scattering of the flame points) + a soft diffuse spot glow in the haze below
    fog = k.volume_box((90, 70, 16), (0, -6, 3), density=0.06, color=(0.95, 0.55, 0.25), anisotropy=0.55,
                       emit=(0.55, 0.22, 0.06), emit_strength=0.012)
    k.tag(fog, "fog")
    k.light("POINT", (0.0, 3.0, 6.0), (1.0, 0.45, 0.12), 8000, 3.0)  # warm glow in the haze behind the priests
    k.sun(azimuth=200, elevation=14, color=(1.0, 0.5, 0.2), strength=0.5)
    k.camera(tuple(cam), (-1.0, -2.0, 0.0), lens=40, roll=8)
    k.post(mist=(30, 70, (0.28, 0.13, 0.05), 0.3), bloom=0.7, bloom_threshold=0.8, vignette=0.5, contrast=10)
