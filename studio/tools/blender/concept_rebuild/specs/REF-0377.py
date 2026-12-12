"""REF-0377 Quiet emotional Karna beside translucent blush-gold veil (9:16 vertical drama): warm amber-lit Karna
in calm side-three-quarter contemplation beside a sheer translucent pink-gold gossamer curtain and carved sandstone
palace archways against a shadowed interior backdrop."""
import math

TITLE = "Karna beside translucent blush-gold veil and warm sandstone arch"
TARGET_CELL = (0, 5)
CHECKLIST = [
    dict(item="Karna in calm reflective stance beside the gossamer veil", src="start_beats / shot_scale", tags=["karna"], min=0.08, where="center"),
    dict(item="Translucent blush-pink and gold gossamer veil curtain", src="start_beats / blender_tasks", tags=["veil"], min=0.10),
    dict(item="Warm sandstone carved palace archways behind", src="start_beats / lighting", tags=["sandstone_arch"], min=0.18),
    dict(item="Soft shadowed interior backdrop", src="palette / atmosphere", tags=["backdrop"], min=0.10),
    dict(item="Eye-level medium-portrait framing", src="camera_angle", cam=dict(lens_min=38, z_min=1.0, z_max=2.0, pitch_min=-6, pitch_max=6)),
    dict(item="Warm golden-amber veil interior light with soft translucent sheen", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def _sheer_veil_mat(name, color=(0.88, 0.58, 0.56), alpha=0.52):
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Emission Color"].default_value = (1.0, 0.72, 0.56, 1)
    b.inputs["Emission Strength"].default_value = 0.18
    return m


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses2(k)

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.04, 0.03), horizon=(0.18, 0.10, 0.06), ground=(0.04, 0.025, 0.02), strength=0.6)

    sand = k.mat_noise("veil_sand", (0.42, 0.28, 0.18), (0.62, 0.44, 0.28), scale=2.0, rough=0.72, bump=0.35)
    dark_int = k.mat("int_shadow", (0.04, 0.025, 0.02), rough=0.88)

    # Interior sandstone archways & dark backdrop
    bd = k.plane("veil_bd", 10.0, 10.0, (0.0, 4.5, 1.8), dark_int, rot=(90, 0, 0))
    fl = k.plane("veil_fl", 12.0, 12.0, (0.0, 2.0, 0.0), sand)
    k.tag(bd, "backdrop")
    k.tag(fl, "sandstone_arch")

    for x in (-1.3, 1.3):
        p = k.pillar((x, 2.8, 0.0), h=3.8, r=0.25, m=sand, name=f"vp_{x}")
        k.tag(p, "sandstone_arch")
    a = k.arch((-1.3, 2.8, 4.0), (1.3, 2.8, 4.0), 1.1, 0.42, sand, name="veil_arch", pointed=0.8)
    k.tag(a, "sandstone_arch")

    # Calm smiling Karna beside the veil
    ka = k.hero("karna", (-0.18, 1.2, 0.0), -22, "counsel", tag_name="karna")
    A.slim(ka, 1)

    # Translucent blush-pink & gold gossamer veil curtain in foreground right/left edge
    veil_m = _sheer_veil_mat("gossamer_veil", (0.90, 0.60, 0.58), alpha=0.55)
    v1 = A.drape(k, "veil_fg_r", 0.95, 2.8, (0.58, 0.25, 0.0), 14, veil_m, folds=7, depth=0.07)
    v2 = A.drape(k, "veil_fg_l", 0.70, 2.8, (-0.75, 0.45, 0.0), -12, veil_m, folds=5, depth=0.06)
    k.tag(v1, "veil")
    k.tag(v2, "veil")

    k.light("AREA", (-1.8, -1.5, 2.6), (1.0, 0.76, 0.46), 420, 1.8, target=(0.0, 1.2, 1.45))
    k.light("AREA", (1.6, 2.2, 2.8), (1.0, 0.65, 0.42), 260, 2.0, target=(0.3, 0.8, 1.45))

    k.camera((0.0, -3.6, 1.45), (0.0, 1.0, 1.50), lens=50)
    k.post(bloom=0.45, contrast=6, saturation=1.12, vignette=0.28)
