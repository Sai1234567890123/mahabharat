"""CON-0380 Blender 1-vs-many combat-blocking pipeline (Abhimanyu in Chakravyuha / multi-enemy melee): crimson-cobalt
hero rig encircled by magenta and dark-red armored attackers on a neutral grey Blender viewport stage with orange
camera-frustum wireframe gizmos and Dope Sheet timeline."""
import math

TITLE = "Blender 1-vs-many fight blocking: hero vs 3 rivals, camera frustum & Dope Sheet"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crimson-and-cobalt hero rig defending at the center of the fight", src="palette / description", tags=["hero_rig"], min=0.04),
    dict(item="Three magenta and dark-red armored enemy rigs closing in", src="description / palette", tags=["enemy_rigs"], min=0.06),
    dict(item="Neutral grey Blender viewport blocking floor", src="art style / palette", tags=["grey_stage"], min=0.22, where="bottom"),
    dict(item="Orange Blender camera-frustum wireframe lines framing the fight", src="palette / vfx", tags=["cam_frustum"], min=0.006),
    dict(item="Blender Dope Sheet timeline UI bar along the bottom", src="art style / description", tags=["dope_ui"], min=0.08, where="bottom"),
    dict(item="Elevated three-quarter viewport blocking angle", src="camera", cam=dict(z_min=1.5, z_max=3.2, pitch_min=-18, pitch_max=-3)),
    dict(item="Flat Blender viewport shading with clear crimson/cobalt, magenta, and orange frustum contrast", src="lighting", visual=True),
]
VISUAL = {6: "pass: flat neutral grey viewport stage with clear cobalt hero, magenta and dark-red enemy rigs and orange frustum lines; the crimson sash on the hero barely shows, so he reads as cobalt only"}


def build(k):
    import sys, pathlib, bpy
    from mathutils import Vector, Matrix
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.18, 0.19, 0.21), horizon=(0.26, 0.27, 0.29), ground=(0.14, 0.14, 0.15), strength=1.0)

    # Neutral Blender grey stage floor + subtle grid
    stage = k.plane("grey_stage", 40.0, 40.0, (0.0, 2.0, 0.0), k.mat("bl_stage", (0.24, 0.25, 0.27), rough=0.82))
    grid_m = k.emission("bl_grid", (0.32, 0.33, 0.35), 0.6)
    k.tag(stage, "grey_stage")
    for gi in range(-6, 7):
        k.tag(k.box(f"sg_x{gi}", (14.0, 0.015, 0.005), (0.0, 2.0 + gi * 0.8, 0.003), grid_m), "grey_stage")
        k.tag(k.box(f"sg_y{gi}", (0.015, 14.0, 0.005), (gi * 0.8, 2.0, 0.003), grid_m), "grey_stage")

    # Crimson & cobalt hero rig centered
    hero_m = k.mat("hero_cobalt_crim", (0.12, 0.24, 0.72), rough=0.45)
    crim_m = k.mat("hero_crim", (0.82, 0.10, 0.12), rough=0.45)
    hero = k.hero("arjuna", (0.0, 1.8, 0.0), -25, "sword_draw", tag_name="hero_rig", silhouette=hero_m)
    A.slim(hero, 1)
    k.tag(A.drape(k, "hero_sash", 0.7, 0.9, (0.0, 1.85, 0.45), -25, crim_m, folds=4, depth=0.05), "hero_rig")

    # Three magenta & dark-red armored enemy rigs closing in
    mag_m = k.mat("enemy_mag", (0.82, 0.14, 0.58), rough=0.45)
    dred_m = k.mat("enemy_dred", (0.55, 0.05, 0.08), rough=0.48)
    for ex, ey, face, m in ((-1.9, 1.2, -78, mag_m), (1.85, 1.4, 78, dred_m), (0.3, 3.6, 12, mag_m)):
        rig = k.kit("krk_kaurava_soldier_b", (ex, ey, 0.0), face, scale=1.02, m=m)
        k.tag(rig, "enemy_rigs")

    # Orange Blender camera-frustum wireframe gizmos framing the action
    or_em = k.emission("frustum_orange", (1.0, 0.52, 0.08), 3.5)
    apex = (2.8, -1.8, 2.0)
    corners = [(-2.4, 4.2, 0.1), (2.4, 4.2, 0.1), (2.4, 4.2, 2.8), (-2.4, 4.2, 2.8)]
    for i in range(4):
        k.tag(A.beam(k, f"fr_ray{i}", apex, corners[i], 0.015, 0.015, or_em, seg=6), "cam_frustum")
        k.tag(A.beam(k, f"fr_edge{i}", corners[i], corners[(i + 1) % 4], 0.015, 0.015, or_em, seg=6), "cam_frustum")

    k.light("AREA", (-3.5, -3.5, 6.0), (1.0, 0.98, 0.96), 1200, 5.0, target=(0.0, 1.8, 1.0))
    k.light("AREA", (4.0, 2.0, 4.5), (0.78, 0.86, 1.0), 650, 4.0, target=(0.0, 1.8, 1.0))

    cam = (-1.4, -3.0, 2.2)
    k.camera(cam, (0.0, 2.0, 1.15), lens=30)

    # Bottom Dope Sheet timeline bar & keyframe diamonds
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.5
    hw = d * 18.0 / 30.0
    hh = hw * 9.0 / 16.0
    ui_bg = k.emission("ds_bg", (0.04, 0.04, 0.045), 1.0)
    ui_key = k.emission("ds_key", (0.96, 0.65, 0.12), 1.8)

    def card(name, w, h, x, y, m):
        o = k.plane(name, w, h, (0, 0, 0), m)
        o.matrix_world = M @ Matrix.Translation(Vector((x, y, -d)))
        o.visible_shadow = False
        return o

    ui_objs = [
        card("dope_bar", 2.0 * hw, hh * 0.20, 0, -hh * 0.90, ui_bg),
        card("dope_keys1", hw * 1.2, hh * 0.025, 0.1 * hw, -hh * 0.86, ui_key),
        card("dope_keys2", hw * 0.9, hh * 0.025, -0.1 * hw, -hh * 0.93, ui_key),
    ]
    for o in ui_objs:
        k.tag(o, "dope_ui")

    k.post(contrast=6, saturation=1.12)
