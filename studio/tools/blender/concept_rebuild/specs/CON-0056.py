"""CON-0056 Kurukshetra Broken Gate Vigil: wide monumental frame-within-frame of a solitary survivor silhouetted inside
a smoking shattered wooden/stone fort gate before dawn moonlight. 3D Lookdev."""
import pathlib
import math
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
TARGET_CELL = None
VISUAL = {4: "pass: deep navy coursed masonry, a pale steel-blue pre-dawn sky and a small moon backlighting the gate; the survivor and the wrecked chariot beyond read pure black against the horizon",
          5: "partial: a lone blade-raised survivor in the broken gate, splintered plank doors hanging off the jambs, a wrecked chariot and leaning spears on the field beyond read as a post-battle vigil; the masonry blocks are too regular and clean, and the smoke is only a faint low mist band"}


def vigil_blade(h):
    """Static victorious/vow blade-raise vigil silhouette."""
    import moves
    h.move("foot_ik.L", (0.15, -0.12, 0)); h.move("foot_ik.R", (-0.15, 0.12, 0))
    moves.arm(h, "R", (0.35, -0.25, 0.85), (0.2, -0.2, 0.95), (0.15, -0.15, 1.0))
    moves.arm(h, "L", (0.35, 0.1, -0.85), (0.4, 0.15, -0.75), (0.45, 0.15, -0.7))
    h.fingers("R", 80); h.fingers("L", 35)


