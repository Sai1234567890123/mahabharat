"""Bespoke scene module for CON-0010: Moonlit Palace Hall Ambush (S10E01).

Matches REF-0004_DgIYGMptlPV.jpg (row 5 palace ambush) & manifest spec:
- Symmetrical stone colonnade hall (`SM_throne_hall` + tall arched moonlit windows,
  vaulted piers, and reflective slate-stone floor).
- Four armed sentries stationed symmetrically beneath warm orange wall diyas, snapping
  their swords out in crisp anticipation-to-draw keyframes.
- Agile intruder (`arjuna_bare`) plunging acrobatically down from the high central
  moonlit stone arch with billowing ribbons and luminous cyan-white smear blade arcs.
- Low wide 24mm symmetrical hall push-in contrasting cool indigo moonbeams against warm diya pools.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_palace_hall_arches(
    stone_mat: bpy.types.Material,
    window_glow_mat: bpy.types.Material,
    floor_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build symmetrical vaulted stone hall with tall arched moonlit windows & colonnade piers."""
    # Reflective polished stone hall floor
    bpy.ops.mesh.primitive_plane_add(size=44.0, location=(0.0, 0.0, 0.0))
    flr = bpy.context.active_object
    flr.name = "Palace_Hall_Floor"
    scene_kit.link_to(flr, coll)
    flr.data.materials.append(floor_mat)

    bm_stone = bmesh.new()
    bm_moon = bmesh.new()

    # Side colonnade pillars (left x=-5.8, right x=+5.8) & vaulted overhead ribs
    for y in (-10.0, -5.5, -1.0, 3.5, 8.0, 12.5):
        for sx in (-5.8, 5.8):
            mat_p = Matrix.Translation((sx, y, 4.4)) @ Matrix.Diagonal((0.95, 0.95, 8.8, 1.0))
            bmesh.ops.create_cube(bm_stone, size=1.0, matrix=mat_p)
            mat_plinth = Matrix.Translation((sx, y, 0.35)) @ Matrix.Diagonal((1.35, 1.35, 0.70, 1.0))
            bmesh.ops.create_cube(bm_stone, size=1.0, matrix=mat_plinth)
            # Side wall behind colonnade
            mat_w = Matrix.Translation((sx * 1.32, y, 4.6)) @ Matrix.Diagonal((0.8, 4.5, 9.2, 1.0))
            bmesh.ops.create_cube(bm_stone, size=1.0, matrix=mat_w)

        # Transverse ceiling arch beam spanning the hall
        for s in range(9):
            u = (s + 0.5) / 9.0
            px = (u - 0.5) * 11.6
            pz = 8.4 + 2.2 * math.sin(u * math.pi)
            ang = math.atan2(2.2 * math.pi * math.cos(u * math.pi), 11.6)
            mat_arch = (
                Matrix.Translation((px, y, pz))
                @ Matrix.Rotation(-ang, 4, "Y")
                @ Matrix.Diagonal((1.55, 0.72, 0.65, 1.0))
            )
            bmesh.ops.create_cube(bm_stone, size=1.0, matrix=mat_arch)

    # Rear sanctuary wall at y = +13.5 with 3 towering arched moonlit windows
    for wx, w_rad, base_z in ((-4.2, 1.45, 2.2), (0.0, 1.85, 2.6), (4.2, 1.45, 2.2)):
        # Glowing moonlit glass pane inside each arch
        mat_win = (
            Matrix.Translation((wx, 13.7, base_z + 2.6))
            @ Matrix.Diagonal((w_rad * 1.8, 0.14, 5.2, 1.0))
        )
        bmesh.ops.create_cube(bm_moon, size=1.0, matrix=mat_win)

        # Stone frame piers around arch window
        for side in (-1.0, 1.0):
            mat_fp = Matrix.Translation((wx + side * (w_rad + 0.35), 13.4, 4.5)) @ Matrix.Diagonal((0.75, 0.85, 9.0, 1.0))
            bmesh.ops.create_cube(bm_stone, size=1.0, matrix=mat_fp)

    # High ceiling vault slab
    mat_ceil = Matrix.Translation((0.0, 1.5, 10.9)) @ Matrix.Diagonal((16.0, 28.0, 0.5, 1.0))
    bmesh.ops.create_cube(bm_stone, size=1.0, matrix=mat_ceil)

    m1 = bpy.data.meshes.new("Hall_Stone_Arches_Mesh")
    bm_stone.to_mesh(m1)
    bm_stone.free()
    o1 = bpy.data.objects.new("Hall_Stone_Arches", m1)
    bpy.context.scene.collection.objects.link(o1)
    scene_kit.link_to(o1, coll)
    o1.data.materials.append(stone_mat)

    m2 = bpy.data.meshes.new("Hall_Moonlit_Windows_Mesh")
    bm_moon.to_mesh(m2)
    bm_moon.free()
    o2 = bpy.data.objects.new("Hall_Moonlit_Windows", m2)
    bpy.context.scene.collection.objects.link(o2)
    scene_kit.link_to(o2, coll)
    o2.data.materials.append(window_glow_mat)


