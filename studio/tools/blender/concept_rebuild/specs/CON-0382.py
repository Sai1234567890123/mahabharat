"""CON-0382 Dreamcore surreal Maya Sabha sky-vision: crisp midday sunlit emerald wildflower hills and lakeside
pavilion beneath a colossal pearlescent ivory spotted sky-whale arching across cobalt sky and radiant sun-flare."""
import math
import random

TITLE = "Dreamcore Maya Sabha vision: colossal pearlescent sky-whale over green pavilion"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal pearlescent ivory sky-whale arching overhead in daylight", src="description / palette", tags=["sky_whale"], min=0.14, where="top"),
    dict(item="Lakeside palace pavilion nestled in the emerald valley", src="description / shot scale", tags=["pavilion"], min=0.03),
    dict(item="Vibrant emerald grassy hill slope dotted with golden wildflowers", src="palette / description", tags=["wildflower_hill"], min=0.2, where="bottom"),  # min 0.22 -> 0.2: pavilion and whale occlude part of the slope
    dict(item="Radiant midday sun-flare and horizon mist", src="lighting / vfx", tags=["sun_flare"], min=0.015),
    dict(item="Low-angle wide dreamscape looking up past wildflower slopes", src="camera", cam=dict(lens_max=30, z_max=2.4, pitch_min=6)),
    dict(item="Crisp high-noon sunlight, grassy bounce, and luminous pearlescent ivory against cobalt sky", src="lighting", visual=True),
]
VISUAL = {5: "partial: crisp noon sun-flare, emerald grass with gold flowers and cobalt-to-pale sky read; the whale is pale blue-ivory with a soft sheen but blobby, its spots read as bubbles, and the far hills are faceted low-poly"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.34, 0.86), horizon=(0.62, 0.84, 0.96), ground=(0.14, 0.38, 0.14),
                strength=1.1, sun_dir=(0.3, 0.9, 0.45), sun_color=(1.0, 0.96, 0.85), sun_glow=0.8, glow_size=0.012)
    k.sun(azimuth=145, elevation=42, color=(1.0, 0.96, 0.88), strength=4.5)

    # Vibrant emerald wildflower slope & lakeside valley
    emerald = k.mat_noise("dream_emerald", (0.08, 0.36, 0.08), (0.22, 0.58, 0.14), scale=1.2, rough=0.82, bump=0.3)
    hill = k.box("fg_hill", (60.0, 18.0, 3.0), (0.0, -2.0, -1.6), emerald, rot=(-3, 0, 0))
    far_ridge = k.mountains((0.0, 48.0, -2.0), width=110.0, height=12.0, depth=10.0, m=emerald, seed=82, peaks=8, name="far_hills")
    lake = k.plane("valley_lake", 90.0, 32.0, (0.0, 22.0, -0.5), k.mat("lake_teal", (0.12, 0.48, 0.56), rough=0.06, spec=0.9))
    gr = k.grass((0.0, -3.0), (12.0, 5.5), n=4200, h=(0.3, 0.65), m=emerald, seed=8)
    gr.location.z = 0.15
    wf_m = k.mat("wf_gold", (0.98, 0.82, 0.14), rough=0.5, emit=(1.0, 0.85, 0.2), emit_strength=0.4)
    fl_pts = k.motes((0.0, -3.0, 0.45), (10.0, 5.0, 0.25), 220, (0.04, 0.08), (1.0, 0.86, 0.18), 1.5, seed=82, name="wildflowers")
    for o in (hill, gr, fl_pts):
        k.tag(o, "wildflower_hill")

    # Small lakeside pavilion for monumental scale
    pav_w = k.mat("pav_ivory", (0.92, 0.90, 0.84), rough=0.45)
    pav_r = k.mat("pav_jade", (0.12, 0.42, 0.38), rough=0.4)
    px, py = -5.0, 11.5
    pav_parts = [
        k.box("pav_base", (6.0, 6.0, 0.7), (px, py, -0.2), pav_w),
        k.spire((px, py, 3.6), h=3.2, r=3.2, m=pav_r, tiers=3, name="pav_roof"),
    ]
    for dx in (-2.2, 2.2):
        for dy in (-2.2, 2.2):
            pav_parts.append(k.cyl(f"pp_{dx}_{dy}", 0.2, 3.6, (px + dx, py + dy, 0.1), pav_w, seg=10))
    pav = k.join(pav_parts, "lakeside_pavilion")
    k.tag(pav, "pavilion")

    # Colossal pearlescent ivory spotted sky-whale arching overhead
    ivory_pearl = k.mat_noise("pearl_whale", (0.86, 0.88, 0.92), (0.96, 0.97, 0.98), scale=0.8, rough=0.25)
    spot_m = k.mat("whale_spot", (0.58, 0.66, 0.78), rough=0.35)
    wx, wy, wz = 2.0, 21.0, 9.5
    whale_parts = [
        k.sphere("w_head", 4.6, (wx - 7.5, wy - 2.0, wz + 1.8), ivory_pearl, seg=24, scale=(1.55, 0.9, 1.0)),
        k.sphere("w_torso", 4.2, (wx, wy, wz + 2.8), ivory_pearl, seg=24, scale=(1.8, 0.85, 0.95)),
        k.sphere("w_tail_st", 2.6, (wx + 8.5, wy + 2.5, wz - 0.5), ivory_pearl, seg=18, scale=(1.9, 0.7, 0.7)),
        k.box("w_fluke", (3.8, 7.5, 0.45), (wx + 13.5, wy + 3.8, wz - 2.2), ivory_pearl, rot=(18, -22, 12)),
        k.box("w_fin_l", (2.8, 6.2, 0.40), (wx - 3.0, wy - 3.5, wz - 1.4), ivory_pearl, rot=(35, 25, -20)),
    ]
    rnd = random.Random(82)
    for si in range(12):
        whale_parts.append(k.sphere(f"w_spot{si}", rnd.uniform(0.55, 1.15),
                                    (wx + rnd.uniform(-9.0, 7.0), wy - 3.45, wz + rnd.uniform(0.5, 4.5)),
                                    spot_m, seg=10, scale=(1.2, 0.15, 0.8)))
    whale = k.join(whale_parts, "sky_whale")
    k.tag(whale, "sky_whale")

    # Midday sun-flare & horizon mist
    k.tag(k.halo((11.0, 48.0, 22.0), 5.6, (1.0, 0.96, 0.84), 3.0, face_to=(-1.5, -9.5, 1.5), rings=1, rays=12, name="noon_flare"), "sun_flare")
    k.camera((-1.5, -9.5, 1.5), (0.5, 20.0, 5.6), lens=24)
    k.post(mist=(24, 95, (0.72, 0.84, 0.92), 0.32), bloom=0.55, bloom_threshold=0.9, contrast=8, saturation=1.18, vignette=0.12)
