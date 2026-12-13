"""CON-0096 EP01 "Arjuna vs Karna": Day 17, Karna heaving at his sunken chariot wheel, low angle, crimson-amber dusk haze,
Arjuna's white-horsed chariot silhouetted on the horizon. REF-0208."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Day 17: Karna at the Sunken Wheel"
TARGET_CELL = (0, 6)
CHECKLIST = [
    dict(item="Karna straining at the wheel, his final stand", src="story", tags=["karna"], min=0.05),
    dict(item="Sunken chariot wheel half-buried in the mud, foreground", src="description / camera", tags=["wheel"], min=0.04),
    dict(item="Karna's tilted, mired chariot", src="assets (krk_chariot_rig)", tags=["chariot"], min=0.03),
    dict(item="Arjuna's chariot with white horses silhouetted on the horizon (impending doom)", src="style shot scale / palette",
         tags=["arjuna_chariot"], min=0.008),
    dict(item="Heavy battlefield dust and red-lit smoke plumes", src="vfx (battlefield_dust_sim)", tags=["smoke"], min=0.05),
    dict(item="Low-angle dramatic framing", src="camera", cam=dict(z_max=0.9, pitch_min=2)),
    dict(item="Dusky haze pierced by golden-amber shafts, crimson sunset backlight rims", src="lighting", visual=True),
    dict(item="Ash-grey / ochre / bronze / muted crimson palette, fatalistic stillness", src="palette / atmosphere", visual=True),
]
VISUAL = {
    6: "partial: crimson-amber sunset backlight rims Karna, wheel and chariot, amber haze shafts behind; the kit chariot's own giant flag/canopy glows orange and dominates the upper right",
    7: "partial: soot-black / crimson / burnt amber with bronze highlights reads; less ash-grey desaturation than the research palette (follows the reel's red grade). Target cell is a stacked multi-panel reel frame, score is rough",
}


def build(k):
    import math
    import _agent2 as A
    rnd = random.Random(96)
    k.render_setup(samples=20, style="photoreal", exposure=-1.3)
    k.world_sky(zenith=(0.12, 0.01, 0.01), horizon=(0.7, 0.08, 0.04), ground=(0.04, 0.02, 0.02), strength=1.4,
                sun_dir=(0.2, 1, 0.06), sun_color=(1.0, 0.55, 0.25), sun_glow=3.0, glow_size=0.12)
    g = k.ground(c1=(0.03, 0.022, 0.02), c2=(0.11, 0.08, 0.06), scale=1.5, bump=0.8)
    mud = k.mat_noise("mud", (0.02, 0.014, 0.01), (0.07, 0.05, 0.035), scale=5, rough=0.4, bump=1.0)
    bronze = k.mat("bronze", (0.35, 0.2, 0.08), rough=0.35, metal=1.0)
    wood = k.mat("wheel_wood", (0.12, 0.06, 0.03), rough=0.7)

    # Karna heaving at the wheel (low wide stance, fists down at the rim)
    h = k.hero("karna", (0.2, 0.2, 0), face=-35, pose_name="mace_slam", scale=1.0)
    # the sunken wheel: tilted, a third of it below the mud, mud ring around it
    w = k.wheel((-0.9, -0.5, 0.75), r=1.3, m=wood, rim_m=bronze, face=-60)
    w.rotation_euler = (math.radians(8), math.radians(-14), math.radians(-60))
    k.tag(w, "wheel")
    mr = k.sphere("mud_ring", 1.2, (-0.9, -0.5, -0.05), mud, seg=20, scale=(1.4, 1.0, 0.12))
    k.displace(mr, 0.08, 0.4, seed=2)
    # Karna's chariot behind, listing to one side
    ch = k.kit("krk_rank_chariot", (-2.4, 2.8, -0.35), face=-60)
    ch.rotation_euler = (math.radians(-6), math.radians(9), math.radians(-60))
    k.tag(ch, "chariot")

    # Arjuna's chariot and white horses on the horizon against the sun
    sil = k.silhouette_mat("far_sil", (0.03, 0.012, 0.01))
    ac = k.kit("krk_arjuna_chariot", (9, 42, 0), face=95, m=sil)
    hw = k.kit("krk_horse_white", (4.5, 42, 0), face=95)
    hw2 = k.kit("krk_horse_white", (4.8, 43.2, 0), face=95)
    for o in (ac, hw, hw2):
        k.tag(o, "arjuna_chariot")
    # broken spears / banners on the field
    for i in range(7):
        x, y = rnd.uniform(-14, 18), rnd.uniform(10, 34)
        k.cyl(f"spear{i}", 0.04, rnd.uniform(2, 4), (x, y, 0), sil, seg=6, rot=(rnd.uniform(-25, 25), rnd.uniform(-25, 25), 0))

    # smoke plumes and dust
    sm = A.solid_clouds((0, 70, 8), (60, 10, 8), n=18, r=(6, 12), c1=(0.08, 0.025, 0.02), c2=(0.5, 0.15, 0.08), seed=4,
                        name="smoke", emit=0.8)
    k.tag(sm, "smoke")
    rays = k.light_rays((14, 80, 16), (0, 0, 0), n=8, length=80, spread=10, width=(1.0, 4.0), color=(1.0, 0.6, 0.25),
                        strength=0.6, seed=3)
    k.motes((0, 2, 1.5), (6, 6, 2), n=250, r=(0.008, 0.02), color=(1, 0.6, 0.3), strength=4, seed=5, name="ash")

    k.sun(azimuth=175, elevation=6, color=(1.0, 0.45, 0.2), strength=5.0)
    k.light("AREA", (2.5, 3.0, 2.5), (1.0, 0.45, 0.18), 500, 2.0, target=(0, 0, 1.0))     # crimson-amber rim
    k.light("AREA", (-1.5, -5, 1.5), (0.5, 0.35, 0.3), 40, 4.0, target=(0, 0, 0.8))       # dusty fill

    k.camera((1.0, -3.4, 0.45), (-0.1, 0.4, 1.3), lens=30, dof_target=(0, 0, 1.0), fstop=4)
    k.post(mist=(12, 120, (0.45, 0.06, 0.04), 0.5), bloom=0.5, vignette=0.35, contrast=14, saturation=1.1, grain=0.02)