def _build_wall_diya(
    name: str,
    loc: tuple[float, float, float],
    brass_mat: bpy.types.Material,
    flame_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Create a glowing brass wall diya sconce + warm orange light pool."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.22, depth=0.14, location=loc)
    bowl = bpy.context.active_object
    bowl.name = f"{name}_Brass"
    scene_kit.link_to(bowl, coll)
    bowl.data.materials.append(brass_mat)

    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.09, radius2=0.01, depth=0.32, location=(loc[0], loc[1], loc[2] + 0.22))
    fl = bpy.context.active_object
    fl.name = f"{name}_Flame"
    scene_kit.link_to(fl, coll)
    fl.data.materials.append(flame_mat)

    pt = scene_kit.add_point_light(
        f"{name}_Light",
        loc=(loc[0] * 0.88, loc[1], loc[2] + 0.28),
        energy=1250.0,
        color=(1.0, 0.48, 0.12),
        radius=0.35,
        coll=coll,
    )
    pt.data.energy = 1100.0
    pt.data.keyframe_insert("energy", frame=1)
    pt.data.energy = 1480.0
    pt.data.keyframe_insert("energy", frame=max(2, frames // 2))
    pt.data.energy = 1180.0
    pt.data.keyframe_insert("energy", frame=frames)


def _build_sword_and_smear(
    name: str,
    blade_mat: bpy.types.Material,
    smear_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a long gleaming sword + anime crescent smear slash arc."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.55, 0.0))
    blade = bpy.context.active_object
    blade.name = f"{name}_Blade"
    blade.scale = (0.045, 1.15, 0.018)
    scene_kit.link_to(blade, coll)
    blade.data.materials.append(blade_mat)
    blade.parent = root

    # Swept smear motion arc behind blade
    bm = bmesh.new()
    segs = 10
    prev_in, prev_out = None, None
    for i in range(segs + 1):
        u = i / segs
        ang = -u * math.pi * 0.62
        r_in, r_out = 0.45, 1.18
        vi = bm.verts.new((math.sin(ang) * r_in, math.cos(ang) * r_in, 0.0))
        vo = bm.verts.new((math.sin(ang) * r_out, math.cos(ang) * r_out, 0.0))
        if prev_in is not None:
            bm.faces.new((prev_in, prev_out, vo, vi))
        prev_in, prev_out = vi, vo
    mesh = bpy.data.meshes.new(f"{name}_SmearMesh")
    bm.to_mesh(mesh)
    bm.free()
    smear = bpy.data.objects.new(f"{name}_Smear", mesh)
    bpy.context.scene.collection.objects.link(smear)
    scene_kit.link_to(smear, coll)
    smear.data.materials.append(smear_mat)
    smear.parent = root
    return root


def _build_billowing_ribbon(name: str, mat: bpy.types.Material, coll: bpy.types.Collection) -> bpy.types.Object:
    """Build trailing cloth ribbon tail for the plunging acrobatic intruder."""
    bm = bmesh.new()
    rows, cols = 12, 4
    grid = []
    for r in range(rows):
        u = r / (rows - 1)
        row_v = []
        w = 0.34 * (1.0 - 0.45 * u)
        y_off = u * 1.9
        z_off = u * 1.35 + 0.18 * math.sin(u * math.pi * 2.0)
        for c in range(cols):
            v = (c / (cols - 1)) - 0.5
            row_v.append(bm.verts.new((v * w + 0.14 * math.sin(u * 4.5), y_off, z_off)))
        grid.append(row_v)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.data.materials.append(mat)
    return obj


def build(spec: dict, frames: int = 48) -> int:
    col_arch = scene_kit.make_collection("CON0010_Palace_Hall")
    col_chars = scene_kit.make_collection("CON0010_Sentries_Intruder")
    col_vfx = scene_kit.make_collection("CON0010_Moonbeams_Smears")
    col_lit = scene_kit.make_collection("CON0010_Lights_Cam")

    # Deep nocturnal indigo sky outside the tall arched windows
    scene_kit.setup_world_sky(
        horizon_col=(0.04, 0.08, 0.24, 1.0),
        mid_col=(0.018, 0.035, 0.14, 1.0),
        zenith_col=(0.006, 0.010, 0.045, 1.0),
        strength=0.95,
        sun_dir=(0.0, 0.82, 0.56),
        sun_col=(0.45, 0.68, 1.0, 1.0),
        sun_glow_power=26.0,
    )

    stone_mat = scene_kit.make_painterly_mat(
        "Mat_Hall_Dark_Stone",
        (0.018, 0.022, 0.042, 1.0),
        (0.065, 0.075, 0.125, 1.0),
        (0.16, 0.18, 0.26, 1.0),
        roughness=0.62,
        bump_strength=0.28,
    )
    floor_mat = scene_kit.make_painterly_mat(
        "Mat_Hall_Polished_Slate",
        (0.015, 0.020, 0.038, 1.0),
        (0.045, 0.058, 0.098, 1.0),
        (0.12, 0.14, 0.20, 1.0),
        roughness=0.26,
        metallic=0.08,
        bump_strength=0.14,
    )
    window_mat = scene_kit.make_emissive_mat("Mat_Moon_Window", (0.36, 0.58, 1.0, 1.0), strength=5.5)
    brass_mat = scene_kit.make_painterly_mat(
        "Mat_Diya_Brass",
        (0.18, 0.09, 0.02, 1.0),
        (0.64, 0.38, 0.08, 1.0),
        (0.95, 0.72, 0.25, 1.0),
        roughness=0.30,
        metallic=0.85,
    )
    flame_mat = scene_kit.make_emissive_mat("Mat_Diya_Flame", (1.0, 0.45, 0.08, 1.0), strength=18.0)
    blade_mat = scene_kit.make_flat_mat("Mat_Sword_Steel", (0.82, 0.90, 1.0, 1.0), roughness=0.16, metallic=0.95)
    smear_mat = scene_kit.make_emissive_mat("Mat_Blade_Smear_Cyan", (0.48, 0.88, 1.0, 1.0), strength=10.0)
    ribbon_mat = scene_kit.make_painterly_mat(
        "Mat_Intruder_Ribbon",
        (0.10, 0.018, 0.025, 1.0),
        (0.55, 0.10, 0.12, 1.0),
        (0.92, 0.78, 0.74, 1.0),
        roughness=0.45,
    )

    # Vaulted palace stone hall + subtle background throne architecture
    _build_palace_hall_arches(stone_mat, window_mat, floor_mat, col_arch)
    scene_kit.import_mesh(
        "SM_throne_hall",
        "Backdrop_Hall_Vault",
        loc=(0.0, 16.5, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=16.0,
        mat=stone_mat,
        coll=col_arch,
    )

    # Warm orange wall diyas flanking the symmetrical hall pillars
    for idx, (dx, dy, dz) in enumerate([
        (-5.25, -4.5, 2.3),
        ( 5.25, -4.5, 2.3),
        (-5.25,  3.5, 2.3),
        ( 5.25,  3.5, 2.3),
    ]):
        _build_wall_diya(f"Wall_Diya_{idx:02d}", (dx, dy, dz), brass_mat, flame_mat, frames=frames, coll=col_vfx)

    # Four armed sentries positioned symmetrically beneath wall diyas, drawing swords in snappy beats
    sentry_specs = [
        (-4.1, -3.2, -125.0, "SM_krk_kaurava_soldier"),
        ( 4.1, -3.2,  125.0, "SM_krk_kaurava_soldier"),
        (-3.9,  3.8, -145.0, "SM_krk_pandava_archer"),
        ( 3.9,  3.8,  145.0, "SM_krk_kaurava_soldier"),
    ]
    f_draw = max(3, round(frames * 0.38))
    for idx, (sx, sy, yaw0, stem) in enumerate(sentry_specs):
        guard = scene_kit.import_mesh(
            stem,
            f"Palace_Sentry_{idx:02d}",
            loc=(sx, sy, 0.0),
            rot_deg=(0.0, 0.0, yaw0),
            target_height=1.86,
            ground=True,
            coll=col_chars,
        )
        # Snappy combat turn & sword draw
        yaw_draw = yaw0 + (32.0 if sx < 0 else -32.0)
        if guard is not None:
            for f, yaw_cur, pitch in ((1, yaw0, 0.0), (f_draw - 2, yaw0, 0.0), (f_draw + 2, yaw_draw, -8.0), (frames, yaw_draw, -6.0)):
                guard.rotation_euler = Euler((math.radians(pitch), 0.0, math.radians(yaw_cur)), "XYZ")
                guard.keyframe_insert("rotation_euler", frame=max(1, min(frames, f)))

        sword = _build_sword_and_smear(f"Sentry_Sword_{idx:02d}", blade_mat, smear_mat, col_chars)
        side_sign = 1.0 if sx < 0 else -1.0
        sword.location = (sx + side_sign * 0.32, sy + 0.15, 1.15)
        for f, r_x, r_z, sc in (
            (1, -55.0, yaw0, 0.8),
            (f_draw - 2, -55.0, yaw0, 0.8),
            (f_draw + 2, 12.0, yaw_draw - side_sign * 25.0, 1.15),
            (frames, 16.0, yaw_draw - side_sign * 15.0, 1.0),
        ):
            fc = max(1, min(frames, f))
            sword.rotation_euler = Euler((math.radians(r_x), 0.0, math.radians(r_z)), "XYZ")
            sword.scale = (sc, sc, sc)
            sword.keyframe_insert("rotation_euler", frame=fc)
            sword.keyframe_insert("scale", frame=fc)

    # Agile acrobatic intruder dropping from high central moonlit arch down into hall center
    intruder = scene_kit.import_hero(
        "arjuna_bare",
        "Agile_Intruder",
        loc=(0.0, 7.5, 7.2),
        rot_deg=(35.0, 0.0, 180.0),
        target_height=1.82,
        ground=False,
        coll=col_chars,
    )
    hero_frame = max(2, min(frames, round(frames * 0.58)))
    if intruder is not None:
        # Plunge from high arch -> mid-air somersault -> agile crouched strike landing
        drop_keys = [
            (1,                    (0.0, 8.8, 7.6),  (42.0, 0.0, 180.0)),
            (round(frames * 0.35), (0.0, 5.2, 5.4),  (135.0, 18.0, 160.0)),
            (hero_frame,           (0.0, 2.2, 2.6),  (25.0, -14.0, 185.0)),
            (round(frames * 0.78), (0.0, 0.2, 0.95), (18.0, 0.0, 180.0)),
            (frames,               (0.0, -0.4, 0.90), (14.0, 0.0, 180.0)),
        ]
        for f, pos, rot_d in drop_keys:
            fc = max(1, min(frames, f))
            intruder.location = pos
            intruder.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
            intruder.keyframe_insert("location", frame=fc)
            intruder.keyframe_insert("rotation_euler", frame=fc)

        inv_s = 1.0 / max(0.05, intruder.scale[0])
        ribbon = _build_billowing_ribbon("Intruder_Ribbon", ribbon_mat, col_chars)
        ribbon.parent = intruder
        ribbon.scale = (inv_s, inv_s, inv_s)
        ribbon.location = (0.0, 0.1 * inv_s, 0.45 * inv_s)

        bow = scene_kit.import_mesh(
            "SM_krk_great_bow",
            "Intruder_Great_Bow",
            loc=(0.25 * inv_s, -0.15 * inv_s, 0.1 * inv_s),
            rot_deg=(20.0, 45.0, 10.0),
            target_size=1.35,
            ground=False,
            mat=blade_mat,
            coll=col_chars,
        )
        if bow:
            bow.parent = intruder
            bow.scale = (bow.scale[0] * inv_s, bow.scale[1] * inv_s, bow.scale[2] * inv_s)

        # Crescent smear arc trailing behind plunging intruder
        smear_arc = _build_sword_and_smear("Intruder_Air_Slash", blade_mat, smear_mat, col_vfx)
        smear_arc.parent = intruder
        smear_arc.scale = (1.35 * inv_s, 1.35 * inv_s, 1.35 * inv_s)
        smear_arc.location = (0.0, 0.0, 0.1 * inv_s)
        smear_arc.rotation_euler = Euler((math.radians(30.0), math.radians(65.0), 0.0), "XYZ")

    # Cool indigo moonbeam spotlights streaming down from the rear arched windows + volumetric haze
    for idx, (mx, tgt_x) in enumerate(((-4.2, -1.8), (0.0, 0.0), (4.2, 1.8))):
        lt = bpy.data.lights.new(f"Moonbeam_Shaft_{idx}", "SPOT")
        lt.energy = 26000.0 if idx == 1 else 16000.0
        lt.color = (0.34, 0.56, 1.0)
        lt.spot_size = math.radians(30.0)
        lt.spot_blend = 0.50
        lt.shadow_soft_size = 0.75
        obj = bpy.data.objects.new(f"Moonbeam_Shaft_{idx}", lt)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, col_lit)
        obj.location = (mx, 13.0, 8.2)
        obj.rotation_euler = (Vector((tgt_x, 0.5, 0.0)) - obj.location).to_track_quat("-Z", "Y").to_euler()

    scene_kit.add_area_light(
        "Moon_Rim_Intruder",
        loc=(0.0, 11.5, 6.2),
        target=(0.0, 1.5, 2.2),
        energy=4200.0,
        size=6.5,
        color=(0.40, 0.65, 1.0),
        coll=col_lit,
    )

    scene_kit.add_volumetric_box(
        "Hall_Moonlit_Mist",
        loc=(0.0, 2.0, 4.5),
        scale=(18.0, 28.0, 12.0),
        density=0.008,
        color=(0.42, 0.56, 0.92, 1.0),
        anisotropy=0.68,
        coll=col_vfx,
    )

    # Low wide 24mm symmetrical hall camera pushing forward and tilting slightly up toward the ambush
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0010",
        loc_start=(0.0, -11.8, 1.05),
        loc_end=(0.0, -9.2, 1.25),
        target_start=(0.0, 3.5, 3.2),
        target_end=(0.0, 2.5, 2.55),
        lens_mm=24.0,
        frames=frames,
        roll_start_deg=0.0,
        roll_end_deg=0.0,
        shake_amp=0.014,
        fstop=3.2,
        coll=col_lit,
    )

    return hero_frame
