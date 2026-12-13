"""CON-0312 Nocturnal Shiva temple invocation (Ashwatthama / Arjuna Shiva penance): low-angle rear-three-quarter
heroic silhouette of a scarred warrior holding his bow low before a colossal multi-tiered carved temple shrine &
giant deity face ringed by flickering amber-orange torch braziers and smoky sanctum shadows."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Nocturnal Shiva Shrine: Rear Warrior Silhouette Before Torch-Lit Temple"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Full-body rear warrior silhouette facing the temple shrine", src="original_shot_description / story_purpose", tags=["warrior"], min=0.05),
    dict(item="Curved bow held low at the warrior's side", src="story_purpose / required_assets", tags=["bow"], min=0.004),
    dict(item="Colossal multi-tiered carved temple shrine and deity relief face", src="original_shot_description", tags=["shrine"], min=0.22, where="upper_half"),
    dict(item="Flickering amber-orange torch braziers ringing the shrine steps", src="lighting_plan", tags=["torches"], min=0.008),
    dict(item="Dark weathered temple courtyard ground", src="lighting_plan", tags=["ground"], min=0.08),
    dict(item="Low-angle rear-three-quarter heroic stance looking up at the shrine", src="camera_plan", cam=dict(z_max=1.4, pitch_min=8)),
    dict(item="Fiery amber-orange torch rim highlights on shoulders against scorched umber sandstone and charcoal sanctum smoke", src="lighting_plan", visual=True),
]
VISUAL = {6: "partial: amber torch glow rings the steps and the shrine reads scorched umber with a charcoal sanctum; the rear warrior is a black silhouette with only a faint orange rim on the shoulders, and there is no visible smoke"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(312)
    k.render_setup(samples=20, style="painterly", exposure=0.05)
    k.world_sky(zenith=(0.02, 0.015, 0.02), horizon=(0.12, 0.055, 0.025), ground=(0.02, 0.015, 0.01), strength=0.9)
    k.ground(size=200, c1=(0.04, 0.028, 0.02), c2=(0.1, 0.07, 0.045), scale=0.45, bump=0.6)
    # colossal multi-tiered carved stone temple shrine & giant deity relief face
    sand_m = k.mat_noise("scorched_sandstone", (0.14, 0.085, 0.05), (0.28, 0.17, 0.1), scale=0.6, rough=0.82, bump=0.7)
    dark_vault = k.mat("sanctum_dark", (0.012, 0.01, 0.012), rough=0.95)
    shr = [
        k.box("shrine_base", (18.0, 8.0, 2.2), (0, 18.0, 1.1), sand_m),
        k.box("shrine_steps", (8.0, 4.0, 1.2), (0, 13.5, 0.6), sand_m),
        k.box("sanctum_vault", (5.5, 4.0, 6.2), (0, 17.5, 4.8), dark_vault),
        a4.pyramid_roof(k, (0.0, 19.0, 8.0), base=13.5, h=14.0, tiers=9, m=sand_m, name="shrine_roof"),
        k.spire((-7.2, 16.5, 2.2), h=13.5, r=2.4, m=sand_m, tiers=7, name="shrine_wing_l"),
        k.spire((7.2, 16.5, 2.2), h=13.5, r=2.4, m=sand_m, tiers=7, name="shrine_wing_r"),
        # colossal carved Shiva / deity relief face above the sanctum doorway
        k.sphere("deity_relief", 2.2, (0.0, 15.4, 7.2), sand_m, seg=24, scale=(0.95, 0.55, 1.18)),
        k.cyl("deity_jatamukut", 1.4, 2.6, (0.0, 15.4, 9.2), sand_m, seg=14, r2=0.4),
    ]
    for o in shr:
        k.tag(o, "shrine")
    # flickering amber-orange torch braziers ringing the shrine perimeter
    flame_m = k.emission("torch_flame", (1.0, 0.46, 0.06), 14.0)
    iron_m = k.mat("brazier_iron", (0.05, 0.04, 0.04), rough=0.5, metal=0.8)
    tor = []
    for i, (tx, ty, tz) in enumerate([(-4.6, 10.8, 0.0), (4.6, 10.8, 0.0), (-5.8, 14.5, 2.2), (5.8, 14.5, 2.2), (-8.5, 12.8, 0.0), (8.5, 12.8, 0.0), (-2.2, 6.5, 0.0), (2.6, 7.0, 0.0)]):
        tor.append(k.cyl(f"t_stand{i}", 0.22, 1.25, (tx, ty, tz), iron_m, seg=10, r2=0.35))
        tor.append(k.cyl(f"t_flame{i}", 0.26, 0.85, (tx, ty, tz + 1.25), flame_m, seg=10, r2=0.02))
        L = k.light("POINT", (tx, ty, tz + 1.9), color=(1.0, 0.48, 0.1), energy=1400, size=0.45)
        L.visible_camera = False
    for o in tor:
        k.tag(o, "torches")
    # full-body rear warrior silhouette in foreground facing the shrine (+Y) holding bow low
    k.hero("arjuna", (-0.65, 1.2, 0.0), 165, "stand", scale=1.06, tag_name="warrior")
    bow_m = k.mat("dark_bow", (0.12, 0.08, 0.04), rough=0.4, metal=0.7)
    bw = k.bow((-0.15, 1.15, 0.88), h=1.9, m=bow_m, rot=(25, 18, 165), string_m=bow_m, name="low_gandiva")
    k.tag(bw, "bow")
    # fierce orange rim on the warrior's back and shoulders from braziers ahead of him (hidden from camera)
    for lx, lz, e in [(1.4, 2.2, 260), (-1.9, 1.8, 200)]:
        L = k.light("SPOT", (lx, 3.6, lz), color=(1.0, 0.45, 0.1), energy=e, size=0.3, target=(-0.65, 1.2, 1.4), spot=40)
        L.visible_camera = False
    k.camera((-1.3, -2.7, 0.6), (0.0, 16.0, 3.6), lens=26)
    k.post(kuwahara=4, mist=(10, 58, (0.14, 0.07, 0.04), 0.58), bloom=0.65, bloom_threshold=1.0,
           vignette=0.38, contrast=12, saturation=1.12)
