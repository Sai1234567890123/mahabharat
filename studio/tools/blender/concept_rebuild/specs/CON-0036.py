"""CON-0036 Monochrome Rim Look-Dev Pass: locked frontal bust of Karna in untextured gunmetal clay armour on a
turntable plinth, carved out of pitch black by two hard rim spots behind his shoulders and a hard top light; chrome
and grey look-dev reference balls in the lower corners. Fully desaturated (the concept text's black-and-white pass
wins over the style sheet's emerald accents)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Monochrome Rim Look-Dev Pass"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Armoured hero bust dead centre", src="description / assets (hero armor bust)", tags=["karna"], min=0.12, where="center"),
    dict(item="Turntable plinth under the bust", src="camera_plan (bust turntable)", tags=["turntable"], min=0.01),
    dict(item="Chrome and grey look-dev reference balls", src="description (look-dev pass before texturing)", tags=["lookdev_balls"], min=0.003),
    dict(item="Locked frontal bust framing at chest height", src="camera_plan / style camera_angle", cam=dict(lens_min=50, pitch_min=-10, pitch_max=10)),
    dict(item="Hard 2-point rim lights carving armour edges and shoulder silhouette out of pitch black", src="lighting_plan / style lighting", visual=True),
    dict(item="Monochrome gunmetal, chrome and pure black, untextured clay look", src="description / palette", visual=True),
]
VISUAL = {4: "pass: two hard white rims trace both shoulders, arms and the crown edge, a hard top light catches head and pauldrons, the rest falls to pitch black", 5: "pass: fully desaturated gunmetal clay armour, chrome turntable rim and chrome/grey reference balls on pure black; the reference balls sit at the lower frame edge and the chrome ball reads small (it mirrors black)"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.004, 0.004, 0.004), ground=(0.0, 0.0, 0.0), strength=1.0)

    clay = k.mat("gunmetal_clay", (0.32, 0.32, 0.34), 0.38, metal=0.7)
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="stand", silhouette=clay)
    bpy.context.view_layer.update()
    head = A.bone_pt(h, ["head"]) or Vector((0, 0, 1.6))
    chest = head - Vector((0, 0, 0.3))
    print("CON-0036 head", tuple(round(c, 2) for c in head))

    # turntable pedestal: graphite column with a chrome-rimmed turntable top cutting the figure into a bust
    tt_m = k.mat("turntable_m", (0.05, 0.05, 0.055), 0.3, metal=0.8)
    rim_m = k.mat("turntable_rim", (0.8, 0.8, 0.82), 0.12, metal=1.0)
    top = head.z - 0.46            # bust cut: a pedestal column hides everything below the ribs
    tt = [k.cyl("turntable", 0.5, top, (0, 0, 0), tt_m, seg=64),
          k.cyl("turntable_top", 0.58, 0.05, (0, 0, top - 0.05), tt_m, seg=64),
          k.torus("turntable_ring", 0.58, 0.012, (0, 0, top), rim_m, seg=96, minor=8)]
    for o in tt:
        k.tag(o, "turntable")

    # pitch-black cyclorama (very dark, slight gradient so the frame is not a flat zero)
    k.plane("backdrop", 30, 30, (0, 6, 6), k.mat("backdrop_m", (0.008, 0.008, 0.009), 0.9), rot=(90, 0, 0))
    k.plane("floor", 30, 30, (0, 0, -0.12), k.mat("floor_m", (0.01, 0.01, 0.011), 0.6))

    # hard 2-point rim (behind both shoulders) + hard top-down metallic rim, faint frontal fill to keep form
    for sx in (-1, 1):
        k.light("SPOT", (sx * 1.7, 1.6, head.z + 0.6), color=(1, 1, 1), energy=1400, size=0.05,
                target=(sx * 0.15, 0, head.z - 0.2), spot=35, blend=0.1)
    k.light("SPOT", (0, 0.35, head.z + 2.6), color=(1, 1, 1), energy=900, size=0.05, target=tuple(chest), spot=28, blend=0.1)
    k.light("AREA", (0, -4, head.z), color=(1, 1, 1), energy=25, size=3, target=tuple(chest))

    # look-dev reference balls (chrome + 18% grey) on small stands left/right of the plinth
    cam = Vector((0, -2.9, head.z + 0.02))
    balls = []
    for sx, m in ((-1, k.mat("chrome_ball", (0.95, 0.95, 0.95), 0.02, metal=1.0)), (1, k.mat("grey_ball", (0.18, 0.18, 0.18), 0.5))):
        p = Vector((sx * 0.55, -0.7, top + 0.1))
        balls.append(k.sphere(f"lookdev_ball{sx}", 0.09, tuple(p), m, seg=32))
        balls.append(k.cyl(f"ball_stand{sx}", 0.012, p.z - 0.09 + 0.12, (p.x, p.y, -0.12), k.mat("stand_m", (0.05, 0.05, 0.05), 0.4), seg=8))
    for o in balls:
        k.tag(o, "lookdev_balls")

    k.camera(tuple(cam), tuple(head + Vector((0, 0, -0.04))), lens=55, dof_target=tuple(head), fstop=8.0)
    k.post(bloom=0.15, bloom_threshold=1.5, saturation=0.0, contrast=14, vignette=0.25)
