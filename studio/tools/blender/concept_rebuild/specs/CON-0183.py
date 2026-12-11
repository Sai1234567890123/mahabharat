"""CON-0183 Full-body action playblast: low crouched warrior lunge with swept-back staff and 2D white wind-smear."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Checkered Course Acrobatics & 2D Wind Smear"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Agile warrior in ultra-low crouched spring/landing lunge", src="description / animation", tags=["warrior"], min=0.04),
    dict(item="Dark wooden staff swept back behind the crouched warrior", src="description / palette", tags=["staff"], min=0.002),
    dict(item="Crisp white 2D air-swipe smear and ring behind trailing foot", src="description / vfx", tags=["smear"], min=0.005),
    dict(item="Checkered obstacle test course blocks and slate-teal backdrop", src="description / palette", tags=["course"], min=0.35),
    dict(item="Dynamic ~40mm action tracking framing", src="camera", cam=dict(lens_min=32, lens_max=48)),
    dict(item="Clean viewport playblast lighting with crisp ground contact shadow", src="lighting", visual=True),
    dict(item="Spider-Verse / stylized 3D playblast look with stark white 2D FX", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import moves
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.35, 0.38), horizon=(0.30, 0.42, 0.44), ground=(0.15, 0.17, 0.19), strength=0.85)

    # Checkered slate-teal backdrop + neutral charcoal ground + greyscale obstacle blocks
    chk = _agent3.checker_mat("course_checker", (0.20, 0.34, 0.37), (0.30, 0.45, 0.47), scale=6.0, rough=0.9)
    floor_m = k.mat("course_floor", (0.16, 0.17, 0.19), rough=0.85, spec=0.2)
    block_m = k.mat("course_block", (0.34, 0.36, 0.38), rough=0.75, spec=0.25)

    for o in (
        k.plane("course_ground", 40, 40, (0, 4, 0), floor_m),
        k.plane("course_wall", 28, 12, (0, 8.5, 5.0), chk, rot=(90, 0, 0)),
        k.box("obs_left", (1.6, 1.4, 1.1), (-2.1, 2.2, 0.55), block_m),
        k.box("obs_step", (1.2, 1.2, 0.55), (-1.4, 0.8, 0.275), block_m),
        k.box("obs_right", (1.8, 1.6, 1.45), (2.4, 2.8, 0.725), block_m),
        k.cyl("obs_pillar", 0.45, 2.2, (1.5, 4.2, 0.0), block_m, seg=16),
    ):
        k.tag(o, "course")

    # Agile warrior in ultra-low crouched lunge
    arj = k.hero("arjuna", (0.15, 0.0, 0.0), face=-62, pose_name="sword_draw", tag_name="warrior")
    arj.move("torso", (0, -0.08, -0.34))
    arj.move("foot_ik.L", (0.25, -0.32, 0))
    arj.move("foot_ik.R", (-0.38, 0.38, 0))
    arj.turn("chest", "X", 28, keep=True)
    moves.arm(arj, "R", (-0.45, 0.55, -0.15), (-0.65, 0.75, -0.05), (-0.75, 0.9, 0.05))
    moves.arm(arj, "L", (0.45, -0.45, -0.45), (0.35, -0.65, -0.55), (0.25, -0.75, -0.6))
    arj.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Swept-back dark wooden staff
    wood_m = k.mat("dark_staff", (0.12, 0.07, 0.035), rough=0.55)
    staff = k.cyl("staff", 0.025, 2.1, (-0.85, 0.35, 0.55), wood_m, seg=10, rot=(68, -18, 45))
    k.tag(staff, "staff")

    # Crisp white 2D wind-smear & concentric ring behind trailing foot
    white_m = k.emission("white_2d", (0.98, 0.99, 1.0), 4.5)
    sm1 = k.smear((-0.55, 0.25, 0.35), 0.78, 130, 250, width=0.14, color=(1, 1, 1), strength=5.0,
                  plane_rot=(82, 10, -25), name="wind_smear")
    sm2 = k.ribbon("slide_streak", [(-1.35, 0.55, 0.08), (-0.7, 0.35, 0.11), (-0.15, 0.15, 0.16)],
                   [0.02, 0.10, 0.04], white_m, up=(0, 0, 1))
    ring = k.torus("launch_ring", 0.42, 0.018, (-1.15, 0.45, 0.38), white_m, rot=(78, 0, -40), seg=48, minor=6)
    for o in (sm1, sm2, ring):
        o.visible_shadow = False
        k.tag(o, "smear")

    # Clean flat directional playblast lighting with crisp ground shadow
    k.sun(azimuth=-35, elevation=52, color=(1.0, 0.98, 0.95), strength=3.2, angle=4)
    k.light("AREA", (0.0, -4.0, 4.5), color=(0.85, 0.92, 0.96), energy=450, size=5.0, target=(0.15, 0.0, 0.7))

    k.camera((0.4, -5.0, 1.05), (0.0, 0.5, 0.9), lens=40)
    k.post(bloom=0.2, bloom_threshold=0.95, posterize=16, ink=0.75, ink_color=(0.04, 0.05, 0.06), contrast=4, vignette=0.15)
