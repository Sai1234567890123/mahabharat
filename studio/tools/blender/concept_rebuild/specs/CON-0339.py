"""CON-0339 Colour-script slide: the Indraprastha temple stair (painterly matte keyframe): a monumental low-angle view up
a colossal stepped stair to a citadel of temple spires, warm hazy golden sun behind billowing cloud banks, dusty
olive-teal shadows; Arjuna stands small on the lower landing holding a blazing golden bow, its energy beaming upward."""
TITLE = "Colour script: Arjuna's blazing bow at the foot of the Indraprastha stair"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal stepped temple stair rising away", src="camera / required_assets", tags=["stairs"], min=0.15),
    dict(item="Citadel of stepped temple spires at the top", src="required_assets", tags=["citadel"], min=0.06),
    dict(item="Arjuna small on the landing (scale contrast)", src="story_purpose / shot_scale", tags=["arjuna"], min=0.006),
    dict(item="Blazing golden energy bow and beam", src="vfx / lighting", tags=["bow_glow"], min=0.003),
    dict(item="Billowing monumental clouds", src="vfx", tags=["clouds"], min=0.05),
    dict(item="Monumental low-angle stair approach", src="camera", cam=dict(lens_max=30, z_max=2.0, pitch_min=8)),
    dict(item="Warm hazy golden sunlight; sepia gold, olive-teal, burnt amber, flame orange", src="lighting / palette", visual=True),
    dict(item="Painterly matte-illustration finish", src="style", visual=True),
]
VISUAL = {6: "pass: warm hazy golden sun bloom behind the citadel, sepia-gold steps, olive-teal balustrades and lions, burnt-amber cloud banks",
          7: "partial: kuwahara gives a soft matte-painting finish, but the stair is flat-shaded sepia (low edge detail) and the bow reads as a bright halo above his head more than a drawn weapon"}


def build(k):
    import random
    from mathutils import Vector
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.32, 0.3), horizon=(1.0, 0.72, 0.38), ground=(0.3, 0.25, 0.16), strength=1.3,
                sun_dir=Vector((0.1, 1.0, 0.45)).normalized(), sun_color=(1.0, 0.8, 0.45), sun_glow=8.0, glow_size=0.1)
    k.sun(azimuth=175, elevation=25, color=(1.0, 0.78, 0.45), strength=5.0, angle=2.0)
    k.ground(c1=(0.35, 0.33, 0.2), c2=(0.48, 0.4, 0.26), scale=0.3)
    sand = k.mat_noise("sepia_stone", (0.62, 0.46, 0.28), (0.45, 0.36, 0.22), scale=2, rough=0.85, bump=0.4)
    teal = k.mat_noise("olive_teal_stone", (0.22, 0.28, 0.22), (0.32, 0.36, 0.26), scale=2, rough=0.85)
    S = []
    for i in range(30):
        S.append(k.box(f"step{i}", (22 - i * 0.25, 1.2, 0.6), (0, 6 + i * 1.2, 0.3 + i * 0.6), sand))
    for sx in (-1, 1):
        S.append(k.box(f"balustrade{sx}", (2.5, 38, 3), (sx * 12.2, 24, 9), teal, rot=(26.5, 0, 0)))
        for j in range(5):
            A.lion_statue(k, (sx * 12.2, 8 + j * 7.5, 3.5 + j * 3.75), 0, teal, s=1.3, name=f"lion{sx}{j}")
    for o in S:
        k.tag(o, "stairs")
    T = [k.box("citadel_terrace", (40, 14, 4), (0, 49, 18), sand)]
    for i, (x, h, r) in enumerate(((0, 30, 6), (-11, 22, 4.5), (11, 22, 4.5), (-19, 15, 3.4), (19, 15, 3.4))):
        T.append(k.spire((x, 50 + abs(x) * 0.2, 20), h=h, r=r, m=sand if i else teal, name=f"spire{i}"))
    for o in T:
        k.tag(o, "citadel")
    cl = k.mat("cloud_m", (1.0, 0.82, 0.6), 0.9)
    C = [A.blobs(k, "cloudbank_l", (-45, 90, 30), (25, 10, 12), 18, (7, 13), cl, seed=1),
         A.blobs(k, "cloudbank_r", (45, 95, 34), (25, 10, 12), 18, (7, 13), cl, seed=2),
         A.blobs(k, "cloudbank_c", (0, 120, 62), (40, 10, 10), 16, (9, 15), cl, seed=3)]
    for o in C:
        k.tag(o, "clouds")
    # Arjuna on the lower landing, bow raised, blazing golden energy
    h = k.hero("arjuna", (0, 4.4, 0), face=180, pose_name="arms_raised")
    A.slim(h, 1)
    bpy_head = A.bone_world(h, "head")
    gold = k.emission("bow_energy", (1.0, 0.7, 0.2), 25)
    bw = k.bow((bpy_head.x + 0.0, bpy_head.y, bpy_head.z + 0.6), h=1.8, m=gold, rot=(0, 90, 0), name="glow_bow")
    k.tag(bw, "bow_glow")
    beam = A.beam(k, "bow_beam", (bpy_head.x, bpy_head.y, bpy_head.z + 0.9), (0, 50, 60), 0.08, 0.6, k.glow_falloff("beam_m", (1.0, 0.75, 0.3), 8, 1.5))
    beam.visible_shadow = False
    k.tag(beam, "bow_glow")
    k.halo((bpy_head.x, bpy_head.y - 0.1, bpy_head.z + 0.75), 0.4, color=(1.0, 0.7, 0.25), strength=5, face_to=(0, -4, 0.8), rays=10)
    k.light("POINT", (bpy_head.x, bpy_head.y - 0.6, bpy_head.z + 0.6), (1.0, 0.6, 0.2), 400, 0.5)
    k.camera((0.6, -3.5, 0.7), (0, 30, 11.5), lens=24)
    k.post(mist=(30, 90, (0.95, 0.72, 0.45), 0.4), bloom=0.8, bloom_threshold=0.85, kuwahara=6, contrast=8, saturation=1.05,
           vignette=0.3, tint=(1.0, 0.85, 0.6, 0.12))
