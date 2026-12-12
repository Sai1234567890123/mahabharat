"""REF-0403 (reel, end beats 067-100) as a Mahabharata frame: Kaliya-mardana in a polluted Yamuna under storm clouds.
Blue Krishna (rig, whole texture hue-shifted blue) stands on the central hood of the towering five-hooded Kaliya,
playing the flute; golden energy veins spread across the charcoal hoods as the serpent calms. Murky olive-teal water
carries floating bottle debris and foam; a break in the grey-green storm sky throws a warm golden rim light from behind.
Extreme low angle looking up from the water. Kaliya from primitives (no serpent rig), 9:16."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kaliya-mardana in the polluted Yamuna"
TARGET_CELL = None
# krishna min 0.012 (not 0.015): he reads clearly atop the hood at thumbnail size
CHECKLIST = [
    dict(item="Blue Krishna playing the flute atop the central hood", src="end_beats / mahabharata_application",
         tags=["krishna"], min=0.012, where="center"),
    dict(item="Towering five-headed Kaliya with charcoal scales", src="end_beats / art_style", tags=["kaliya"], min=0.1),
    dict(item="Glowing golden energy veins across the scales", src="end_beats / vfx_elements", tags=["veins"],
         min=0.002),
    dict(item="Murky olive-teal river water", src="art_style / palette", tags=["water"], min=0.06, where="bottom"),
    dict(item="Floating bottle and trash debris", src="art_style / vfx_elements", tags=["debris"], min=0.0015),
    dict(item="Grey-green storm clouds overhead", src="end_beats / lighting", tags=["clouds"], min=0.04, where="top"),
    dict(item="Extreme low angle looking up at the towering serpent", src="camera_angle",
         cam=dict(z_max=1.5, pitch_min=8)),
    dict(item="Polluted grey-green haze turning to warm golden rim light; olive-grey, teal, charcoal, saffron, slate-blue",
         src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: grey-green overcast haze, murky teal water, charcoal hoods with gold veins and a pale break behind "
               "read, but the golden rim is weak, storm clouds are heavy dark blobs, and the whole-texture hue shift "
               "turns Krishna and his dhoti violet-blue (no saffron); primitive Kaliya reads toy-like, not photoreal"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent3 as A
    rnd = random.Random(403)
    GOLD = (1.0, 0.68, 0.28)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.09, 0.11, 0.1), horizon=(0.5, 0.52, 0.4), ground=(0.03, 0.04, 0.03), strength=1.6,
                sun_dir=(0, 1, 0.1), sun_color=(1.0, 0.72, 0.38), sun_glow=1.2, glow_size=0.01)
    k.sun(azimuth=180, elevation=10, color=(1.0, 0.7, 0.38), strength=2.5)
    k.sun(azimuth=-20, elevation=50, color=(0.75, 0.82, 0.75), strength=0.6, angle=20)
    water = k.mat_noise("yamuna_murky", (0.025, 0.045, 0.035), (0.07, 0.09, 0.06), scale=1.5, rough=0.18, bump=0.3)
    k.tag(k.plane("water", 400, 400, (0, 100, 0), water), "water")
    # storm clouds: solid flattened grey-green blobs, a warm break low behind Kaliya
    cl1 = k.mat_noise("storm_dark", (0.12, 0.14, 0.12), (0.3, 0.33, 0.28), scale=0.08, rough=1.0, bump=0.2)
    C = []
    for i in range(16):
        x = rnd.uniform(-60, 60)
        if abs(x) < 14 and i % 3:
            x += 30 if x > 0 else -30
        C.append(k.sphere(f"storm{i}", rnd.uniform(12, 22), (x, rnd.uniform(70, 120), rnd.uniform(45, 85)), cl1, seg=20,
                          scale=(1.6, 1.0, 0.45)))
    for o in C:
        o.visible_shadow = False
        k.tag(o, "clouds")
    k.tag(A.cloud_cards(k, (0, 130, 14), (40, 8, 4), 6, r=(8, 16), c1=(0.9, 0.5, 0.2), c2=(1.0, 0.72, 0.38),
                        strength=0.5, seed=4, squash=0.25)[0], "clouds")

    scale = k.mat_noise("kaliya_scales", (0.03, 0.034, 0.034), (0.09, 0.1, 0.095), scale=24, rough=0.3, bump=0.7)
    belly = k.mat_noise("kaliya_belly", (0.18, 0.16, 0.1), (0.3, 0.27, 0.16), scale=10, rough=0.4, bump=0.3)
    eye_m = k.emission("kaliya_eye", (1.0, 0.6, 0.15), 6.0)
    vein_m = k.emission("vein_gold", (1.0, 0.7, 0.2), 2.5)
    cam = Vector((0, -7.0, 1.3))
    hoods = [(0, 0.0, 2.7, 0.6), (-1.35, 0.4, 2.25, 0.48), (1.35, 0.4, 2.25, 0.48), (-2.5, 0.9, 1.75, 0.42),
             (2.5, 0.9, 1.75, 0.42)]
    tops = []
    for i, (x, y, z, r) in enumerate(hoods):
        base = Vector((x * 0.6, y + 1.2, -0.5))
        top = Vector((x, y, z))
        body, eyes = A.naga_hood(k, base, top, r, scale, belly, eye_m, face_to=tuple(cam), name=f"hood{i}", seed=i)
        k.tag(body, "kaliya")
        k.tag(eyes, "kaliya")
        tops.append((top, r))
        # golden veins radiating over the hood fan, just proud of its front surface
        fwd = (cam - top); fwd.z = 0; fwd = fwd.normalized()
        side = fwd.cross(Vector((0, 0, 1))).normalized()
        c = top + Vector((0, 0, r * 1.3)) - fwd * r * 0.3 + fwd * (r * 0.33)
        for j in range(7):
            a = math.radians(-160 + j * 50 + rnd.uniform(-12, 12))
            pts = []
            for t in range(5):
                f = 0.25 + t * 0.17
                ang = a + rnd.uniform(-0.25, 0.25)
                pts.append(c + side * math.cos(ang) * r * 1.7 * f + Vector((0, 0, math.sin(ang) * r * 2.0 * f)))
            k.tag(A.streak(k, f"vein{i}_{j}", pts, [r * 0.07, r * 0.06, r * 0.05, r * 0.04, r * 0.02], vein_m, tuple(cam)),
                  "veins")
    for j in range(3):   # coils looping out of the water behind
        x0 = rnd.uniform(-4, 4)
        pts = [Vector((x0 + math.cos(t) * 1.6, 3.5 + j * 1.5 + math.sin(t) * 0.4, math.sin(t) * 1.2 - 0.3))
               for t in [i * math.pi / 6 for i in range(7)]]
        k.tag(A.serpent_neck(k, pts, [0.5] * len(pts), scale, name=f"coil{j}"), "kaliya")

    t0, r0 = tops[0]
    stand_z = t0.z + r0 * 3.1
    h = k.hero("krishna", (0, t0.y - r0 * 0.75, stand_z), face=0, pose_name="stand", tag_name="krishna", scale=1.1)
    A.flute_pose(h)
    A.tint_hero(h, (0.12, 0.3, 0.95), fac=0.6)
    bpy.context.view_layer.update()
    fl = A.flute(k, h, k.mat("flute_m", (0.6, 0.42, 0.15), 0.4))
    if fl:
        k.tag(fl, "krishna")
    hd = A.bone_pt(h, ["head"], "tail")
    if hd is not None:
        k.tag(A.peacock_feather(k, hd + Vector((0.03, 0.02, -0.02)), h=0.3), "krishna")
    k.light("SPOT", (2.0, -5, stand_z + 1.5), color=(0.85, 0.9, 1.0), energy=500, size=0.6,
            target=(0, t0.y, stand_z + 1.0), spot=18, blend=0.4)
    k.light("POINT", (0, 2.5, stand_z + 2.2), color=GOLD, energy=1800, size=0.5)   # golden rim from behind

    # floating bottles / trash and foam on the murky water
    bot = [k.mat("bottle_clear", (0.7, 0.78, 0.72), 0.15), k.mat("bottle_green", (0.15, 0.35, 0.2), 0.2),
           k.mat("bottle_blue", (0.3, 0.45, 0.6), 0.2), k.mat("trash_white", (0.75, 0.74, 0.7), 0.6)]
    D = []
    for i in range(34):
        p = Vector((rnd.uniform(-3.5, 3.5), rnd.uniform(-6.5, 1.5), 0.04))
        if i % 4 == 3:
            D.append(k.box(f"trash{i}", (rnd.uniform(0.15, 0.35), rnd.uniform(0.1, 0.25), 0.03), tuple(p), bot[3],
                           rot=(rnd.uniform(-10, 10), rnd.uniform(-10, 10), rnd.uniform(0, 180))))
            continue
        o = k.cyl(f"bottle{i}", 0.045, 0.24, (0, 0, 0), bot[i % 3], seg=12)
        neck = k.cyl(f"bneck{i}", 0.018, 0.07, (0, 0, 0.24), bot[i % 3], seg=8)
        b = k.join([o, neck], f"bottlej{i}")
        b.location = p
        b.rotation_euler = (math.radians(90 + rnd.uniform(-15, 15)), 0, math.radians(rnd.uniform(0, 180)))
        D.append(b)
    for o in D:
        k.tag(o, "debris")
    foam = k.mat("foam_dirty", (0.5, 0.52, 0.45), 0.7)
    for i, (top, r) in enumerate(tops):
        bx = top.x * 0.6
        k.tag(k.torus(f"foam{i}", r * 2.0, r * 0.3, (bx, top.y + 1.2, 0.02), foam, scale=(1.3, 0.7, 0.3)), "kaliya")
    k.light("AREA", (0, -13, 3.0), color=(0.78, 0.84, 0.8), energy=2500, size=6, target=(0, 0, 2.5))   # slate fill from behind camera
    k.camera(tuple(cam), (0, 0.5, 3.0), lens=32)
    k.post(mist=(25, 160, (0.45, 0.48, 0.4), 0.3), bloom=0.35, bloom_threshold=1.0, vignette=0.3, saturation=1.0,
           contrast=10)
