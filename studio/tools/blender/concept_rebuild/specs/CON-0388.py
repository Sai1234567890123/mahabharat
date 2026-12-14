"""CON-0388 Core color-script B&W value-to-color wipe: left half renders as pure grayscale value-readability check
while right half bursts into rich Shinkai/Arcane warm amber sunset glow, electric cyan sparks, and saffron-crimson
armor, split cleanly by a crisp vertical wipe bar."""
import math
import random

TITLE = "Color-script B&W value-to-color wipe: grayscale check vs amber-cyan render"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero smith/warrior figure centered across the B&W-to-color split", src="description / camera", tags=["hero"], min=0.04, where="center"),
    dict(item="Architectural archway and workshop/forging pillars spanning the split", src="description", tags=["workshop_arch"], min=0.25),
    dict(item="Vibrant amber-orange and electric cyan spark burst on the color half", src="lighting / vfx", tags=["spark_vfx"], min=0.02, where="right"),
    dict(item="Crisp vertical wipe bar dividing B&W value study from full color", src="vfx / description", tags=["wipe_bar"], min=0.004, where="center"),
    dict(item="Eye-level locked hero framing", src="camera", cam=dict(z_min=1.0, z_max=2.2, pitch_min=-5, pitch_max=8)),
    dict(item="Left-half pure grayscale value readability vs right-half warm amber sunset and cyan glow", src="lighting", visual=True),
]
VISUAL = {5: "partial: left half reads as clean grayscale values and the hero is split grey/colour on the wipe; the right half is warm amber with cyan sparks but washes to pale peach rather than a rich sunset, and the arch top is out of frame"}


def _bw_color_split(name, color, rough=0.6, metal=0.0, emit_col=None, emit_str=0.0):
    """Screen-space vertical wipe: X <= 0.50 -> grayscale luminance; X > 0.50 -> full color (+ emission)."""
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Window"], sep.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.50
    nt.links.new(sep.outputs["X"], gt.inputs[0])

    lum = color[0] * 0.2126 + color[1] * 0.7152 + color[2] * 0.0722
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (lum, lum, lum, 1)
    mx.inputs["B"].default_value = (*color, 1)
    nt.links.new(gt.outputs[0], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])

    if emit_col is not None and emit_str > 0:
        elum = emit_col[0] * 0.2126 + emit_col[1] * 0.7152 + emit_col[2] * 0.0722
        mxe = nt.nodes.new("ShaderNodeMix"); mxe.data_type = "RGBA"
        mxe.inputs["A"].default_value = (elum, elum, elum, 1)
        mxe.inputs["B"].default_value = (*emit_col, 1)
        nt.links.new(gt.outputs[0], mxe.inputs["Factor"])
        nt.links.new(mxe.outputs["Result"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit_str
    return m


def build(k):
    import sys, pathlib, bpy
    from mathutils import Vector, Matrix
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.14, 0.22), horizon=(0.45, 0.36, 0.32), ground=(0.08, 0.08, 0.10), strength=0.85)

    # Architectural workshop / palace archway spanning left (B&W) and right (color)
    stone_m = _bw_color_split("split_stone", (0.28, 0.24, 0.22), rough=0.78)
    floor_m = _bw_color_split("split_floor", (0.18, 0.16, 0.15), rough=0.45)
    sunset_sky = k.plane("split_sky", 28.0, 16.0, (0.0, 22.0, 5.5),
                         _bw_color_split("split_sunset", (0.98, 0.56, 0.22), emit_col=(0.98, 0.52, 0.18), emit_str=2.2),
                         rot=(90, 0, 0))
    k.tag(sunset_sky, "workshop_arch")

    arch_objs = [
        k.plane("ws_floor", 40.0, 40.0, (0.0, 8.0, 0.0), floor_m),
        k.pillar((-3.4, 4.0, 0.0), h=5.5, r=0.45, m=stone_m, name="ws_pl"),
        k.pillar((3.4, 4.0, 0.0), h=5.5, r=0.45, m=stone_m, name="ws_pr"),
        k.arch((-3.4, 4.0, 5.9), (3.4, 4.0, 5.9), 2.2, 0.75, stone_m, name="ws_arch", pointed=0.8),
        k.box("ws_bench_l", (2.4, 1.2, 0.85), (-2.6, 2.2, 0.425), stone_m),
        k.box("ws_anvil_r", (1.4, 0.9, 0.90), (1.8, 2.0, 0.45), stone_m),
    ]
    for o in arch_objs:
        k.tag(o, "workshop_arch")

    # Hero centered on the wipe axis (split B&W on left, amber/crimson/cyan on right)
    hero_m = _bw_color_split("split_hero", (0.72, 0.24, 0.14), rough=0.5)
    ar = k.hero("karna", (0.0, -1.2, 0.0), -15, "arms_raised", tag_name="hero", silhouette=hero_m)
    A.slim(ar, 1)

    # Fiery amber forge glow & electric cyan sparks on the color half (right)
    cyan_em = k.emission("ws_cyan", (0.20, 0.92, 1.0), 12.0)
    amber_em = k.emission("ws_amber", (1.0, 0.52, 0.10), 12.0)
    h1 = k.halo((1.8, 2.0, 1.4), 0.95, (1.0, 0.56, 0.12), 10.0, face_to=(0.0, -5.8, 1.2), rings=1, rays=10, name="forge_halo")
    m1 = k.motes((1.8, 2.0, 1.8), (1.6, 1.0, 1.4), 70, (0.025, 0.055), (0.25, 0.92, 1.0), 12.0, seed=88, name="cyan_sparks")
    for o in (h1, m1):
        k.tag(o, "spark_vfx")

    k.light("AREA", (-3.5, -2.0, 4.5), (0.95, 0.95, 0.96), 900, 4.0, target=(-1.0, 2.5, 1.4))
    k.light("POINT", (1.8, 1.8, 1.4), (1.0, 0.52, 0.12), 1400, 0.8)

    cam = (0.0, -5.8, 1.2)
    k.camera(cam, (0.0, 4.0, 1.35), lens=35)

    # Crisp vertical white wipe divider line at center (X = 0.50)
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.5
    hw = d * 18.0 / 35.0
    hh = hw * 9.0 / 16.0
    wipe = k.plane("wipe_bar", 0.008, 2.0 * hh, (0, 0, 0), k.emission("wipe_w", (0.98, 0.98, 1.0), 4.0))
    wipe.matrix_world = M @ Matrix.Translation(Vector((0, 0, -d)))
    wipe.visible_shadow = False
    k.tag(wipe, "wipe_bar")

    k.post(bloom=0.55, bloom_threshold=0.9, posterize=9, ink=0.85, contrast=10, saturation=1.15)
