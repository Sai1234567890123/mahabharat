"""Bespoke Blender scene module for CON-0043: Colossal Temple-Bell Archway Fly-Through.

Matches work/contact_sheets/REF-0015_DgCYyshPE7v.jpg (rows 5-6) & manifest spec:
- Fast 24mm rear-chase aerial fly-through along +Y diving cleanly beneath a colossal
  carved bronze temple bell hanging inside a dark stone mandapa portal flanked by
  carved stone elephants & pillars, framing a bright misty waterfall valley beyond.
- Animated `hanuman` hero in horizontal forward flight gripping golden `SM_krk_gada` at
  his right side with a fluttering saffron-red dhoti sash and trailing speed sparks.
- High-contrast lighting: dark shadowed basalt mandapa foreground contrasting a bright
  backlit misty waterfall chasm, with warm bronze specular gleams on the colossal bell.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


def _build_carved_bronze_bell(
    name: str,
    pivot_loc: tuple[float, float, float],
    bell_height: float,
    bell_radius: float,
    bronze_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    iron_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a monumental lathe-profiled carved bronze temple bell suspended from a yoke."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = pivot_loc

    # Heavy iron chain suspension links
    for idx, rz in enumerate((-0.42, -1.02, -1.62)):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.24,
            minor_radius=0.07,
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

    top_z = -1.85
    profile = [
        (0.02, 0.00),
        (0.28, -0.05),
        (0.44, -0.22),
        (0.57, -0.44),
        (0.64, -0.60),
        (0.69, -0.72),
        (0.78, -0.82),
        (0.90, -0.92),
        (1.04, -1.00),
        (0.96, -1.00),
        (0.82, -0.90),
        (0.60, -0.68),
        (0.42, -0.34),
        (0.18, -0.10),
    ]
    bm = bmesh.new()
    segs = 48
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
    for p in bell_obj.data.polygons:
        p.use_smooth = True

    # Embossed horizontal carved gold-bronze relief bands
    for idx, (z_off, r_fac, min_r) in enumerate(((-0.25, 0.48, 0.085), (-0.62, 0.68, 0.095), (-0.90, 0.94, 0.115))):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=bell_radius * r_fac,
            minor_radius=min_r,
            major_segments=48,
            minor_segments=10,
            location=(0.0, 0.0, top_z + z_off * bell_height),
        )
        band = bpy.context.active_object
        band.name = f"{name}_CarvedBand_{idx}"
        band.data.materials.append(gold_mat)
        scene_kit.link_to(band, coll)
        band.parent = root

    # Heavy clapper
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12,
        radius=0.075,
        depth=bell_height * 0.78,
        location=(0.0, 0.0, top_z - bell_height * 0.48),
    )
    rod = bpy.context.active_object
    rod.name = f"{name}_ClapperRod"
    rod.data.materials.append(iron_mat)
    scene_kit.link_to(rod, coll)
    rod.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=18,
        ring_count=12,
        radius=0.34,
        location=(0.0, 0.0, top_z - bell_height * 0.92),
    )
    ball = bpy.context.active_object
    ball.name = f"{name}_ClapperBall"
    ball.data.materials.append(bronze_mat)
    scene_kit.link_to(ball, coll)
    ball.parent = root

    return root


def _build_mandapa_portal_kit(
    y_pos: float,
    stone_mat: bpy.types.Material,
    moss_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a monumental stone mandapa portal archway with flanking guardian elephants."""
    root = bpy.data.objects.new("Mandapa_Portal_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = (0.0, y_pos, 0.0)

    # Stepped rock ledge platform beneath the archway
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -1.6))
    deck = bpy.context.active_object
    deck.name = "Mandapa_CliffLedge"
    deck.scale = (26.0, 10.5, 2.6)
    deck.data.materials.append(moss_mat)
    scene_kit.link_to(deck, coll)
    deck.parent = root

    # Massive carved vertical portal piers on left and right
    for side, s_tag in ((-1.0, "L"), (1.0, "R")):
        for px_off, py_off in ((5.4, -1.6), (5.4, 1.6), (7.6, 0.0)):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side * px_off, py_off, 5.4))
            pier = bpy.context.active_object
            pier.name = f"Mandapa_Pier_{s_tag}_{px_off:.1f}_{py_off:.1f}"
            pier.scale = (2.1, 2.2, 11.4)
            pier.data.materials.append(stone_mat)
            scene_kit.link_to(pier, coll)
            pier.parent = root

        # Flanking carved stone war-elephant sentinel outside the portal columns
        el = scene_kit.import_mesh(
            "SM_krk_war_elephant",
            f"Mandapa_StoneElephant_{s_tag}",
            loc=(side * 7.8, -2.8, -0.30),
            rot_deg=(0.0, 0.0, 180.0 - side * 14.0),
            target_height=4.4,
            ground=True,
            mat=moss_mat,
            coll=coll,
        )
        if el:
            el.parent = root

    # Tiered corbelled stone lintel beams spanning across the archway
    for idx, (lz, lw, ld, lh) in enumerate((
        (11.1, 16.5, 5.4, 1.15),
        (12.3, 14.6, 4.6, 1.05),
        (13.4, 12.2, 3.8, 0.95),
    )):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, lz))
        lintel = bpy.context.active_object
        lintel.name = f"Mandapa_Lintel_{idx}"
        lintel.scale = (lw, ld, lh)
        lintel.data.materials.append(stone_mat if idx != 1 else moss_mat)
        scene_kit.link_to(lintel, coll)
        lintel.parent = root

    # Ornate bronze/gold cornice trim beneath the lintel
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -2.35, 10.6))
    frieze = bpy.context.active_object
    frieze.name = "Mandapa_Bronze_Cornice"
    frieze.scale = (11.6, 0.36, 0.34)
    frieze.data.materials.append(gold_mat)
    scene_kit.link_to(frieze, coll)
    frieze.parent = root

    # Towering Dravidian gopuram crown above the mandapa roof
    gop = scene_kit.import_mesh(
        "SM_Dwaraka_gopuram_0",
        "Mandapa_Gopuram_Crown",
        loc=(0.0, y_pos, 13.8),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=12.0,
        mat=moss_mat,
        coll=coll,
    )
    if gop:
        gop.parent = root
        gop.location = (0.0, 0.0, 13.8)

    return root


