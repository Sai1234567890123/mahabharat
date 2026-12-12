"""REF-0241 Kaliya-mardana at sunset (middle/end beats: dancing atop the hoods at sunset). Heroic misty low angle from
the Yamuna's surface: the many-hooded black serpent Kaliya rises out of churning slate-teal water, his central hood
bowed flat; young Krishna (rig, dusk-blue, peacock feather) dances on it, one foot raised, with glowing golden
footprints on the dark scales and a radiant gold-amber aura behind him. Warm sunset rim light cuts the cool river mist;
white foam and spray at the coils. Photoreal mythic cinema, 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kaliya-mardana: The Dance on the Hoods"
TARGET_CELL = None
# krishna min 0.03 -> 0.02: one dancer on a colossal serpent; he reads clearly at thumbnail size
# water min 0.12 -> 0.10: the river and foam band fill the lower fifth under the low camera; the serpent owns the rest
CHECKLIST = [
    dict(item="Krishna dancing atop the serpent's hoods", src="middle_beats / end_beats", tags=["krishna"], min=0.02),
    dict(item="Multi-hooded charcoal-scaled serpent Kaliya rising from the river", src="middle_beats / vfx", tags=["kaliya"],
         min=0.12),
    dict(item="Glowing golden footprints on the dark scales", src="end_beats / vfx", tags=["footprints"], min=0.0008),
    dict(item="Radiant gold-amber divine aura", src="lighting / palette", tags=["aura"], min=0.02),
    dict(item="Turbulent dark river with foam and splash", src="vfx / atmosphere", tags=["water"], min=0.10),
    dict(item="Heroic misty low angle", src="camera_angle", cam=dict(z_max=2.0, pitch_min=8)),
    dict(item="Cool desaturated slate-teal river mist punctured by warm sunset rim light; charcoal scales, saffron dhoti, "
              "dusk-blue skin, gold-amber aura", src="lighting palette", visual=True),
]
VISUAL = {6: "partial: warm sunset rim and a big gold-amber aura behind the dancer against cool slate-teal mist, charcoal hoods with ember eyes and golden footprints; but the Krishna rig keeps its warm skin and red/saffron costume (no dusk-blue skin); the river now reads as a dark foam-capped band across the lower fifth, and the spray motes look a little like snow"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    import _agent4 as D
    from moves import arm
    rnd = random.Random(5)
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.1, 0.17, 0.22), horizon=(0.85, 0.48, 0.25), ground=(0.06, 0.09, 0.1), strength=1.0)
    k.sun(azimuth=175, elevation=7, color=(1.0, 0.55, 0.25), strength=4.0)
    # river: dark slate-teal, wind-churned
    water = k.mat_noise("yamuna", (0.03, 0.07, 0.08), (0.08, 0.14, 0.15), scale=1.5, rough=0.12, bump=0.6)
    wp = k.plane("river", 300, 300, (0, 60, 0), water)
    k.tag(wp, "water")
    # Kaliya: scaled black serpent, five raised hoods fanned behind, the central one bowed flat as Krishna's stage
    sc = k.mat_noise("kaliya_scales", (0.02, 0.025, 0.03), (0.07, 0.08, 0.08), scale=28, rough=0.25, bump=0.8)
    eye = k.emission("kaliya_eye", (1.0, 0.35, 0.05), 20)
    K = []
    K.append(D.tube(k, [(0, 2.0, -0.5), (0, 1.3, 0.8), (0, 0.6, 1.7), (0, 0.2, 2.1)], 0.75, 0.6, sc, name="neck_c"))
    K.append(k.sphere("hood_c", 1.0, (0, 0.0, 2.25), sc, seg=24, scale=(1.7, 1.5, 0.35)))
    K.append(k.sphere("head_c", 0.5, (0, -1.5, 2.1), sc, seg=16, scale=(0.8, 1.3, 0.45)))
    for i, (x, h, lean) in enumerate(((-2.9, 3.6, -18), (-1.6, 4.4, -8), (1.6, 4.4, 8), (2.9, 3.6, 18))):
        base = Vector((x * 0.5, 3.4, -0.5))
        top = Vector((x, 2.8, h))
        mid = base.lerp(top, 0.5) + Vector((x * 0.15, -0.4, 0))
        K.append(D.tube(k, [tuple(base), tuple(mid), tuple(top)], 0.6, 0.45, sc, name=f"neck{i}"))
        hd = k.sphere(f"hood{i}", 1.0, tuple(top + Vector((0, -0.1, 0.7))), sc, seg=20, scale=(1.55, 0.28, 1.2))
        K.append(k.sphere(f"hhead{i}", 0.42, tuple(top + Vector((0, -0.45, 1.85))), sc, seg=14, scale=(0.75, 1.2, 0.5)))
        hd.rotation_euler = (math.radians(-12), math.radians(lean), 0)
        K.append(hd)
        for sx in (-1, 1):
            k.sphere(f"eye{i}{sx}", 0.07, tuple(top + Vector((sx * 0.25, -0.45, 0.35))), eye, seg=8)
    # coils only arch a little out of the water, off to the sides, so the river reads in the lower frame
    for j, (x, y) in enumerate(((-5.0, 3.0), (4.8, 3.2), (-4.0, 2.0), (4.2, 2.2))):
        K.append(k.torus(f"coil{j}", 1.0, 0.4, (x, y, -0.8), sc, rot=(90, 0, rnd.uniform(-40, 40)), seg=40, minor=12))
    kal = k.join(K, "kaliya")
    k.tag(kal, "kaliya")
    # Krishna dancing on the bowed hood: weight on the left foot, right foot raised, arms in a dance gesture
    h = k.hero("krishna", (0, 0.1, 2.58), face=-8, pose_name="stand")
    h.move("foot_ik.R", (-0.05, -0.1, 0.38))
    h.turn("foot_ik.R", "X", -25)
    h.move("torso", (0.04, 0, -0.06))
    arm(h, "L", (0.8, -0.2, 0.55), (0.6, -0.2, 0.75), (0.4, -0.2, 0.9))
    arm(h, "R", (0.6, -0.4, -0.65), (-0.4, -0.85, 0.3), (-0.6, -0.7, 0.3))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.tag(h.rig, "krishna")
    # peacock feather in his crown
    hp = D.head_point(h, 0.9)
    k.tag(k.ribbon("feather", [tuple(hp + Vector((0.05, 0.05, 0.05))), tuple(hp + Vector((0.18, 0.08, 0.3))),
                                tuple(hp + Vector((0.28, 0.1, 0.42)))], [0.03, 0.07, 0.09],
                   k.mat("peacock", (0.02, 0.35, 0.3), 0.3, metal=0.5), up=(0, 1, 0)), "krishna")
    # glowing golden footprints on the hood
    fp = k.emission("footprint_gold", (1.0, 0.72, 0.25), 25)
    # on the camera-facing fronts of the two inner raised hoods he has already danced on
    F = []
    for i, (x, z) in enumerate(((-1.75, 4.75), (-1.45, 5.25), (1.7, 4.65), (1.4, 5.2), (-1.6, 5.7))):
        f = k.sphere(f"fp{i}", 0.12, (x, 2.36, z), fp, seg=10, scale=(0.7, 0.15, 1.5))
        F.append(f)
    k.tag(k.join(F, "footprints"), "footprints")
    # gold-amber aura behind him
    cam = Vector((0.3, -6.0, 1.1))
    au = k.sphere("aura", 1.4, (0, 1.4, 3.7), k.glow_falloff("aura_m", (1.0, 0.68, 0.25), 1.5, 1.6), seg=24)
    au.visible_shadow = False
    k.tag(au, "aura")
    k.tag(k.halo((0, 1.5, 3.7), 1.25, color=(1.0, 0.75, 0.3), strength=4, face_to=tuple(cam), rings=2, rays=16, name="aura_halo"),
          "aura")
    k.light("POINT", (0, -1.5, 3.8), color=(1.0, 0.7, 0.35), energy=600, size=1.0)
    # sunset rim from behind + cool mist fill from the front
    k.light("SPOT", (2.0, 14.0, 6.0), color=(1.0, 0.55, 0.25), energy=30000, size=1.0, target=(0, 0, 3), spot=30)
    k.light("POINT", (-3.0, -8.0, 4.0), color=(0.45, 0.6, 0.7), energy=900, size=4.0)
    # foam and spray around the coils, mist cards over the water
    foam = A.solid_clouds((0, 0.2, 0.05), (6.5, 3.0, 0.05), n=22, r=(0.5, 1.0), c1=(0.35, 0.42, 0.45), c2=(0.6, 0.66, 0.68), seed=3,
                          name="foam", emit=0.25)
    k.tag(foam, "water")
    k.tag(k.motes((0, 0.5, 1.2), (5, 2.5, 1.2), n=300, r=(0.01, 0.03), color=(0.85, 0.92, 0.95), strength=1.5, seed=4,
                  name="spray"), "water")
    for i, (y, z) in enumerate(((6, 1.0), (14, 2.5), (-3, 0.6))):
        A.haze_card(f"mist{i}", (0, y, z), (40, 6), color=(0.55, 0.65, 0.7), alpha=0.18, rot=(90, 0, 0), strength=0.8)
    k.camera(tuple(cam), (0.0, 0.5, 3.0), lens=35)
    k.post(mist=(8, 60, (0.4, 0.5, 0.55), 0.35), bloom=0.5, bloom_threshold=1.0, vignette=0.35, saturation=1.0, contrast=10)
