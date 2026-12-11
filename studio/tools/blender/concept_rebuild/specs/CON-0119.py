"""CON-0119 Gurukul Training Duel / Bhishma-Parashurama Reed-Field Standoff: Wide / medium-wide two-shot of two
warriors facing off in tall sunlit kash grass. Warm golden-hour sun centered behind the fighters creating glowing rim
edges on muscles, terracotta dhotis, kicked-up golden dust, and translucent cream kash plumes under soft teal sky."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Golden-Hour Kash-Grass Field Warrior Standoff"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Left warrior (rigged hero) in drawn-weapon duel stance facing opponent", src="original_shot_description", tags=["warrior1"], min=0.02, where="left"),
    dict(item="Right warrior facing off in dark backlit silhouette with terracotta accent", src="original_shot_description / palette", tags=["warrior2"], min=0.02, where="right"),
    dict(item="Tall wind-swept kash grass and sunlit cream plumes framing field", src="original_shot_description / vfx_elements", tags=["kash_grass"], min=0.08, where="lower_third"),
    dict(item="Centered golden-hour sun-flare bloom behind the fighters", src="lighting / vfx_elements", tags=["sun_flare"], min=0.02),
    dict(item="Kicked-up golden battlefield dust clouds around feet", src="style vfx_elements", tags=["dust"], min=0.015),
    dict(item="Low-angle horizontal profile standoff keeping horizon low", src="camera_plan / camera_angle", cam=dict(lens_max=45, z_max=1.3, pitch_min=0)),
    dict(item="Backlit golden-amber haze, rim-lit silhouettes, cream kash plumes, soft teal upper sky", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    import random
    import _agent2 as A

    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.2, 0.42, 0.48), horizon=(0.98, 0.68, 0.24), ground=(0.22, 0.14, 0.06), strength=1.15,
                sun_dir=(0.0, 1.0, 0.08), sun_color=(1.0, 0.78, 0.32), sun_glow=4.0, glow_size=0.14)
    k.sun(azimuth=180, elevation=6, color=(1.0, 0.72, 0.26), strength=6.5, angle=2.2)

    k.ground(size=350, c1=(0.22, 0.14, 0.06), c2=(0.36, 0.24, 0.1), scale=0.45, rough=0.92, bump=0.45)

    # Warrior 1 (left): rigged Arjuna facing right (+X) in drawn sword stance
    w1_m = k.mat("w1_umber", (0.14, 0.08, 0.05), rough=0.45, spec=0.6)
    h1 = k.hero("arjuna", (-1.55, 1.4, 0.0), face=90, pose_name="sword_draw", scale=1.0, silhouette=w1_m, tag_name="warrior1")
    sw1, _, _ = A.hold_sword(h1, "R", length=1.1, m=k.mat("blade_m", (0.8, 0.78, 0.72), rough=0.2, metal=0.95), name="duel_sword")
    k.tag(sw1, "warrior1")

    # Warrior 2 (right): kit warrior facing left (-X) in dark backlit umber + terracotta dhoti
    w2_m = k.mat("w2_terracotta", (0.28, 0.08, 0.05), rough=0.5, spec=0.5)
    w2 = k.kit("krk_kaurava_soldier", (1.55, 1.4, 0.0), face=-90, scale=1.0, m=w2_m)
    k.tag(w2, "warrior2")

    # Tall wind-swept kash grass + luminous cream kash plumes (leaving center sightline lower so warriors read cleanly)
    grass_m = k.mat("kash_stalk", (0.52, 0.38, 0.14), rough=0.85)
    plume_m = k.mat("kash_plume", (0.96, 0.9, 0.74), rough=0.6, emit=(1.0, 0.88, 0.58), emit_strength=0.45)
    GR = [
        k.grass((0, 0.5), (14, 8), n=6000, h=(0.45, 1.05), m=grass_m, seed=119, name="reed_bed", lean=0.42),
    ]
    rnd = random.Random(119)
    PL = []
    for i in range(65):
        px = rnd.uniform(-6.5, 6.5)
        py = rnd.uniform(-1.5, 6.5)
        if abs(px) < 2.2 and -0.5 < py < 2.2:
            continue
        ph = rnd.uniform(1.0, 1.65)
        lean_x = rnd.uniform(0.15, 0.45)
        PL.append(k.ribbon(f"plume{i}", [(px, py, 0.1), (px + lean_x * 0.5, py, ph * 0.6), (px + lean_x, py, ph)],
                           [0.015, 0.05, 0.01], plume_m, up=(0, 1, 0)))
    plj = k.join(PL, "kash_plumes")
    GR.append(plj)
    for o in GR:
        k.tag(o, "kash_grass")

    # Centered golden sun-flare bloom behind the fighters
    cam = (0.0, -4.6, 0.92)
    sf = k.halo((0.0, 18.0, 2.3), 3.4, color=(1.0, 0.84, 0.36), strength=14, face_to=cam, rings=2, rays=14, name="sun_flare")
    k.tag(sf, "sun_flare")

    # Kicked-up golden dust clouds around the duelists' feet
    dc = A.solid_clouds((0.0, 1.4, 0.38), (2.4, 0.7, 0.25), n=8, r=(0.45, 0.95), c1=(0.68, 0.45, 0.18),
                        c2=(0.92, 0.72, 0.34), seed=9, emit=0.5, name="duel_dust")
    k.tag(dc, "dust")

    # Warm backlit rim & subtle cool sky bounce on foreground grass
    k.light("SPOT", (0.0, 6.5, 2.2), color=(1.0, 0.74, 0.28), energy=2800, size=0.6, target=(0.0, 1.4, 1.2), spot=50)
    k.light("AREA", (0.0, -3.5, 3.0), color=(0.5, 0.72, 0.78), energy=60, size=3.5, target=(0.0, 1.4, 1.0))

    k.camera(cam, (0.0, 2.0, 1.35), lens=35)
    k.post(mist=(12, 95, (0.85, 0.58, 0.26), 0.42), bloom=0.75, kuwahara=4, saturation=1.1, contrast=10, vignette=0.25)
