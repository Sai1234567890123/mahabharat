"""CON-0147 Bhima or Ghatotkacha growing to colossal scale / tearing pillars & shattering Kaurava rathas.
Vibrant cel-shaded 2D Indian mythological animation: mountain-sized warrior tearing a huge temple pillar overhead
to sweep Kaurava chariots against blazing sunset orange sky, white-gold sun disc, and golden Lanka palace spires."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Colossal Warrior Tearing Temple Pillar Over Chariots"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Mountain-sized colossal warrior lifting torn pillar overhead", src="original_shot_description / animation_requirements", tags=["colossus"], min=0.10),
    dict(item="Massive torn stone/gold temple pillar gripped across raised hands", src="original_shot_description", tags=["pillar"], min=0.04),
    dict(item="Tiny Kaurava chariots and fleeing soldiers scattered around giant feet", src="original_shot_description / style", tags=["chariots"], min=0.025),
    dict(item="Golden sunset impact shockwaves, kinetic arc, and blinding sun disc", src="style vfx_elements", tags=["impact_fx"], min=0.025),
    dict(item="Golden Lanka / Hastinapur temple spires on the horizon", src="style palette", tags=["palace"], min=0.03),
    dict(item="Monumental low ground-to-sky upward angle", src="camera_angle", cam=dict(lens_max=30, z_max=1.6, pitch_min=10)),
    dict(item="Fiery sunset orange backlight with crisp dark silhouettes and golden palace highlights", src="style lighting / palette", visual=True),
]
VISUAL = {
    6: "pass: fiery orange sunset sky with a white-gold sun disc behind a dark backlit colossus and black chariot/soldier silhouettes, golden highlights on the spires; the colossus is a re-skinned Karna rig and the torn pillar reads as a banded column, not carved temple stone",
}


def build(k):
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.05)
    k.world_sky(zenith=(0.35, 0.1, 0.04), horizon=(1.0, 0.52, 0.12), ground=(0.12, 0.04, 0.02), strength=1.15,
                sun_dir=(0.0, 1.0, 0.16), sun_color=(1.0, 0.85, 0.35), sun_glow=1.2, glow_size=0.012)
    k.sun(azimuth=175, elevation=14, color=(1.0, 0.72, 0.24), strength=5.8, angle=2.5)

    k.ground(size=350, c1=(0.16, 0.07, 0.03), c2=(0.32, 0.14, 0.05), scale=0.45, rough=0.88, bump=0.4)

    # Mountain-sized colossal warrior lifting a torn pillar overhead
    giant_m = k.mat("colossus_bronze", (0.2, 0.1, 0.05), rough=0.45, spec=0.6)
    h = k.hero("karna", (0.0, 3.0, 0.0), face=15, pose_name="mace_lift", scale=6.5, silhouette=giant_m, tag_name="colossus")
    hp_l, _ = A.hand_pos(h, "L")
    hp_r, _ = A.hand_pos(h, "R")
    grip_c = (hp_l + hp_r) * 0.5 + Vector((0.0, 0.0, 0.6))

    # Massive torn temple pillar held horizontally across his overhead grip
    pil_m = k.mat_noise("torn_pillar", (0.45, 0.38, 0.28), (0.68, 0.56, 0.36), scale=0.8, rough=0.72, bump=0.45)
    pl = k.pillar((0, 0, 0), h=16.0, r=0.9, m=pil_m, bands=9, name="torn_pillar")
    pl.location = tuple(grip_c + Vector((-8.0, 0.0, 0.0)))
    pl.rotation_euler = (0.0, math.radians(82), math.radians(10))
    k.tag(pl, "pillar")

    # Tiny shattered Kaurava chariots and fleeing soldiers below
    sil = k.silhouette_mat("kaurava_sil", (0.03, 0.015, 0.01))
    CH = [
        k.kit("krk_chariot_wreck", (-3.4, 2.2, 0.0), face=42, scale=0.5, m=sil),
        k.kit("krk_rank_chariot_red", (3.6, 2.4, 0.0), face=-35, scale=0.5),
        k.kit("krk_rank_chariot", (-5.6, 3.6, 0.0), face=65, scale=0.5),
        k.kit("krk_rank_chariot", (5.8, 3.4, 0.0), face=-70, scale=0.5),
    ]
    CH += k.soldier_line(-7.0, 7.0, 1.8, 18, kind="krk_kaurava_soldier", m=sil, seed=147, scale=0.55, tag_name="chariots")
    for o in CH:
        k.tag(o, "chariots")

    # Golden Lanka / palace spires on the horizon
    pal_gold = k.mat("lanka_gold", (0.92, 0.62, 0.16), rough=0.3, metal=0.85)
    PL = [
        k.spire((-9.5, 18.0, 0.0), h=14.0, r=2.8, m=pal_gold, tiers=8, name="pal_spL"),
        k.spire((9.5, 18.0, 0.0), h=14.0, r=2.8, m=pal_gold, tiers=8, name="pal_spR"),
        k.spire((5.5, 22.0, 0.0), h=11.0, r=2.2, m=pal_gold, tiers=7, name="pal_spM"),
    ]
    for o in PL:
        k.tag(o, "palace")

    # Golden sunset disc, shockwave rings & kinetic slash arc
    cam = (-1.1, -9.2, 1.1)
    FX = [
        k.halo((0.0, 30.0, 8.5), 4.5, color=(1.0, 0.85, 0.35), strength=12, face_to=cam, rings=1, rays=14, name="sun_burst"),
        k.smear(tuple(grip_c), 7.5, 15, 165, width=0.8, color=(1.0, 0.78, 0.24), strength=10, plane_rot=(82, 0, 0), name="sweep_arc"),
    ]
    FX += k.shock_rings((0.0, 3.0, 0.15), [5.0, 8.0], color=(1.0, 0.68, 0.18), strength=14, thick=0.09, name="stomp_ring")
    for o in FX:
        o.visible_shadow = False
        k.tag(o, "impact_fx")

    k.light("AREA", (-1.5, -4.5, 2.5), color=(1.0, 0.55, 0.14), energy=320, size=3.5, target=(0, 4.5, 6.0))
    k.camera(cam, (0.0, 4.5, 6.0), lens=20)
    k.post(mist=(14, 95, (0.85, 0.42, 0.1), 0.38), bloom=0.75, posterize=8, ink=0.9, contrast=12, saturation=1.18, vignette=0.25)
