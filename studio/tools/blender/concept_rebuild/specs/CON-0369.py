"""CON-0369 Rangabhoomi Tournament spectacle (stylized 2.5D/3D cel-shaded anime): warm sandy limestone and terracotta
tiered colosseum packed with spectators under an azure sky, blinding sunlit archway gate bursting with golden sun
shafts, champion warrior & chariot charging through vivid yellow-orange cel flame plumes and drifting petals."""
import math
import random

TITLE = "Rangabhoomi colosseum: blinding sun gate, packed stands & cel flame burst"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Champion hero and war chariot bursting forward into the arena", src="description / animation", tags=["champion"], min=0.05),
    dict(item="Tiered sandy limestone and terracotta colosseum arena walls", src="required_assets / palette", tags=["colosseum"], min=0.25),
    dict(item="Packed silhouetted spectator crowd lining the colosseum tiers", src="description", tags=["crowd"], min=0.05),
    dict(item="Blinding sunlit archway tunnel gate at the arena entrance", src="description / vfx", tags=["sun_gate"], min=0.04),
    dict(item="Vivid yellow-orange cel flame plumes around the champion", src="vfx / palette", tags=["flame_fx"], min=0.02),
    dict(item="Drifting arena petals and confetti in the sunlight", src="vfx", tags=["petals"], min=0.004),
    dict(item="Elevated arena establishing angle looking down across the colosseum", src="camera", cam=dict(lens_max=32, z_min=2.5, z_max=6.0, pitch_max=0)),
    dict(item="Crisp azure sky daylight with sharp cel shadows, warm limestone, terracotta, and bright flame orange", src="lighting", visual=True),
]
VISUAL = {7: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.14, 0.48, 0.90), horizon=(0.68, 0.84, 0.95), ground=(0.55, 0.44, 0.28), strength=1.05)
    k.sun(azimuth=150, elevation=34, color=(1.0, 0.94, 0.80), strength=4.2)

    sand_floor = k.mat_noise("arena_sand", (0.62, 0.48, 0.30), (0.78, 0.62, 0.40), scale=1.4, rough=0.9)
    limestone = k.mat_noise("col_lime", (0.58, 0.46, 0.32), (0.76, 0.62, 0.44), scale=1.8, rough=0.82)
    terra = k.mat_noise("col_terra", (0.52, 0.22, 0.14), (0.68, 0.32, 0.20), scale=2.0, rough=0.8)

    # Sunlit sandy colosseum floor
    arena_fl = k.plane("arena_floor", 90.0, 90.0, (0.0, 12.0, 0.0), sand_floor)
    k.tag(arena_fl, "colosseum")

    # Curved tiered limestone & terracotta colosseum stadium arc behind & flanking
    rnd = random.Random(69)
    for ti in range(4):
        rad = 18.0 + ti * 2.6
        zh = 1.6 + ti * 1.9
        m = terra if ti % 2 == 1 else limestone
        for ai in range(17):
            ang = math.radians(-78 + ai * 9.75)
            if abs(ang) < math.radians(12) and ti < 2:
                continue  # leave central tunnel gate open!
            x = math.sin(ang) * rad
            y = 4.0 + math.cos(ang) * rad
            blk = k.box(f"tier{ti}_{ai}", (3.6, 2.8, zh), (x, y, zh * 0.5), m, rot=(0, 0, -math.degrees(ang)))
            k.tag(blk, "colosseum")
            if ti in (1, 2) and ai % 2 == 0:
                sp = k.kit("krk_pandava_archer", (x * 0.96, y - 0.6, zh), 180 - math.degrees(ang), scale=0.85,
                           m=k.silhouette_mat("crowd_sil", (0.08, 0.05, 0.05)))
                k.tag(sp, "crowd")
    # Packed crowd banners along upper rim
    for ai in range(9):
        ang = math.radians(-64 + ai * 16)
        bx = math.sin(ang) * 23.0
        by = 4.0 + math.cos(ang) * 23.0
        ban = k.kit("krk_ape_banner", (bx, by, 5.5), 180, scale=0.95)
        k.tag(ban, "crowd")

    # Blinding sunlit archway tunnel gate in back center
    gate_arch = k.arch((-3.8, 21.0, 0.0), (3.8, 21.0, 0.0), 6.2, 1.1, limestone, name="ranga_gate", pointed=0.6)
    gate_glow = k.plane("gate_bloom", 6.2, 6.2, (0.0, 21.8, 3.0), k.emission("gate_sun", (1.0, 0.94, 0.72), 14.0), rot=(90, 0, 0))
    k.tag(gate_arch, "sun_gate")
    k.tag(gate_glow, "sun_gate")
    for r in k.light_rays((0.0, 21.5, 4.5), (0.0, 4.0, 0.5), n=8, length=20, spread=12, width=(0.5, 1.4),
                          color=(1.0, 0.92, 0.68), strength=2.6, seed=6):
        k.tag(r, "sun_gate")

    # Champion hero & war chariot bursting forward into the arena
    chariot = k.kit("krk_rank_chariot", (1.2, 6.5, 0.0), 15, scale=1.05)
    k.tag(chariot, "champion")
    champ = k.hero("karna", (-0.8, 2.2, 0.0), -18, "sword_draw", tag_name="champion")
    A.slim(champ, 1)

    # Vivid yellow-orange cel flame plumes & drifting crimson/gold arena petals
    fl_o = k.emission("cel_flame_o", (1.0, 0.36, 0.04), 8.0)
    fl_y = k.emission("cel_flame_y", (1.0, 0.78, 0.12), 10.0)
    k.tag(A.blobs(k, "flame_l", (-2.2, 3.0, 0.8), (1.0, 1.2, 0.9), 8, (0.35, 0.75), fl_o, seed=1), "flame_fx")
    k.tag(A.blobs(k, "flame_r", (2.6, 4.2, 0.9), (1.0, 1.2, 0.9), 8, (0.35, 0.75), fl_y, seed=2), "flame_fx")

    pet_m = k.emission("arena_petals", (0.98, 0.32, 0.42), 2.5)
    k.tag(k.motes((0.0, 4.0, 3.5), (6.5, 5.5, 2.8), 110, (0.03, 0.065), (1.0, 0.45, 0.45), 3.0, seed=69, name="petals"), "petals")

    k.light("AREA", (-4.0, -3.0, 8.0), (1.0, 0.92, 0.78), 2200, 6.0, target=(0.0, 4.0, 1.5))
    k.camera((-2.5, -10.5, 4.2), (0.0, 8.0, 2.2), lens=26)
    k.post(mist=(20, 75, (0.76, 0.78, 0.82), 0.25), bloom=0.60, bloom_threshold=0.9, posterize=9, ink=0.85, contrast=10,
           saturation=1.15, vignette=0.15)
