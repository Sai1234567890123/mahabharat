"""CON-0093 Monochromatic Crimson Eye-Glow Loom (Kurukshetra, ChariotDuel). Villain torso sunk in red haze, eyes burning, REF-0031."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Monochromatic Crimson Eye-Glow Loom"
TARGET_CELL = (6, 6)
CHECKLIST = [
    dict(item="Villain torso and head looming, only dark contours readable", src="description / assets", tags=["villain"], min=0.2),
    dict(item="Bright white-gold eyes breaking through the haze", src="description / lighting", tags=["eyes"], min=0.0008,
         where="upper_half"),
    dict(item="Dense red fog (mist pass + crimson haze plate)", src="lighting / assets", tags=["fog"], min=0.3),
    dict(item="Low 85 mm close-up", src="camera", cam=dict(lens_min=80, pitch_min=2)),
    dict(item="Deep monochromatic crimson haze, dark silhouette contours", src="description / palette", visual=True),
    dict(item="Dread: eyes are the only bright points", src="story / lighting", visual=True),
    dict(item="2D cel anime look with ink contours and glow", src="style", visual=True),
]
VISUAL = {4: "partial: deep crimson field with a black ink-contoured torso, but the compositor bloom from the eyes washes the "
               "face pale, so it is not monochrome crimson (try bloom ~0.2); volume fog was replaced by mist + haze plate "
               "because Cycles volume at 8 samples turned the eyes to speckle noise",
          5: "partial: eyes are the brightest points, but the bloom halo lights the whole face, which softens the dread",
          6: "pass: posterized cel shading with heavy ink contours"}


def build(k):
    import bpy
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.006, 0.005), horizon=(0.12, 0.015, 0.012), ground=(0.06, 0.006, 0.005), strength=1.0)
    k.ground(c1=(0.05, 0.006, 0.005), c2=(0.08, 0.01, 0.008), scale=1.0, bump=0.2)
    dark = k.mat("villain_m", (0.08, 0.01, 0.01), rough=0.6)
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="stand", scale=1.0, tag_name="villain", silhouette=dark)
    bpy.context.view_layer.update()
    hb = h.rig.matrix_world @ h.pb["DEF-spine.006"].matrix if "DEF-spine.006" in h.pb else None
    rest = h.rig.data.bones["DEF-spine.006"].head_local if "DEF-spine.006" in h.rig.data.bones else None
    off = (hb.translation - rest) if (hb is not None and rest is not None) else Vector((0, 0, 0))

    cam = (0.0, -1.3, 1.56)
    gold = k.emission("eye_m", (1.0, 0.92, 0.7), 40.0)
    for x, nm in ((0.031, "eyeR"), (-0.031, "eyeL")):
        e = k.sphere(nm, 0.02, Vector((x, -0.128, 1.664)) + off, gold, seg=12, scale=(1.3, 0.45, 0.5))
        e.rotation_euler = (0, -0.25 if x > 0 else 0.25, 0)
        e.visible_shadow = False
        e.visible_diffuse = False
        e.visible_glossy = False
        k.tag(e, "eyes")
    eye_c = Vector((0, -0.13, 1.662)) + off

    # red haze: a dense crimson volume in front of and around him, back-lit by red rims
    fog = k.plane("haze", 8, 5, (0, 1.2, 1.6), k.emission("haze_m", (0.5, 0.06, 0.04), 0.6), rot=(90, 0, 0))
    fog.visible_shadow = False
    k.tag(fog, "fog")
    k.light("AREA", (-1.2, 1.6, 2.2), (1.0, 0.08, 0.04), 50, 1.5, target=tuple(eye_c))
    k.light("AREA", (1.3, 1.4, 1.8), (1.0, 0.12, 0.05), 40, 1.5, target=tuple(eye_c))
    k.light("AREA", (0, -3, 0.6), (1.0, 0.15, 0.1), 3, 3.0, target=tuple(eye_c))

    k.camera(cam, tuple(eye_c + Vector((0, 0, -0.03))), lens=85, dof_target=tuple(eye_c), fstop=4.0)
    k.post(mist=(0.6, 3.0, (0.45, 0.05, 0.04), 0.45), bloom=0.6, posterize=8, ink=1.0, saturation=0.85, contrast=12, vignette=0.4, tint=(1.0, 0.15, 0.1, 0.3))
