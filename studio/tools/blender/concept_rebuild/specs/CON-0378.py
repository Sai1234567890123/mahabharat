"""CON-0378 Stylized Rakshasa/mace-brute 3D workshop turntable: comparing Blender Workbench studio grey/crimson
beak-masked mace brute with gold wireframe accents on the left against a vivid violet-purple and crisp white
cel-shaded spiky fighter idle on the right inside a #303030 Blender viewport."""
import math

TITLE = "3D character workshop turntable: grey/red beak-masked brute vs violet toon idle"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bulky grey-and-crimson beak-masked brute holding spiked mace on the left turntable", src="description / palette", tags=["wip_brute"], min=0.06, where="left"),
    dict(item="Vivid violet-purple and white cel-shaded spiky fighter on the right turntable", src="description / palette", tags=["toon_warrior"], min=0.06, where="right"),
    dict(item="Blender studio #303030 floor and dual turntable pedestals", src="art style / camera", tags=["studio_stage"], min=0.18),
    dict(item="Blender dark-grey viewport header and Dope Sheet timeline bar", src="art style / description", tags=["blender_ui"], min=0.12),
    dict(item="Front-three-quarter character turntable showcase framing", src="camera", cam=dict(z_min=0.9, z_max=2.0, pitch_min=-10, pitch_max=4)),
    dict(item="Studio MatCap/Workbench grey-crimson WIP shading contrasted with vivid violet-purple cel-shaded look", src="lighting", visual=True),
]
VISUAL = {5: "pass: grey clay brute with crimson plates and gold wire ring in studio light beside a vivid violet and white cel-shaded fighter, in a dark viewport with header and dope-sheet bars; the beak visor is small and the turntable floor bands under posterize"}


