"""CON-0181 Medium-full battle shot: crowned warrior planted center-right knocking armored enemy back through smoke."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Crowned Warrior Knockback Battle Shot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crowned warrior planted in wide power stance center-right", src="description / animation", tags=["warrior"], min=0.035, where="right"),
    dict(item="Armored enemy general with shield blasted backward upper-left", src="description / camera", tags=["enemy"], min=0.01, where="left"),
    dict(item="Dark war-smoke plumes and fiery impact arc across horizon", src="story_purpose / lighting", tags=["smoke"], min=0.03),
    dict(item="Glowing battlefield embers rising from fiery horizon", src="lighting / vfx", tags=["embers"], min=0.001),
    dict(item="Low eye-level wide action framing", src="camera", cam=dict(z_max=1.5)),
    dict(item="Warm amber firelight rising from below rim-lighting gold against slate-blue storm sky", src="lighting", visual=True),
    dict(item="Stylized semi-painterly 3D mythic battle aesthetic", src="style", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(14)
    k.render_setup(samples=20, style="painterly", exposure=-0.1)
    k.world_sky(zenith=(0.05, 0.09, 0.17), horizon=(0.55, 0.24, 0.07), ground=(0.05, 0.03, 0.02),
                strength=0.85, sun_dir=(0, 1, 0.08), sun_color=(1.0, 0.5, 0.15), sun_glow=1.4, glow_size=0.25)

    # Scorched battlefield & distant silhouetted skirmishes
    k.ground(size=240, c1=(0.06, 0.045, 0.035), c2=(0.15, 0.09, 0.05), scale=1.2, rough=0.95, bump=0.5)
    sil = k.silhouette_mat("skirmish_sil", (0.03, 0.025, 0.025))
    k.soldier_line(-14, 14, 18, 10, kind="krk_kaurava_soldier", m=sil, seed=3, jitter=1.5, tag_name="skirmish")
    k.tag(k.kit("krk_rank_chariot", (-7.0, 22.0, 0), face=25, m=sil), "skirmish")

    # Hero planted wide power stance center-right
    hero = k.hero("karna", (1.25, 0.8, 0), face=28, pose_name="braced", tag_name="warrior")
    sash_m = k.mat("crimson_sash", (0.55, 0.04, 0.03), rough=0.6)
    sash = k.ribbon("sash", [(1.15, 0.85, 0.95), (1.55, 1.15, 0.72), (1.95, 1.45, 0.45)], [0.22, 0.28, 0.15], sash_m, up=(0, -1, 0))
    k.tag(sash, "warrior")
    gada = k.kit("krk_gada", (0.65, 0.45, 0.85), face=20, scale=0.9)
    gada.rotation_euler = (math.radians(40), math.radians(-35), math.radians(20))
    k.tag(gada, "warrior")
    _agent3.no_hero_subsurf()

    # Blasted armored enemy general flying backward upper-left with shield
    enemy = k.kit("krk_kaurava_soldier_b", (-2.1, 3.0, 1.9), face=-35, scale=1.18,
                  m=k.mat("enemy_bronze", (0.14, 0.12, 0.11), rough=0.45, metal=0.7))
    enemy.rotation_euler = (math.radians(-48), math.radians(32), math.radians(-35))
    k.tag(enemy, "enemy")
    shield = k.disc("enemy_shield", 0.48, (-1.65, 2.7, 2.25), k.mat("shield_brass", (0.45, 0.32, 0.12), 0.35, metal=0.85),
                    rot=(65, 20, -25), seg=32)
    k.tag(shield, "enemy")

    # Sculpted dark smoke columns + fiery impact smear
    smoke_m = k.mat_noise("war_smoke", (0.025, 0.022, 0.025), (0.09, 0.07, 0.06), scale=2.0, rough=0.95, bump=0.3)
    for i in range(14):
        p = (-2.6 + rnd.uniform(-1.6, 1.4), 3.6 + rnd.uniform(-0.8, 2.2), 0.9 + rnd.uniform(0, 2.6))
        s = k.sphere(f"smoke_{i}", rnd.uniform(0.45, 1.1), p, smoke_m, seg=12, scale=(1.2, 0.9, 1.0))
        k.tag(s, "smoke")
    arc = k.smear((-0.5, 1.6, 1.55), 1.85, 115, 215, width=0.28, color=(1.0, 0.58, 0.16), strength=10.0,
                  plane_rot=(78, 12, -10), name="knockback_arc")
    k.tag(arc, "smoke")

    # Rising embers & warm horizon firelights
    em = k.motes((0.0, 2.5, 1.4), (4.5, 3.0, 1.5), n=180, r=(0.008, 0.025), color=(1.0, 0.45, 0.08), strength=14.0, seed=6, name="embers")
    k.tag(em, "embers")
    k.sun(azimuth=155, elevation=12, color=(1.0, 0.55, 0.2), strength=3.5, angle=8)
    k.light("AREA", (0.5, 4.5, 0.6), color=(1.0, 0.45, 0.12), energy=1400, size=5.0, target=(1.2, 0.8, 1.2))
    k.light("AREA", (-1.5, -2.5, 4.0), color=(0.45, 0.62, 0.9), energy=350, size=3.5, target=(0.0, 1.5, 1.5))

    k.camera((0.0, -5.2, 1.1), (-0.3, 1.5, 1.55), lens=28)
    k.post(mist=(14, 85, (0.35, 0.16, 0.07), 0.45), bloom=0.65, bloom_threshold=0.85, kuwahara=4, contrast=8, saturation=1.15, vignette=0.3)
