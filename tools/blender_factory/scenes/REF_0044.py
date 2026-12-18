"""Bespoke Blender scene module for REF-0044: Sunlit Sandstone Desert Megacity & Ruined Colonnade.

Matches work/contact_sheets/REF-0044_DgMO9RcxvA9.jpg & manifest spec:
- Extreme wide epic architectural overlook framed asymmetrically by dark charcoal-silhouette
  ruined vertical temple colonnade pillars & broken lintels on left and right margins.
- Sprawling dense terraced sandstone desert megacity (`220+` procedural stepped dwellings,
  courtyards, rampart walls + `SM_Dwaraka_palace_0` & `SM_Dwaraka_gopuram_0` citadels)
  cascading down into a hazy olive-ochre desert valley.
- Towering rugged displaced sandstone cliffs rising behind the valley, catching crisp raking
  golden sunlight against deep atmospheric depth haze (`Principled Volume`).
- 2-phase animation:
  - START (0..32%): Blender clay-tone viewport setup with central rotating orientation
    gizmo frame aligning into vertical framing.
  - MID/END (33..100%): Gizmo vanishes as blazing raking golden sunlight & warm desert
    dust haze ignite across the megacity and distant golden cliffs while foreground ruins
    drop into deep dark silhouette.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


def _build_foreground_ruined_colonnade(
    ruin_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build dark silhouetted ruined vertical temple colonnades framing left and right edges."""
    root = bpy.data.objects.new("Foreground_Ruined_Colonnade", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    # Dark foreground overlook terrace wall at bottom edge
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -4.5, 1.2))
    parapet = bpy.context.active_object
    parapet.name = "Foreground_Overlook_Parapet"
    parapet.scale = (22.0, 4.0, 2.8)
    parapet.data.materials.append(ruin_mat)
    scene_kit.link_to(parapet, coll)
    parapet.parent = root

    # Tall vertical ruined columns & lintel beams framing left & right margins
    pillar_specs = [
        # Left colonnade margin
        (-6.2, -3.2, 8.2, 0.95, 13.5),
        (-4.6, -2.4, 7.6, 0.85, 12.2),
        (-5.4, -0.6, 6.8, 0.78, 10.6),
        (-7.4, -2.0, 9.0, 1.15, 15.0),
        # Right colonnade margin
        (6.2, -3.2, 8.2, 0.95, 13.5),
        (4.7, -2.5, 7.4, 0.82, 11.8),
        (5.5, -0.8, 6.5, 0.75, 10.2),
        (7.5, -2.0, 9.0, 1.15, 15.0),
    ]
    for idx, (px, py, pz, pw, ph) in enumerate(pillar_specs):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=pw * 0.5, depth=ph, location=(px, py, pz))
        col = bpy.context.active_object
        col.name = f"Ruined_Pillar_{idx:02d}"
        col.data.materials.append(ruin_mat)
        scene_kit.link_to(col, coll)
        col.parent = root

        # Stepped stone capital & base plinth
        for cap_z, cap_s in ((pz + ph * 0.48, 1.45), (pz - ph * 0.48, 1.55)):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(px, py, cap_z))
            cap = bpy.context.active_object
            cap.name = f"Ruined_Cap_{idx:02d}_{cap_z:.1f}"
            cap.scale = (pw * cap_s, pw * cap_s, 0.65)
            cap.data.materials.append(ruin_mat)
            scene_kit.link_to(cap, coll)
            cap.parent = root

    # Broken upper overhead lintel beams framing top-left, top-right, and upper cornice
    for l_idx, (lx, ly, lz, lw, ld, lh, rz) in enumerate((
        (-5.8, -2.6, 14.2, 5.2, 1.8, 1.3, -4.0),
        (5.8, -2.6, 14.2, 5.2, 1.8, 1.3, 4.0),
        (0.0, -3.0, 15.2, 16.0, 1.6, 1.1, 0.0),
    )):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lx, ly, lz))
        beam = bpy.context.active_object
        beam.name = f"Ruined_UpperLintel_{l_idx}"
        beam.scale = (lw, ld, lh)
        beam.rotation_euler = Euler((0.0, math.radians(rz), 0.0), "XYZ")
        beam.data.materials.append(ruin_mat)
        scene_kit.link_to(beam, coll)
        beam.parent = root

    # Flanking monumental plinths just inside the foreground
    for sx, s_tag in ((-6.8, "L"), (6.8, "R")):
        scene_kit.import_mesh(
            "SM_colossal_plinth",
            f"Foreground_RuinedPlinth_{s_tag}",
            loc=(sx, 4.5, -1.5),
            rot_deg=(0.0, 0.0, 18.0 if sx < 0 else -18.0),
            target_height=6.5,
            mat=ruin_mat,
            coll=coll,
        )


