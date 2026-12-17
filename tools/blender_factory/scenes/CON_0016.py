"""Bespoke Blender scene module for CON-0016: Diya-to-Vasavi-Shakti Match Cut (EP01 / Night).

Based on REF-0006_Dfw1Loez37-.jpg & CON-0016 manifest spec:
- Pitch-dark Kaurava tent interior lit by an intense flickering orange diya flame key
  and supernatural crimson-violet Vasavi Shakti rim light.
- Ornate gold-trimmed brass diya prop dead-center on a dark carved war table, with
  an incandescent teardrop flame morphing upward via curling crimson smoke wisps
  into Karna's glowing celestial Vasavi Shakti spear.
- Hero `karna` hovering in menacing poise with a slow billowing crimson cloak revealed
  behind the spear as the camera performs a macro lock-off match cut into a slow pullback.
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


def _build_brass_diya(
    brass_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    flame_core_mat: bpy.types.Material,
    flame_outer_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a macro-detail gold-trimmed brass diya with flickering teardrop flame."""
    root = bpy.data.objects.new("Hero_Brass_Diya", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    # Lathe-spun brass pedestal & flared lotus oil bowl
    profile = [
        (0.01, 0.000),
        (0.11, 0.000),
        (0.115, 0.016),
        (0.085, 0.028),
        (0.038, 0.052),
        (0.055, 0.072),
        (0.135, 0.105),
        (0.165, 0.132),
        (0.152, 0.136),
        (0.120, 0.110),
        (0.015, 0.088),
    ]
    bm = bmesh.new()
    segs = 48
    rings: list[list[bmesh.types.BMVert]] = []
    for r, z in profile:
        ring = []
        for s in range(segs):
            ang = (2.0 * math.pi * s) / segs
            # Subtle spout elongation toward -Y (facing macro camera)
            spout = 1.0 + 0.38 * max(0.0, -math.sin(ang)) ** 4 * max(0.0, (z - 0.08) / 0.06)
            ring.append(bm.verts.new((math.cos(ang) * r, math.sin(ang) * r * spout, z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    bm.normal_update()

    mesh = bpy.data.meshes.new("Brass_Diya_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    body = bpy.data.objects.new("Brass_Diya_Body", mesh)
    bpy.context.scene.collection.objects.link(body)
    scene_kit.link_to(body, coll)
    body.parent = root
    body.data.materials.append(brass_mat)
    for p in body.data.polygons:
        p.use_smooth = True

    # Gold-trimmed upper rim ring & base filigree collar
    for idx, (r_maj, r_min, z_pos) in enumerate(((0.162, 0.010, 0.134), (0.108, 0.008, 0.014))):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r_maj,
            minor_radius=r_min,
            major_segments=48,
            minor_segments=10,
            location=(0.0, 0.0, z_pos),
        )
        trim = bpy.context.active_object
        trim.name = f"Diya_Gold_Trim_{idx}"
        trim.data.materials.append(gold_mat)
        scene_kit.link_to(trim, coll)
        trim.parent = root

    # Teardrop multi-layered flame emerging from the spout wick
    flame_root = bpy.data.objects.new("Diya_Flame_Root", None)
    bpy.context.scene.collection.objects.link(flame_root)
    scene_kit.link_to(flame_root, coll)
    flame_root.parent = root
    flame_root.location = (0.0, -0.135, 0.138)

    for tag, rad, sx, sy, sz, mat_use in (
        ("Core", 0.022, 0.85, 0.85, 2.2, flame_core_mat),
        ("Aura", 0.036, 1.0, 1.0, 2.8, flame_outer_mat),
    ):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=rad, location=(0.0, 0.0, rad * sz))
        fl = bpy.context.active_object
        fl.name = f"Diya_Flame_{tag}"
        fl.scale = (sx, sy, sz)
        fl.visible_shadow = False
        fl.data.materials.append(mat_use)
        scene_kit.link_to(fl, coll)
        fl.parent = flame_root

    # Subtle live flame flicker across frames
    for idx in range(9):
        f = 1 + round((idx / 8) * (frames - 1))
        s_z = 1.0 + 0.18 * math.sin(idx * 2.1)
        flame_root.scale = (1.0 - 0.05 * math.sin(idx * 2.1), 1.0, s_z)
        flame_root.rotation_euler = Euler((math.radians(4.0 * math.sin(idx * 1.7)), math.radians(6.0 * math.cos(idx * 1.3)), 0.0), "XYZ")
        flame_root.keyframe_insert("scale", frame=f)
        flame_root.keyframe_insert("rotation_euler", frame=f)

    return root


def _build_vasavi_shakti_spear(
    gold_mat: bpy.types.Material,
    crimson_glow_mat: bpy.types.Material,
    core_glow_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build Karna's glowing celestial Vasavi Shakti spear with vajra rings & barbed blade."""
    root = bpy.data.objects.new("Hero_Vasavi_Shakti_Spear", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    # Ornate golden shaft + glowing crimson-energy inlay core
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.026, depth=2.35, location=(0.0, 0.0, 1.15))
    shaft = bpy.context.active_object
    shaft.name = "Vasavi_Shaft"
    shaft.data.materials.append(gold_mat)
    scene_kit.link_to(shaft, coll)
    shaft.parent = root

    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.030, depth=1.80, location=(0.0, 0.0, 1.25))
    energy_core = bpy.context.active_object
    energy_core.name = "Vasavi_Energy_Ribs"
    energy_core.scale = (1.15, 0.45, 1.0)
    energy_core.data.materials.append(crimson_glow_mat)
    scene_kit.link_to(energy_core, coll)
    energy_core.parent = root

    # Celestial vajra guard rings at spear neck
    for idx, (rz, rad, mat_u) in enumerate((
        (2.12, 0.11, gold_mat),
        (2.24, 0.16, crimson_glow_mat),
        (2.34, 0.12, gold_mat),
    )):
        bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=0.018, major_segments=28, minor_segments=8, location=(0.0, 0.0, rz))
        ring = bpy.context.active_object
        ring.name = f"Vasavi_GuardRing_{idx}"
        ring.data.materials.append(mat_u)
        scene_kit.link_to(ring, coll)
        ring.parent = root

    # Central blazing lance blade + twin curved celestial crescent barbs
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.085, radius2=0.004, depth=0.78, location=(0.0, 0.0, 2.74))
    tip = bpy.context.active_object
    tip.name = "Vasavi_MainBlade"
    tip.scale = (1.0, 0.35, 1.0)
    tip.data.materials.append(core_glow_mat)
    scene_kit.link_to(tip, coll)
    tip.parent = root

    for side in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cone_add(
            vertices=6,
            radius1=0.045,
            radius2=0.004,
            depth=0.42,
            location=(side * 0.13, 0.0, 2.48),
            rotation=(0.0, math.radians(side * -26.0), 0.0),
        )
        barb = bpy.context.active_object
        barb.name = f"Vasavi_Barb_{'L' if side < 0 else 'R'}"
        barb.scale = (1.0, 0.35, 1.0)
        barb.data.materials.append(crimson_glow_mat)
        scene_kit.link_to(barb, coll)
        barb.parent = root

    return root


def _build_curling_smoke_wisps(
    smoke_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create helical curling crimson smoke tendrils bridging the diya flame and Vasavi spear."""
    root = bpy.data.objects.new("Crimson_Smoke_Wisps", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    for idx in range(3):
        curve = bpy.data.curves.new(f"Smoke_Wisp_{idx}", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.0045
        curve.bevel_resolution = 3
        sp = curve.splines.new("POLY")
        pts = []
        phase = idx * (math.tau / 3.0)
        for k in range(18):
            t = k / 17.0
            rad = 0.025 + 0.095 * math.sin(t * math.pi)
            ang = phase + t * math.pi * 2.4
            pts.append((math.cos(ang) * rad, math.sin(ang) * rad - 0.12 * (1.0 - t), 0.24 + t * 1.45))
        sp.points.add(len(pts) - 1)
        for p, co in zip(sp.points, pts):
            p.co = (co[0], co[1], co[2], 1.0)

        wisp = bpy.data.objects.new(f"Smoke_Wisp_{idx}", curve)
        bpy.context.scene.collection.objects.link(wisp)
        curve.materials.append(smoke_mat)
        scene_kit.link_to(wisp, coll)
        wisp.parent = root

    scene_kit.key_transform(
        root,
        1,
        frames,
        loc_start=(0.0, 0.0, -0.05),
        loc_end=(0.0, 0.0, 0.28),
        rot_start_deg=(0.0, 0.0, 0.0),
        rot_end_deg=(0.0, 0.0, 110.0),
    )
    return root


def _build_billowing_cloak(mat: bpy.types.Material, frames: int, coll: bpy.types.Collection) -> bpy.types.Object:
    """Build a slow-billowing crimson war cloak behind Karna."""
    bm = bmesh.new()
    rows, cols = 10, 6
    grid: list[list[bmesh.types.BMVert]] = []
    for r in range(rows):
        t = r / (rows - 1)
        z = 1.48 - t * 1.65
        y = 0.14 + t * 0.55 + math.sin(t * math.pi * 1.4) * 0.12
        half_w = 0.34 + t * 0.62
        row_v = []
        for c in range(cols):
            u = (c / (cols - 1)) - 0.5
            row_v.append(bm.verts.new((u * half_w * 2.0, y + abs(u) * 0.18, z)))
        grid.append(row_v)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bm.normal_update()
    mesh = bpy.data.meshes.new("Karna_Cloak_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    cloak = bpy.data.objects.new("Karna_Billowing_Cloak", mesh)
    bpy.context.scene.collection.objects.link(cloak)
    scene_kit.link_to(cloak, coll)
    cloak.data.materials.append(mat)
    for idx in range(7):
        f = 1 + round((idx / 6) * (frames - 1))
        cloak.rotation_euler = Euler((math.radians(5.0 * math.sin(idx * 1.1)), math.radians(4.0 * math.cos(idx * 1.2)), 0.0), "XYZ")
        cloak.keyframe_insert("rotation_euler", frame=f)
    return cloak


def build(spec: dict, frames: int = 48) -> int:
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.45

    col_env = scene_kit.make_collection("CON0016_Kaurava_Tent")
    col_prop = scene_kit.make_collection("CON0016_Diya_Vasavi")
    col_hero = scene_kit.make_collection("CON0016_Karna")
    col_fx = scene_kit.make_collection("CON0016_Smoke_VFX")
    col_lit = scene_kit.make_collection("CON0016_Cam_Lights")

    # Pitch darkness inside the Kaurava war tent
    scene_kit.setup_world_sky(
        horizon_col=(0.004, 0.001, 0.003, 1.0),
        mid_col=(0.001, 0.001, 0.002, 1.0),
        zenith_col=(0.0, 0.0, 0.001, 1.0),
        strength=0.02,
    )

    mat_table = scene_kit.make_painterly_mat(
        "Mat_Dark_WarTable",
        dark_col=(0.01, 0.008, 0.008, 1.0),
        mid_col=(0.035, 0.022, 0.018, 1.0),
        bright_col=(0.08, 0.045, 0.03, 1.0),
        roughness=0.58,
    )
    mat_brass = scene_kit.make_painterly_mat(
        "Mat_Hammered_Brass",
        dark_col=(0.18, 0.10, 0.02, 1.0),
        mid_col=(0.64, 0.40, 0.10, 1.0),
        bright_col=(0.98, 0.76, 0.28, 1.0),
        roughness=0.24,
        metallic=0.90,
        bump_strength=0.14,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Royal_GoldTrim",
        dark_col=(0.28, 0.16, 0.03, 1.0),
        mid_col=(0.86, 0.62, 0.16, 1.0),
        bright_col=(1.0, 0.90, 0.45, 1.0),
        roughness=0.18,
        metallic=0.94,
    )
    mat_flame_core = scene_kit.make_emissive_mat("Mat_Diya_Core", (1.0, 0.88, 0.48, 1.0), strength=24.0)
    mat_flame_outer = scene_kit.make_emissive_mat("Mat_Diya_Outer", (1.0, 0.38, 0.04, 1.0), strength=12.0)
    mat_vasavi_crimson = scene_kit.make_emissive_mat("Mat_Vasavi_Crimson", (1.0, 0.06, 0.14, 1.0), strength=10.0)
    mat_vasavi_core = scene_kit.make_emissive_mat("Mat_Vasavi_WhiteHot", (1.0, 0.65, 0.38, 1.0), strength=16.0)
    mat_smoke_crimson = scene_kit.make_emissive_mat("Mat_Crimson_Smoke", (0.62, 0.04, 0.12, 1.0), strength=1.6)
    mat_cloak = scene_kit.make_painterly_mat(
        "Mat_Karna_Cloak",
        dark_col=(0.02, 0.002, 0.004, 1.0),
        mid_col=(0.10, 0.008, 0.012, 1.0),
        bright_col=(0.28, 0.03, 0.02, 1.0),
        roughness=0.58,
    )
    mat_tent = scene_kit.make_painterly_mat(
        "Mat_Dark_Tent_Silk",
        dark_col=(0.002, 0.001, 0.002, 1.0),
        mid_col=(0.006, 0.002, 0.004, 1.0),
        bright_col=(0.015, 0.004, 0.006, 1.0),
        roughness=0.82,
    )

    hero_frame = max(1, min(frames, round(frames * 0.64)))

    # 1. Dark Carved War Altar Table & Distant Kaurava Tent Silhouette Backdrop
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1.2, depth=0.6, location=(0.0, 0.0, -0.3))
    table = bpy.context.active_object
    table.name = "Kaurava_Altar_Table"
    table.data.materials.append(mat_table)
    scene_kit.link_to(table, col_env)

    scene_kit.import_mesh(
        "SM_krk_war_tent",
        "Kaurava_Tent_Interior",
        loc=(0.0, 9.5, -1.8),
        rot_deg=(0.0, 0.0, 180.0),
        target_height=9.2,
        mat=mat_tent,
        coll=col_env,
    )

    # 2. Gold-Trimmed Brass Diya Dead-Center + Curling Crimson Smoke Wisps
    _build_brass_diya(mat_brass, mat_gold, mat_flame_core, mat_flame_outer, frames, col_prop)
    _build_curling_smoke_wisps(mat_smoke_crimson, frames, col_fx)

    # 3. Vasavi Shakti Spear rising vertically dead-center out of the smoke morph
    spear = _build_vasavi_shakti_spear(mat_gold, mat_vasavi_crimson, mat_vasavi_core, col_prop)
    spear_keys = [
        (1,                          (0.0, 0.18, 0.82), (0.0, 0.0, 0.0)),
        (round(frames * 0.35),       (0.0, 0.16, 0.52), (0.0, 0.0, 8.0)),
        (hero_frame,                 (0.0, 0.14, 0.22), (0.0, 0.0, 0.0)),
        (frames,                     (0.0, 0.14, 0.28), (-4.0, 2.0, -6.0)),
    ]
    for f, sloc, srot in spear_keys:
        fc = max(1, min(frames, f))
        spear.location = sloc
        spear.rotation_euler = Euler(tuple(math.radians(a) for a in srot), "XYZ")
        spear.keyframe_insert("location", frame=fc)
        spear.keyframe_insert("rotation_euler", frame=fc)

    # 4. Hero Karna hovering in ominous poise behind the spear with slow billowing cloak
    karna_root = bpy.data.objects.new("Karna_Hover_Root", None)
    bpy.context.scene.collection.objects.link(karna_root)
    scene_kit.link_to(karna_root, col_hero)
    karna = scene_kit.import_hero(
        "karna",
        "Hero_Karna_Omen",
        loc=(0.0, 1.35, -0.32),
        rot_deg=(4.0, 0.0, 0.0),
        target_height=2.05,
        ground=False,
        coll=col_hero,
    )
    if karna:
        karna.parent = karna_root

    cloak = _build_billowing_cloak(mat_cloak, frames, col_hero)
    cloak.parent = karna_root
    cloak.location = (0.0, 1.45, -0.32)

    scene_kit.key_transform(
        karna_root,
        1,
        frames,
        loc_start=(0.0, 0.0, -0.08),
        loc_end=(0.0, 0.0, 0.14),
    )

    # 5. Lighting: Intense orange diya flame key + Crimson-violet supernatural Vasavi rim
    flame_pt = scene_kit.add_point_light(
        "Diya_Flame_Key",
        loc=(0.0, -0.14, 0.24),
        energy=220.0,
        color=(1.0, 0.48, 0.08),
        radius=0.06,
        coll=col_lit,
    )
    for idx in range(7):
        f = 1 + round((idx / 6) * (frames - 1))
        flame_pt.data.energy = 210.0 + 70.0 * math.sin(idx * 2.1)
        flame_pt.data.keyframe_insert("energy", frame=f)

    scene_kit.add_point_light(
        "Vasavi_Blade_Glow",
        loc=(0.0, 0.12, 2.35),
        energy=140.0,
        color=(1.0, 0.14, 0.36),
        radius=0.25,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Karna_Crimson_BackRim",
        loc=(0.0, 3.2, 2.4),
        target=(0.0, 1.2, 1.0),
        energy=900.0,
        size=3.2,
        color=(0.88, 0.10, 0.38),
        coll=col_lit,
    )

    # Subtle localized volumetric smoke around diya & spear
    scene_kit.add_volumetric_box(
        name="Tent_Incense_Smoke",
        loc=(0.0, 1.2, 1.4),
        scale=(6.5, 6.5, 4.5),
        density=0.012,
        color=(0.75, 0.22, 0.32, 1.0),
        anisotropy=0.65,
        coll=col_fx,
    )
    scene_kit.add_animated_particles(
        prefix="Crimson_Ember_Motes",
        count=40,
        origin_box=((-0.6, 0.6), (-0.3, 0.8), (0.15, 2.6)),
        vel_range=((-0.12, 0.12), (-0.08, 0.08), (0.35, 0.95)),
        radius=0.016,
        mat=mat_vasavi_crimson,
        frames=frames,
        seed=1608,
        streak_scale=(0.8, 0.8, 1.6),
        coll=col_fx,
    )

    # 6. Camera: Macro lock-off on Diya -> Match Cut Rise -> Pullback revealing Diya + Vasavi + Karna
    cam_data = bpy.data.cameras.new("Con0016_MatchCut_Cam")
    cam_data.lens = 26.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 200.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 4.0

    cam = bpy.data.objects.new("Con0016_MatchCut_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    cam_pts = [
        Vector((0.0, -0.62, 0.16)),   # F1: Dead-center macro lock-off on gold-trimmed brass diya flame
        Vector((0.0, -0.85, 0.24)),   # Subtle macro breathing hold
        Vector((0.0, -2.55, 0.92)),   # Match cut rise along curling crimson smoke
        Vector((0.0, -4.15, 1.42)),   # Hero_frame: Diya below + Vasavi Shakti spearhead + Karna in dark tent!
        Vector((0.0, -4.85, 1.52)),   # Slow dramatic pullback revealing hovering Karna & billowing cloak
    ]
    tgt_pts = [
        Vector((0.0, -0.06, 0.14)),   # Locked dead-center on diya flame
        Vector((0.0, -0.04, 0.18)),
        Vector((0.0, 0.14, 1.15)),
        Vector((0.0, 0.35, 1.42)),    # Centered so Diya flame, Vasavi spearhead, & Karna all read
        Vector((0.0, 0.65, 1.45)),
    ]

    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        pos = _catmull_rom(cam_pts, t)
        tgt = _catmull_rom(tgt_pts, t)
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.dof.focus_distance = max(0.3, (tgt - pos).length * 0.95)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return hero_frame
