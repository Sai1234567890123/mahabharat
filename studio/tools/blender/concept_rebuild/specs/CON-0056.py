"""CON-0056 Kurukshetra Broken Gate Vigil: wide monumental frame-within-frame of a solitary survivor silhouetted inside
a smoking shattered wooden/stone fort gate before dawn moonlight. 3D Lookdev."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kurukshetra Broken Gate Vigil"
CHECKLIST = [
    dict(item="Solitary survivor silhouetted inside the ruined gate", src="description / animation", tags=["survivor"], min=0.015, where="center"),
    dict(item="Shattered wooden and stone fort gate framing the vigil", src="description / assets", tags=["gate"], min=0.22),
    dict(item="Smoking ground mist drifting through the gate threshold", src="description / assets", tags=["mist"], min=0.05),
    dict(item="Wide monumental frame-within-frame camera", src="camera", cam=dict(lens_max=34)),
    dict(item="Deep navy ambient with pale blue dawn moonlight backlight", src="lighting", visual=True),
    dict(item="Epic solitude and post-battle threshold vigil", src="story / vfx", visual=True),
]
TARGET_CELL = (1, 0)
VISUAL = {
    4: "pending: ready for L4 render",
    5: "pending: ready for L4 render",
}


def vigil_blade(h):
    """Static victorious/vow blade-raise vigil silhouette."""
    import moves
    h.move("foot_ik.L", (0.15, -0.12, 0)); h.move("foot_ik.R", (-0.15, 0.12, 0))
    moves.arm(h, "R", (0.35, -0.25, 0.85), (0.2, -0.2, 0.95), (0.15, -0.15, 1.0))
    moves.arm(h, "L", (0.35, 0.1, -0.85), (0.4, 0.15, -0.75), (0.45, 0.15, -0.7))
    h.fingers("R", 80); h.fingers("L", 35)


def build(k):
    import _agent1 as a1
    k.POSES["vigil_blade"] = vigil_blade
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.010, 0.020, 0.048), horizon=(0.05, 0.14, 0.28), ground=(0.01, 0.018, 0.036), strength=0.8)
    k.sun(azimuth=180, elevation=10, color=(0.45, 0.75, 1.0), strength=3.0)
    k.ground(c1=(0.018, 0.028, 0.05), c2=(0.035, 0.055, 0.095), scale=0.6)

    # Shattered stone fort bastion walls + splintered heavy wooden gate timbers
    stone = k.mat_noise("fort_gate_stone", (0.04, 0.06, 0.10), (0.09, 0.13, 0.20), scale=3.0, rough=0.85, bump=0.65)
    wood = k.mat_noise("charred_timber", (0.03, 0.03, 0.04), (0.07, 0.06, 0.07), scale=5.0, rough=0.92, bump=0.7)
    gate_parts = [
        k.box("bastion_L", (7.0, 3.2, 11.0), (-6.2, 10.5, 5.5), stone),
        k.box("bastion_R", (7.0, 3.2, 11.0), (6.2, 10.5, 5.5), stone),
        k.box("gate_lintel", (10.0, 2.2, 1.4), (0.0, 10.5, 9.5), stone, rot=(0, -3, 0)),
        k.box("threshold_mound", (6.5, 3.8, 0.9), (0.0, 11.0, 0.45), stone),
        # Broken heavy wooden gate doors & splintered beams leaning inside jambs
        k.box("door_L", (2.1, 0.28, 6.2), (-2.3, 10.0, 3.1), wood, rot=(0, 8, -22)),
        k.box("door_R", (2.1, 0.28, 5.4), (2.4, 10.2, 2.7), wood, rot=(0, -10, 26)),
    ]
    rnd = random.Random(56)
    for i in range(8):
        sx = rnd.choice((-1, 1)) * rnd.uniform(1.6, 3.2)
        gate_parts.append(k.box(f"splinter_beam{i}", (0.18, 0.18, rnd.uniform(1.8, 3.6)),
                                (sx, 9.8 + rnd.uniform(-0.5, 0.5), rnd.uniform(2.0, 7.5)),
                                wood, rot=(rnd.uniform(-25, 25), rnd.uniform(-35, 35), rnd.uniform(-20, 20))))
    for o in gate_parts:
        k.tag(o, "gate")

    # Solitary survivor silhouetted atop threshold raising blade
    sil = k.silhouette_mat("survivor_sil", (0.008, 0.012, 0.022))
    k.hero("karna", (0.0, 11.0, 0.90), face=0, pose_name="vigil_blade", silhouette=sil, tag_name="survivor")
    k.tag(k.sword((-0.44, 10.9, 2.65), length=1.15, m=sil, rot=(-12, 18, 0), name="vigil_sword"), "survivor")

    # Pale blue dawn moonlight & smoking ground mist drifting through gate
    glow_disk = k.glow_falloff("dawn_moon_glow", (0.42, 0.80, 1.0), 4.5, 1.4)
    gd = k.disc("moon_aura", 3.6, (0.0, 15.0, 2.8), glow_disk, rot=(90, 0, 0))
    gd.visible_shadow = False
    k.tag(gd, "mist")
    for o in a1.open_rays(k, (0.0, 15.5, 2.8), (0.0, -3.0, 1.5), n=12, length=20.0, spread=22.0, width=(0.4, 2.2),
                          color=(0.35, 0.72, 1.0), strength=0.85, seed=56, name="gate_mist_rays"):
        k.tag(o, "mist")

    k.light("SPOT", (0.0, 15.5, 2.8), color=(0.40, 0.78, 1.0), energy=1.1e4, size=1.2, target=(0.0, 10.5, 2.4), spot=58)
    k.camera((0.0, -4.5, 1.35), (0.0, 10.5, 3.9), lens=26)
    k.post(mist=(10, 48, (0.05, 0.16, 0.30), 0.48), bloom=0.95, bloom_threshold=0.82, vignette=0.45, contrast=12)
