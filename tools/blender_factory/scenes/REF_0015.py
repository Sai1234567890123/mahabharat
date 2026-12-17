"""Bespoke Blender scene module for REF-0015: Hanuman Aerial Temple-Bell Mandapa Chase.

Matches work/contact_sheets/REF-0015_DgCYyshPE7v.jpg & manifest spec:
- High-speed third-person rear-chase flight along +Y threading twin carved
  temple towers & levitating storm boulders (F1), diving directly beneath a
  colossal hanging burnished bronze temple bell inside a monumental Dravidian/Nagara
  stone mandapa archway framing sheer waterfall cliffs (F2, hero_frame), and
  soaring out over a sprawling stepped ancient temple city & river gorge (F3).
- Animated `hanuman` hero in horizontal flight gripping golden `SM_krk_gada` at his
  side with a fluttering saffron-red dhoti tail ribbon.
- Overcast stormy slate daylight with crisp warm bronze/gold specular gleams on the
  crown, colossal bell, and Gada, plus cascading waterfall mist & storm sparks.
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


def _build_colossal_bronze_bell(
    name: str,
    pivot_loc: tuple[float, float, float],
    bell_height: float,
    bell_radius: float,
    bronze_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    iron_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a monumental lathe-profiled temple bell suspended from a top pivot."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = pivot_loc

    # Heavy iron suspension rod & yoke links above the crown
    for idx, rz in enumerate((-0.45, -1.05, -1.65)):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.22,
            minor_radius=0.065,
            major_segments=20,
            minor_segments=8,
            location=(0.0, 0.0, rz),
            rotation=(math.radians(90.0), 0.0, math.radians(90.0 if idx % 2 else 0.0)),
        )
        lnk = bpy.context.active_object
        lnk.name = f"{name}_Chain_{idx}"
        lnk.data.materials.append(iron_mat)
        scene_kit.link_to(lnk, coll)
        lnk.parent = root

    # Bell body spun around Z, hanging down from z = -1.85
    top_z = -1.85
    profile = [
        (0.02, 0.00),
        (0.26, -0.05),
        (0.42, -0.22),
        (0.55, -0.42),
        (0.62, -0.58),
        (0.67, -0.70),
        (0.66, -0.74),
        (0.73, -0.82),
        (0.84, -0.90),
        (0.96, -0.96),
        (1.04, -1.00),
        (0.98, -1.00),
        (0.84, -0.92),
        (0.62, -0.72),
        (0.45, -0.35),
        (0.18, -0.10),
    ]
    bm = bmesh.new()
    segs = 44
    rings: list[list[bmesh.types.BMVert]] = []
    for r_norm, z_norm in profile:
        r = r_norm * bell_radius
        z = top_z + z_norm * bell_height
        ring = []
        for s in range(segs):
            ang = (2.0 * math.pi * s) / segs
            ring.append(bm.verts.new((math.cos(ang) * r, math.sin(ang) * r, z)))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    bm.normal_update()

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    bell_obj = bpy.data.objects.new(f"{name}_Body", mesh)
    bpy.context.scene.collection.objects.link(bell_obj)
    scene_kit.link_to(bell_obj, coll)
    bell_obj.parent = root
    bell_obj.data.materials.append(bronze_mat)
    for poly in bell_obj.data.polygons:
        poly.use_smooth = True

    # Embossed horizontal gold-bronze relief bands around skirt & shoulder
    for idx, (z_off, r_fac, min_r) in enumerate(((-0.26, 0.48, 0.08), (-0.64, 0.68, 0.09), (-0.91, 0.94, 0.11))):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=bell_radius * r_fac,
            minor_radius=min_r,
            major_segments=44,
            minor_segments=10,
            location=(0.0, 0.0, top_z + z_off * bell_height),
        )
        band = bpy.context.active_object
        band.name = f"{name}_ReliefBand_{idx}"
        band.data.materials.append(gold_mat)
        scene_kit.link_to(band, coll)
        band.parent = root

    # Heavy bronze clapper suspended inside the skirt
    clapper_z = top_z - bell_height * 0.94
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12,
        radius=0.07,
        depth=bell_height * 0.80,
        location=(0.0, 0.0, top_z - bell_height * 0.50),
    )
    rod = bpy.context.active_object
    rod.name = f"{name}_ClapperRod"
    rod.data.materials.append(iron_mat)
    scene_kit.link_to(rod, coll)
    rod.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=20,
        ring_count=12,
        radius=bell_radius * 0.18,
        location=(0.0, 0.0, clapper_z),
    )
    clap = bpy.context.active_object
    clap.name = f"{name}_ClapperBall"
    clap.data.materials.append(gold_mat)
    scene_kit.link_to(clap, coll)
    clap.parent = root

    return root


def _build_mandapa_portal(
    y_pos: float,
    stone_mat: bpy.types.Material,
    moss_stone_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a monumental Dravidian/Nagara stone mandapa portal framing the canyon."""
    root = bpy.data.objects.new("Mandapa_Portal_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = (0.0, y_pos, 0.0)

    # Massive cliffside stone plinths & flanking stepped buttresses
    for side in (-1.0, 1.0):
        for tier, (w, d, h, ox, oz) in enumerate((
            (5.2, 5.4, 7.0, side * 7.2, -3.5),
            (3.6, 3.8, 3.2, side * 5.8, 0.8),
        )):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(ox, 0.0, oz))
            blk = bpy.context.active_object
            blk.name = f"Mandapa_Plinth_{side:+.0f}_{tier}"
            blk.scale = (w, d, h)
            blk.data.materials.append(moss_stone_mat)
            scene_kit.link_to(blk, coll)
            blk.parent = root

        # Inner & outer carved octagonal temple pillars
        for px_off, py_off in ((4.4, -1.2), (4.4, 1.2), (6.4, -1.4), (6.4, 1.4)):
            px = side * px_off
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.68, depth=9.8, location=(px, py_off, 5.6))
            col_shaft = bpy.context.active_object
            col_shaft.name = f"Mandapa_Pillar_{px:+.1f}_{py_off:+.1f}"
            col_shaft.data.materials.append(stone_mat)
            scene_kit.link_to(col_shaft, coll)
            col_shaft.parent = root

            # Carved lotus bracket capital & square base
            for cz, cw, ch in ((1.1, 1.85, 0.85), (10.3, 2.25, 0.95)):
                bpy.ops.mesh.primitive_cube_add(size=1.0, location=(px, py_off, cz))
                cap = bpy.context.active_object
                cap.name = f"Mandapa_Cap_{px:+.1f}_{py_off:+.1f}_{cz:.0f}"
                cap.scale = (cw, cw, ch)
                cap.data.materials.append(stone_mat)
                scene_kit.link_to(cap, coll)
                cap.parent = root

        # Flanking carved stone guardian elephants on outer ledges (visible in F2)
        ele = scene_kit.import_mesh(
            "SM_krk_war_elephant",
            f"Mandapa_Guardian_Elephant_{'L' if side < 0 else 'R'}",
            loc=(side * 7.2, y_pos - 1.8, 0.2),
            rot_deg=(0.0, 0.0, 180.0 - side * 16.0),
            target_height=3.9,
            mat=moss_stone_mat,
            coll=coll,
        )
        if ele:
            ele.parent = root
            ele.location = (side * 7.2, -1.8, 0.2)

    # Heavy multi-tiered horizontal lintel & stepped Dravidian kapota cornice
    for idx, (lz, lw, ld, lh) in enumerate((
        (11.1, 16.5, 4.4, 1.15),
        (12.2, 17.6, 5.1, 1.05),
        (13.2, 15.2, 4.1, 0.95),
    )):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, lz))
        lintel = bpy.context.active_object
        lintel.name = f"Mandapa_Lintel_Tier_{idx}"
        lintel.scale = (lw, ld, lh)
        lintel.data.materials.append(stone_mat if idx != 1 else moss_stone_mat)
        scene_kit.link_to(lintel, coll)
        lintel.parent = root

    # Ornate bronze/gold cornice trim strip under lintel catching overhead rim gleam
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -2.05, 10.65))
    trim = bpy.context.active_object
    trim.name = "Mandapa_Gold_Frieze"
    trim.scale = (11.2, 0.35, 0.32)
    trim.data.materials.append(gold_mat)
    scene_kit.link_to(trim, coll)
    trim.parent = root

    # Crown the mandapa roof with a stepped Dravidian gopuram tower
    gopuram = scene_kit.import_mesh(
        "SM_Dwaraka_gopuram_0",
        "Mandapa_Roof_Gopuram",
        loc=(0.0, y_pos, 13.5),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=11.5,
        mat=moss_stone_mat,
        coll=coll,
    )
    if gopuram:
        gopuram.parent = root
        gopuram.location = (0.0, 0.0, 13.5)

    return root


