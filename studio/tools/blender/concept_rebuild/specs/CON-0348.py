"""CON-0348 Ashwatthama's night raid / Karna Agneyastra midnight duel (dark-fantasy PBR 3D): low-angle
over-the-shoulder behind a tattered-cloak warrior holding a pale-violet glowing greatsword while charging a molten
orange-white fire gauntlet over wet specular stone, as a winged spectral foe descends through icy cyan fog."""
import math
import random

TITLE = "Midnight duel: molten Agneyastra fire gauntlet vs winged foe in cyan fog"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Foreground warrior with billowing tattered cloak and pale-violet greatsword", src="description / palette", tags=["hero"], min=0.06, where="left"),
    dict(item="Molten orange-yellow fire gauntlet glow and rising ember sparks", src="vfx / lighting", tags=["agneyastra"], min=0.025),
    dict(item="Winged spectral adversary hovering high in cyan fog with wind shockwave ring", src="description / camera", tags=["winged_foe"], min=0.02, where="top"),
    dict(item="Wet specular dark stone battlefield arena and ruined pillars", src="art style / description", tags=["arena"], min=0.18, where="bottom"),
    dict(item="Low-angle over-the-shoulder framing keeping flying foe high in negative space", src="camera", cam=dict(lens_max=35, z_max=1.6, pitch_min=8)),
    dict(item="Cold cyan-indigo moonlight and pale violet steel clashing with intense molten orange firelight", src="lighting", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=-0.05)
    k.world_sky(zenith=(0.01, 0.025, 0.06), horizon=(0.04, 0.15, 0.22), ground=(0.01, 0.015, 0.025), strength=0.75)
    k.sun(azimuth=165, elevation=28, color=(0.35, 0.72, 0.95), strength=2.6)

    # Wet specular dark stone battlefield floor & broken perimeter ruins
    wet_stone = k.mat_noise("wet_arena", (0.025, 0.03, 0.04), (0.06, 0.075, 0.095), scale=1.6, rough=0.16, bump=0.35)
    ruin_stone = k.mat_noise("dark_ruin", (0.04, 0.045, 0.06), (0.10, 0.12, 0.14), scale=2.0, rough=0.42, bump=0.45)
    floor = k.plane("wet_arena_floor", 120.0, 120.0, (0.0, 20.0, 0.0), wet_stone)
    k.tag(floor, "arena")
    for px, py, ph in ((-8.0, 8.0, 4.5), (8.5, 10.0, 5.2), (-10.0, 18.0, 6.0), (10.0, 19.0, 5.5)):
        p = k.pillar((px, py, 0.0), h=ph, r=0.55, m=ruin_stone, name=f"ar_pil{px}")
        k.tag(p, "arena")

    # Foreground warrior over-the-shoulder on the left + tattered billowing cloak + pale-violet greatsword
    ka = k.hero("karna", (-0.9, -0.4, 0.0), 165, "sword_draw", tag_name="hero")
    A.slim(ka, 1)
    cloak_m = k.mat("tattered_cloak", (0.03, 0.025, 0.035), rough=0.82)
    cloak = A.drape(k, "hero_cloak", 1.15, 1.45, (-0.75, -0.55, 0.12), 145, cloak_m, folds=5, depth=0.10)
    k.tag(cloak, "hero")

    # Pale-violet glowing greatsword gripped in hero's right hand
    violet_edge = k.mat("violet_steel", (0.45, 0.35, 0.65), rough=0.22, metal=0.9, emit=(0.68, 0.48, 1.0), emit_strength=4.5)
    sw_p = tuple(A.hand(ka, "R"))
    sw = k.sword(sw_p, length=1.35, m=violet_edge, rot=(-35, 25, 155), name="violet_greatsword")
    k.tag(sw, "hero")

    # Molten orange-yellow Agneyastra fire gauntlet charge & lingering fire sparks
    lh = A.hand(ka, "L")
    fire_core = k.halo(lh, 0.58, (1.0, 0.48, 0.08), 16.0, face_to=(-1.6, -2.6, 0.95), rings=2, rays=10, name="gauntlet_fire")
    fire_m = k.emission("fire_wisp", (1.0, 0.56, 0.10), 10.0)
    fire_puffs = A.blobs(k, "gauntlet_flames", tuple(lh), (0.35, 0.30, 0.45), 9, (0.10, 0.22), fire_m, seed=6)
    embers = k.motes((lh[0], lh[1] + 0.4, lh[2] + 0.4), (1.4, 1.2, 1.3), 90, (0.015, 0.04), (1.0, 0.62, 0.12), 14.0, seed=9, name="fire_embers")
    for o in (fire_core, fire_puffs, embers):
        k.tag(o, "agneyastra")
    k.light("POINT", tuple(lh), (1.0, 0.48, 0.08), 950, 0.45)

    # Winged spectral foe high in the upper-right icy cyan fog negative space + circular wind shockwave
    fx, fy, fz = 1.6, 11.5, 5.4
    foe_m = k.mat("spectral_foe", (0.05, 0.08, 0.12), rough=0.35, metal=0.75, emit=(0.25, 0.72, 0.90), emit_strength=0.45)
    boss = k.kit("krk_kaurava_soldier_b", (fx, fy, fz), -20, scale=1.18, m=foe_m)
    k.tag(boss, "winged_foe")
    for sx in (-1, 1):
        for wi in range(3):
            wing = k.box(f"boss_wing{sx}_{wi}", (2.4 - wi * 0.4, 0.10, 0.75 - wi * 0.15),
                         (fx + sx * (1.2 + wi * 0.25), fy + 0.35, fz + 1.45 - wi * 0.25),
                         foe_m, rot=(15, sx * (22 + wi * 12), -sx * 18))
            k.tag(wing, "winged_foe")
    for sr in k.shock_rings((fx, fy, fz - 0.3), [2.2, 3.2], color=(0.35, 0.88, 1.0), strength=9.0, thick=0.05, name="wind_ring"):
        k.tag(sr, "winged_foe")

    # Cold cyan moonlight fog rim behind the flying boss
    k.light("AREA", (fx, fy + 6.0, fz + 3.0), (0.30, 0.85, 1.0), 5000, 6.0, target=(fx, fy, fz))
    k.light("AREA", (-3.5, -1.0, 3.5), (0.28, 0.62, 0.95), 400, 3.0, target=(-0.9, -0.4, 1.2))

    k.camera((-1.6, -2.6, 0.95), (0.4, 10.0, 4.4), lens=28)
    k.post(mist=(6, 36, (0.04, 0.18, 0.25), 0.55), bloom=0.70, bloom_threshold=0.9, contrast=12, saturation=1.15, vignette=0.35)
