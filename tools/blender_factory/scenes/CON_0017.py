"""Bespoke Blender scene module for CON-0017: Shattered Sky Omen Before War (S5E12).

Based on REF-0006_Dfw1Loez37-.jpg & CON-0017 manifest spec:
- Low 24mm wide establishing shot across jagged dark Kurukshetra sandstone
  ridges and broken chariot wreckage silhouetted against a blazing storm-torn
  crimson and violet horizon sky tear.
- Custom procedural swirling volumetric storm vortex dome & jagged glowing
  crimson-magenta sky-shatter rift overhead.
- Hero `karna` hovering in ominous poise atop the central sandstone crag with a
  slow billowing crimson-black cloak and curling smoke wisps.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _catmull_rom(pts: list[Vector], t: float) -> Vector:
    n = len(pts) - 1
    u = max(0.0, min(1.0, t)) * n
    i = min(n - 1, int(u))
    f = u - i
    p0 = pts[max(0, i - 1)]
    p1 = pts[i]
    p2 = pts[min(n, i + 1)]
    p3 = pts[min(n, i + 2)]
    f2 = f * f
    f3 = f2 * f
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * f
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * f2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * f3
    )


def _build_jagged_sandstone_ridge(
    name: str,
    loc: tuple[float, float, float],
    width: float,
    depth: float,
    height: float,
    tilt_deg: float,
    seed: int,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a sharp jagged sandstone crag silhouette with diagonal strata."""
    rng = random.Random(seed)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=36, y_subdivisions=14, size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for v in bm.verts:
        u = v.co.x
        vy = v.co.y
        env_y = max(0.0, 1.0 - abs(vy * 2.0)) ** 1.2
        saw = abs(math.sin(u * 9.5 + seed * 0.7)) * 0.65 + abs(math.cos(u * 21.0 + vy * 6.0)) * 0.35
        strata = math.sin((u * 14.0 + saw * 4.0)) * 0.14
        z = (saw + strata) * height * env_y + rng.uniform(-0.25, 0.25) * env_y
        v.co = Vector((u * width, vy * depth, z))
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()

    obj.rotation_euler = Euler((0.0, math.radians(tilt_deg), 0.0), "XYZ")
    obj.data.materials.append(mat)
    scene_kit.link_to(obj, coll)
    return obj


