"""CON-0129 Painterly Arcane-style shader/lookdev & magical energy FX benchmark for Kurukshetra army clashes.
Large-scale mythic battle ensemble: heroic archer firing star-flare celestial arrow against a towering war elephant
& Kaurava army under sunset amber clouds clashing with cool slate-blue shadows, magenta & cyan energy shockwaves."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Arcane-Style Painterly Mythic Battle and Energy FX"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Heroic warrior drawing bow in foreground-left Arcane painterly rim light", src="style camera_angle", tags=["hero"], min=0.025, where="left"),
    dict(item="Towering war elephant, red chariots, and Kaurava army line", src="original_shot_description / required_assets", tags=["army"], min=0.08),
    dict(item="Electric magenta and cyan shockwave rings, smear arcs, and celestial arrow FX", src="lighting_plan / vfx_elements", tags=["energy_fx"], min=0.02),
    dict(item="Dramatic sunset amber clouds breaking through dark slate storm clouds", src="style art_style", tags=["clouds"], min=0.08),
    dict(item="Low-angle sweeping mythic combat framing", src="camera_plan / camera_angle", cam=dict(lens_max=34, z_max=1.6, pitch_min=2)),
    dict(item="Golden-hour amber rim vs cool slate-blue storm shadows and magenta/cyan energy flashes", src="style lighting / palette", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
}


def build(k):
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="painterly", exposure=0.05)
    k.world_sky(zenith=(0.08, 0.13, 0.24), horizon=(0.95, 0.56, 0.2), ground=(0.08, 0.08, 0.12), strength=1.1,
                sun_dir=(-0.25, 1.0, 0.18), sun_color=(1.0, 0.68, 0.26), sun_glow=2.8, glow_size=0.16)
    k.sun(azimuth=-155, elevation=15, color=(1.0, 0.7, 0.28), strength=5.0, angle=2.5)

    k.ground(size=350, c1=(0.1, 0.11, 0.15), c2=(0.24, 0.18, 0.14), scale=0.45, rough=0.85, bump=0.45)

    # Foreground hero drawing celestial bow toward the war elephant & army
    h = k.hero("arjuna", (-1.35, -0.6, 0.0), face=50, pose_name="bow_full_draw", scale=1.0, tag_name="hero")
    L, _ = A.hand_pos(h, "L")
    R, _ = A.hand_pos(h, "R")
    d = (L - R).normalized()
    yaw = math.degrees(math.atan2(-d.y, -d.x))
    gold = k.mat("arcane_gold", (0.95, 0.72, 0.2), rough=0.28, metal=0.85)
    bw = k.bow(tuple(L), h=1.7, m=gold, rot=(0, 0, yaw), draw=max(0.1, (R - L).length - 0.1), name="gandiva")
    k.tag(bw, "hero")

    # Massive war elephant + Kaurava chariots & army phalanx
    bronze = k.mat("army_bronze", (0.28, 0.2, 0.14), rough=0.45, metal=0.6)
    AR = [
        k.kit("krk_war_elephant", (3.5, 5.8, 0.0), face=-145, scale=1.2, m=bronze),
        k.kit("krk_rank_chariot_red", (-4.8, 9.2, 0.0), face=165, scale=1.05),
        k.kit("krk_rank_chariot", (6.5, 11.5, 0.0), face=200, scale=1.0),
    ]
    AR += k.soldier_line(-14, 14, 11.5, 22, kind="krk_kaurava_soldier", m=bronze, seed=129)
    for o in AR:
        k.tag(o, "army")

    # Electric magenta & cyan spell shockwaves, smear arc, and star-flare arrow
    mag_em = k.emission("fx_magenta", (1.0, 0.16, 0.72), 16.0)
    cyan_em = k.emission("fx_cyan", (0.14, 0.92, 1.0), 16.0)
    FX = [
        k.arrow(tuple(R), tuple(L + d * 0.45), r=0.018, m=cyan_em, head_m=mag_em, name="arcane_arrow"),
        k.halo(tuple(L + d * 0.35), 0.55, color=(0.25, 0.94, 1.0), strength=14, face_to=(-1.8, -5.8, 1.15), rings=1, rays=10, name="arr_flare"),
        k.smear((1.5, 2.8, 1.8), 1.8, -30, 145, width=0.32, color=(1.0, 0.22, 0.78), strength=10, plane_rot=(70, 15, 20), name="mag_arc"),
        k.motes((1.5, 3.0, 1.8), (4.0, 3.0, 1.8), n=160, r=(0.012, 0.032), color=(1.0, 0.76, 0.28), strength=18, seed=129, name="fx_sparks"),
    ]
    FX += k.shock_rings((2.4, 4.2, 0.12), [2.0, 3.4], color=(0.2, 0.9, 1.0), strength=14, thick=0.06, name="cyan_shock")
    FX += k.shock_rings((2.4, 4.2, 0.2), [1.3, 2.7], color=(1.0, 0.2, 0.75), strength=14, thick=0.05, name="mag_shock")
    for o in FX:
        o.visible_shadow = False
        k.tag(o, "energy_fx")

    # Volumetric-look sunset amber & dark slate cloudbanks
    cl1 = A.solid_clouds((-5.0, 20.0, 9.5), (10.0, 3.5, 2.0), n=10, r=(2.4, 4.2), c1=(0.14, 0.18, 0.28),
                         c2=(0.35, 0.32, 0.38), seed=1, emit=0.55, name="slate_clouds")
    cl2 = A.solid_clouds((5.0, 22.0, 8.5), (10.0, 3.5, 2.0), n=10, r=(2.4, 4.2), c1=(0.65, 0.3, 0.14),
                         c2=(0.95, 0.58, 0.22), seed=2, emit=0.65, name="amber_clouds")
    for o in (cl1, cl2):
        k.tag(o, "clouds")

    k.light("POINT", (2.2, 3.8, 2.2), color=(1.0, 0.25, 0.75), energy=550, size=0.5)
    k.light("POINT", tuple(L + d * 0.4), color=(0.2, 0.92, 1.0), energy=320, size=0.3)
    k.light("AREA", (-2.5, -3.5, 2.2), color=(0.38, 0.58, 0.92), energy=120, size=2.5, target=(-1.2, -0.5, 1.2))

    k.camera((-1.8, -5.8, 1.15), (0.8, 4.5, 1.8), lens=28)
    k.post(mist=(14, 90, (0.28, 0.32, 0.42), 0.34), bloom=0.8, kuwahara=5, contrast=11, saturation=1.18, vignette=0.24)