def build(k):
    import sys, pathlib, bpy
    from mathutils import Vector, Matrix
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.14, 0.14, 0.16), horizon=(0.20, 0.20, 0.22), ground=(0.12, 0.12, 0.13), strength=1.0)

    # Dark #303030 Blender viewport stage + twin turntable pedestals
    vp_fl = k.plane("vp_stage_fl", 30.0, 30.0, (0.0, 1.5, 0.0), k.mat("b30_fl", (0.04, 0.04, 0.045), rough=0.85))
    turntable_m = k.mat("tt_grey", (0.14, 0.14, 0.16), rough=0.65)
    grid_m = k.emission("tt_grid", (0.20, 0.20, 0.22), 0.7)
    stage_objs = [
        vp_fl,
        k.cyl("tt_left", 0.95, 0.12, (-1.05, 1.5, 0.0), turntable_m, seg=36),
        k.cyl("tt_right", 0.95, 0.12, (1.05, 1.5, 0.0), turntable_m, seg=36),
    ]
    for gi in range(-5, 6):
        stage_objs.append(k.box(f"g_x{gi}", (10.0, 0.012, 0.005), (0.0, 1.5 + gi * 0.6, 0.003), grid_m))
        stage_objs.append(k.box(f"g_y{gi}", (0.012, 10.0, 0.005), (gi * 0.6, 1.5, 0.003), grid_m))
    for o in stage_objs:
        k.tag(o, "studio_stage")

    # Left: bulky grey/crimson beak-masked brute holding spiked mace + gold wireframe ring
    grey_clay = k.mat("wip_grey", (0.48, 0.50, 0.52), rough=0.65)
    crim_plate = k.mat("wip_crim", (0.72, 0.08, 0.10), rough=0.55)
    gold_wire = k.emission("gold_wire", (0.98, 0.74, 0.18), 2.5)
    bx, by = -1.05, 1.5
    brute = k.kit("krk_kaurava_soldier_b", (bx, by, 0.12), -18, scale=1.12, m=grey_clay)
    beak_mask = k.cyl("beak_visor", 0.13, 0.30, (bx - 0.06, by - 0.14, 1.82), crim_plate, seg=8, r2=0.01, rot=(-78, 0, -18))
    pauldron_l = k.sphere("wip_paul_l", 0.26, (bx - 0.34, by, 1.62), crim_plate, seg=12, scale=(1.1, 0.9, 0.8))
    pauldron_r = k.sphere("wip_paul_r", 0.26, (bx + 0.32, by, 1.62), crim_plate, seg=12, scale=(1.1, 0.9, 0.8))
    spiked_mace = k.kit("krk_gada", (bx + 0.44, by - 0.22, 0.95), -15, scale=1.25, m=crim_plate)
    spiked_mace.rotation_euler = (math.radians(35), math.radians(-18), 0)
    wire_ring = k.torus("wip_wire_ring", 0.48, 0.012, (bx, by, 1.62), gold_wire, seg=36, minor=6)
    for o in (brute, beak_mask, pauldron_l, pauldron_r, spiked_mace, wire_ring):
        k.tag(o, "wip_brute")

    # Right: vivid violet-purple & crisp white cel-shaded spiky warrior idle
    violet_m = k.mat("toon_violet", (0.42, 0.14, 0.78), rough=0.45)
    white_trim = k.mat("toon_white", (0.94, 0.94, 0.96), rough=0.5)
    rx, ry = 1.05, 1.5
    toon = k.hero("karna", (rx, ry, 0.12), 18, "braced", tag_name="toon_warrior", silhouette=violet_m)
    A.slim(toon, 1)
    k.tag(A.drape(k, "toon_sash", 0.65, 0.75, (rx, ry + 0.05, 0.45), 18, white_trim, folds=4, depth=0.05), "toon_warrior")
    hw = A.bone_world(toon, "head")
    for si in range(5):
        ang = -45 + si * 22
        spike = k.cyl(f"hair_sp{si}", 0.045, 0.28, (hw.x + math.sin(math.radians(ang)) * 0.08, hw.y, hw.z + 0.14),
                      white_trim, seg=6, r2=0.0, rot=(-12, ang, 0))
        k.tag(spike, "toon_warrior")
    toon_mace = k.kit("krk_gada", (rx - 0.40, ry - 0.25, 0.95), 18, scale=1.15, m=white_trim)
    k.tag(toon_mace, "toon_warrior")

    k.light("AREA", (-2.5, -3.0, 4.5), (1.0, 0.98, 0.96), 1100, 4.0, target=(0.0, 1.5, 1.0))
    k.light("AREA", (2.8, 2.5, 3.5), (0.78, 0.84, 1.0), 650, 3.5, target=(0.0, 1.5, 1.0))

    cam = (0.0, -3.9, 1.3)
    k.camera(cam, (0.0, 1.5, 1.05), lens=36)

    # Dark Blender viewport header & Dope Sheet timeline bar
    bpy.context.view_layer.update()
    camo = bpy.context.scene.camera
    M = camo.matrix_world
    d = 0.5
    hw_c = d * 18.0 / 36.0
    hh_c = hw_c * 9.0 / 16.0
    ui_bg = k.emission("bl_bar", (0.042, 0.042, 0.046), 1.0)
    ui_key = k.emission("bl_key", (0.98, 0.65, 0.12), 1.6)

    def card(name, w, h, x, y, m):
        o = k.plane(name, w, h, (0, 0, 0), m)
        o.matrix_world = M @ Matrix.Translation(Vector((x, y, -d)))
        o.visible_shadow = False
        return o

    ui_objs = [
        card("ui_hdr", 2.0 * hw_c, hh_c * 0.10, 0, hh_c * 0.95, ui_bg),
        card("ui_dope", 2.0 * hw_c, hh_c * 0.16, 0, -hh_c * 0.92, ui_bg),
        card("ui_kf1", hw_c * 0.55, hh_c * 0.03, -hw_c * 0.2, -hh_c * 0.90, ui_key),
    ]
    for o in ui_objs:
        k.tag(o, "blender_ui")

    k.post(posterize=10, ink=0.8, contrast=8, saturation=1.15)
