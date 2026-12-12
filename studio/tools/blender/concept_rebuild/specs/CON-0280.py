"""CON-0280 Rotoscopic crimson-ink Tandava close-up (Ashwatthama's Rudra rage / Shiva Kiratarjuniya): tight symmetrical
portrait on a pitch-black crosshatched deity face with glowing pure-white eyes and vertical third-eye mark over a
blood-crimson and burnt-sienna ink-wash backdrop with geometric flying ember shards."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Crimson-Ink Tandava Close-Up: Shiva Third-Eye & Crosshatched Wash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tight symmetrical meditative deity head and shoulders in dark crosshatched ink", src="original_shot_description / style", tags=["deity"], min=0.14, where="center"),
    dict(item="Glowing pure-white eyes and vertical third-eye mark", src="original_shot_description / style", tags=["third_eye"], min=0.004, where="center"),
    dict(item="Saturated blood-crimson and burnt-sienna crosshatched ink-wash backdrop", src="lighting_plan / style", tags=["backdrop"], min=0.40),
    dict(item="Flying geometric crimson and antique-gold ember particles", src="lighting_plan / style", tags=["embers"], min=0.003),
    dict(item="Tight symmetrical extreme close-up portrait lens", src="original_shot_description / camera_plan", cam=dict(lens_min=55)),
    dict(item="Mood-drenched blood-crimson wash over scratchy black cross-hatched ink shadows and stark white eye cutouts", src="lighting_plan / style", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(280)
    k.render_setup(samples=18, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.22, 0.015, 0.015), horizon=(0.68, 0.05, 0.03), ground=(0.14, 0.01, 0.01), strength=1.0)
    # blood-crimson crosshatched ink-wash backdrop + burnt-sienna radial ripple halo
    bg_ink = a4.ink_hatch_mat("crimson_wash", light_dir=(0.0, -1.0, 0.2), tone=0.22, scale=32.0,
                              paper=(0.76, 0.05, 0.04), ink=(0.02, 0.005, 0.005))
    sienna_ink = a4.ink_hatch_mat("sienna_ring", light_dir=(0.0, -1.0, 0.2), tone=0.35, scale=40.0,
                                  paper=(0.68, 0.28, 0.08), ink=(0.02, 0.005, 0.005))
    shiva_ink = a4.ink_hatch_mat("shiva_silhouette", light_dir=(0.0, -1.0, 0.35), tone=0.72, scale=44.0,
                                 paper=(0.24, 0.02, 0.02), ink=(0.008, 0.004, 0.004))
    h = k.hero("krishna", (0.0, 0.0, 0.0), 0, "mudra", scale=1.0, tag_name="deity", silhouette=shiva_ink)
    face = a4.head_point(h, 0.48)
    bg = [
        k.plane("ink_backdrop", 8.0, 6.0, (0.0, 1.4, face.z), bg_ink, rot=(90, 0, 0)),
        k.torus("aura_ring1", 0.42, 0.018, (0.0, 0.6, face.z + 0.02), sienna_ink, rot=(90, 0, 0), seg=64, minor=6),
        k.torus("aura_ring2", 0.62, 0.014, (0.0, 0.8, face.z + 0.02), sienna_ink, rot=(90, 0, 0), seg=64, minor=6),
    ]
    for o in bg:
        k.tag(o, "backdrop")
    # crescent moon hair ornament & matted lock ridges on the deity
    gold_m = k.mat("antique_gold_orn", (0.9, 0.65, 0.18), rough=0.3, metal=0.9, emit=(0.95, 0.62, 0.14), emit_strength=1.2)
    cres = k.torus("shiva_crescent", 0.075, 0.012, (-0.09, -0.05, face.z + 0.16), gold_m, rot=(70, -25, 0), seg=24, minor=6)
    k.tag(cres, "deity")
    # glowing pure-white eyes, tripundra horizontal lines & vertical third-eye mark
    eye_w = k.emission("white_eye", (1.0, 0.98, 0.95), 14.0)
    third_g = k.emission("third_eye_glow", (1.0, 0.88, 0.35), 18.0)
    eyes = [
        k.sphere("eye_l", 0.022, (-0.036, -0.115, face.z + 0.005), eye_w, seg=12, scale=(1.5, 0.3, 0.42)),
        k.sphere("eye_r", 0.022, (0.036, -0.115, face.z + 0.005), eye_w, seg=12, scale=(1.5, 0.3, 0.42)),
        k.sphere("third_eye", 0.024, (0.0, -0.122, face.z + 0.058), third_g, seg=12, scale=(0.42, 0.3, 1.85)),
        k.box("tripundra_1", (0.085, 0.01, 0.006), (0.0, -0.118, face.z + 0.042), eye_w),
        k.box("tripundra_2", (0.075, 0.01, 0.006), (0.0, -0.118, face.z + 0.074), eye_w),
    ]
    for o in eyes:
        o.visible_shadow = False
        k.tag(o, "third_eye")
    # geometric flying ember shards
    em_gold = k.emission("shard_gold", (1.0, 0.72, 0.2), 10.0)
    em_crim = k.emission("shard_crim", (1.0, 0.18, 0.08), 8.0)
    ems = []
    for i in range(44):
        x = rnd.uniform(-0.65, 0.65)
        y = rnd.uniform(-0.3, 0.7)
        z = face.z + rnd.uniform(-0.35, 0.35)
        if abs(x) < 0.16 and abs(z - face.z) < 0.14:
            continue
        sh = k.box(f"shard{i}", (rnd.uniform(0.01, 0.035), 0.006, rnd.uniform(0.006, 0.018)), (x, y, z),
                   em_gold if i % 3 == 0 else em_crim, rot=(rnd.uniform(-30, 30), rnd.uniform(-45, 45), rnd.uniform(0, 180)))
        sh.visible_shadow = False
        ems.append(sh)
    for o in ems:
        k.tag(o, "embers")
    k.camera((0.0, -1.08, face.z + 0.01), (0.0, 0.0, face.z + 0.01), lens=65)
    k.post(posterize=8, ink=0.95, ink_color=(0.015, 0.005, 0.005), bloom=0.55, bloom_threshold=1.2,
           vignette=0.42, contrast=18, saturation=1.2)
