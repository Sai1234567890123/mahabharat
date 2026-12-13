"""CON-0089 Macro Divine Iris Glow Cut (REF-0030): smash-cut from the gold flash into a 135 mm macro of Karna's eye,
molten gold light burning inside the iris, intense warm key blowing the skin to cream-gold, a few rising embers."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Macro Divine Iris Glow Cut"
TARGET_CELL = (7, 6)
CHECKLIST = [
    dict(item="Extreme macro close-up: Karna's eye region fills the frame", src="description / camera", tags=["karna"], min=0.6),
    dict(item="Iris glowing with molten gold light", src="description / lighting", tags=["iris"], min=0.004),
    dict(item="Rising golden embers of the transformation aura", src="vfx", tags=["embers"], min=0.001),
    dict(item="135 mm macro eye ECU, shallow focus", src="camera", cam=dict(lens_min=120, dof=True)),
    dict(item="Intense warm key + glowing iris emission", src="lighting", visual=True),
    dict(item="Anime cel look (flat shading, ink edges), cream-gold / red-iris palette of the reel", src="style", visual=True),
]
VISUAL = {}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.3)
    k.world_sky(zenith=(0.08, 0.01, 0.008), horizon=(0.2, 0.04, 0.02), ground=(0.05, 0.01, 0.01), strength=1.0)
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="stand", scale=1.0)
    bpy.context.view_layer.update()
    hb = h.rig.matrix_world @ h.pb["DEF-spine.006"].matrix if "DEF-spine.006" in h.pb else None
    rest = h.rig.data.bones["DEF-spine.006"].head_local if "DEF-spine.006" in h.rig.data.bones else None
    off = (hb.translation - rest) if (hb is not None and rest is not None) else Vector((0, 0, 0))
    eye = Vector((0.031, -0.112, 1.662)) + off   # face_rig.KARNA eye landmark

    # molten iris: dark crimson ring, gold core, white-hot catchlight (sits on the eye surface, facing camera)
    ring = k.disc("iris_ring", 0.0055, (0, 0, 0), k.emission("iris_red", (0.55, 0.05, 0.02), 3.0), rot=(90, 0, 0))
    core = k.disc("iris_core", 0.0037, (0, -0.0004, 0), k.emission("iris_gold", (1.0, 0.62, 0.12), 14.0), rot=(90, 0, 0))
    pup = k.disc("iris_pupil", 0.0016, (0, -0.0008, 0.0012), k.emission("iris_hot", (1.0, 0.95, 0.8), 40.0), rot=(90, 0, 0))
    iris = k.join([ring, core, pup], "iris")
    iris.location = eye + Vector((0, -0.0035, 0))
    iris.visible_shadow = False
    k.tag(iris, "iris")
    k.light("POINT", tuple(eye + Vector((0, -0.02, 0))), (1.0, 0.6, 0.15), 0.4, 0.005)

    # intense warm key from upper camera-left, gold bounce from below
    k.light("AREA", tuple(eye + Vector((-0.5, -0.7, 0.5))), (1.0, 0.8, 0.45), 120, 0.6, target=tuple(eye))
    k.light("AREA", tuple(eye + Vector((0.3, -0.6, -0.4))), (1.0, 0.55, 0.15), 40, 0.6, target=tuple(eye))

    em = A.embers(tuple(eye + Vector((0.02, -0.05, 0.0))), (0.035, 0.01, 0.022), n=22, color=(1.0, 0.7, 0.2), strength=20, seed=9,
                  streak=0.02, dirn=(0.1, 0, 1))
    k.tag(em, "embers")

    cam = eye + Vector((0.05, -0.30, 0.012))
    k.camera(tuple(cam), tuple(eye + Vector((-0.004, 0, -0.002))), lens=135, roll=-14, dof_target=tuple(eye), fstop=11.0)
    k.post(bloom=0.7, posterize=8, ink=0.9, saturation=1.15, contrast=10, vignette=0.25)
