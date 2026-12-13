"""REF-0328 Kalia-mardana reveal: young cobalt-skinned Krishna (rig) in saffron silk stands playing the flute on the
broad obsidian-scaled head of the serpent Kalia, whose glowing amber slit eyes stare at the lens; more cobra hoods
rear behind in silhouette, golden-hour sun shafts burst through spray mist over the Yamuna. Heroic low backlit
angle. Kalia is a primitive build (no rig)."""
TITLE = "Krishna plays the flute on Kalia's head in golden spray light"
TARGET_CELL = (6, 5)
CHECKLIST = [
    dict(item="Krishna standing on the serpent's head, flute pose", src="end_beats", tags=["krishna"], min=0.02),
    dict(item="Obsidian-scaled Kalia head with glowing amber eyes", src="end_beats / art_style", tags=["kalia"], min=0.15),
    dict(item="Glowing amber slit eyes", src="art_style / palette", tags=["eyes"], min=0.002),
    dict(item="Cobra hoods rising behind", src="middle_beats / end_beats", tags=["hoods"], min=0.04),
    dict(item="Golden sun shafts through spray mist", src="lighting / vfx_elements", tags=["shafts"], min=0.05),
    dict(item="Heroic low-angle backlit reveal", src="camera_angle", cam=dict(z_max=2.0, pitch_min=5)),
    dict(item="Radiant warm golden-hour backlight through spray", src="lighting", visual=True),
    dict(item="Cobalt blue, saffron gold, obsidian black, glowing amber orange", src="palette", visual=True),
]
VISUAL = {6: "pending", 7: "pending"}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.33, 0.3), horizon=(0.95, 0.85, 0.65), ground=(0.1, 0.12, 0.12), strength=1.2)
    water = k.mat("river", (0.05, 0.08, 0.09), rough=0.08, spec=0.8)
    k.tag(k.plane("river", 300, 300, (0, 0, -0.5), water), "water")
    cam = (0.6, -9.0, 1.2)
    rnd = random.Random(2)
    scale = k.mat_noise("scales", (0.005, 0.006, 0.008), (0.06, 0.06, 0.07), scale=30, rough=0.25, metal=0.2, bump=0.9)
    amber = k.emission("amber", (1.0, 0.5, 0.05), 25)
    # central head: broad flattened snout rising from the water, neck going back/down
    K = [k.sphere("head", 2.2, (0, 2, 2.0), scale, seg=32, scale=(1.25, 1.6, 0.6)),
         k.sphere("snout", 1.4, (0, 0.2, 1.75), scale, seg=24, scale=(1.1, 1.0, 0.55)),
         k.cyl("neck", 1.8, 6, (0, 4.5, -0.5), scale, seg=24, r2=1.5, rot=(-35, 0, 0)),
         k.sphere("brow_l", 0.5, (-1.2, 0.9, 2.55), scale, seg=16, scale=(1.2, 0.8, 0.5)),
         k.sphere("brow_r", 0.5, (1.2, 0.9, 2.55), scale, seg=16, scale=(1.2, 0.8, 0.5))]
    S.tag_all(k, K, "kalia")
    E = []
    for sx in (-1, 1):
        E.append(k.sphere(f"eye{sx}", 0.34, (sx * 1.25, 0.55, 2.3), amber, seg=16, scale=(1, 0.6, 0.8)))
        E.append(k.box(f"pupil{sx}", (0.06, 0.05, 0.5), (sx * 1.25, 0.35, 2.3), k.mat("slit", (0, 0, 0), rough=0.3)))
    S.tag_all(k, E, "eyes")
    k.light("POINT", (0, -0.6, 2.3), color=(1.0, 0.5, 0.1), energy=150, size=0.5)
    # Krishna on top of the head
    kr = k.hero("krishna", (0, 2.2, 3.15), 5, "mudra")
    k.tag(kr.rig, "krishna")
    lh, rh = S.hand_pos(kr, "L"), S.hand_pos(kr, "R")
    d = (rh - lh).normalized() if (rh - lh).length > 0.05 else Vector((1, 0, 0))
    fl = k.cyl("flute", 0.018, 0.6, (0, 0, 0), k.mat("flute", (0.7, 0.45, 0.12), rough=0.3, metal=0.4), seg=8)
    fl.location = lh - d * 0.12
    fl.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    k.tag(fl, "krishna")
    # hoods behind (silhouettes)
    H = []
    for i, (x, y, z, s) in enumerate(((-5, 10, 6, 1.4), (5, 11, 6.5, 1.5), (-9, 16, 7, 1.6), (9, 17, 7, 1.6), (0, 18, 9, 2.0))):
        H.append(k.cyl(f"hneck{i}", 0.6 * s, z, (x, y, -0.5), scale, seg=16, r2=0.5 * s))
        H.append(k.sphere(f"hood{i}", 1.6 * s, (x, y, z), scale, seg=20, scale=(1.0, 0.25, 1.3)))
    S.tag_all(k, H, "hoods")
    # golden backlight shafts and spray
    R = k.light_rays((0, 40, 30), (0, 0, 0), n=12, length=45, spread=12, width=(0.4, 2.0), color=(1.0, 0.82, 0.5), strength=0.9, seed=3)
    R.append(S.haze(k, "sunburst", (0, 30, 14), 22, 18, cam, (1.0, 0.85, 0.55), 2.0, 1.4))
    R += [S.haze(k, f"spray{i}", (rnd.uniform(-6, 6), 6 + i * 3, 0.5), 14, 3, cam, (0.95, 0.92, 0.85), 0.8, 1.4) for i in range(3)]
    S.tag_all(k, R, "shafts")
    k.sun(180, 30, color=(1.0, 0.78, 0.45), strength=5.0)
    k.light("AREA", (2, -6, 3), color=(0.55, 0.65, 0.8), energy=400, size=5, target=(0, 2, 3.5))
    k.camera(cam, (0, 2, 4.0), lens=30)
    k.post(mist=(10, 50, (0.8, 0.72, 0.55), 0.45), bloom=0.8, contrast=12, saturation=1.05, vignette=0.4)
