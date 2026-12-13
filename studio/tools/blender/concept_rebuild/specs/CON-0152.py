"""CON-0152 Bhima vs Duryodhana gada/staff parry choreography & celestial cloud-arena lighting. UE5 photorealistic
real-time 3D action game cinematography: wide symmetrical two-shot of two armored warriors clashing gada/halberd in
a misty celestial cloud arena under cool cerulean sky with blinding white-gold lightning clash bursts."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Celestial Cloud-Arena Gada Clash Two-Shot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Left warrior wielding bronze gada in forward clash stance", src="original_shot_description / style", tags=["warrior1"], min=0.025, where="left"),
    dict(item="Right warrior in pale ice-blue robes blocking with weapon", src="original_shot_description / lighting_plan", tags=["warrior2"], min=0.025, where="right"),
    dict(item="Blinding white-gold lightning burst and sparks at weapon clash", src="style vfx_elements", tags=["clash_fx"], min=0.015),
    dict(item="Misty silver-white celestial clouds framing the sky arena", src="lighting_plan", tags=["clouds"], min=0.08),
    dict(item="Low-angle symmetrical side-profile two-shot standoff", src="camera_plan", cam=dict(lens_max=38, z_max=1.4, pitch_min=0)),
    dict(item="Cool cerulean/slate sky backlight vs antique bronze armor and incandescent white-gold lightning", src="style lighting / palette", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.42, 0.64), horizon=(0.74, 0.84, 0.92), ground=(0.14, 0.22, 0.34), strength=1.1,
                sun_dir=(0.0, 1.0, 0.22), sun_color=(1.0, 0.94, 0.82), sun_glow=2.2, glow_size=0.18)
    k.sun(azimuth=175, elevation=20, color=(0.95, 0.96, 1.0), strength=4.2, angle=2.5)

    # Dark slate-cerulean stone/cloud arena floor (avoids white void floor)
    k.ground(size=300, c1=(0.14, 0.2, 0.3), c2=(0.24, 0.32, 0.44), scale=0.45, rough=0.75, bump=0.35)

    # Left warrior (rigged) with bronze gada
    bronze = k.mat("clash_bronze", (0.58, 0.42, 0.18), rough=0.3, metal=0.88)
    w1 = k.hero("karna", (-1.35, 0.6, 0.0), face=80, pose_name="sword_draw", scale=1.0, tag_name="warrior1")
    hp1, _ = A.hand_pos(w1, "R")
    mc1 = A.mace(hp1, (0.05, 0.45, 1.85), bronze, name="bhima_gada")
    k.tag(mc1, "warrior1")

    # Right warrior in pale ice-blue robes blocking with bronze halberd/gada
    ice_blue = k.mat("ice_blue_robe", (0.48, 0.66, 0.84), rough=0.5, metal=0.35)
    w2 = k.kit("krk_kaurava_soldier", (1.35, 0.6, 0.0), face=-80, scale=1.05, m=ice_blue)
    mc2 = A.mace((0.85, 0.55, 1.15), (-0.05, 0.45, 1.88), bronze, name="dury_gada")
    for o in (w2, mc2):
        k.tag(o, "warrior2")

    # Blinding white-gold clash burst, lightning arcs & sparks at (0, 0.45, 1.86)
    cam = (0.0, -5.4, 1.05)
    spark_em = k.emission("clash_gold", (1.0, 0.92, 0.55), 26.0)
    FX = [
        k.sphere("clash_core", 0.14, (0.0, 0.45, 1.86), spark_em, seg=14),
        k.halo((0.0, 0.45, 1.86), 0.95, color=(1.0, 0.9, 0.48), strength=16, face_to=cam, rings=2, rays=16, name="clash_halo"),
        k.smear((0.0, 0.45, 1.86), 1.1, 25, 165, width=0.18, color=(1.0, 0.92, 0.62), strength=14, plane_rot=(85, 0, 0), name="parry_arc"),
        A.embers((0.0, 0.45, 1.86), (1.8, 0.8, 1.2), n=140, color=(1.0, 0.85, 0.35), strength=24, seed=152, streak=0.14),
    ]
    FX += k.shock_rings((0.0, 0.5, 0.1), [2.0, 3.6], color=(0.75, 0.88, 1.0), strength=8.0, thick=0.05, name="arena_ring")
    for o in FX:
        o.visible_shadow = False
        k.tag(o, "clash_fx")

    # Celestial cloud-arena banks surrounding the fighters
    cl1 = A.solid_clouds((-5.5, 7.5, 2.2), (4.5, 2.5, 1.2), n=10, r=(1.4, 2.8), c1=(0.38, 0.48, 0.62),
                         c2=(0.76, 0.84, 0.92), seed=1, emit=0.55, name="arena_cloudsL")
    cl2 = A.solid_clouds((5.5, 7.5, 2.2), (4.5, 2.5, 1.2), n=10, r=(1.4, 2.8), c1=(0.38, 0.48, 0.62),
                         c2=(0.76, 0.84, 0.92), seed=2, emit=0.55, name="arena_cloudsR")
    for o in (cl1, cl2):
        k.tag(o, "clouds")

    k.light("POINT", (0.0, 0.25, 1.86), color=(1.0, 0.92, 0.58), energy=480, size=0.25)
    k.light("AREA", (0.0, -4.0, 2.5), color=(0.65, 0.8, 1.0), energy=150, size=3.5, target=(0, 0.6, 1.3))

    k.camera(cam, (0.0, 0.8, 1.45), lens=32)
    k.post(mist=(14, 85, (0.58, 0.7, 0.84), 0.38), bloom=0.75, contrast=10, saturation=1.08, vignette=0.22)
