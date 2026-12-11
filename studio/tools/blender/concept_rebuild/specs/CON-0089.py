"""CON-0089 Macro Divine Iris Glow Cut (Kurukshetra, Karna vs Arjuna). Extreme eye close-up of Karna, REF-0030."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Macro Divine Iris Glow Cut"
TARGET_CELL = (8, 0)
CHECKLIST = [
    dict(item="Extreme macro close-up: Karna's face fills the frame", src="description / camera", tags=["karna"], min=0.6),
    dict(item="Iris glowing with molten gold light", src="description / lighting", tags=["iris"], min=0.004),
    dict(item="Rising golden embers of the aura", src="vfx / animation", tags=["embers"], min=0.001),
    dict(item="135 mm macro eye ECU, shallow focus", src="camera", cam=dict(lens_min=120, dof=True)),
    dict(item="Intense warm key + glowing iris emission against crimson-black", src="lighting / palette", visual=True),
    dict(item="Anime cel look (flat shading, ink edges)", src="style", visual=True),
]
VISUAL = {}


def build(k):
    import bpy
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.005, 0.005), horizon=(0.1, 0.015, 0.01), ground=(0.02, 0.004, 0.004), strength=1.0)
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="stand", scale=1.0)
    bpy.context.view_layer.update()
    hb = h.rig.matrix_world @ h.pb["DEF-spine.006"].matrix if "DEF-spine.006" in h.pb else None
    rest = h.rig.data.bones["DEF-spine.006"].head_local if "DEF-spine.006" in h.rig.data.bones else None
    off = (hb.translation - rest) if (hb is not None and rest is not None) else Vector((0, 0, 0))
    eye = Vector((0.031, -0.113, 1.662)) + off        # Karna's right-of-frame eye (face_rig landmark)

    # glowing iris overlay on the painted eye: molten gold core, crimson rim, black pupil, white catch-light
    gold = k.emission("iris_gold", (1.0, 0.7, 0.15), 6.0)
    red = k.emission("iris_red", (0.7, 0.08, 0.04), 2.0)
    blk = k.mat("pupil", (0.01, 0.005, 0.005), rough=0.2)
    P = [k.disc("iris_rim", 0.0075, eye + Vector((0, -0.0004, 0)), red, rot=(90, 0, 0)),
         k.disc("iris_core", 0.0058, eye + Vector((0, -0.0008, 0)), gold, rot=(90, 0, 0)),
         k.disc("pupil", 0.0022, eye + Vector((0, -0.0012, 0)), blk, rot=(90, 0, 0)),
         k.disc("catch", 0.0011, eye + Vector((-0.0028, -0.0014, 0.0028)), k.emission("catch_m", (1, 1, 1), 10), rot=(90, 0, 0))]
    for o in P:
        o.visible_shadow = False
        k.tag(o, "iris")
    k.light("POINT", tuple(eye + Vector((0, -0.01, 0))), (1, 0.7, 0.2), 0.3, 0.005)

    k.light("AREA", tuple(eye + Vector((-0.8, -0.6, 0.5))), (1, 0.72, 0.4), 120, 0.6, target=tuple(eye))
    k.light("AREA", tuple(eye + Vector((0.7, 0.3, 0.2))), (1, 0.2, 0.1), 40, 0.5, target=tuple(eye))
    em = k.motes(tuple(eye + Vector((0.0, -0.12, 0.0))), (0.05, 0.04, 0.04), n=40, r=(0.0006, 0.0015), color=(1, 0.7, 0.2),
                 strength=12, seed=3, name="embers")
    k.tag(em, "embers")
    cam = eye + Vector((-0.012, -0.36, 0.004))
    k.camera(tuple(cam), tuple(eye + Vector((-0.012, 0, 0))), lens=135, dof_target=tuple(eye), fstop=4.0)
    k.post(bloom=0.6, posterize=10, ink=0.6, saturation=1.25, contrast=8, tint=(1.0, 0.6, 0.3, 0.15))