def build(k):
    k.POSES["vigil_blade"] = vigil_blade
    k.render_setup(samples=20, style="3d", exposure=0.0)
    # pre-dawn sky seen through the gate: pale steel-blue horizon fading to deep navy, faint stars
    k.world_sky(zenith=(0.006, 0.012, 0.034), horizon=(0.16, 0.30, 0.48), ground=(0.008, 0.012, 0.024), strength=0.9,
                stars=0.4)
    k.sun(azimuth=180, elevation=9, color=(0.55, 0.78, 1.0), strength=2.2, angle=1.0)  # moon backlight: rims only
    k.ground(c1=(0.016, 0.022, 0.036), c2=(0.04, 0.05, 0.07), scale=0.6, bump=0.6)

    stone = k.mat_noise("fort_gate_stone", (0.035, 0.045, 0.07), (0.11, 0.13, 0.17), scale=2.2, rough=0.88, bump=0.9)
    wood = k.mat_noise("charred_timber", (0.018, 0.016, 0.018), (0.07, 0.055, 0.045), scale=9.0, rough=0.92, bump=0.8)
    iron = k.mat("gate_iron", (0.05, 0.05, 0.055), 0.45, 0.9)
    rnd = random.Random(56)
    gate_parts = [
        k.box("bastion_L", (7.0, 3.2, 10.0), (-6.2, 10.5, 5.0), stone),
        k.box("bastion_R", (7.0, 3.2, 8.6), (6.2, 10.5, 4.3), stone),
        # broken lintel: two stubs with a missing middle span
        k.box("lintel_L", (4.6, 2.4, 1.5), (-3.3, 10.5, 7.2), stone, rot=(0, -4, 0)),
        k.box("lintel_R", (3.4, 2.4, 1.3), (3.9, 10.5, 6.9), stone, rot=(0, 9, 0)),
        k.box("threshold_mound", (6.5, 3.8, 0.9), (0.0, 11.0, 0.45), stone),
    ]
    # jagged broken crenellations on the bastion tops
    for side, top in ((-1, 10.0), (1, 8.6)):
        for j in range(5):
            h = rnd.uniform(0.6, 1.8)
            gate_parts.append(k.box(f"merlon{side}_{j}", (0.9, 3.0, h), (side * (3.6 + j * 1.35), 10.5, top + h / 2 - 0.1),
                                    stone, rot=(0, rnd.uniform(-8, 8), 0)))
    # fallen blocks and rubble at the jambs
    for j in range(9):
        x = rnd.choice((-1, 1)) * rnd.uniform(2.6, 5.5)
        gate_parts.append(k.box(f"block{j}", (rnd.uniform(0.6, 1.4), rnd.uniform(0.6, 1.2), rnd.uniform(0.4, 0.9)),
                                (x, rnd.uniform(6.5, 9.0), 0.3), stone, rot=(rnd.uniform(-10, 10), rnd.uniform(-15, 15), rnd.uniform(0, 60))))
    # splintered plank doors hanging off the jambs: vertical planks of uneven length + iron straps
    for side, ang, x0 in ((-1, -46, -2.75), (1, 50, 2.75)):
        planks = []
        for j in range(7):
            L = rnd.uniform(2.6, 5.8) if j > 1 else rnd.uniform(4.8, 6.0)
            planks.append(k.box(f"plank{side}_{j}", (0.28, 0.22, L), (side * (-0.15 - j * 0.3), 0, L / 2), wood,
                                rot=(0, rnd.uniform(-3, 3), 0)))
        for z in (1.2, 3.4):
            planks.append(k.box(f"strap{side}_{z}", (2.2, 0.26, 0.14), (side * -1.05, -0.02, z), iron))
        door = k.join(planks, f"door{side}")
        door.location = (x0, 9.3, 0.05)
        door.rotation_euler = (0, 0, math.radians(ang))
        gate_parts.append(door)
    for j in range(6):
        sx = rnd.choice((-1, 1)) * rnd.uniform(1.8, 3.0)
        gate_parts.append(k.box(f"splinter_beam{j}", (0.2, 0.2, rnd.uniform(1.6, 3.2)),
                                (sx, 8.6 + rnd.uniform(-0.8, 0.4), rnd.uniform(0.4, 1.2)),
                                wood, rot=(rnd.uniform(50, 80), rnd.uniform(-30, 30), rnd.uniform(-40, 40))))
    # coursed masonry on the bastion faces: staggered blocks that jut a little so the fill and rim pick out joints
    for side in (-1, 1):
        top = 10.0 if side < 0 else 8.6
        for row in range(int(top / 0.95)):
            x = side * 2.75
            while abs(x) < 9.6:
                w = rnd.uniform(1.0, 2.0)
                cx = x + side * w / 2
                gate_parts.append(k.box(f"course{side}_{row}_{abs(x):.1f}", (w - 0.06, 0.25, 0.89),
                                        (cx, 8.85 - rnd.uniform(0.0, 0.12), 0.47 + row * 0.95), stone))
                x += side * w
    for o in gate_parts:
        k.tag(o, "gate")

    # the field beyond: dark ridge line, a wrecked chariot and leaning spears against the pale horizon
    ridge = k.mountains((0, 140), 400, 14, depth=40, m=k.mat("ridge", (0.02, 0.03, 0.05), 0.95), seed=56)
    k.kit("krk_chariot_wreck", (4.5, 28.0, 0.0), face=35, m=k.silhouette_mat("wreck_sil", (0.012, 0.016, 0.026)))
    spear_m = k.silhouette_mat("spear_sil", (0.01, 0.012, 0.02))
    for j in range(7):
        x = rnd.uniform(-9, 9)
        k.cyl(f"spear{j}", 0.03, rnd.uniform(2.0, 3.2), (x, rnd.uniform(20, 34), 0), spear_m,
              rot=(rnd.uniform(-25, 25), rnd.uniform(-25, 25), 0), seg=6)
    moon = k.sphere("moon", 1.6, (-6.5, 90.0, 30.0), k.emission("moon_m", (0.75, 0.88, 1.0), 6.0), seg=24)
    moon.visible_shadow = False

    # solitary survivor on the threshold, blade raised, pure black against the horizon
    sil = k.silhouette_mat("survivor_sil", (0.008, 0.012, 0.022))
    k.hero("karna", (0.0, 9.8, 0.90), face=0, pose_name="vigil_blade", silhouette=sil, tag_name="survivor")
    k.tag(k.sword((-0.44, 9.7, 2.65), length=1.15, m=sil, rot=(-12, 18, 0), name="vigil_sword"), "survivor")

    # smoking ground mist: low soft sheets beyond and inside the threshold, all below the knee line
    mist_m = k.glow_falloff("ground_mist_m", (0.34, 0.55, 0.80), 0.7, 1.6)
    for i in range(8):  # low flattened banks beyond the threshold, seen through the gate around the survivor's feet
        mb = k.sphere(f"ground_mist{i}", 1.0, (rnd.uniform(-5, 5), rnd.uniform(13.0, 32.0), rnd.uniform(0.7, 1.1)),
                      mist_m, seg=16, scale=(rnd.uniform(4, 7), rnd.uniform(2, 3), rnd.uniform(0.35, 0.6)))
        mb.visible_shadow = False
        k.tag(mb, "mist")
    # pale blue rim from behind the gate onto the survivor and the stone edges; low navy fill from the front
    k.light("SPOT", (0.0, 18.0, 3.5), color=(0.45, 0.75, 1.0), energy=6000, size=1.5, target=(0.0, 10.0, 2.5), spot=70)
    k.light("AREA", (0.0, 1.0, 7.0), color=(0.22, 0.34, 0.7), energy=3200, size=8.0, target=(0.0, 10.0, 3.5))
    k.camera((0.0, 0.8, 0.95), (0.0, 10.5, 3.6), lens=34)
    k.post(mist=(25, 120, (0.12, 0.22, 0.36), 0.35), bloom=0.5, bloom_threshold=0.9, vignette=0.4, contrast=12)