def _build_shattered_sky_omen(
    center: tuple[float, float, float],
    storm_cloud_mat: bpy.types.Material,
    tear_crimson_mat: bpy.types.Material,
    tear_violet_mat: bpy.types.Material,
    tear_core_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build the towering storm-torn crimson & violet shattered sky vortex dome."""
    root = bpy.data.objects.new("Shattered_Sky_Omen_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = center

    # Glowing crimson-violet horizon storm eye & concentric swirling rift rings
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=16.0, fill_type="NGON", location=(0.0, 6.0, 2.0))
    eye = bpy.context.active_object
    eye.name = "Omen_Storm_Core_Disc"
    eye.rotation_euler = Euler((math.radians(82.0), 0.0, 0.0), "XYZ")
    eye.visible_shadow = False
    eye.data.materials.append(tear_core_mat)
    scene_kit.link_to(eye, coll)
    eye.parent = root

    for idx, (rad, min_r, y_off, z_off, mat_u, rot_speed) in enumerate((
        (22.0, 1.35, 3.5, 2.4, tear_crimson_mat, 12.0),
        (30.0, 1.85, 1.8, 3.2, tear_violet_mat, -9.0),
        (42.0, 2.80, 0.0, 4.0, storm_cloud_mat, 6.0),
    )):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rad,
            minor_radius=min_r,
            major_segments=56,
            minor_segments=10,
            location=(0.0, y_off, z_off),
            rotation=(math.radians(78.0), 0.0, 0.0),
        )
        ring = bpy.context.active_object
        ring.name = f"Omen_Vortex_Ring_{idx}"
        ring.scale = (1.45, 0.72, 1.0)
        ring.visible_shadow = False
        ring.data.materials.append(mat_u)
        scene_kit.link_to(ring, coll)
        ring.parent = root
        scene_kit.key_transform(
            ring,
            1,
            frames,
            rot_start_deg=(78.0, 0.0, 0.0),
            rot_end_deg=(78.0, rot_speed, 0.0),
        )

    # Jagged horizon sky-shatter lightning cracks branching across the storm dome
    rng = random.Random(1707)
    for k in range(10):
        ang = (k / 10.0) * math.tau + rng.uniform(-0.2, 0.2)
        curve = bpy.data.curves.new(f"Sky_Tear_Crack_{k}", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.28 if k % 2 == 0 else 0.16
        curve.bevel_resolution = 2
        sp = curve.splines.new("POLY")
        pts = []
        for s in range(7):
            t = s / 6.0
            r = 5.0 + t * 34.0
            jitter_a = ang + rng.uniform(-0.18, 0.18) * t
            px = math.cos(jitter_a) * r * 1.35
            pz = math.sin(jitter_a) * r * 0.65 + 2.0
            py = 4.0 - t * 4.5
            pts.append((px, py, pz))
        sp.points.add(len(pts) - 1)
        for p, co in zip(sp.points, pts):
            p.co = (co[0], co[1], co[2], 1.0)
        crack = bpy.data.objects.new(f"Sky_Tear_Crack_{k}", curve)
        bpy.context.scene.collection.objects.link(crack)
        curve.materials.append(tear_core_mat if k % 3 == 0 else tear_crimson_mat)
        crack.visible_shadow = False
        scene_kit.link_to(crack, coll)
        crack.parent = root

    return root


def _build_billowing_cloak(mat: bpy.types.Material, frames: int, coll: bpy.types.Collection) -> bpy.types.Object:
    """Create a dramatic crimson-black war cloak billowing behind Karna on the ridge."""
    bm = bmesh.new()
    rows, cols = 10, 5
    grid: list[list[bmesh.types.BMVert]] = []
    for r in range(rows):
        t = r / (rows - 1)
        z = 1.52 - t * 1.75
        x = -t * 0.95 - math.sin(t * math.pi * 1.6) * 0.22
        y = 0.18 + t * 0.45
        half_w = 0.28 + t * 0.58
        row_v = []
        for c in range(cols):
            u = (c / (cols - 1)) - 0.5
            row_v.append(bm.verts.new((x, y + u * 2.0 * half_w, z)))
        grid.append(row_v)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bm.normal_update()
    mesh = bpy.data.meshes.new("Omen_Cloak_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    cloak = bpy.data.objects.new("Karna_Omen_Cloak", mesh)
    bpy.context.scene.collection.objects.link(cloak)
    scene_kit.link_to(cloak, coll)
    cloak.data.materials.append(mat)
    for idx in range(7):
        f = 1 + round((idx / 6) * (frames - 1))
        cloak.rotation_euler = Euler((math.radians(6.0 * math.sin(idx * 1.3)), math.radians(8.0 * math.cos(idx * 1.1)), 0.0), "XYZ")
        cloak.keyframe_insert("rotation_euler", frame=f)
    return cloak


def build(spec: dict, frames: int = 48) -> int:
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.15

    col_env = scene_kit.make_collection("CON0017_Sandstone_Ridges")
    col_sky = scene_kit.make_collection("CON0017_Storm_Omen")
    col_hero = scene_kit.make_collection("CON0017_Karna_Poise")
    col_fx = scene_kit.make_collection("CON0017_Smoke_VFX")
    col_lit = scene_kit.make_collection("CON0017_Cam_Lights")

    # Storm-torn crimson and violet horizon sky vs dark obsidian zenith
    scene_kit.setup_world_sky(
        horizon_col=(0.64, 0.045, 0.16, 1.0),
        mid_col=(0.18, 0.025, 0.24, 1.0),
        zenith_col=(0.015, 0.005, 0.035, 1.0),
        strength=1.15,
        sun_dir=(0.0, 0.92, 0.18),
        sun_col=(1.0, 0.24, 0.42, 1.0),
        sun_glow_power=14.0,
    )

    mat_ridge_fg = scene_kit.make_painterly_mat(
        "Mat_Dark_Sandstone_FG",
        dark_col=(0.008, 0.004, 0.008, 1.0),
        mid_col=(0.024, 0.010, 0.016, 1.0),
        bright_col=(0.065, 0.022, 0.030, 1.0),
        roughness=0.88,
        bump_strength=0.45,
        noise_scale=7.0,
    )
    mat_ridge_bg = scene_kit.make_painterly_mat(
        "Mat_Sandstone_Silhouette_BG",
        dark_col=(0.012, 0.006, 0.015, 1.0),
        mid_col=(0.042, 0.014, 0.035, 1.0),
        bright_col=(0.12, 0.028, 0.055, 1.0),
        roughness=0.90,
        bump_strength=0.40,
    )
    mat_storm_cloud = scene_kit.make_painterly_mat(
        "Mat_Storm_Cloud_Bank",
        dark_col=(0.03, 0.006, 0.04, 1.0),
        mid_col=(0.16, 0.018, 0.14, 1.0),
        bright_col=(0.48, 0.04, 0.16, 1.0),
        roughness=0.95,
        emission_col=(0.35, 0.02, 0.18, 1.0),
        emission_strength=0.85,
    )
    # Textured turbulent emission for shattered storm rings & core
    def _make_storm_rift_mat(m_name: str, col_a: tuple[float, float, float, float], col_b: tuple[float, float, float, float], strength: float, scale: float) -> bpy.types.Material:
        m = bpy.data.materials.new(m_name)
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = strength
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = scale
        ns.inputs["Detail"].default_value = 6.0
        rmp = nt.nodes.new("ShaderNodeValToRGB")
        rmp.color_ramp.elements[0].position = 0.25
        rmp.color_ramp.elements[0].color = col_a
        rmp.color_ramp.elements[1].position = 0.78
        rmp.color_ramp.elements[1].color = col_b
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
        nt.links.new(rmp.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        return m

    mat_tear_crimson = _make_storm_rift_mat("Mat_Omen_Crimson", (0.10, 0.005, 0.03, 1.0), (0.95, 0.06, 0.18, 1.0), strength=4.2, scale=0.18)
    mat_tear_violet = _make_storm_rift_mat("Mat_Omen_Violet", (0.04, 0.004, 0.08, 1.0), (0.48, 0.06, 0.88, 1.0), strength=3.4, scale=0.14)
    mat_tear_core = _make_storm_rift_mat("Mat_Omen_Core", (0.55, 0.04, 0.18, 1.0), (1.0, 0.42, 0.56, 1.0), strength=6.8, scale=0.22)
    mat_smoke_wisp = scene_kit.make_emissive_mat("Mat_Omen_SmokeWisp", (0.72, 0.06, 0.24, 1.0), strength=2.6)
    mat_cloak = scene_kit.make_painterly_mat(
        "Mat_Karna_Omen_Cloak",
        dark_col=(0.02, 0.004, 0.008, 1.0),
        mid_col=(0.12, 0.01, 0.018, 1.0),
        bright_col=(0.36, 0.03, 0.04, 1.0),
        roughness=0.58,
    )

    # 1. Foreground Terrain & Jagged Dark Sandstone Ridges (3 receding planes)
    scene_kit.add_terrain("Kurukshetra_Omen_Plain", size=220.0, subdivisions=64, hill_amp=2.2, seed=17, mat=mat_ridge_fg, coll=col_env)

    _build_jagged_sandstone_ridge("FG_Sandstone_Crag_L", (-11.0, 7.5, -0.5), width=20.0, depth=8.0, height=5.8, tilt_deg=-8.0, seed=171, mat=mat_ridge_fg, coll=col_env)
    _build_jagged_sandstone_ridge("FG_Sandstone_Crag_R", (10.5, 9.5, -0.5), width=22.0, depth=9.0, height=6.4, tilt_deg=9.0, seed=172, mat=mat_ridge_fg, coll=col_env)
    _build_jagged_sandstone_ridge("Hero_Sandstone_Spire", (0.0, 14.5, -0.8), width=14.0, depth=7.0, height=5.2, tilt_deg=3.0, seed=173, mat=mat_ridge_fg, coll=col_env)
    _build_jagged_sandstone_ridge("Mid_Sandstone_Ridge", (0.0, 38.0, -2.0), width=86.0, depth=18.0, height=14.5, tilt_deg=-4.0, seed=174, mat=mat_ridge_bg, coll=col_env)
    _build_jagged_sandstone_ridge("Far_Horizon_Jagged_Ridge", (0.0, 76.0, -3.5), width=165.0, depth=26.0, height=22.0, tilt_deg=2.0, seed=175, mat=mat_ridge_bg, coll=col_env)

    # Broken war relics silhouetted in foreground cleft
    scene_kit.import_mesh("SM_krk_chariot_wreck", "Omen_Chariot_Wreck", loc=(-4.8, 3.6, 0.0), rot_deg=(6.0, -12.0, 32.0), target_height=2.8, mat=mat_ridge_fg, coll=col_env)
    scene_kit.import_mesh("SM_krk_arrow_cluster", "Omen_Broken_Arrows", loc=(3.6, 2.8, 0.0), rot_deg=(8.0, 5.0, -20.0), target_height=1.6, mat=mat_ridge_fg, coll=col_env)

    # 2. Volumetric Storm Sky Dome & Horizon Tear
    _build_shattered_sky_omen(
        center=(0.0, 88.0, 18.0),
        storm_cloud_mat=mat_storm_cloud,
        tear_crimson_mat=mat_tear_crimson,
        tear_violet_mat=mat_tear_violet,
        tear_core_mat=mat_tear_core,
        frames=frames,
        coll=col_sky,
    )

    # 3. Hovering Warrior Silhouette (Karna) with Slow Billowing Cloak on Central Crag
    hero_frame = max(1, min(frames, round(frames * 0.56)))
    karna_root = bpy.data.objects.new("Karna_Ridge_Hover", None)
    bpy.context.scene.collection.objects.link(karna_root)
    scene_kit.link_to(karna_root, col_hero)

    karna = scene_kit.import_hero(
        "karna",
        "Hero_Karna_Silhouette",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 12.0),
        target_height=2.15,
        ground=True,
        coll=col_hero,
    )
    if karna:
        karna.parent = karna_root

    cloak = _build_billowing_cloak(mat_cloak, frames, col_hero)
    cloak.parent = karna_root
    cloak.location = (-0.1, 0.15, 0.0)

    scene_kit.key_transform(
        karna_root,
        1,
        frames,
        loc_start=(-0.3, 14.2, 4.15),
        loc_end=(-0.3, 14.2, 4.75),
        rot_start_deg=(0.0, 0.0, -6.0),
        rot_end_deg=(-3.0, 0.0, 8.0),
    )

    # 4. Curling Smoke Wisps & Volumetric Storm Haze
    scene_kit.add_volumetric_box(
        name="Omen_Storm_Volume",
        loc=(0.0, 48.0, 14.0),
        scale=(110.0, 110.0, 42.0),
        density=0.006,
        color=(0.78, 0.14, 0.42, 1.0),
        anisotropy=0.68,
        coll=col_fx,
    )
    scene_kit.add_animated_particles(
        prefix="Omen_Ash_Wisps",
        count=70,
        origin_box=((-18.0, 18.0), (2.0, 40.0), (0.5, 14.0)),
        vel_range=((-1.2, -0.3), (-0.4, 0.4), (0.35, 1.15)),
        radius=0.05,
        mat=mat_smoke_wisp,
        frames=frames,
        seed=1717,
        streak_scale=(2.2, 0.6, 0.8),
        coll=col_fx,
    )

    # 5. Deep Silhouette Contrast Lighting vs Glowing Storm Sky
    scene_kit.add_sun(
        "Storm_Tear_Backlight",
        rot_deg=(80.0, 4.0, 178.0),
        energy=4.8,
        color=(1.0, 0.24, 0.45),
        angle_deg=6.0,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Violet_Ridge_Rim",
        loc=(0.0, 42.0, 22.0),
        target=(0.0, 12.0, 4.5),
        energy=5500.0,
        size=18.0,
        color=(0.68, 0.18, 1.0),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Karna_Crown_Rim",
        loc=(1.5, 18.5, 8.5),
        target=(-0.3, 14.2, 5.8),
        energy=1200.0,
        size=3.0,
        color=(1.0, 0.42, 0.56),
        coll=col_lit,
    )

    # 6. Low 24mm Wide Establish Camera
    cam_data = bpy.data.cameras.new("Con0017_Wide_Cam")
    cam_data.lens = 24.0
    cam_data.clip_start = 0.2
    cam_data.clip_end = 600.0
    cam_data.dof.use_dof = False

    cam = bpy.data.objects.new("Con0017_Wide_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    cam_pts = [
        Vector((-1.8, -6.5, 1.35)),   # Low foreground ridge establish
        Vector((-0.9, -3.8, 1.55)),   # Slow forward push & slight rise
        Vector((-0.2, -1.2, 1.75)),   # Framing Karna silhouette against storm sky vortex
    ]
    tgt_pts = [
        Vector((0.0, 22.0, 8.2)),
        Vector((-0.2, 22.0, 9.6)),
        Vector((-0.2, 24.0, 10.8)),
    ]

    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        pos = _catmull_rom(cam_pts, t)
        tgt = _catmull_rom(tgt_pts, t)
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        roll_deg = -2.2 + 3.2 * t
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_deg), 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

    return hero_frame
