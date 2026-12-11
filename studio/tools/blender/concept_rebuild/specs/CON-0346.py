"""CON-0346 Blender 3D viewport prop lookdev for a stylized Padma (sacred lotus) asset: multi-ring sculpted soft
pink lotus flower (#D96B7D) with golden stamen crown on a lily pad over a #303030 viewport grid with orange
selection highlights and dark-grey Blender UI panels."""
import math

TITLE = "Blender #303030 viewport Padma lotus prop lookdev with orange selection accents"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Multi-ring sculpted soft-pink Padma lotus flower with golden stamen center", src="description / palette", tags=["lotus"], min=0.10, where="center"),
    dict(item="Dark #303030 Blender viewport grid floor and axis lines", src="art style / palette", tags=["viewport_grid"], min=0.18),
    dict(item="Orange selection outline and 3D transform gizmo axes", src="palette / description", tags=["gizmo"], min=0.004),
    dict(item="Dark-grey Blender viewport UI border and modifier stack panels", src="art style / description", tags=["ui"], min=0.15),
    dict(item="Elevated three-quarter viewport orbit framing on the lotus prop", src="camera", cam=dict(z_min=1.0, z_max=2.4, pitch_min=-25, pitch_max=-5)),
    dict(item="Blender #303030 solid/matcap shading with soft lotus pink, golden center, and orange accents", src="lighting", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import bpy
    from mathutils import Vector, Matrix

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.14, 0.14, 0.15), horizon=(0.18, 0.18, 0.19), ground=(0.12, 0.12, 0.13), strength=1.0)

    # Dark #303030 viewport floor + grid lines + red X / green Y axes
    vp_floor = k.plane("vp_floor", 30.0, 30.0, (0.0, 1.5, 0.0), k.mat("b30", (0.032, 0.032, 0.035), rough=0.85))
    k.tag(vp_floor, "viewport_grid")
    grid_m = k.emission("b_grid", (0.14, 0.14, 0.15), 0.7)
    ax_x = k.emission("ax_x", (0.75, 0.15, 0.15), 1.4)
    ax_y = k.emission("ax_y", (0.15, 0.75, 0.18), 1.4)
    for gi in range(-7, 8):
        lx = k.box(f"gx{gi}", (14.0, 0.012, 0.006), (0.0, 1.5 + gi * 0.6, 0.003), ax_x if gi == 0 else grid_m)
        ly = k.box(f"gy{gi}", (0.012, 14.0, 0.006), (gi * 0.6, 1.5, 0.003), ax_y if gi == 0 else grid_m)
        k.tag(lx, "viewport_grid")
        k.tag(ly, "viewport_grid")

    # Sculpted multi-ring Padma (lotus) prop centered at (0, 1.5, 0.12)
    cx, cy, cz = 0.0, 1.5, 0.12
    petal_outer = k.mat("lotus_pink_out", (0.85, 0.42, 0.49), rough=0.45, spec=0.4)
    petal_inner = k.mat("lotus_pink_in", (0.94, 0.56, 0.64), rough=0.42, spec=0.4)
    stamen_m = k.mat("lotus_gold", (0.95, 0.74, 0.18), rough=0.45)
    pad_m = k.mat("lily_pad", (0.14, 0.38, 0.16), rough=0.55)

    lotus_parts = [
        k.cyl("lily_pad", 1.15, 0.04, (cx, cy, 0.02), pad_m, seg=32),
        k.sphere("stamen_bud", 0.24, (cx, cy, cz + 0.34), stamen_m, seg=18, scale=(1.0, 1.0, 1.3)),
    ]
    for si in range(12):
        ang = 2 * math.pi * si / 12
        lotus_parts.append(k.cyl(f"stamen{si}", 0.018, 0.24, (cx + math.cos(ang) * 0.24, cy + math.sin(ang) * 0.24, cz + 0.22),
                                 stamen_m, seg=8, r2=0.032, rot=(math.degrees(math.sin(ang)) * 0.3, -math.degrees(math.cos(ang)) * 0.3, 0)))

    # 3 radial rings of curved lotus petals
    for count, rad, tilt, sc, mat_p, zoff, nm in (
        (10, 0.58, 66, (0.28, 0.58, 0.06), petal_outer, 0.14, "p_out"),
        (8, 0.44, 44, (0.24, 0.50, 0.055), petal_outer, 0.24, "p_mid"),
        (6, 0.30, 22, (0.19, 0.42, 0.05), petal_inner, 0.34, "p_in"),
    ):
        for i in range(count):
            a = 2 * math.pi * (i + 0.35 * (count % 3)) / count
            px = cx + math.cos(a) * rad
            py = cy + math.sin(a) * rad
            p = k.sphere(f"{nm}{i}", 1.0, (px, py, cz + zoff), mat_p, seg=14, scale=sc)
            # orient outward along angle a and tilt up
            p.rotation_euler = (math.radians(tilt), 0, a - math.pi * 0.5)
            lotus_parts.append(p)

    lotus = k.join(lotus_parts, "padma_lotus")
    k.tag(lotus, "lotus")

    # Orange selection outline ring + 3D transform gizmo axes
    orange_em = k.emission("sel_orange", (1.0, 0.52, 0.08), 3.2)
    sel_ring = k.torus("sel_ring", 1.18, 0.015, (cx, cy, 0.08), orange_em, seg=64, minor=6)
    giz_z = k.cyl("giz_z", 0.018, 0.95, (cx, cy, cz + 0.45), k.emission("gz_b", (0.25, 0.55, 1.0), 3.0), seg=8)
    giz_x = k.cyl("giz_x", 0.018, 0.95, (cx, cy, cz + 0.45), k.emission("gz_r", (1.0, 0.25, 0.25), 3.0), seg=8, rot=(0, 90, 0))
    giz_y = k.cyl("giz_y", 0.018, 0.95, (cx, cy, cz + 0.45), k.emission("gz_g", (0.25, 0.95, 0.30), 3.0), seg=8, rot=(-90, 0, 0))
    for o in (sel_ring, giz_z, giz_x, giz_y):
        o.visible_shadow = False
        k.tag(o, "gizmo")

    k.light("AREA", (-3.0, -2.5, 4.5), (1.0, 0.96, 0.92), 950, 4.0, target=(cx, cy, 0.4))
    k.light("AREA", (3.5, 2.5, 3.0), (0.75, 0.85, 1.0), 550, 4.0, target=(cx, cy, 0.4))

    cam = (-1.6, -2.6, 1.5)
    k.camera(cam, (0.0, 1.5, 0.35), lens=42)

    # Dark-grey #303030 Blender viewport UI border + orange active modifier buttons + small presenter inset card
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.5
    hw = d * 18.0 / 42.0
    hh = hw * 9.0 / 16.0
    ui_bg = k.emission("bl_ui", (0.042, 0.042, 0.045), 1.0)
    ui_side = k.emission("bl_side", (0.062, 0.062, 0.066), 1.0)
    ui_or = k.emission("bl_or", (0.95, 0.48, 0.10), 1.5)
    cam_inset = k.emission("cam_olive", (0.26, 0.30, 0.18), 1.2)

    def card(name, w, h, x, y, m):
        o = k.plane(name, w, h, (0, 0, 0), m)
        o.matrix_world = M @ Matrix.Translation(Vector((x, y, -d)))
        o.visible_shadow = False
        return o

    ui_objs = [
        card("ui_top", 2.0 * hw, hh * 0.13, 0, hh * 0.935, ui_bg),
        card("ui_bot", 2.0 * hw, hh * 0.10, 0, -hh * 0.95, ui_bg),
        card("ui_left", hw * 0.12, 2.0 * hh, -hw * 0.94, 0, ui_side),
        card("ui_right", hw * 0.34, 2.0 * hh, hw * 0.83, 0, ui_side),
        card("ui_mod1", hw * 0.24, hh * 0.065, hw * 0.83, hh * 0.56, ui_or),
        card("ui_mod2", hw * 0.24, hh * 0.065, hw * 0.83, hh * 0.38, ui_or),
        card("ui_inset", hw * 0.28, hh * 0.28, hw * 0.48, -hh * 0.72, cam_inset),
    ]
    for o in ui_objs:
        k.tag(o, "ui")

    k.post(contrast=4, saturation=1.06)
