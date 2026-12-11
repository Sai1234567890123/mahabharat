"""CON-0339 Color-script and monumental scale reference for Indraprastha/Hastinapura temple stairs: three figures
ascending colossal stepped stone palace stairs framed by dusty olive-teal spires, towering sunlit clouds, and a
giant golden winged Garuda vimana soaring overhead in warm sepia-gold haze."""
import math
import random

TITLE = "Monumental temple stairs, three ascending pilgrims & flying golden Garuda vimana"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal stepped stone temple-palace stairs and flanking spires", src="description / assets", tags=["temple_stairs"], min=0.22),
    dict(item="Three small figures ascending the central steps for monumental scale", src="description / shot scale", tags=["pilgrims"], min=0.015),
    dict(item="Giant flying golden winged Garuda vimana overhead", src="description / assets", tags=["vimana"], min=0.04, where="top"),
    dict(item="Billowing monumental sunlit cloud banks around the citadel", src="vfx / description", tags=["clouds"], min=0.08),
    dict(item="Monumental low-angle upward stair approach", src="camera", cam=dict(lens_max=35, z_max=2.5, pitch_min=8)),
    dict(item="Warm hazy sepia-gold sunlight against dusty olive-teal stone and burnt amber shadows", src="lighting", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.30, 0.28), horizon=(0.84, 0.64, 0.35), ground=(0.24, 0.19, 0.13),
                strength=1.0, sun_dir=(0.15, 0.92, 0.36), sun_color=(1.0, 0.78, 0.38), sun_glow=0.85, glow_size=0.35)
    k.sun(azimuth=158, elevation=22, color=(1.0, 0.78, 0.42), strength=4.5)

    olive_stone = k.mat_noise("olive_temple", (0.20, 0.23, 0.19), (0.36, 0.35, 0.26), scale=1.2, rough=0.85, bump=0.5)
    amber_stone = k.mat_noise("amber_step", (0.34, 0.26, 0.16), (0.52, 0.40, 0.24), scale=1.6, rough=0.82, bump=0.4)
    gold_m = k.mat("garuda_gold", (0.92, 0.68, 0.20), rough=0.28, metal=0.92, emit=(1.0, 0.65, 0.15), emit_strength=0.45)

    k.ground(260, c1=(0.26, 0.22, 0.15), c2=(0.40, 0.32, 0.20), scale=1.0)

    # Colossal stepped temple stairs rising from y=2 to y=38
    for i in range(28):
        y = 1.5 + i * 1.25
        z = i * 0.48
        w = 12.0 - i * 0.12
        st = k.box(f"stair{i}", (w, 1.35, 0.52), (0.0, y, z + 0.24), amber_stone)
        k.tag(st, "temple_stairs")

    # Stepped flanking balustrades, monumental pillars, and temple spires
    for sx in (-1, 1):
        rail = k.box(f"rail{sx}", (1.8, 36.0, 2.2), (sx * 6.5, 19.0, 7.2), olive_stone, rot=(21, 0, 0))
        k.tag(rail, "temple_stairs")
        for j, (py, pz, ph) in enumerate(((4.0, 1.2, 7.0), (14.0, 5.0, 10.0), (26.0, 10.0, 14.0))):
            sp = k.spire((sx * (8.5 + j * 1.5), py, pz), h=ph, r=2.2 + j * 0.5, m=olive_stone, tiers=7, name=f"t_sp{sx}_{j}")
            k.tag(sp, "temple_stairs")
    citadel = k.spire((0.0, 42.0, 13.0), h=22.0, r=5.2, m=olive_stone, tiers=9, name="citadel_top")
    k.tag(citadel, "temple_stairs")

    # Three pilgrims ascending the colossal stairs (Krishna + 2 Pandava archers)
    kr = k.hero("krishna", (0.0, 6.5, 1.95), 180, "stand", tag_name="pilgrims")
    A.slim(kr, 1)
    for dx, dy, dz in ((-1.15, 5.4, 1.48), (1.2, 5.8, 1.65)):
        p = k.kit("krk_pandava_archer", (dx, dy, dz), 180, scale=0.96)
        k.tag(p, "pilgrims")

    # Giant flying golden Garuda vimana soaring overhead
    vx, vy, vz = 0.6, 26.0, 17.5
    v_parts = [
        k.box("vimana_hull", (2.4, 6.8, 1.4), (vx, vy, vz), gold_m, rot=(10, 0, -6)),
        k.spire((vx, vy + 0.4, vz + 0.7), h=3.8, r=1.2, m=gold_m, tiers=5, name="vimana_shikhara"),
        k.sphere("vimana_prow", 1.1, (vx, vy - 3.6, vz + 0.6), gold_m, seg=14, scale=(0.8, 1.4, 1.0)),
    ]
    for sx in (-1, 1):
        for wi in range(4):
            wing = k.box(f"v_wing{sx}_{wi}", (6.5 - wi * 1.1, 1.6 - wi * 0.2, 0.22),
                         (vx + sx * (4.2 - wi * 0.3), vy + wi * 0.75, vz + 0.6 + wi * 0.35),
                         gold_m, rot=(8, sx * (14 + wi * 4), -sx * (18 + wi * 6)))
            v_parts.append(wing)
    vim = k.join(v_parts, "garuda_vimana")
    k.tag(vim, "vimana")
    k.tag(k.halo((vx, vy, vz + 1.2), 3.2, (1.0, 0.76, 0.30), 8.0, face_to=(-1.5, -8.0, 1.4), rings=1, rays=8, name="vim_halo"), "vimana")

    # Monumental sunlit clouds
    cld_hi = k.mat("cloud_gold", (0.78, 0.58, 0.34), 0.95)
    cld_lo = k.mat("cloud_olive", (0.36, 0.34, 0.28), 0.95)
    k.tag(A.blobs(k, "clouds_l", (-16.0, 32.0, 14.0), (7.0, 6.0, 4.0), 12, (3.2, 5.8), cld_hi, seed=3), "clouds")
    k.tag(A.blobs(k, "clouds_r", (16.0, 34.0, 15.0), (7.0, 6.0, 4.0), 12, (3.2, 5.8), cld_hi, seed=4), "clouds")
    k.tag(A.blobs(k, "clouds_base", (0.0, 36.0, 6.0), (18.0, 5.0, 2.5), 10, (3.0, 5.0), cld_lo, seed=5), "clouds")

    k.light("AREA", (0.0, 20.0, 12.0), (1.0, 0.72, 0.32), 5000, 10.0, target=(0.0, 6.5, 2.5))
    k.camera((-1.5, -8.0, 1.4), (0.0, 24.0, 10.5), lens=26)
    k.post(mist=(15, 72, (0.76, 0.56, 0.32), 0.45), kuwahara=5, bloom=0.5, contrast=10, saturation=1.1, vignette=0.22)