def _build_waterfall_valley(
    rock_mat: bpy.types.Material,
    foam_mat: bpy.types.Material,
    water_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Build bright distant cliff amphitheater and roaring multi-tier waterfalls beyond the arch."""
    rng = random.Random(4303)
    cliff_specs = [
        (-21.0, 38.0, -10.0, 18.0, 44.0, 32.0),
        (21.0, 38.0, -10.0, 18.0, 44.0, 32.0),
        (-13.0, 56.0, -8.0, 14.0, 14.0, 30.0),
        (13.0, 56.0, -8.0, 14.0, 14.0, 30.0),
        (0.0, 62.0, -14.0, 26.0, 12.0, 26.0),
    ]
    for idx, (cx, cy, cz, sx, sy, sz) in enumerate(cliff_specs):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
        c = bpy.context.active_object
        c.name = f"Valley_Cliff_{idx:02d}"
        bm = bmesh.new()
        bm.from_mesh(c.data)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
        for v in bm.verts:
            nx, ny, nz = v.co.x * sx, v.co.y * sy, v.co.z * sz
            crag = math.sin(nx * 0.25 + idx) * 1.4 + math.cos(ny * 0.2 - nz * 0.22) * 1.1 + rng.uniform(-0.4, 0.4)
            v.co = Vector((nx + crag, ny + crag * 0.5, nz))
        bm.normal_update()
        bm.to_mesh(c.data)
        bm.free()
        c.data.materials.append(rock_mat)
        scene_kit.link_to(c, coll)

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 68.0, -15.5))
    river = bpy.context.active_object
    river.name = "Valley_Mist_River"
    river.scale = (34.0, 110.0, 1.0)
    river.data.materials.append(water_mat)
    scene_kit.link_to(river, coll)

    # 3 Bright foaming waterfalls framed directly through the dark mandapa portal
    for wf_name, loc, w, h in (
        ("Valley_Waterfall_Center", (0.0, 55.5, -1.0), 5.2, 26.0),
        ("Valley_Waterfall_Left", (-7.4, 52.0, -0.5), 3.4, 24.0),
        ("Valley_Waterfall_Right", (7.6, 53.0, -0.8), 3.6, 25.0),
    ):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=12, y_subdivisions=26, size=1.0, location=loc)
        wf = bpy.context.active_object
        wf.name = wf_name
        bm = bmesh.new()
        bm.from_mesh(wf.data)
        for v in bm.verts:
            u = v.co.x
            t = 0.5 - v.co.y
            y_curve = -1.6 * math.sin(min(1.0, max(0.0, t)) * math.pi * 0.5)
            z_pos = (0.5 - t) * h
            ripple = math.sin(u * 14.0 + t * 18.0) * 0.22
            v.co = Vector((u * w, y_curve + ripple, z_pos))
        bm.normal_update()
        bm.to_mesh(wf.data)
        bm.free()
        wf.data.materials.append(foam_mat)
        scene_kit.link_to(wf, coll)
        scene_kit.key_transform(wf, 1, frames, loc_start=(loc[0], loc[1], loc[2] + 0.8), loc_end=(loc[0], loc[1], loc[2] - 1.4))


def _build_dhoti_ribbon(mat: bpy.types.Material, coll: bpy.types.Collection, frames: int) -> bpy.types.Object:
    """Build fluttering saffron-red dhoti sash behind flying Hanuman."""
    bm = bmesh.new()
    rows, cols = 10, 4
    grid: list[list[bmesh.types.BMVert]] = []
    for r in range(rows):
        t = r / (rows - 1)
        y = -t * 1.40
        z = math.sin(t * math.pi * 1.8) * 0.11 + t * 0.08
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
    mesh = bpy.data.meshes.new("CON0043_Dhoti_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Hanuman_Dhoti_Ribbon", mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.data.materials.append(mat)
    for idx in range(7):
        f = 1 + round((idx / 6) * (frames - 1))
        obj.rotation_euler = Euler((math.radians(9.0 * math.sin(idx * 1.6)), 0.0, math.radians(11.0 * math.cos(idx * 1.4))), "XYZ")
        obj.keyframe_insert("rotation_euler", frame=f)
    return obj


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.15

    col_env = scene_kit.make_collection("CON0043_WaterfallValley")
    col_portal = scene_kit.make_collection("CON0043_MandapaBell")
    col_hero = scene_kit.make_collection("CON0043_Hanuman")
    col_fx = scene_kit.make_collection("CON0043_MistSparks")
    col_lit = scene_kit.make_collection("CON0043_CamLights")

    # Stormy slate sky breaking into bright misty horizon light beyond the archway
    scene_kit.setup_world_sky(
        horizon_col=(0.42, 0.48, 0.54, 1.0),
        mid_col=(0.14, 0.19, 0.26, 1.0),
        zenith_col=(0.03, 0.045, 0.08, 1.0),
        strength=1.05,
        sun_dir=(0.12, 0.94, 0.25),
        sun_col=(1.0, 0.88, 0.65, 1.0),
        sun_glow_power=14.0,
    )

    mat_dark_stone = scene_kit.make_painterly_mat(
        "Mat_CON0043_DarkBasalt",
        (0.025, 0.025, 0.030, 1.0),
        (0.075, 0.070, 0.068, 1.0),
        (0.16, 0.14, 0.13, 1.0),
        roughness=0.82,
        bump_strength=0.40,
        noise_scale=9.0,
    )
    mat_moss_stone = scene_kit.make_painterly_mat(
        "Mat_CON0043_MossStone",
        (0.035, 0.045, 0.038, 1.0),
        (0.11, 0.12, 0.095, 1.0),
        (0.24, 0.23, 0.17, 1.0),
        roughness=0.84,
        bump_strength=0.42,
        noise_scale=7.0,
    )
    mat_bronze = scene_kit.make_painterly_mat(
        "Mat_CON0043_BronzeBell",
        (0.14, 0.08, 0.03, 1.0),
        (0.48, 0.30, 0.10, 1.0),
        (0.90, 0.65, 0.26, 1.0),
        roughness=0.26,
        metallic=0.90,
        bump_strength=0.22,
        noise_scale=12.0,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_CON0043_Gold",
        (0.24, 0.14, 0.03, 1.0),
        (0.76, 0.52, 0.12, 1.0),
        (1.0, 0.86, 0.38, 1.0),
        roughness=0.22,
        metallic=0.92,
    )
    mat_iron = scene_kit.make_painterly_mat(
        "Mat_CON0043_Iron",
        (0.03, 0.03, 0.035, 1.0),
        (0.09, 0.10, 0.12, 1.0),
        (0.22, 0.24, 0.28, 1.0),
        roughness=0.46,
        metallic=0.82,
    )
    mat_foam = scene_kit.make_painterly_mat(
        "Mat_CON0043_WaterfallFoam",
        (0.62, 0.72, 0.80, 1.0),
        (0.88, 0.94, 0.98, 1.0),
        (1.0, 1.0, 1.0, 1.0),
        roughness=0.24,
        emission_col=(0.86, 0.94, 1.0, 1.0),
        emission_strength=1.15,
    )
    mat_water = scene_kit.make_painterly_mat(
        "Mat_CON0043_River",
        (0.06, 0.12, 0.16, 1.0),
        (0.18, 0.28, 0.34, 1.0),
        (0.42, 0.56, 0.64, 1.0),
        roughness=0.16,
    )
    mat_dhoti = scene_kit.make_painterly_mat(
        "Mat_CON0043_Dhoti",
        (0.32, 0.04, 0.015, 1.0),
        (0.76, 0.16, 0.03, 1.0),
        (0.98, 0.46, 0.08, 1.0),
        roughness=0.52,
    )
    mat_sparks = scene_kit.make_emissive_mat("Mat_CON0043_SpeedSparks", (1.0, 0.72, 0.28, 1.0), strength=10.0)

    # 1. Waterfall valley beyond the dark archway
    _build_waterfall_valley(mat_moss_stone, mat_foam, mat_water, frames, col_env)

    # 2. Dark Stone Mandapa Portal + Colossal Carved Bronze Bell at Y = 18.0
    mandapa_y = 18.0
    _build_mandapa_portal_kit(mandapa_y, mat_dark_stone, mat_moss_stone, mat_gold, col_portal)

    bell = _build_carved_bronze_bell(
        "Colossal_Mandapa_Bell",
        pivot_loc=(0.0, mandapa_y, 10.7),
        bell_height=4.5,
        bell_radius=2.50,
        bronze_mat=mat_bronze,
        gold_mat=mat_gold,
        iron_mat=mat_iron,
        coll=col_portal,
    )
    scene_kit.key_transform(
        bell,
        1,
        frames,
        rot_start_deg=(-3.5, 4.0, 0.0),
        rot_end_deg=(3.0, -4.5, 0.0),
    )

    # 3. Hero Hanuman flying horizontally at high speed diving beneath the bell
    flight_root = bpy.data.objects.new("CON0043_Hanuman_Flight", None)
    bpy.context.scene.collection.objects.link(flight_root)
    scene_kit.link_to(flight_root, col_hero)

    hanuman = scene_kit.import_hero(
        "hanuman",
        "Hero_Hanuman",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(80.0, 0.0, 180.0),
        target_height=1.85,
        ground=False,
        coll=col_hero,
    )
    if hanuman:
        hanuman.parent = flight_root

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

    dhoti = _build_dhoti_ribbon(mat_dhoti, col_hero, frames)
    dhoti.parent = flight_root
    dhoti.location = (0.0, -0.45, 0.14)

    # High-speed fly-through flight rail diving down under the bell (Y=18) then lifting into the waterfall chasm
    for idx in range(17):
        t = idx / 16.0
        f = 1 + round(t * (frames - 1))
        y_pos = -2.0 + 38.0 * t
        z_pos = 3.85 - 1.25 * math.sin(t * math.pi) + 0.9 * (t ** 2)
        x_pos = -0.65 * math.sin(t * math.pi * 1.2)
        bank = 10.0 * math.cos(t * math.pi * 1.5)
        pitch = -8.0 + 18.0 * t
        flight_root.location = (x_pos, y_pos, z_pos)
        flight_root.rotation_euler = Euler((math.radians(pitch), math.radians(bank), math.radians(-x_pos * 4.0)), "XYZ")
        flight_root.keyframe_insert("location", frame=f)
        flight_root.keyframe_insert("rotation_euler", frame=f)

    # 4. Waterfall mist haze & wind-whipped golden speed sparks
    scene_kit.add_volumetric_box(
        "Valley_Waterfall_Mist",
        loc=(0.0, 44.0, 4.0),
        scale=(52.0, 44.0, 26.0),
        density=0.0048,
        color=(0.82, 0.90, 0.98, 1.0),
        anisotropy=0.68,
        coll=col_fx,
    )
    scene_kit.add_animated_particles(
        "Archway_Speed_Sparks",
        count=48,
        origin_box=((-4.5, 4.5), (6.0, 32.0), (1.0, 7.5)),
        vel_range=((-0.2, 0.2), (-6.5, -2.5), (-0.4, 0.5)),
        radius=0.024,
        mat=mat_sparks,
        frames=frames,
        seed=4343,
        streak_scale=(0.45, 0.45, 4.8),
        coll=col_fx,
    )

    # 5. Lighting: Dark foreground archway silhouette vs. bright misty waterfall valley & warm bell gleam
    scene_kit.add_area_light(
        "Valley_Bright_Backlight",
        loc=(0.0, 46.0, 11.0),
        target=(0.0, mandapa_y, 2.5),
        energy=5200.0,
        size=16.0,
        color=(0.88, 0.95, 1.0),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Bell_Bronze_SpecKey",
        loc=(3.4, mandapa_y - 4.2, 6.8),
        target=(0.0, mandapa_y, 6.0),
        energy=2200.0,
        size=4.0,
        color=(1.0, 0.72, 0.34),
        coll=col_lit,
    )
    scene_kit.add_point_light(
        "Bell_Skirt_AmberGlow",
        loc=(0.0, mandapa_y, 4.8),
        energy=1100.0,
        color=(1.0, 0.60, 0.22),
        radius=0.85,
        coll=col_lit,
    )

    # 6. 24mm forward fly-through rail tracking cleanly behind Hanuman
    cam_data = bpy.data.cameras.new("Cam_FlyThrough_CON0043")
    cam_data.lens = 24.0
    cam_data.clip_end = 450.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new("Cam_FlyThrough_CON0043", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    for idx in range(17):
        t = idx / 16.0
        f = 1 + round(t * (frames - 1))
        hy = -2.0 + 38.0 * t
        hz = 3.85 - 1.25 * math.sin(t * math.pi) + 0.9 * (t ** 2)
        hx = -0.65 * math.sin(t * math.pi * 1.2)
        pos = Vector((hx * 0.72, hy - 5.2, hz + 0.85))
        tgt = Vector((hx * 0.35, hy + 8.5, hz + 0.55))
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = rot
        cam_data.dof.focus_distance = max(2.0, (Vector((hx, hy, hz)) - pos).length)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return max(1, round(frames * 0.54))
