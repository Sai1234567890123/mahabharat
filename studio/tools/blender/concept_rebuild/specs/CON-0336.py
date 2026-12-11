"""CON-0336 Rapid Dev/QA clay-shaded look-dev breakdown: low-angle monumental upward shot of a colossal guardian
figure among city towers, split diagonally across the frame between fiery soot-and-ember VFX comp on the left and a
clean matte neutral-grey clay Detail Lighting pass under cool blue-white light on the right, with green tracking
gizmos and diagonal wipe bar."""
import math
import random

TITLE = "Colossal guardian look-dev breakdown: fiery comp vs matte grey clay Detail Lighting wipe"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal towering guardian figure seen from low upward angle", src="description / camera", tags=["colossus"], min=0.10),
    dict(item="Flanking city towers framing the colossal figure", src="description", tags=["towers"], min=0.12),
    dict(item="Fiery orange-amber explosion rim glow and embers on the lit half", src="lighting / palette", tags=["fire_vfx"], min=0.02, where="left"),
    dict(item="Green motion-tracking gizmo crosshairs over the subject", src="vfx", tags=["trackers"], min=0.003),
    dict(item="Diagonal clay-pass wipe bar and UE5 Detail Lighting header strip", src="art style / description", tags=["wipe_ui"], min=0.02),
    dict(item="Low-angle monumental upward hero framing", src="camera", cam=dict(z_max=2.2, pitch_min=8)),
    dict(item="Diagonal wipe between fiery orange-amber night VFX comp and cool blue-white matte grey clay pass", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def _split_mat(name, lit_col, clay_col=(0.46, 0.48, 0.52), rough_lit=0.55):
    """Screen-space diagonal split shader: lower-left = dark lit PBR, upper-right = matte neutral grey clay."""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Window"], sep.inputs[0])
    mad = nt.nodes.new("ShaderNodeMath"); mad.operation = "MULTIPLY_ADD"; mad.inputs[1].default_value = 0.65
    nt.links.new(sep.outputs["Y"], mad.inputs[0])
    nt.links.new(sep.outputs["X"], mad.inputs[2])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.80
    nt.links.new(mad.outputs[0], gt.inputs[0])

    mx_c = nt.nodes.new("ShaderNodeMix"); mx_c.data_type = "RGBA"
    mx_c.inputs["A"].default_value = (*lit_col, 1)
    mx_c.inputs["B"].default_value = (*clay_col, 1)
    nt.links.new(gt.outputs[0], mx_c.inputs["Factor"])
    nt.links.new(mx_c.outputs["Result"], b.inputs["Base Color"])

    mx_r = nt.nodes.new("ShaderNodeMix"); mx_r.data_type = "FLOAT"
    mx_r.inputs["A"].default_value = rough_lit
    mx_r.inputs["B"].default_value = 0.90
    nt.links.new(gt.outputs[0], mx_r.inputs["Factor"])
    nt.links.new(mx_r.outputs["Result"], b.inputs["Roughness"])
    return m


def build(k):
    import bpy
    from mathutils import Vector, Matrix

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.06, 0.10), horizon=(0.14, 0.13, 0.16), ground=(0.03, 0.03, 0.04), strength=0.8)

    # Split ground
    gnd_m = _split_mat("split_gnd", (0.05, 0.045, 0.04), (0.40, 0.42, 0.45), 0.75)
    gnd = k.plane("ground", 220, 220, (0, 20, 0), gnd_m)
    k.tag(gnd, "ground")

    # Colossal towering guardian figure
    col_m = _split_mat("split_colossus", (0.06, 0.05, 0.05), (0.50, 0.52, 0.56), 0.45)
    col = k.guardian_statue((0.0, 14.0, 0.0), h=16.0, m=col_m, face=-12, weapon="gada", name="colossus")
    k.tag(col, "colossus")

    # Flanking city towers & temple spires
    tow_m = _split_mat("split_towers", (0.07, 0.07, 0.08), (0.48, 0.50, 0.54), 0.65)
    for tx, ty, tw, th, rot in ((-9.0, 10.0, 4.2, 16.0, 12), (9.5, 11.5, 4.4, 17.5, -10),
                                (-14.5, 22.0, 5.5, 24.0, 8), (14.0, 24.0, 5.5, 25.0, -8)):
        t = k.box(f"tower_{tx}", (tw, tw, th), (tx, ty, th * 0.5), tow_m, rot=(0, 0, rot))
        k.tag(t, "towers")
    sp_l = k.spire((-5.5, 19.0, 0.0), h=18.0, r=3.0, m=tow_m, name="spire_l")
    sp_r = k.spire((6.2, 20.0, 0.0), h=19.0, r=3.2, m=tow_m, name="spire_r")
    k.tag(sp_l, "towers")
    k.tag(sp_r, "towers")

    # Left-side fiery explosion glow, smoke, and embers
    smoke_m = k.mat("soot_smoke", (0.08, 0.05, 0.04), 0.95)
    k.tag(A_blobs_local(k, "soot_l", (-5.5, 13.0, 3.5), (3.5, 2.0, 2.5), 10, (1.2, 2.2), smoke_m), "fire_vfx")
    k.tag(k.halo((-4.2, 13.5, 4.5), 3.6, (1.0, 0.45, 0.08), 14.0, face_to=(0.0, -14.0, 1.4), rings=2, rays=10, name="blast_l"), "fire_vfx")
    k.tag(k.motes((-4.0, 12.0, 5.0), (4.5, 3.0, 4.0), 90, (0.04, 0.12), (1.0, 0.6, 0.15), 14.0, seed=4, name="embers"), "fire_vfx")

    # Green motion-tracking gizmo crosshairs
    gm = k.emission("trk_green", (0.1, 1.0, 0.25), 6.0)
    for ti, (tx, ty, tz) in enumerate(((-1.2, 10.5, 9.2), (0.8, 10.2, 12.4), (-2.2, 10.8, 6.2), (2.4, 10.4, 8.2))):
        h_bar = k.box(f"trk_h{ti}", (0.75, 0.03, 0.05), (tx, ty, tz), gm)
        v_bar = k.box(f"trk_v{ti}", (0.05, 0.03, 0.75), (tx, ty, tz), gm)
        h_bar.visible_shadow = v_bar.visible_shadow = False
        k.tag(h_bar, "trackers")
        k.tag(v_bar, "trackers")

    # Lighting: fiery orange rim/explosion on left, cool blue-white Detail Lighting key on right
    k.light("AREA", (-11.0, 11.0, 6.0), (1.0, 0.42, 0.08), 8000, 5.0, target=(0.0, 14.0, 8.0))
    k.light("AREA", (14.0, -4.0, 18.0), (0.68, 0.84, 1.0), 9000, 8.0, target=(0.0, 14.0, 8.0))

    cam_loc = (0.0, -14.0, 1.4)
    k.camera(cam_loc, (0.0, 14.0, 9.5), lens=26)

    # Diagonal wipe bar + UE5 top-right Detail Lighting bar in front of camera
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.55
    hw = d * 18.0 / 26.0
    hh = hw * 9.0 / 16.0
    wipe_m = k.emission("wipe_white", (0.95, 0.85, 0.65), 4.0)
    ui_bg = k.emission("ue_bar", (0.08, 0.08, 0.09), 1.0)
    ui_pill = k.emission("ue_pill", (0.22, 0.45, 0.75), 1.5)

    def card(name, w, h, x, y, m, rz=0.0):
        o = k.plane(name, w, h, (0, 0, 0), m, rot=(0, 0, rz))
        o.matrix_world = M @ Matrix.Translation(Vector((x, y, -d))) @ Matrix.Rotation(math.radians(rz), 4, "Z")
        o.visible_shadow = False
        return o

    # Diagonal wipe line matching X + 0.65*Y = 0.80 in screen window space
    wipe = card("wipe_line", 0.008, 2.4 * hh, 0.04 * hw, 0.0, wipe_m, rz=-33.0)
    top_bar = card("ue_top", 2.0 * hw, hh * 0.10, 0.0, hh * 0.95, ui_bg)
    pill = card("ue_detail_pill", hw * 0.36, hh * 0.06, hw * 0.72, hh * 0.95, ui_pill)
    for o in (wipe, top_bar, pill):
        k.tag(o, "wipe_ui")

    k.post(mist=(18, 70, (0.12, 0.14, 0.18), 0.3), bloom=0.55, contrast=8, saturation=1.1, vignette=0.2)


def A_blobs_local(k, name, center, spread, n, r, m):
    import random as _r
    rnd = _r.Random(3)
    P = []
    for i in range(n):
        p = (center[0] + rnd.uniform(-spread[0], spread[0]),
             center[1] + rnd.uniform(-spread[1], spread[1]),
             center[2] + rnd.uniform(-spread[2], spread[2]))
        P.append(k.sphere(f"{name}{i}", rnd.uniform(*r), p, m, seg=10, scale=(1.3, 1.0, 0.8)))
    return k.join(P, name)