def _build_canyon_cliffs_and_waterfalls(
    rock_mat: bpy.types.Material,
    water_mat: bpy.types.Material,
    foam_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Build towering mossy canyon cliffs, river chasm, and animated cascading waterfalls."""
    rng = random.Random(1502)

    # Sheer flanking canyon walls & distant waterfall amphitheater
    cliff_specs = [
        (-22.0, 26.0, -14.0, 18.0, 48.0, 34.0),
        (22.0, 26.0, -14.0, 18.0, 48.0, 34.0),
        (-24.0, 74.0, -16.0, 22.0, 52.0, 40.0),
        (24.0, 74.0, -16.0, 22.0, 52.0, 40.0),
        (-13.5, 62.0, -12.0, 12.0, 14.0, 28.0),
        (13.5, 62.0, -12.0, 12.0, 14.0, 28.0),
        (0.0, 68.0, -18.0, 22.0, 10.0, 24.0),
    ]
    for idx, (cx, cy, cz, sx, sy, sz) in enumerate(cliff_specs):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
        c = bpy.context.active_object
        c.name = f"Canyon_Cliff_{idx:02d}"
        bm = bmesh.new()
        bm.from_mesh(c.data)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
        for v in bm.verts:
            nx = v.co.x * sx
            ny = v.co.y * sy
            nz = v.co.z * sz
            crag = (
                math.sin(nx * 0.24 + idx) * 1.4
                + math.cos(ny * 0.18 - nz * 0.22) * 1.2
                + rng.uniform(-0.45, 0.45)
            )
            v.co = Vector((nx + crag, ny + crag * 0.6, nz))
        bm.normal_update()
        bm.to_mesh(c.data)
        bm.free()
        c.data.materials.append(rock_mat)
        scene_kit.link_to(c, coll)

    # Winding silver-slate canyon river far below
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 82.0, -17.5))
    river = bpy.context.active_object
    river.name = "Valley_River"
    river.scale = (26.0, 150.0, 1.0)
    river.data.materials.append(water_mat)
    scene_kit.link_to(river, coll)

    # 3 Cascading white-foam waterfalls visible directly through the mandapa archway
    wf_specs = [
        ("Waterfall_Center", (0.0, 62.5, -3.0), 4.6, 26.0),
        ("Waterfall_Left", (-7.6, 58.0, -2.0), 3.1, 24.0),
        ("Waterfall_Right", (7.8, 59.5, -2.5), 3.4, 25.0),
    ]
    for wf_name, loc, width, height in wf_specs:
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=12, y_subdivisions=28, size=1.0, location=loc)
        wf = bpy.context.active_object
        wf.name = wf_name
        bm = bmesh.new()
        bm.from_mesh(wf.data)
        for v in bm.verts:
            u = v.co.x
            t = 0.5 - v.co.y  # 0 at top lip, 1 at bottom plunge
            # Curve outward at the lip then plunge vertically
            y_curve = -1.6 * math.sin(min(1.0, max(0.0, t)) * math.pi * 0.5)
            z_pos = (0.5 - t) * height
            ripple = math.sin(u * 14.0 + t * 18.0) * 0.22
            v.co = Vector((u * width, y_curve + ripple, z_pos))
        bm.normal_update()
        bm.to_mesh(wf.data)
        bm.free()
        wf.data.materials.append(foam_mat)
        scene_kit.link_to(wf, coll)

        # Subtle vertical water-sheet pulse across frames
        scene_kit.key_transform(
            wf,
            1,
            frames,
            loc_start=(loc[0], loc[1], loc[2] + 0.6),
            loc_end=(loc[0], loc[1], loc[2] - 1.4),
        )


def _build_dhoti_ribbon(mat: bpy.types.Material, coll: bpy.types.Collection, frames: int) -> bpy.types.Object:
    """Build an animated saffron-red dhoti sash trailing behind flying Hanuman."""
    bm = bmesh.new()
    rows, cols = 10, 4
    grid: list[list[bmesh.types.BMVert]] = []
    for r in range(rows):
        t = r / (rows - 1)
        y = -t * 1.35  # trails behind (-Y)
        z = math.sin(t * math.pi * 1.8) * 0.10 + t * 0.08
        w = 0.22 * (1.0 - 0.55 * t)
        row_v = []
        for c in range(cols):
            u = (c / (cols - 1)) - 0.5
            row_v.append(bm.verts.new((u * w * 2.0, y, z + math.cos(u * 3.0) * 0.025)))
        grid.append(row_v)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bm.normal_update()
    mesh = bpy.data.meshes.new("Hanuman_Dhoti_Tail_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Hanuman_Dhoti_Tail", mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.data.materials.append(mat)
    for idx in range(7):
        f = 1 + round((idx / 6) * (frames - 1))
        obj.rotation_euler = Euler((math.radians(8.0 * math.sin(idx * 1.5)), 0.0, math.radians(10.0 * math.cos(idx * 1.3))), "XYZ")
        obj.keyframe_insert("rotation_euler", frame=f)
    return obj


def build(spec: dict, frames: int = 48) -> int:
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.15

    col_env = scene_kit.make_collection("REF0015_Canyon_City")
    col_portal = scene_kit.make_collection("REF0015_Mandapa_Bell")
    col_hero = scene_kit.make_collection("REF0015_Hanuman")
    col_fx = scene_kit.make_collection("REF0015_VFX")
    col_lit = scene_kit.make_collection("REF0015_Lights_Cam")

    # Overcast stormy slate sky with distant break of warm golden horizon light
    scene_kit.setup_world_sky(
        horizon_col=(0.18, 0.23, 0.29, 1.0),
        mid_col=(0.08, 0.11, 0.16, 1.0),
        zenith_col=(0.025, 0.038, 0.068, 1.0),
        strength=0.95,
        sun_dir=(0.15, 0.92, 0.28),
        sun_col=(0.95, 0.78, 0.48, 1.0),
        sun_glow_power=16.0,
    )

    # Palette: storm slate-grey, mossy sandstone, burnished bronze, saffron-red dhoti, deep valley green
    mat_moss_stone = scene_kit.make_painterly_mat(
        "Mat_Mossy_Sandstone",
        dark_col=(0.045, 0.055, 0.048, 1.0),
        mid_col=(0.14, 0.14, 0.115, 1.0),
        bright_col=(0.28, 0.25, 0.19, 1.0),
        roughness=0.84,
        bump_strength=0.40,
        noise_scale=6.5,
    )
    mat_temple_stone = scene_kit.make_painterly_mat(
        "Mat_Carved_Sandstone",
        dark_col=(0.06, 0.05, 0.045, 1.0),
        mid_col=(0.19, 0.15, 0.12, 1.0),
        bright_col=(0.36, 0.28, 0.20, 1.0),
        roughness=0.72,
        bump_strength=0.34,
        noise_scale=9.5,
    )
    mat_bronze = scene_kit.make_painterly_mat(
        "Mat_Burnished_Bronze",
        dark_col=(0.14, 0.08, 0.03, 1.0),
        mid_col=(0.48, 0.30, 0.10, 1.0),
        bright_col=(0.88, 0.62, 0.24, 1.0),
        roughness=0.28,
        metallic=0.88,
        bump_strength=0.22,
        noise_scale=11.0,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Temple_Gold",
        dark_col=(0.24, 0.14, 0.03, 1.0),
        mid_col=(0.74, 0.50, 0.12, 1.0),
        bright_col=(1.0, 0.84, 0.36, 1.0),
        roughness=0.22,
        metallic=0.92,
        bump_strength=0.14,
        noise_scale=14.0,
    )
    mat_iron = scene_kit.make_painterly_mat(
        "Mat_Bell_Iron",
        dark_col=(0.03, 0.035, 0.04, 1.0),
        mid_col=(0.10, 0.11, 0.13, 1.0),
        bright_col=(0.24, 0.26, 0.30, 1.0),
        roughness=0.46,
        metallic=0.82,
    )
    mat_jungle = scene_kit.make_painterly_mat(
        "Mat_Deep_Valley_Green",
        dark_col=(0.02, 0.045, 0.025, 1.0),
        mid_col=(0.055, 0.115, 0.055, 1.0),
        bright_col=(0.12, 0.20, 0.09, 1.0),
        roughness=0.86,
        bump_strength=0.35,
    )
    mat_dhoti = scene_kit.make_painterly_mat(
        "Mat_Saffron_Red_Dhoti",
        dark_col=(0.28, 0.03, 0.02, 1.0),
        mid_col=(0.76, 0.14, 0.04, 1.0),
        bright_col=(0.98, 0.44, 0.08, 1.0),
        roughness=0.52,
    )
    mat_water = scene_kit.make_painterly_mat(
        "Mat_Canyon_River",
        dark_col=(0.05, 0.10, 0.14, 1.0),
        mid_col=(0.16, 0.28, 0.35, 1.0),
        bright_col=(0.55, 0.70, 0.78, 1.0),
        roughness=0.14,
        metallic=0.12,
    )
    mat_waterfall = scene_kit.make_painterly_mat(
        "Mat_Waterfall_Foam",
        dark_col=(0.28, 0.38, 0.46, 1.0),
        mid_col=(0.68, 0.78, 0.84, 1.0),
        bright_col=(0.96, 0.98, 1.0, 1.0),
        roughness=0.35,
        bump_strength=0.30,
        noise_scale=16.0,
        emission_col=(0.72, 0.84, 0.94, 1.0),
        emission_strength=0.65,
    )
    mat_spark = scene_kit.make_emissive_mat("Mat_Bell_Sparks", (1.0, 0.56, 0.14, 1.0), strength=14.0)
    mat_mist = scene_kit.make_emissive_mat("Mat_Spray_Mist", (0.78, 0.86, 0.94, 1.0), strength=1.2)

    # 1. Canyon Cliffs & Animated Waterfalls (seen directly through mandapa archway)
    _build_canyon_cliffs_and_waterfalls(mat_moss_stone, mat_water, mat_waterfall, frames, col_env)

    # 2. Zone 1 (F1): Twin Carved Temple Towers & Levitating Storm Boulders (Y = 8..22)
    for side in (-1.0, 1.0):
        scene_kit.import_mesh(
            "SM_Dwaraka_gopuram_0",
            f"Twin_Tower_{'L' if side < 0 else 'R'}",
            loc=(side * 10.5, 15.5, -5.0),
            rot_deg=(0.0, 0.0, side * 12.0),
            target_height=18.5,
            mat=mat_temple_stone,
            coll=col_env,
        )
        scene_kit.import_mesh(
            "SM_Dwaraka_gold_shikhara_0",
            f"Tower_Shikhara_{'L' if side < 0 else 'R'}",
            loc=(side * 14.2, 22.0, -3.0),
            rot_deg=(0.0, 0.0, -side * 18.0),
            target_height=15.0,
            mat=mat_moss_stone,
            coll=col_env,
        )

    rng = random.Random(1509)
    for idx in range(18):
        bx = rng.uniform(-11.0, 11.0)
        if abs(bx) < 2.2:
            bx += 3.2 if bx >= 0 else -3.2  # keep center flight corridor clear
        by = rng.uniform(5.0, 26.0)
        bz = rng.uniform(0.5, 10.5)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rng.uniform(0.55, 1.45), location=(bx, by, bz))
        boulder = bpy.context.active_object
        boulder.name = f"Storm_Boulder_{idx:02d}"
        boulder.scale = (rng.uniform(0.8, 1.4), rng.uniform(0.8, 1.4), rng.uniform(0.6, 1.2))
        boulder.data.materials.append(mat_moss_stone)
        scene_kit.link_to(boulder, col_env)
        scene_kit.key_transform(
            boulder,
            1,
            frames,
            loc_start=(bx, by, bz),
            loc_end=(bx + rng.uniform(-0.8, 0.8), by + rng.uniform(-1.0, 0.8), bz + rng.uniform(0.8, 2.4)),
            rot_start_deg=(rng.uniform(0, 40), rng.uniform(0, 40), 0.0),
            rot_end_deg=(rng.uniform(30, 80), rng.uniform(20, 70), rng.uniform(15, 45)),
        )

    # 3. Zone 2 (F2): Monumental Stone Mandapa Portal + Colossal Hanging Bronze Bell (Y = 31.5)
    mandapa_y = 31.5
    _build_mandapa_portal(mandapa_y, mat_temple_stone, mat_moss_stone, mat_gold, col_portal)

    bell = _build_colossal_bronze_bell(
        "Colossal_Temple_Bell",
        pivot_loc=(0.0, mandapa_y, 10.7),
        bell_height=4.3,
        bell_radius=2.35,
        bronze_mat=mat_bronze,
        gold_mat=mat_gold,
        iron_mat=mat_iron,
        coll=col_portal,
    )
    scene_kit.key_transform(
        bell,
        1,
        frames,
        rot_start_deg=(-3.0, 4.5, 0.0),
        rot_end_deg=(2.5, -5.0, 0.0),
    )

    # 4. Zone 3 (F3): Sprawling Ancient Stepped Temple City & Jungle Cliffs (Y = 72..135)
    city_placements = [
        ("SM_Dwaraka_palace_0", (-12.0, 84.0, -15.0), 16.0, mat_temple_stone),
        ("SM_Dwaraka_palace_0", (13.0, 92.0, -14.5), 17.5, mat_temple_stone),
        ("SM_Dwaraka_gopuram_0", (-8.5, 104.0, -14.0), 18.0, mat_moss_stone),
        ("SM_Dwaraka_gopuram_0", (9.5, 112.0, -13.5), 19.0, mat_moss_stone),
        ("SM_Dwaraka_gold_shikhara_0", (0.0, 124.0, -13.0), 22.0, mat_gold),
        ("SM_gold_dome_cluster", (-16.0, 114.0, -14.0), 14.0, mat_temple_stone),
        ("amalaka-spire-stone-optimized", (15.5, 78.0, -15.0), 12.5, mat_moss_stone),
    ]
    for idx, (stem, cloc, ch, cmat) in enumerate(city_placements):
        scene_kit.import_mesh(
            stem,
            f"Temple_City_{idx:02d}",
            loc=cloc,
            rot_deg=(0.0, 0.0, (idx % 4) * 35.0),
            target_height=ch,
            mat=cmat,
            coll=col_env,
        )

    for idx, (tx, ty, tz, th) in enumerate((
        (-13.0, 38.0, -10.0, 14.0),
        (13.5, 42.0, -10.5, 14.5),
        (-18.0, 74.0, -15.0, 16.0),
        (18.0, 82.0, -15.0, 16.0),
        (-14.0, 98.0, -15.5, 15.0),
        (14.0, 106.0, -15.5, 15.0),
    )):
        scene_kit.import_mesh(
            "SM_Vrindavan_banyan",
            f"Valley_Jungle_{idx:02d}",
            loc=(tx, ty, tz),
            rot_deg=(0.0, 0.0, idx * 45.0),
            target_height=th,
            mat=mat_jungle,
            coll=col_env,
        )

    # 5. Hero Hanuman in horizontal forward flight gripping golden Gada at side
    hero_frame = max(1, min(frames, round(frames * 0.48)))
    flight_root = bpy.data.objects.new("Hanuman_Flight_Root", None)
    bpy.context.scene.collection.objects.link(flight_root)
    scene_kit.link_to(flight_root, col_hero)

    hanuman = scene_kit.import_hero(
        "hanuman",
        "Hero_Hanuman_Flyer",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(80.0, 0.0, 180.0),
        target_height=1.85,
        ground=False,
        coll=col_hero,
    )
    if hanuman:
        hanuman.parent = flight_root

    # Golden Gada gripped at Hanuman's right flank pointing forward (+Y) away from camera
    gada = scene_kit.import_mesh(
        "SM_krk_gada",
        "Hero_Golden_Gada",
        loc=(0.46, 0.22, -0.08),
        rot_deg=(-84.0, 0.0, 10.0),
        target_height=0.72,
        ground=False,
        mat=mat_gold,
        coll=col_hero,
    )
    if gada:
        gada.parent = flight_root

    dhoti_tail = _build_dhoti_ribbon(mat_dhoti, col_hero, frames)
    dhoti_tail.parent = flight_root
    dhoti_tail.location = (0.0, -0.45, 0.14)

    flight_pts = [
        Vector((-0.8, 3.5, 4.4)),     # F1: Threading between twin towers & storm boulders
        Vector((0.2, 16.5, 4.2)),     # Banking between towers
        Vector((0.0, 30.8, 2.85)),    # F2 (hero_frame): Diving right underneath colossal bronze bell!
        Vector((-0.3, 44.5, 3.6)),    # Bursting out past mandapa into waterfall chasm
        Vector((0.4, 61.0, 6.2)),     # F3: Soaring high over river & sprawling temple city
    ]
    bank_angles = [-9.0, 7.0, -4.0, 8.0, -3.0]
    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        pos = _catmull_rom(flight_pts, t)
        pos_next = _catmull_rom(flight_pts, min(1.0, t + 0.02))
        fwd = (pos_next - pos)
        pitch = math.degrees(math.atan2(fwd.z, max(0.01, fwd.y))) * 0.65
        yaw = -math.degrees(math.atan2(fwd.x, max(0.01, fwd.y))) * 0.55
        b_idx = min(len(bank_angles) - 2, int(t * (len(bank_angles) - 1)))
        b_u = t * (len(bank_angles) - 1) - b_idx
        bank = bank_angles[b_idx] + (bank_angles[b_idx + 1] - bank_angles[b_idx]) * b_u

        flight_root.location = pos
        flight_root.rotation_euler = Euler((math.radians(pitch), math.radians(bank), math.radians(yaw)), "XYZ")
        flight_root.keyframe_insert("location", frame=f)
        flight_root.keyframe_insert("rotation_euler", frame=f)

    # 6. Lighting: Overcast stormy slate daylight + crisp warm bronze/gold specular gleams
    scene_kit.add_sun(
        "Storm_Sky_Key",
        rot_deg=(54.0, -18.0, 145.0),
        energy=3.2,
        color=(0.76, 0.84, 0.96),
        angle_deg=12.0,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Bell_Bronze_Gleam",
        loc=(3.2, mandapa_y - 4.5, 7.2),
        target=(0.0, mandapa_y, 6.2),
        energy=2400.0,
        size=4.5,
        color=(1.0, 0.72, 0.34),
        coll=col_lit,
    )
    scene_kit.add_point_light(
        "Bell_Inner_Glow",
        loc=(0.0, mandapa_y, 5.1),
        energy=1200.0,
        color=(1.0, 0.58, 0.18),
        radius=0.85,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Waterfall_Valley_Backlight",
        loc=(0.0, 56.0, 12.0),
        target=(0.0, mandapa_y, 3.0),
        energy=3600.0,
        size=12.0,
        color=(0.82, 0.90, 1.0),
        coll=col_lit,
    )
    # Tracking rim light following Hanuman so crown & golden Gada gleam along the whole chase
    hero_rim = scene_kit.add_point_light(
        "Hanuman_Chase_Rim",
        loc=(0.0, 3.5, 6.2),
        energy=420.0,
        color=(1.0, 0.78, 0.38),
        radius=0.6,
        coll=col_lit,
    )
    for f in (1, hero_frame, frames):
        t = (f - 1) / max(1, frames - 1)
        p = _catmull_rom(flight_pts, t)
        hero_rim.location = (p.x + 1.2, p.y - 1.1, p.z + 1.4)
        hero_rim.keyframe_insert("location", frame=f)

    # 7. Volumetric Storm Mist + Speed Sparks & Waterfall Spray Particles
    scene_kit.add_volumetric_box(
        name="Storm_Valley_Mist",
        loc=(0.0, 48.0, 2.0),
        scale=(54.0, 110.0, 38.0),
        density=0.0052,
        color=(0.56, 0.64, 0.72, 1.0),
        anisotropy=0.58,
        coll=col_fx,
    )
    scene_kit.add_animated_particles(
        prefix="Bell_Golden_Sparks",
        count=65,
        origin_box=((-3.2, 3.2), (mandapa_y - 4.0, mandapa_y + 3.0), (1.8, 6.2)),
        vel_range=((-1.4, 1.4), (-3.5, -0.5), (-1.2, 1.2)),
        radius=0.036,
        mat=mat_spark,
        frames=frames,
        seed=1515,
        streak_scale=(0.35, 0.35, 3.2),
        coll=col_fx,
    )
    scene_kit.add_animated_particles(
        prefix="Waterfall_Spray",
        count=45,
        origin_box=((-9.5, 9.5), (54.0, 64.0), (-14.0, -3.0)),
        vel_range=((-0.6, 0.6), (-1.8, -0.4), (0.8, 2.4)),
        radius=0.14,
        mat=mat_mist,
        frames=frames,
        seed=1520,
        streak_scale=(1.2, 1.2, 1.0),
        coll=col_fx,
    )

    # 8. Continuous 22mm Rear-Chase Fly-Through Camera
    cam_data = bpy.data.cameras.new("Ref0015_Chase_Cam")
    cam_data.lens = 22.0
    cam_data.clip_start = 0.2
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 4.0
    cam_data.dof.focus_distance = 4.2

    cam = bpy.data.objects.new("Ref0015_Chase_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        h_pos = _catmull_rom(flight_pts, t)
        h_ahead = _catmull_rom(flight_pts, min(1.0, t + 0.08))
        cam_pos = h_pos + Vector((-0.25 * math.sin(t * math.pi * 2.0), -4.15, 0.78 - 0.32 * math.sin(t * math.pi)))
        tgt_pos = h_pos.lerp(h_ahead, 0.65) + Vector((0.0, 4.5, 0.35))
        cam.location = cam_pos
        rot = (tgt_pos - cam_pos).to_track_quat("-Z", "Y").to_euler()
        roll_deg = -4.5 * math.sin(t * math.pi * 2.5)
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_deg), 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

    return hero_frame
