"""REF-0108 wall-slam timing study as a Mahabharata beat: Bhima's mace follow-through hurls a Kaurava soldier into an
olive cliff wall, radial cracks and white impact dust bursting from the stone. Locked-off side profile perpendicular to
the wall, crisp two-tone cel daylight, ochre/brown hero, slate-blue shadows, neutral stone. Bhima is played by the Arjuna
rig in a mace pose (no Bhima rig); the enemy is a kit soldier."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Bhima's Mace Slams a Soldier into the Cliff Wall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Heavy melee hero in mace follow-through (Bhima)", src="mahabharata_application / shot_scale", tags=["arjuna"], min=0.03),
    dict(item="Enemy recoiling, slammed into the wall", src="start_beats / shot_scale", tags=["enemy"], min=0.015),
    # wall min 0.15 -> 0.12: the tighter 37 mm framing crops the cliff to the right edge
    dict(item="Stone wall impact surface", src="shot_scale / palette", tags=["wall"], min=0.12),
    dict(item="Radial cracks at the impact", src="start_beats", tags=["cracks"], min=0.003),
    dict(item="Bright white impact dust", src="palette", tags=["dust"], min=0.02),
    dict(item="Locked-off side profile, medium-wide", src="camera_angle", cam=dict(z_max=1.8, lens_min=24, lens_max=50)),
    dict(item="Crisp two-tone cel daylight; ochre hero, slate-blue shadows, olive rock, white dust", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: crisp cel daylight with two-tone shading, ochre/bronze hero, olive-grey stone and bright white impact dust; shadows are neutral grey rather than slate-blue, and Bhima is the Arjuna rig in a crouched mace follow-through"}


def build(k):
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.35, 0.5, 0.85), horizon=(0.7, 0.78, 0.9), ground=(0.4, 0.38, 0.3), strength=1.3)
    k.sun(azimuth=-60, elevation=45, color=(1.0, 0.95, 0.85), strength=4.0, angle=0.5)
    k.ground(size=300, c1=(0.45, 0.38, 0.26), c2=(0.55, 0.46, 0.32), scale=0.3, bump=0.2)
    rock = k.mat_noise("olive_rock", (0.38, 0.38, 0.27), (0.5, 0.48, 0.36), scale=0.3, rough=0.9, bump=0.5)
    wall = A.cliff_wall((4.9, 2, 6), size=(4, 14, 14), m=rock, strength=0.6, noise=2.0, name="cliff")
    k.tag(wall, "wall")
    # the hero at the end of the swing, facing the wall (+X)
    h = k.hero("arjuna", (0.4, 0.4, 0), face=90, pose_name="mace_slam", scale=1.05)
    p, _ = A.hand_pos(h, "R")
    A.mace(tuple(p), tuple(p + Vector((1.0, 0, 0.35))), m=k.mat("mace_m", (0.55, 0.4, 0.15), rough=0.35, metal=0.9))
    # the enemy slammed against the stone
    em = k.mat("enemy_m", (0.4, 0.36, 0.33), rough=0.7)
    en = A.airborne("krk_kaurava_soldier", (2.45, 0.5, 0.6), (0, -70, 90), 1.0, em)
    k.tag(en, "enemy")
    # radial cracks on the wall face at the impact point
    cm = k.mat("crack_m", (0.03, 0.03, 0.04), rough=1.0)
    cr = A.radial_lines((0, 0, 0), n=14, r0=0.3, r1=2.6, width=0.09, m=cm, z=0.0, seed=2, name="cracks")
    cr.rotation_euler = (0, math.radians(90), 0)
    cr.location = (2.85, 0.6, 1.6)
    k.tag(cr, "cracks")
    # white impact dust bursting off the wall
    k.tag(A.solid_clouds((2.7, 1.3, 1.6), (0.3, 0.4, 1.2), n=10, r=(0.35, 0.7), c1=(0.85, 0.85, 0.83), c2=(1.0, 1.0, 0.98), seed=3,
                         emit=0.6, name="dust"), "dust")
    k.tag(A.speed_lines((1.9, 0.3, 1.4), n=10, spread=(0.4, 0.2), length=(0.8, 1.6), dirn=(1, 0, 0.05), color=(1, 1, 1), strength=4,
                        seed=4, name="impact_lines"), "dust")
    k.camera((1.6, -5.6, 1.2), (1.6, 0.5, 1.2), lens=37)
    k.post(posterize=9, ink=0.9, saturation=1.05, contrast=8, vignette=0.15)