def _build_desert_megacity(
    sandstone_mat: bpy.types.Material,
    ochre_mat: bpy.types.Material,
    shadow_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build a sprawling dense terraced ancient desert city descending into the valley."""
    rng = random.Random(4401)

    # Terraced valley floor slope
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=44, y_subdivisions=44, size=1.0, location=(0.0, 56.0, -10.0))
    ground = bpy.context.active_object
    ground.name = "Desert_Valley_Floor"
    ground.scale = (140.0, 120.0, 1.0)
    bm_g = bmesh.new()
    bm_g.from_mesh(ground.data)
    for v in bm_g.verts:
        # Undulating sandy basin sloping gently toward far cliffs
        v.co.z += 0.04 * math.sin(v.co.x * 12.0) + 0.02 * (v.co.y + 0.3)
    bm_g.normal_update()
    bm_g.to_mesh(ground.data)
    bm_g.free()
    ground.data.materials.append(ochre_mat)
    scene_kit.link_to(ground, coll)

    # Combine 240 dense sandstone city blocks into one fast batched bmesh for crisp rendering
    bm = bmesh.new()
    for i in range(240):
        # Spread across X = -34..34, Y = 14..82, descending gently in Z with stepped tiers
        row = i // 15
        col = i % 15
        cx = (col - 7.0) * 4.4 + rng.uniform(-1.1, 1.1)
        cy = 14.0 + row * 4.2 + rng.uniform(-1.0, 1.0)
        tier_z = -2.0 - 0.32 * row + rng.uniform(-0.4, 0.8)

        bw = rng.uniform(2.0, 4.2)
        bd = rng.uniform(2.0, 4.0)
        bh = rng.uniform(2.2, 6.8) * (1.15 if abs(cx) < 12.0 else 0.90)

        # Base dwelling block
        b_tmp = bmesh.new()
        bmesh.ops.create_cube(b_tmp, size=1.0)
        for v in b_tmp.verts:
            v.co = Vector((cx + v.co.x * bw, cy + v.co.y * bd, tier_z + (v.co.z + 0.5) * bh))
        me_tmp = bpy.data.meshes.new("_tmp_blk")
        b_tmp.to_mesh(me_tmp)
        b_tmp.free()
        bm.from_mesh(me_tmp)
        bpy.data.meshes.remove(me_tmp)

        # Optional upper rooftop parapet / stepped tower on 45% of dwellings
        if i % 2 == 0:
            b_top = bmesh.new()
            bmesh.ops.create_cube(b_top, size=1.0)
            tw, td, th = bw * 0.56, bd * 0.56, rng.uniform(1.0, 2.4)
            for v in b_top.verts:
                v.co = Vector((cx + v.co.x * tw, cy + v.co.y * td, tier_z + bh + (v.co.z + 0.5) * th))
            me_top = bpy.data.meshes.new("_tmp_top")
            b_top.to_mesh(me_top)
            b_top.free()
            bm.from_mesh(me_top)
            bpy.data.meshes.remove(me_top)

    # Terraced fortified rampart walls slicing horizontally across the city tiers
    for r_idx, ry in enumerate((26.0, 46.0, 68.0)):
        rz = -3.8 - r_idx * 2.2
        b_wall = bmesh.new()
        bmesh.ops.create_cube(b_wall, size=1.0)
        for v in b_wall.verts:
            v.co = Vector((v.co.x * 74.0, ry + v.co.y * 1.4, rz + (v.co.z + 0.5) * 3.8))
        me_w = bpy.data.meshes.new("_tmp_wall")
        b_wall.to_mesh(me_w)
        b_wall.free()
        bm.from_mesh(me_w)
        bpy.data.meshes.remove(me_w)

    bm.normal_update()
    city_mesh = bpy.data.meshes.new("Megacity_Blocks_Mesh")
    bm.to_mesh(city_mesh)
    bm.free()

    city_obj = bpy.data.objects.new("Sandstone_Desert_Megacity", city_mesh)
    bpy.context.scene.collection.objects.link(city_obj)
    scene_kit.link_to(city_obj, coll)
    city_obj.data.materials.append(sandstone_mat)

    # Hero architectural citadels & gopuram spires rising amidst the dense city
    citadels = [
        ("SM_Dwaraka_palace_0", (-9.0, 38.0, -4.5), 11.5, sandstone_mat),
        ("SM_Dwaraka_palace_0", (11.0, 52.0, -6.5), 12.5, ochre_mat),
        ("SM_Dwaraka_gopuram_0", (-3.5, 62.0, -7.2), 14.0, sandstone_mat),
        ("SM_Dwaraka_gopuram_0", (15.5, 42.0, -5.0), 11.0, shadow_mat),
        ("SM_SFA_ArmoryBuilding_001", (-18.0, 48.0, -5.8), 9.0, shadow_mat),
    ]
    for idx, (stem, cloc, ch, cmat) in enumerate(citadels):
        scene_kit.import_mesh(
            stem,
            f"Megacity_Citadel_{idx:02d}",
            loc=cloc,
            rot_deg=(0.0, 0.0, (idx % 3) * 28.0),
            target_height=ch,
            mat=cmat,
            coll=coll,
        )


def _build_towering_sandstone_cliffs(
    cliff_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build massive towering golden sandstone mesa cliffs rising behind the hazy valley."""
    rng = random.Random(4409)
    cliff_specs = [
        # Right & center-right towering golden cliff faces catching raking sunlight
        (24.0, 102.0, 20.0, 38.0, 26.0, 62.0),
        (4.0, 114.0, 24.0, 34.0, 28.0, 72.0),
        # Left & far-back cliff escarpments receding into warm desert haze
        (-22.0, 108.0, 18.0, 40.0, 28.0, 58.0),
        (-36.0, 82.0, 14.0, 24.0, 44.0, 46.0),
        (38.0, 80.0, 15.0, 24.0, 44.0, 48.0),
    ]
    for idx, (cx, cy, cz, sx, sy, sz) in enumerate(cliff_specs):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
        cliff = bpy.context.active_object
        cliff.name = f"Sunlit_Cliff_Massif_{idx:02d}"
        bm = bmesh.new()
        bm.from_mesh(cliff.data)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
        for v in bm.verts:
            nx, ny, nz = v.co.x * sx, v.co.y * sy, v.co.z * sz
            strata = math.sin(nz * 0.28) * 1.4 + math.cos(nx * 0.16 + idx) * 2.2
            crag = rng.uniform(-0.8, 0.8)
            v.co = Vector((nx + strata * 0.7 + crag, ny + strata, nz))
        bm.normal_update()
        bm.to_mesh(cliff.data)
        bm.free()
        cliff.data.materials.append(cliff_mat)
        scene_kit.link_to(cliff, coll)


def _build_viewport_gizmo_overlay(frames: int, coll: bpy.types.Collection) -> bpy.types.Object:
    """Create the rotating Blender clay-viewport orientation frame gizmo for frames 1..32%."""
    mat_gizmo = scene_kit.make_emissive_mat("Mat_Viewport_Gizmo", (0.85, 0.88, 0.92, 1.0), strength=1.4)
    root = bpy.data.objects.new("Viewport_Orientation_Gizmo", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    # Crisp thin wireframe rectangle bars
    for tag, loc, sc in (
        ("Top", (0.0, 0.0, 0.42), (0.56, 0.012, 0.014)),
        ("Bot", (0.0, 0.0, -0.42), (0.56, 0.012, 0.014)),
        ("L", (-0.28, 0.0, 0.0), (0.014, 0.012, 0.84)),
        ("R", (0.28, 0.0, 0.0), (0.014, 0.012, 0.84)),
    ):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        bar = bpy.context.active_object
        bar.name = f"Gizmo_Bar_{tag}"
        bar.scale = sc
        bar.data.materials.append(mat_gizmo)
        scene_kit.link_to(bar, coll)
        bar.parent = root

    # Outer dashed rotation ring
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.52,
        minor_radius=0.008,
        major_segments=36,
        minor_segments=6,
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    ring = bpy.context.active_object
    ring.name = "Gizmo_OrbitRing"
    ring.data.materials.append(mat_gizmo)
    scene_kit.link_to(ring, coll)
    ring.parent = root

    snap_f = max(2, round(frames * 0.33))
    root.location = (0.0, -7.2, 8.2)
    root.rotation_euler = Euler((0.0, math.radians(-90.0), 0.0), "XYZ")
    root.scale = (1.0, 1.0, 1.0)
    root.keyframe_insert("location", frame=1)
    root.keyframe_insert("rotation_euler", frame=1)
    root.keyframe_insert("scale", frame=1)

    root.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    root.keyframe_insert("rotation_euler", frame=max(2, snap_f - 1))
    root.keyframe_insert("scale", frame=max(2, snap_f - 1))

    # Shrink/hide cleanly at snap frame so lit render is unobstructed
    root.scale = (0.0001, 0.0001, 0.0001)
    root.location = (0.0, -7.2, 40.0)
    root.keyframe_insert("scale", frame=snap_f)
    root.keyframe_insert("location", frame=snap_f)

    return root


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.25

    col_fg = scene_kit.make_collection("REF0044_ForegroundRuins")
    col_city = scene_kit.make_collection("REF0044_DesertMegacity")
    col_cliff = scene_kit.make_collection("REF0044_GoldenCliffs")
    col_fx = scene_kit.make_collection("REF0044_DesertHaze")
    col_lit = scene_kit.make_collection("REF0044_CamLights")

    # Warm golden sunlit desert horizon sky
    scene_kit.setup_world_sky(
        horizon_col=(0.98, 0.80, 0.44, 1.0),
        mid_col=(0.62, 0.56, 0.42, 1.0),
        zenith_col=(0.24, 0.28, 0.30, 1.0),
        strength=1.15,
        sun_dir=(0.75, 0.55, 0.28),
        sun_col=(1.0, 0.88, 0.58, 1.0),
        sun_glow_power=18.0,
    )

    mat_ruin_charcoal = scene_kit.make_painterly_mat(
        "Mat_REF0044_CharcoalRuins",
        (0.012, 0.012, 0.014, 1.0),
        (0.032, 0.030, 0.028, 1.0),
        (0.075, 0.068, 0.058, 1.0),
        roughness=0.86,
        bump_strength=0.45,
        noise_scale=10.0,
    )
    mat_sandstone_gold = scene_kit.make_painterly_mat(
        "Mat_REF0044_SandstoneGold",
        (0.24, 0.18, 0.10, 1.0),
        (0.58, 0.44, 0.24, 1.0),
        (0.95, 0.78, 0.46, 1.0),
        roughness=0.78,
        bump_strength=0.35,
        noise_scale=8.0,
    )
    mat_desert_ochre = scene_kit.make_painterly_mat(
        "Mat_REF0044_DesertOchre",
        (0.18, 0.15, 0.10, 1.0),
        (0.45, 0.36, 0.22, 1.0),
        (0.76, 0.62, 0.36, 1.0),
        roughness=0.88,
        bump_strength=0.30,
        noise_scale=6.0,
    )
    mat_city_shadow = scene_kit.make_painterly_mat(
        "Mat_REF0044_OliveShadowStone",
        (0.08, 0.09, 0.08, 1.0),
        (0.20, 0.22, 0.18, 1.0),
        (0.38, 0.35, 0.26, 1.0),
        roughness=0.85,
        bump_strength=0.38,
    )

    _build_foreground_ruined_colonnade(mat_ruin_charcoal, col_fg)
    _build_desert_megacity(mat_sandstone_gold, mat_desert_ochre, mat_city_shadow, col_city)
    _build_towering_sandstone_cliffs(mat_sandstone_gold, col_cliff)
    _build_viewport_gizmo_overlay(frames, col_lit)

    # Multi-layered warm golden-olive desert depth haze separating city tiers & cliffs
    scene_kit.add_volumetric_box(
        "Valley_Desert_Haze",
        loc=(0.0, 58.0, 14.0),
        scale=(120.0, 110.0, 54.0),
        density=0.0044,
        color=(0.88, 0.76, 0.48, 1.0),
        anisotropy=0.62,
        coll=col_fx,
    )

    # Raking golden sunlight ramping up cleanly from clay-preview phase (0..32%) to sunlit phase (33..100%)
    sun = scene_kit.add_sun(
        "Desert_Raking_Sun",
        rot_deg=(68.0, 14.0, -118.0),
        energy=1.2,
        color=(1.0, 0.84, 0.48),
        angle_deg=2.2,
        coll=col_lit,
    )
    snap_f = max(2, round(frames * 0.33))
    sun.data.energy = 1.1
    sun.data.color = (0.78, 0.80, 0.84)
    sun.data.keyframe_insert("energy", frame=1)
    sun.data.keyframe_insert("color", frame=1)
    sun.data.keyframe_insert("energy", frame=max(2, snap_f - 1))
    sun.data.keyframe_insert("color", frame=max(2, snap_f - 1))

    sun.data.energy = 6.8
    sun.data.color = (1.0, 0.82, 0.44)
    sun.data.keyframe_insert("energy", frame=snap_f)
    sun.data.keyframe_insert("color", frame=snap_f)
    sun.data.keyframe_insert("energy", frame=frames)

    # Soft cool shadow bounce into the misty valley floor
    scene_kit.add_area_light(
        "Valley_Olive_Bounce",
        loc=(-18.0, 35.0, 26.0),
        target=(4.0, 56.0, -4.0),
        energy=2200.0,
        size=18.0,
        color=(0.74, 0.80, 0.68),
        coll=col_lit,
    )

    # High majestic overlook camera framed cleanly between the dark ruined vertical colonnades
    cam_data = bpy.data.cameras.new("Cam_Overlook_REF0044")
    cam_data.lens = 26.0
    cam_data.clip_end = 600.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 5.6
    cam = bpy.data.objects.new("Cam_Overlook_REF0044", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    # Subtle viewport roll pivot during clay setup (0..32%), locked steady overlook after snap (33..100%)
    cam_keys = [
        (0.00, Vector((0.0, -9.8, 8.2)), Vector((0.0, 62.0, 6.2)), -12.0),
        (0.30, Vector((0.0, -9.8, 8.2)), Vector((0.0, 62.0, 6.2)), -1.5),
        (0.34, Vector((0.0, -9.8, 8.2)), Vector((0.0, 62.0, 6.2)), 0.0),
        (0.70, Vector((0.0, -9.2, 8.35)), Vector((0.2, 64.0, 6.4)), 0.0),
        (1.00, Vector((0.0, -8.8, 8.45)), Vector((0.3, 65.0, 6.5)), 0.0),
    ]
    for t_norm, pos, tgt, roll_deg in cam_keys:
        f = max(1, min(frames, 1 + round(t_norm * (frames - 1))))
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        rot.rotate_axis("Z", math.radians(roll_deg))
        cam.rotation_euler = rot
        cam_data.dof.focus_distance = 52.0
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

    return max(1, round(frames * 0.68))
