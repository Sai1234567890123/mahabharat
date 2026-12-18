"""Bespoke Blender scene module for CON-0034: Luminous Yantra Temple Tapasya (S3E05).

Matches work/contact_sheets/REF-0012_DgKb_LXmiEr.jpg (emerald-teal temple rows) & manifest spec:
- Meditating warrior (`arjuna_bare`) seated centered on a glowing emerald-gold
  circular Sri-Yantra floor mandala inside a dark Himalayan carved stone colonnade.
- Flanking rows of massive carved stone guardian statues (`SM_krk_kaurava_soldier`
  on `SM_colossal_plinth`) and carved pillars (`SM_throne_hall` rear backdrop).
- Animation: meditative stillness on the luminous yantra breaking into synchronized
  multi-arm unfolding and forward punch reach across `frames`.
- Camera: smooth low 35mm orbital track sweeping around the meditating ascetic.
- Lighting: strong emerald-gold floor emissive key + slanted teal mist shafts.
"""

from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_emerald_gold_yantra(
    center: tuple[float, float, float],
    emerald_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
    frames: int,
) -> bpy.types.Object:
    """Create a multi-ring emerald-gold sacred Yantra floor mandala casting upward key light."""
    root = bpy.data.objects.new("Tapasya_Floor_Yantra", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = center

    # Concentric glowing emerald & gold torus rings
    for radius, minor_r, mat_u, tag in (
        (3.35, 0.075, emerald_mat, "OuterEmerald"),
        (2.70, 0.036, gold_mat, "GoldTrim"),
        (1.85, 0.052, emerald_mat, "InnerEmerald"),
        (1.10, 0.032, gold_mat, "CoreGold"),
    ):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=radius,
            minor_radius=minor_r,
            major_segments=64,
            minor_segments=10,
            location=(0.0, 0.0, 0.025),
        )
        ring = bpy.context.active_object
        ring.name = f"Yantra_{tag}"
        ring.visible_shadow = False
        ring.data.materials.append(mat_u)
        scene_kit.link_to(ring, coll)
        ring.parent = root

    # Interlocking Sri-Yantra triangles + 8-petal lotus radial bars
    bm = bmesh.new()
    for tri_idx in range(4):
        ang_off = tri_idx * (math.pi * 0.25)
        r_tri = 2.55 if tri_idx % 2 == 0 else 1.75
        pts = [
            Vector((math.cos(ang_off + k * (math.tau / 3.0)) * r_tri, math.sin(ang_off + k * (math.tau / 3.0)) * r_tri, 0.02))
            for k in range(3)
        ]
        for k in range(3):
            a, b = pts[k], pts[(k + 1) % 3]
            mid = (a + b) * 0.5
            vec = b - a
            ang_bar = math.atan2(vec.y, vec.x)
            mat_b = (
                Matrix.Translation(mid)
                @ Matrix.Rotation(ang_bar, 4, "Z")
                @ Matrix.Diagonal((vec.length, 0.045, 0.02, 1.0))
            )
            bmesh.ops.create_cube(bm, size=1.0, matrix=mat_b)

    bm.normal_update()
    mesh = bpy.data.meshes.new("Yantra_SacredTriangles_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    geom = bpy.data.objects.new("Yantra_SacredTriangles", mesh)
    bpy.context.scene.collection.objects.link(geom)
    geom.visible_shadow = False
    geom.data.materials.append(emerald_mat)
    scene_kit.link_to(geom, coll)
    geom.parent = root

    scene_kit.key_transform(root, 1, frames, rot_start_deg=(0.0, 0.0, 0.0), rot_end_deg=(0.0, 0.0, 28.0))
    return root


def _build_himalayan_colonnade(
    stone_mat: bpy.types.Material,
    guardian_mat: bpy.types.Material,
    gold_trim_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build dark Himalayan carved pillar hall with flanking guardian monoliths & temple braziers."""
    bm = bmesh.new()
    for y in (-7.0, -2.0, 3.0, 8.0, 13.0):
        for side in (-1.0, 1.0):
            px = side * 6.0
            bmesh.ops.create_cube(
                bm, size=1.0, matrix=Matrix.Translation((px, y, 0.55)) @ Matrix.Diagonal((2.1, 2.1, 1.1, 1.0))
            )
            bmesh.ops.create_cone(
                bm,
                cap_ends=True,
                cap_tris=False,
                segments=10,
                radius1=0.66,
                radius2=0.54,
                depth=9.0,
                matrix=Matrix.Translation((px, y, 5.6)),
            )
            bmesh.ops.create_cube(
                bm, size=1.0, matrix=Matrix.Translation((px, y, 10.5)) @ Matrix.Diagonal((2.3, 2.3, 0.9, 1.0))
            )
        # Carved overhead stone lintel beam with skylight gaps for teal mist shafts
        bmesh.ops.create_cube(
            bm, size=1.0, matrix=Matrix.Translation((0.0, y, 11.4)) @ Matrix.Diagonal((14.2, 1.35, 1.1, 1.0))
        )

    for side in (-1.0, 1.0):
        bmesh.ops.create_cube(
            bm, size=1.0, matrix=Matrix.Translation((side * 8.2, 3.0, 6.2)) @ Matrix.Diagonal((1.4, 28.0, 12.6, 1.0))
        )
    bmesh.ops.create_cube(
        bm, size=1.0, matrix=Matrix.Translation((0.0, 16.5, 6.2)) @ Matrix.Diagonal((17.5, 1.6, 12.6, 1.0))
    )

    bm.normal_update()
    mesh = bpy.data.meshes.new("Himalayan_Colonnade_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    hall = bpy.data.objects.new("Himalayan_Colonnade", mesh)
    bpy.context.scene.collection.objects.link(hall)
    hall.data.materials.append(stone_mat)
    scene_kit.link_to(hall, coll)

    scene_kit.import_mesh(
        "SM_throne_hall",
        "Shrine_Sanctum_Backdrop",
        loc=(0.0, 14.8, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=12.0,
        ground=True,
        mat=stone_mat,
        coll=coll,
    )

    # Flanking guardian warrior statues on basalt plinths
    for idx, (gx, gy, yaw) in enumerate((
        (-4.35, 4.4, -38.0),
        (4.35, 4.4, 38.0),
        (-4.45, 9.2, -24.0),
        (4.45, 9.2, 24.0),
    )):
        scene_kit.import_mesh(
            "SM_colossal_plinth",
            f"Guardian_Plinth_{idx}",
            loc=(gx, gy, 0.0),
            rot_deg=(0.0, 0.0, yaw),
            target_height=1.45,
            ground=True,
            mat=stone_mat,
            coll=coll,
        )
        scene_kit.import_mesh(
            "SM_krk_kaurava_soldier",
            f"Guardian_Warrior_{idx}",
            loc=(gx, gy, 1.42),
            rot_deg=(0.0, 0.0, yaw),
            target_height=3.6,
            ground=True,
            mat=guardian_mat,
            coll=coll,
        )

    # Ritual bronze temple Urli lamps flanking the yantra dais
    for side in (-1.0, 1.0):
        scene_kit.import_mesh(
            "Urli",
            f"Shrine_Urli_{side:+.0f}",
            loc=(side * 3.1, 1.2, 0.0),
            rot_deg=(0.0, 0.0, 0.0),
            target_height=0.55,
            ground=True,
            mat=gold_trim_mat,
            coll=coll,
        )


def _build_cosmic_arm(
    name: str,
    side: float,
    armor_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build an articulated cosmic arm with golden bangle & open hand for unfolding."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bm = bmesh.new()
    for pos, rad, depth, rot in (
        (Vector((side * 0.22, 0.0, 0.0)), 0.074, 0.42, (0.0, math.radians(90.0), 0.0)),
        (Vector((side * 0.58, -0.05, 0.08)), 0.062, 0.40, (0.0, math.radians(74.0 * side), math.radians(-14.0 * side))),
    ):
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=12,
            radius1=rad,
            radius2=rad * 0.82,
            depth=depth,
            matrix=Matrix.Translation(pos) @ Euler(rot, "XYZ").to_matrix().to_4x4(),
        )
    bmesh.ops.create_cube(
        bm,
        size=1.0,
        matrix=Matrix.Translation((side * 0.84, -0.10, 0.14)) @ Matrix.Diagonal((0.18, 0.05, 0.11, 1.0)),
    )
    bm.normal_update()
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    geo = bpy.data.objects.new(f"{name}_Geo", mesh)
    bpy.context.scene.collection.objects.link(geo)
    geo.data.materials.append(armor_mat)
    scene_kit.link_to(geo, coll)
    geo.parent = root

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.068,
        minor_radius=0.014,
        major_segments=20,
        minor_segments=8,
        location=(side * 0.68, -0.07, 0.10),
        rotation=(0.0, math.radians(75.0), 0.0),
    )
    bangle = bpy.context.active_object
    bangle.name = f"{name}_GoldBangle"
    bangle.data.materials.append(gold_mat)
    scene_kit.link_to(bangle, coll)
    bangle.parent = root
    return root


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.35
    col_env = scene_kit.make_collection("CON0034_HimalayanShrine")
    col_hero = scene_kit.make_collection("CON0034_MeditatingWarrior")
    col_vfx = scene_kit.make_collection("CON0034_YantraMist")
    col_lit = scene_kit.make_collection("CON0034_CamLights")

    f_still = max(4, round(frames * 0.28))
    f_unfold = max(f_still + 4, round(frames * 0.62))
    hero_frame = f_unfold

    # Nocturnal Himalayan shrine atmosphere
    scene_kit.setup_world_sky(
        horizon_col=(0.006, 0.035, 0.032, 1.0),
        mid_col=(0.002, 0.014, 0.016, 1.0),
        zenith_col=(0.001, 0.003, 0.006, 1.0),
        strength=0.16,
    )

    mat_floor = scene_kit.make_painterly_mat(
        "Mat_Shrine_WetSlate",
        (0.006, 0.012, 0.014, 1.0),
        (0.018, 0.032, 0.034, 1.0),
        (0.042, 0.068, 0.066, 1.0),
        roughness=0.20,
        metallic=0.35,
        bump_strength=0.12,
        noise_scale=9.0,
    )
    mat_stone = scene_kit.make_painterly_mat(
        "Mat_Himalayan_Basalt",
        (0.012, 0.016, 0.018, 1.0),
        (0.042, 0.052, 0.056, 1.0),
        (0.095, 0.11, 0.12, 1.0),
        roughness=0.72,
        bump_strength=0.36,
        noise_scale=7.0,
    )
    mat_guardian = scene_kit.make_painterly_mat(
        "Mat_Guardian_CarvedStone",
        (0.016, 0.022, 0.024, 1.0),
        (0.062, 0.075, 0.078, 1.0),
        (0.15, 0.18, 0.18, 1.0),
        roughness=0.48,
        metallic=0.28,
        bump_strength=0.26,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Tapasya_Gold",
        (0.24, 0.14, 0.03, 1.0),
        (0.75, 0.54, 0.16, 1.0),
        (1.0, 0.88, 0.42, 1.0),
        roughness=0.26,
        metallic=0.88,
    )
    mat_emerald_glow = scene_kit.make_emissive_mat("Mat_Yantra_EmeraldKey", (0.04, 1.0, 0.58, 1.0), strength=9.5)
    mat_gold_glow = scene_kit.make_emissive_mat("Mat_Yantra_GoldKey", (1.0, 0.78, 0.24, 1.0), strength=7.5)
    mat_hero_armor = scene_kit.make_painterly_mat(
        "Mat_Ascetic_Bronze",
        (0.04, 0.045, 0.05, 1.0),
        (0.16, 0.18, 0.19, 1.0),
        (0.45, 0.48, 0.46, 1.0),
        roughness=0.30,
        metallic=0.65,
    )

    bpy.ops.mesh.primitive_plane_add(size=60.0, location=(0.0, 2.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Shrine_Obsidian_Floor"
    floor.data.materials.append(mat_floor)
    scene_kit.link_to(floor, col_env)

    _build_himalayan_colonnade(mat_stone, mat_guardian, mat_gold, col_env)
    _build_emerald_gold_yantra((0.0, 0.0, 0.0), mat_emerald_glow, mat_gold_glow, col_vfx, frames=frames)

    # Low sculpted meditation stone dais in center of yantra
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.68, depth=0.14, location=(0.0, 0.0, 0.07))
    dais = bpy.context.active_object
    dais.name = "Tapasya_Meditation_Seat"
    dais.data.materials.append(mat_stone)
    scene_kit.link_to(dais, col_env)

    # Meditating warrior (`arjuna_bare`) seated low on the yantra center -> rises smoothly as arms unfold
    hero = scene_kit.import_hero(
        "arjuna_bare",
        "Meditating_Warrior",
        loc=(0.0, 0.0, -0.42),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=1.78,
        ground=False,
        coll=col_hero,
    )
    # Build unscaled arm rig anchored at hero shoulders so multi-arm unfolding works cleanly
    arm_rig = bpy.data.objects.new("Tapasya_MultiArm_Rig", None)
    bpy.context.scene.collection.objects.link(arm_rig)
    scene_kit.link_to(arm_rig, col_hero)
    arm_rig.location = (0.0, 0.0, 0.0)

    if hero is not None:
        # Lowered seated tapasya start (legs tucked beneath seat plane), subtle levitation on unfold
        for f, z_loc in ((1, -0.34), (f_still, -0.34), (f_unfold, -0.18), (frames, -0.14)):
            fc = max(1, min(frames, f))
            hero.location = (0.0, 0.0, z_loc)
            hero.keyframe_insert("location", frame=fc)
        for f, z_rig in ((1, 0.0), (f_still, 0.0), (f_unfold, 0.16), (frames, 0.20)):
            fc = max(1, min(frames, f))
            arm_rig.location = (0.0, 0.0, z_rig)
            arm_rig.keyframe_insert("location", frame=fc)

    for tag, z_off, ang_open, ang_reach in (
        ("Upper", 1.12, 46.0, 26.0),
        ("Mid",   0.96, 10.0, 0.0),
        ("Lower", 0.80, -24.0, -24.0),
    ):
        for side_lbl, side in (("L", -1.0), ("R", 1.0)):
            arm = _build_cosmic_arm(f"Tapasya_Arm_{tag}_{side_lbl}", side, mat_hero_armor, mat_gold, col_hero)
            arm.parent = arm_rig
            arm.location = (side * 0.15, 0.08, z_off)
            keys = [
                (1, (0.0, math.radians(-68.0 * side), math.radians(56.0 * side))),
                (f_still, (0.0, math.radians(-62.0 * side), math.radians(52.0 * side))),
                (f_unfold, (math.radians(-4.0), math.radians(ang_open * side), math.radians(-10.0 * side))),
                (frames, (math.radians(16.0), math.radians(ang_reach * side), math.radians(-48.0 * side))),
            ]
            for f, rot in keys:
                arm.rotation_euler = Euler(rot, "XYZ")
                arm.keyframe_insert("rotation_euler", frame=max(1, min(frames, f)))

    # Emerald-gold floor emissive key + slanted teal mist shafts slicing through colonnade
    scene_kit.add_area_light(
        "Yantra_Emerald_FloorKey",
        loc=(0.0, -0.35, 0.16),
        target=(0.0, 0.0, 2.2),
        energy=420.0,
        size=4.2,
        color=(0.06, 1.0, 0.62),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Yantra_Gold_CoreBounce",
        loc=(0.0, 0.0, 0.12),
        target=(0.0, 0.0, 2.4),
        energy=180.0,
        size=2.0,
        color=(1.0, 0.78, 0.25),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Teal_Mist_Shaft_L",
        loc=(-5.5, 4.5, 11.8),
        target=(0.0, 0.0, 0.5),
        energy=3200.0,
        size=2.4,
        color=(0.14, 0.88, 0.84),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Teal_Mist_Shaft_R",
        loc=(5.5, 4.5, 11.8),
        target=(0.0, 0.0, 0.5),
        energy=3200.0,
        size=2.4,
        color=(0.14, 0.88, 0.84),
        coll=col_lit,
    )

    scene_kit.add_volumetric_box(
        "Himalayan_Teal_Mist",
        loc=(0.0, 3.0, 5.5),
        scale=(20.0, 28.0, 12.5),
        density=0.0055,
        color=(0.08, 0.68, 0.58, 1.0),
        anisotropy=0.66,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Tapasya_Gold_Mote",
        count=44,
        origin_box=((-3.4, 3.4), (-3.0, 3.0), (0.10, 3.2)),
        vel_range=((-0.08, 0.08), (-0.08, 0.08), (0.22, 0.75)),
        radius=0.012,
        mat=mat_gold_glow,
        frames=frames,
        seed=34,
        streak_scale=(0.8, 0.8, 1.5),
        coll=col_vfx,
    )

    # Smooth low 35mm orbital track sweeping around the glowing yantra & guardian hall
    cam_data = bpy.data.cameras.new("Hero_Cam_CON0034")
    cam_data.lens = 35.0
    cam_data.clip_end = 400.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.8
    cam = bpy.data.objects.new("Hero_Cam_CON0034", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    for idx in range(17):
        t = idx / 16.0
        f = 1 + round(t * (frames - 1))
        ang = math.radians(-110.0 + 48.0 * t)
        dist = 5.6 - 0.8 * math.sin(t * math.pi)
        z_cam = 0.68 + 0.22 * t
        pos = Vector((dist * math.cos(ang), dist * math.sin(ang), z_cam))
        tgt = Vector((0.0, 0.5, 0.98 + 0.12 * t))
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.dof.focus_distance = (tgt - pos).length
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return hero_frame
