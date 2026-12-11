"""CON-0343 Technical 3D VFX lookdev breakdown (Brahmashira planar fracture slicing a war-chariot inside dark grey
#1E1E1E viewport UI): matte clay-shaded chariot hull split down the middle by an emissive cyan-white #7DF9FF
fracture plane, flying Voronoi chunks, dark grid floor, and charcoal/orange UI panels."""
import math
import random

TITLE = "Dark viewport VFX breakdown: clay war-chariot sliced by cyan fracture wave"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Matte neutral-grey clay chariot hull split along the fracture seam", src="description / assets", tags=["hull"], min=0.10),
    dict(item="Emissive cyan-white planar fracture wave and flying hull debris chunks", src="vfx / palette", tags=["fracture"], min=0.04),
    dict(item="Dark charcoal viewport grid stage floor", src="art style / palette", tags=["stage"], min=0.12),
    dict(item="Charcoal #1E1E1E 3D software viewport UI border with orange button accents", src="art style / palette", tags=["ui"], min=0.18),
    dict(item="Three-quarter elevated viewport orbit angle", src="camera", cam=dict(z_min=1.2, z_max=2.8, pitch_min=-18, pitch_max=0)),
    dict(item="Matte clay viewport shading contrasted against high-contrast cyan-white plasma flare and dark UI", src="lighting", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import bpy
    from mathutils import Vector, Matrix

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.04, 0.045), horizon=(0.06, 0.06, 0.07), ground=(0.03, 0.03, 0.035), strength=0.85)

    # Dark viewport grid stage floor
    stage_m = k.mat("vp_floor", (0.04, 0.04, 0.045), rough=0.85)
    grid_m = k.emission("vp_grid", (0.16, 0.17, 0.19), 0.7)
    stage = k.plane("vp_stage", 36.0, 36.0, (0.0, 2.0, 0.0), stage_m)
    k.tag(stage, "stage")
    for gi in range(-8, 9):
        gx = k.box(f"grid_x{gi}", (18.0, 0.018, 0.008), (0.0, 2.0 + gi * 1.0, 0.004), grid_m)
        gy = k.box(f"grid_y{gi}", (0.018, 18.0, 0.008), (gi * 1.0, 2.0, 0.004), grid_m)
        k.tag(gx, "stage")
        k.tag(gy, "stage")

    # Matte neutral grey clay war-chariot hull split across the planar seam
    clay = k.mat("clay_hull", (0.48, 0.50, 0.53), rough=0.72, spec=0.3)
    h1 = k.kit("krk_rank_chariot", (-0.55, 2.0, 0.0), 38, scale=1.05, m=clay)
    h2 = k.kit("krk_chariot_wreck", (0.75, 2.5, 0.0), -28, scale=1.0, m=clay)
    k.tag(h1, "hull")
    k.tag(h2, "hull")

    # Emissive cyan-white (#7DF9FF) planar fracture wave + jagged fracture seams + flying chunks
    cyan_em = k.emission("plasma_cyan", (0.49, 0.98, 1.0), 14.0)
    cyan_soft = k.glow_falloff("plasma_soft", (0.49, 0.98, 1.0), 7.0, 1.5)
    slice_disc = k.disc("fracture_wave", 2.6, (0.15, 2.25, 1.05), cyan_soft, rot=(82, 0, 12), seg=64)
    slice_ring = k.torus("fracture_rim", 2.35, 0.035, (0.15, 2.25, 1.05), cyan_em, rot=(82, 0, 12), seg=64, minor=8)
    slice_disc.visible_shadow = slice_ring.visible_shadow = False
    k.tag(slice_disc, "fracture")
    k.tag(slice_ring, "fracture")

    rnd = random.Random(43)
    for bi in range(4):
        pts = [(0.15 + rnd.uniform(-0.2, 0.2), 1.0 + j * 0.7, 0.2 + j * 0.45 + rnd.uniform(-0.15, 0.15)) for j in range(5)]
        seam = k.ribbon(f"seam{bi}", pts, [0.06, 0.08, 0.07, 0.05, 0.02], cyan_em, up=(0, 1, 0))
        seam.visible_shadow = False
        k.tag(seam, "fracture")
    for ci in range(18):
        ang = rnd.uniform(0, 2 * math.pi)
        rad = rnd.uniform(0.9, 2.4)
        p = (0.15 + math.cos(ang) * rad, 2.2 + rnd.uniform(-0.8, 0.8), 0.45 + abs(math.sin(ang)) * rad * 0.85)
        chk = k.box(f"chunk{ci}", (rnd.uniform(0.12, 0.28), rnd.uniform(0.12, 0.26), rnd.uniform(0.08, 0.2)),
                    p, clay, rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90)))
        k.tag(chk, "fracture")
    k.tag(k.motes((0.15, 2.2, 1.1), (1.8, 1.4, 1.2), 90, (0.015, 0.045), (0.55, 0.98, 1.0), 12.0, seed=8, name="debris_sparks"), "fracture")

    k.light("AREA", (-4.5, -2.5, 5.5), (0.85, 0.90, 0.96), 1400, 5.0, target=(0.1, 2.2, 1.0))
    k.light("POINT", (0.15, 2.2, 1.1), (0.45, 0.96, 1.0), 450, 0.5)

    cam = (-2.8, -4.2, 1.85)
    k.camera(cam, (0.1, 2.0, 0.9), lens=32)

    # Charcoal #1E1E1E Houdini-style viewport UI border + orange highlight buttons
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.5
    hw = d * 18.0 / 32.0
    hh = hw * 9.0 / 16.0
    ui_dark = k.emission("hou_ui", (0.032, 0.032, 0.035), 1.0)
    ui_panel = k.emission("hou_panel", (0.055, 0.055, 0.060), 1.0)
    ui_orange = k.emission("hou_orange", (0.95, 0.42, 0.06), 1.6)

    def card(name, w, h, x, y, m):
        o = k.plane(name, w, h, (0, 0, 0), m)
        o.matrix_world = M @ Matrix.Translation(Vector((x, y, -d)))
        o.visible_shadow = False
        return o

    ui_objs = [
        card("ui_top", 2.0 * hw, hh * 0.14, 0, hh * 0.93, ui_dark),
        card("ui_bot", 2.0 * hw, hh * 0.14, 0, -hh * 0.93, ui_dark),
        card("ui_left", hw * 0.24, 2.0 * hh, -hw * 0.88, 0, ui_panel),
        card("ui_right", hw * 0.36, 2.0 * hh, hw * 0.82, 0, ui_panel),
        card("ui_btn1", hw * 0.16, hh * 0.07, -hw * 0.88, hh * 0.68, ui_orange),
        card("ui_btn2", hw * 0.22, hh * 0.07, hw * 0.82, hh * 0.55, ui_orange),
        card("ui_timeline", hw * 0.45, hh * 0.04, -hw * 0.1, -hh * 0.93, ui_orange),
    ]
    for o in ui_objs:
        k.tag(o, "ui")

    k.post(bloom=0.55, contrast=6, saturation=1.05)
