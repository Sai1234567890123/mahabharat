"""REF-0372 Karna dialogue monologue close-up (9:16 vertical reel with 4:5 letterbox framing): intimate eye-level
head-and-shoulders close-up of Karna speaking earnestly with a red tilak on his brow, softly lit from the front
against cool slate-blue sky tones and warm fiery-orange foliage bokeh orbs."""
import math
import random

TITLE = "Karna intimate monologue close-up with slate-blue & orange bokeh"
TARGET_CELL = (1, 4)
CHECKLIST = [
    dict(item="Karna head-and-shoulders portrait filling the center frame", src="shot_scale / start_beats", tags=["karna"], min=0.14, where="center"),
    dict(item="Crimson tilak mark on Karna's forehead", src="palette / description", tags=["tilak"], min=0.0005),
    dict(item="Warm fiery-orange out-of-focus foliage bokeh discs behind", src="lighting / vfx_elements", tags=["bokeh_lights"], min=0.04),
    dict(item="Soft cool slate-blue atmospheric backdrop", src="lighting / palette", tags=["backdrop"], min=0.18),
    dict(item="Top and bottom dark letterbox framing bars", src="art_style", tags=["letterbox"], min=0.12),
    dict(item="Eye-level portrait close-up with shallow depth-of-field", src="camera_angle / shot_scale", cam=dict(lens_min=55, pitch_min=-8, pitch_max=8, dof=True)),
    dict(item="Warm frontal skin key light balanced against cool slate-blue and fiery orange bokeh", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib, bpy
    from mathutils import Vector, Matrix
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses2(k)

    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.14, 0.24, 0.36), horizon=(0.28, 0.40, 0.52), ground=(0.10, 0.12, 0.16), strength=0.9)

    # Karna close-up facing slightly camera-left
    ka = k.hero("karna", (0.0, 0.0, 0.0), 16, "counsel", tag_name="karna")
    A.slim(ka, 2)
    hd = A.bone_world(ka, "head")
    hx, hy, hz = hd.x, hd.y, hd.z

    # Crimson tilak on forehead
    tilak = k.box("red_tilak", (0.018, 0.02, 0.048), (hx - 0.025, hy - 0.115, hz + 0.045),
                  k.mat("tilak_red", (0.85, 0.08, 0.06), 0.45), rot=(0, 0, 16))
    k.tag(tilak, "tilak")

    # Cool slate-blue atmospheric backdrop + fiery orange bokeh orbs far behind
    bd = k.plane("slate_backdrop", 8.0, 8.0, (0.0, 5.2, hz),
                 A.gradient_emit("slate_boke_bg", (0.14, 0.24, 0.36), (0.28, 0.42, 0.56), 1.1, axis="Y", lo=-4, hi=4),
                 rot=(90, 0, 0))
    k.tag(bd, "backdrop")

    rnd = random.Random(72)
    bokeh_o = k.glow_falloff("or_bokeh", (1.0, 0.48, 0.10), 6.0, 0.8)
    bokeh_b = k.glow_falloff("bl_bokeh", (0.38, 0.72, 0.96), 4.0, 0.8)
    for bi in range(18):
        bx = rnd.uniform(-1.3, 1.3)
        bz = hz + rnd.uniform(-1.1, 1.1)
        by = rnd.uniform(3.4, 4.8)
        bk = k.disc(f"boke{bi}", rnd.uniform(0.14, 0.32), (bx, by, bz), bokeh_o if bi % 3 != 0 else bokeh_b, rot=(90, 0, 0), seg=24)
        bk.visible_shadow = False
        k.tag(bk, "bokeh_lights")

    # Warm frontal portrait key + cool rim
    k.light("AREA", (hx - 0.9, hy - 1.4, hz + 0.35), (1.0, 0.82, 0.64), 160, 0.9, target=(hx, hy, hz))
    k.light("AREA", (hx + 1.2, hy + 0.8, hz + 0.4), (0.42, 0.68, 0.95), 95, 0.8, target=(hx, hy, hz))

    cam = (hx - 0.08, hy - 1.65, hz - 0.02)
    k.camera(cam, (hx, hy, hz - 0.03), lens=72, dof_target=(hx, hy, hz), fstop=1.8)

    # Top & bottom dark letterbox bars (4:5 framing inside 9:16 portrait)
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.4
    hh = d * 18.0 / 72.0
    hw = hh * 9.0 / 16.0
    lb_m = k.emission("lb_blk", (0.01, 0.01, 0.012), 0.1)
    for nm, y_pos in (("lb_top", hh * 0.85), ("lb_bot", -hh * 0.85)):
        o = k.plane(nm, 2.2 * hw, hh * 0.32, (0, 0, 0), lb_m)
        o.matrix_world = M @ Matrix.Translation(Vector((0, y_pos, -d)))
        o.visible_shadow = False
        k.tag(o, "letterbox")

    k.post(bloom=0.45, contrast=6, saturation=1.12, vignette=0.22)
