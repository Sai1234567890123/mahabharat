"""CON-0068 Overhead Maw Vault Scale Shot: 90-degree top-down birds-eye camera looking straight down as an agile
hero vaults cleanly above giant tusked Rakshasa jaws and lunging claws on the forest floor. 3D Lookdev."""
import pathlib
import math
import random
import sys

from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Overhead Maw Vault Scale Shot"
CHECKLIST = [
    dict(item="Agile hero vaulting mid-air high above the forest floor", src="description / animation", tags=["hero"], min=0.025, where="center"),
    dict(item="Flowing speed-smear cloth trail behind the vaulting hero", src="vfx", tags=["cloth"], min=0.005),
    dict(item="Giant tusked Rakshasa maw & lunging claws below", src="description / assets", tags=["maw"], min=0.14),
    dict(item="Lush jungle forest floor & ferns beneath", src="description / assets", tags=["floor"], min=0.25),
    dict(item="90-degree top-down birds-eye tracking camera", src="camera", cam=dict(lens_max=34, z_min=8.0, pitch_max=-75)),
    dict(item="Canopy rim light & vertiginous vertical scale gap", src="lighting / story", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: 'partial: warm sun rims the hero laid full-length in a face-down vault straight above a gaping teal rakshasa maw (crimson throat, ivory teeth and tusks, magenta mane, amber eyes) over a dark dappled jungle floor, so the hero-to-jaws-to-floor depth now reads; the creature is still a primitive-built head and the saffron sash reads as a stiff bright zigzag',
}

# a3 redo (14 Dec): hero rig laid flat face-down and stretched in a diving vault (arms forward, head up-frame) so he
# reads full length from above, placed over the dark crimson throat for contrast with a warm key; maw scaled 1.5x and
# sunk lower, camera raised, deeper floor mist, so the drop from hero to jaws to floor reads as a real gap.
# a4 redo (14 Dec): canopy gobo for dappled light, dark loam floor with flat ferns and roots, open-jaw maw built from
# primitives (teeth ring, tusks, mane locks, clawed hands, eyes), saffron sash.


def vault_leap(h):
    """Dynamic mid-air athletic vault pose with trailing arms and tucked legs."""
    import moves
    h.turn("torso", "X", 78)
    h.move("foot_ik.L", (0.18, 0.28, 0.25)); h.move("foot_ik.R", (-0.18, 0.15, 0.10))
    moves.arm(h, "L", (0.65, -0.45, 0.25), (0.7, -0.5, 0.4), (0.75, -0.5, 0.5))
    moves.arm(h, "R", (0.55, 0.35, -0.4), (0.65, 0.45, -0.3), (0.7, 0.5, -0.25))


def build(k):
    import _agent1 as a1
    import _agent4 as a4
    k.POSES["vault_leap"] = vault_leap
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.10, 0.18, 0.10), horizon=(0.22, 0.32, 0.16), ground=(0.04, 0.07, 0.03), strength=0.6)
    k.sun(azimuth=150, elevation=55, color=(1.0, 0.86, 0.58), strength=6.5, angle=1.0)  # warm low-ish sun: rims + dapple
    # leaf canopy above the camera casts dappled pools of light on the floor (camera looks down, never sees it)
    gobo = k.plane("canopy_gobo", 90, 90, (0, 0, 19.0), a4.gobo_mat("canopy_gobo_m", scale=0.75, hole=0.5))

    # jungle floor: dark loam and moss, fallen leaves, root tubes, ferns laid flat
    floor_m = k.mat_noise("jungle_floor", (0.03, 0.035, 0.015), (0.10, 0.14, 0.05), scale=0.6, rough=0.9, bump=0.7)
    k.tag(k.plane("forest_floor", 40, 40, (0, 0, 0), floor_m), "floor")
    fern_ms = [k.mat("fern_a", (0.10, 0.30, 0.05), rough=0.6), k.mat("fern_b", (0.16, 0.40, 0.08), rough=0.6),
               k.mat("fern_c", (0.06, 0.20, 0.05), rough=0.6)]
    rnd = random.Random(68)
    for j in range(34):
        r = rnd.uniform(2.6, 7.5)
        a = rnd.uniform(0, 2 * math.pi)
        f = k.fern_card((math.cos(a) * r, math.sin(a) * r * 0.7, 0.05 + 0.01 * j), size=rnd.uniform(1.0, 2.0),
                        m=fern_ms[j % 3], rot=(90, 0, rnd.uniform(0, 360)), seed=j, name=f"fern{j}")
        k.tag(f, "floor")
    root_m = k.mat_noise("root_m", (0.08, 0.05, 0.03), (0.18, 0.12, 0.07), scale=4.0, rough=0.85, bump=0.6)
    for j in range(6):
        a = rnd.uniform(0, 2 * math.pi)
        p0 = (math.cos(a) * 9, math.sin(a) * 7, 0.1)
        p1 = (math.cos(a + 0.4) * 4.5, math.sin(a + 0.4) * 3.5, 0.25)
        k.tag(a4.tube(k, [p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0.5), p1], 0.32, 0.12, root_m, name=f"root{j}"), "floor")
    k.tag(k.grass((0, 0), (9, 7), n=1200, h=(0.2, 0.5), m=fern_ms[2], seed=68), "floor")

    # giant rakshasa looking straight up with jaws gaping, clawed hands sweeping up at the hero
    skin = k.mat_noise("rakshasa_skin", (0.02, 0.09, 0.08), (0.10, 0.27, 0.21), scale=5.0, rough=0.6, bump=1.0)
    gum = k.mat("maw_throat", (0.12, 0.01, 0.015), rough=0.5)
    tusk_m = k.mat("ivory_tusk", (0.85, 0.80, 0.66), rough=0.35)
    mane_m = k.mat("magenta_mane", (0.42, 0.02, 0.26), rough=0.75)
    maw = []
    maw.append(k.sphere("rk_body", 1.0, (0.0, 2.6, 0.9), skin, seg=24, scale=(3.0, 2.6, 1.6)))     # hunched back below
    maw.append(k.sphere("rk_head", 1.0, (0.0, 0.0, 2.2), skin, seg=24, scale=(2.0, 1.9, 1.3)))
    maw.append(k.sphere("rk_throat", 1.0, (0.0, -0.1, 3.0), gum, seg=24, scale=(1.35, 1.15, 0.55)))  # gaping dark mouth
    maw.append(k.sphere("rk_upper_jaw", 1.0, (0.0, -1.0, 3.2), skin, seg=20, scale=(1.6, 0.6, 0.5)))
    maw.append(k.sphere("rk_lower_jaw", 1.0, (0.0, 1.0, 3.0), skin, seg=20, scale=(1.5, 0.6, 0.45)))
    for j in range(11):  # teeth ringing the mouth, pointing up
        a = math.pi * (0.1 + 0.8 * j / 10)
        for sy, yy in ((-1, -0.8), (1, 0.8)):
            maw.append(k.cyl(f"tooth{sy}_{j}", 0.09, 0.45, (math.cos(a) * 1.15, yy + sy * 0.1 * math.sin(a), 3.25), tusk_m,
                             seg=8, r2=0.01))
    for sx in (-1, 1):
        maw.append(a4.tusk(k, (sx * 1.0, -1.1, 3.1), 1.6, tusk_m, curl=0.5, side=sx, r=0.22, name=f"rk_tusk{sx}"))
        maw.append(a4.tube(k, [(sx * 2.4, 1.6, 1.4), (sx * 3.2, -0.6, 2.8), (sx * 2.4, -2.2, 4.4)], 0.7, 0.45, skin,
                           name=f"rk_arm{sx}"))
        maw.append(k.sphere(f"rk_hand{sx}", 0.6, (sx * 2.2, -2.5, 4.6), skin, seg=14, scale=(1.0, 1.2, 0.6)))
        for c in range(4):
            a = math.radians(-40 + c * 26) * sx
            base = Vector((sx * 2.2, -2.5, 4.7))
            tip = base + Vector((math.sin(a) * 1.3, -math.cos(a) * 1.3, 0.9))
            maw.append(a4.tube(k, [tuple(base), tuple(base.lerp(tip, 0.6) + Vector((0, 0, 0.2))), tuple(tip)], 0.11, 0.01,
                               tusk_m, name=f"rk_claw{sx}_{c}"))
    for j in range(30):  # shaggy magenta mane: thin curving locks swept back from the skull
        a = math.pi * (0.9 + 1.2 * j / 29) + rnd.uniform(-0.05, 0.05)
        r0 = 1.7 + rnd.uniform(-0.1, 0.2)
        p0 = (math.cos(a) * r0, -math.sin(a) * r0 * 0.95 + 0.4, 2.6)
        p2 = (math.cos(a) * (r0 + 1.3), -math.sin(a) * (r0 + 1.3) + 0.9, 1.6 + rnd.uniform(-0.3, 0.3))
        p1 = ((p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2, 2.7)
        maw.append(a4.tube(k, [p0, p1, p2], rnd.uniform(0.14, 0.22), 0.02, mane_m, name=f"mane{j}", seg=6))
    eye_m = k.emission("rk_eye_m", (1.0, 0.45, 0.04), 1.2)
    for sx in (-1, 1):  # burning amber eyes staring up past the hero
        maw.append(k.sphere(f"rk_brow{sx}", 0.5, (sx * 0.85, -1.45, 2.75), skin, seg=14, scale=(1.3, 0.8, 0.6)))
        maw.append(k.sphere(f"rk_eye{sx}", 0.2, (sx * 0.85, -1.62, 3.02), eye_m, seg=12, scale=(1.3, 0.8, 0.6)))
    import bpy
    from mathutils import Matrix
    bpy.context.view_layer.update()
    S = Matrix.Diagonal((1.5, 1.5, 1.5, 1.0))
    for o in maw:
        o.matrix_world = S @ o.matrix_world
        k.tag(o, "maw")
    pit = k.sphere("rk_gullet", 1.0, (0.0, -0.15, 4.35), k.mat("gullet_m", (0.03, 0.0, 0.005), rough=0.9), seg=20,
                   scale=(1.6, 1.3, 0.3))
    k.tag(pit, "maw")

    # agile hero vaulting high above the jaws, saffron sash smearing behind
    # laid flat face-down, head toward +Y (top of frame), arms stretched forward over the jaws
    h = k.hero("arjuna", (0.3, -1.1, 10.6), face=0, pose_name="arms_raised", tag_name="hero")
    h.rig.rotation_euler = (math.radians(80), 0.0, math.radians(180))
    cloth_m = k.mat("vault_sash_m", (0.45, 0.12, 0.02), rough=0.8)
    sash = k.ribbon("vault_cloth", [(0.3, -0.4, 10.7), (0.55, -1.0, 10.85), (0.35, -1.6, 10.8), (0.75, -2.2, 10.6),
                                    (1.2, -2.7, 10.4)], [0.22, 0.2, 0.16, 0.1, 0.03], cloth_m, up=(0, 0, 1))
    k.tag(sash, "cloth")

    fill = k.light("AREA", (-4.0, 3.0, 9.0), color=(0.45, 0.75, 0.5), energy=500, size=6.0, target=(0.0, 0.0, 3.0))
    fill.visible_camera = False
    key = k.light("SPOT", (2.5, -3.0, 15.0), color=(1.0, 0.78, 0.45), energy=900, size=0.5, target=(0.3, -0.3, 10.6), spot=18)
    key.visible_camera = False
    k.camera((0.0, -0.4, 15.0), (0.0, 0.2, 0.0), lens=26)
    k.post(mist=(6, 16, (0.05, 0.09, 0.05), 0.45), bloom=0.3, bloom_threshold=0.9, vignette=0.45, contrast=14)
