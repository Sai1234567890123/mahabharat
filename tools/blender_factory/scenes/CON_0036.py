"""Bespoke Blender scene module for CON-0036: Monochrome Rim Look-Dev Pass (Pipeline / Character QC).

Matches work/contact_sheets/REF-0012_DgKb_LXmiEr.jpg & manifest spec:
- High-contrast black-and-white / liquid-silver rim turntable pass on pitch black
  to verify armor edge bevels, kavacha shoulder pauldrons, crown crest, and
  multi-arm silhouette reads before texturing.
- Locked 55mm bust turntable camera framing the armored hero bust (`karna`) atop
  an engraved dark basalt look-dev turntable plinth.
- Synchronized animation: meditative chest-center stillness (frames 1..14) breaking
  into symmetrical multi-arm cosmic unfolding (frames 15..34) and a sharp forward
  punch reach (frames 35..frames), while the turntable smoothly rotates across angles.
- Hard 2-point rim lights on pitch black + crisp vertical monochrome light-slat
  accent pillars behind the silhouette and subtle floating dust motes.
"""

from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Euler, Matrix

import scene_kit


def _build_turntable_plinth(
    stone_mat: bpy.types.Material,
    rim_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a dark monochrome look-dev turntable pedestal with beveled collar rings."""
    root = bpy.data.objects.new("LookDev_Turntable_Plinth", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    for idx, (r, h, z_c, mat_u) in enumerate((
        (1.05, 0.14, -0.07, stone_mat),
        (0.82, 0.18, 0.08, stone_mat),
        (0.76, 0.04, 0.18, rim_mat),
    )):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=h, location=(0.0, 0.0, z_c))
        c = bpy.context.active_object
        c.name = f"Turntable_Tier_{idx}"
        c.data.materials.append(mat_u)
        scene_kit.link_to(c, coll)
        c.parent = root

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.80,
        minor_radius=0.016,
        major_segments=48,
        minor_segments=8,
        location=(0.0, 0.0, 0.175),
    )
    ring = bpy.context.active_object
    ring.name = "Turntable_Spec_Ring"
    ring.data.materials.append(rim_mat)
    scene_kit.link_to(ring, coll)
    ring.parent = root
    return root


def _build_armor_silhouette_kit(
    armor_mat: bpy.types.Material,
    silver_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build sculptural shoulder pauldrons, gorget collar, and crest for crisp rim reads."""
    root = bpy.data.objects.new("Hero_Armor_Kit", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    # Layered shoulder pauldrons (left & right) with upturned warrior flanges
    for side, sx in (("L", -1.0), ("R", 1.0)):
        for tier, (dx, dz, rad, tilt_y) in enumerate((
            (0.24, 1.47, 0.125, -24.0),
            (0.29, 1.40, 0.105, -36.0),
            (0.32, 1.33, 0.088, -48.0),
        )):
            bpy.ops.mesh.primitive_uv_sphere_add(
                segments=18,
                ring_count=10,
                radius=rad,
                location=(sx * dx, 0.0, dz),
            )
            p = bpy.context.active_object
            p.name = f"Pauldron_{side}_{tier}"
            p.scale = (1.15, 0.85, 0.42)
            p.rotation_euler = Euler((0.0, math.radians(sx * tilt_y), 0.0), "XYZ")
            p.data.materials.append(silver_mat if tier == 0 else armor_mat)
            scene_kit.link_to(p, coll)
            p.parent = root

    # Gorget collar & chest medallion ridge
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.145,
        minor_radius=0.024,
        major_segments=28,
        minor_segments=8,
        location=(0.0, -0.01, 1.50),
        rotation=(math.radians(14.0), 0.0, 0.0),
    )
    gorget = bpy.context.active_object
    gorget.name = "Armor_Gorget"
    gorget.data.materials.append(silver_mat)
    scene_kit.link_to(gorget, coll)
    gorget.parent = root

    # Back-mounted quiver / bow silhouette crescent ridge
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=14,
        radius=0.048,
        depth=0.68,
        location=(0.14, 0.16, 1.36),
        rotation=(math.radians(12.0), math.radians(-28.0), 0.0),
    )
    quiver = bpy.context.active_object
    quiver.name = "Armor_BackQuiver"
    quiver.data.materials.append(armor_mat)
    scene_kit.link_to(quiver, coll)
    quiver.parent = root
    return root


def _build_armored_arm(
    name: str,
    side: float,
    armor_mat: bpy.types.Material,
    silver_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a sculpted upper/forearm + armored gauntlet pivotable at the shoulder."""
    pivot = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(pivot)
    scene_kit.link_to(pivot, coll)

    bm = bmesh.new()
    # Upper arm cylinder
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=12,
        radius1=0.048,
        radius2=0.042,
        depth=0.28,
        matrix=Matrix.Translation((side * 0.14, 0.0, 0.0)) @ Matrix.Rotation(math.radians(90.0), 4, "Y"),
    )
    # Elbow vambrace guard
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=12,
        radius1=0.052,
        radius2=0.036,
        depth=0.26,
        matrix=Matrix.Translation((side * 0.39, -0.04, 0.04))
        @ Matrix.Rotation(math.radians(90.0), 4, "Y")
        @ Matrix.Rotation(math.radians(side * -14.0), 4, "X"),
    )
    # Fist / gauntlet knuckle block
    bmesh.ops.create_cube(
        bm,
        size=0.088,
        matrix=Matrix.Translation((side * 0.55, -0.07, 0.06)) @ Matrix.Diagonal((1.25, 0.85, 0.85, 1.0)),
    )
    bm.normal_update()
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    arm_obj = bpy.data.objects.new(f"{name}_Geo", mesh)
    bpy.context.scene.collection.objects.link(arm_obj)
    arm_obj.data.materials.append(silver_mat if "1" in name else armor_mat)
    scene_kit.link_to(arm_obj, coll)
    arm_obj.parent = pivot
    return pivot


def _animate_multi_arms(
    turntable_root: bpy.types.Object,
    armor_mat: bpy.types.Material,
    silver_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> int:
    """Animate meditative stillness breaking into 6-arm unfolding and forward punch reach."""
    f_still_end = max(2, round(frames * 0.28))
    f_unfold = max(f_still_end + 2, round(frames * 0.62))
    f_punch = frames

    # 3 pairs of cosmic/armor arms anchored behind shoulders
    arm_specs = [
        ("Upper", 1.50, 0.12, 34.0, -18.0),
        ("Mid",   1.38, 0.16, 4.0,  -26.0),
        ("Lower", 1.26, 0.14, -26.0, -20.0),
    ]

    for idx, (tag, z_h, y_off, spread_z_deg, punch_pitch) in enumerate(arm_specs):
        for side_lbl, s in (("L", -1.0), ("R", 1.0)):
            arm = _build_armored_arm(f"CosmicArm_{tag}_{idx}_{side_lbl}", s, armor_mat, silver_mat, coll)
            arm.parent = turntable_root
            arm.location = (s * 0.16, y_off, z_h)

            # 1) Meditative stillness: tucked symmetrically behind torso
            tuck_rot = (0.0, math.radians(s * -58.0), math.radians(s * 55.0))
            for f in (1, f_still_end):
                arm.rotation_euler = Euler(tuck_rot, "XYZ")
                arm.keyframe_insert("rotation_euler", frame=f)

            # 2) Synchronized multi-arm unfolding fan (REF-0012 silhouette signature)
            fan_rot = (0.0, math.radians(s * -spread_z_deg), math.radians(s * 12.0))
            arm.rotation_euler = Euler(fan_rot, "XYZ")
            arm.keyframe_insert("rotation_euler", frame=f_unfold)

            # 3) Forward punch reach toward camera
            punch_rot = (
                math.radians(punch_pitch),
                math.radians(s * (-spread_z_deg * 0.45)),
                math.radians(s * -68.0),
            )
            arm.rotation_euler = Euler(punch_rot, "XYZ")
            arm.keyframe_insert("rotation_euler", frame=f_punch)

    return f_unfold


def _build_monochrome_light_slats(
    slat_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Create crisp vertical white/silver rim slat columns on pitch black (REF-0012)."""
    for idx, (px, py, w, h) in enumerate((
        (-2.2, 4.8, 0.055, 7.5),
        (-1.1, 5.2, 0.085, 8.0),
        (1.1, 5.2, 0.085, 8.0),
        (2.2, 4.8, 0.055, 7.5),
    )):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(px, py, h * 0.42))
        slat = bpy.context.active_object
        slat.name = f"Rim_Light_Slat_{idx}"
        slat.scale = (w, 0.04, h)
        slat.visible_shadow = False
        slat.data.materials.append(slat_mat)
        scene_kit.link_to(slat, coll)


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.35

    col_stage = scene_kit.make_collection("CON0036_Stage")
    col_hero = scene_kit.make_collection("CON0036_BustTurntable")
    col_vfx = scene_kit.make_collection("CON0036_VFX")
    col_lit = scene_kit.make_collection("CON0036_Lights")

    # Pitch-black look-dev void
    scene_kit.setup_world_sky(
        horizon_col=(0.0, 0.0, 0.0, 1.0),
        mid_col=(0.0, 0.0, 0.0, 1.0),
        zenith_col=(0.0, 0.0, 0.0, 1.0),
        strength=0.02,
    )

    # Monochrome clay-chrome & brushed-gunmetal look-dev materials (high specular edge read)
    mat_floor = scene_kit.make_painterly_mat(
        "Mat_LookDev_BlackFloor",
        (0.004, 0.004, 0.005, 1.0),
        (0.010, 0.010, 0.012, 1.0),
        (0.022, 0.022, 0.025, 1.0),
        roughness=0.16,
        metallic=0.25,
        bump_strength=0.08,
    )
    mat_armor_dark = scene_kit.make_painterly_mat(
        "Mat_Monochrome_Gunmetal",
        (0.03, 0.03, 0.035, 1.0),
        (0.14, 0.145, 0.155, 1.0),
        (0.32, 0.33, 0.35, 1.0),
        roughness=0.26,
        metallic=0.82,
        bump_strength=0.14,
        noise_scale=16.0,
    )
    mat_silver_rim = scene_kit.make_painterly_mat(
        "Mat_Monochrome_Chrome",
        (0.18, 0.18, 0.19, 1.0),
        (0.58, 0.59, 0.62, 1.0),
        (0.92, 0.94, 0.96, 1.0),
        roughness=0.18,
        metallic=0.92,
        bump_strength=0.08,
        noise_scale=20.0,
    )
    mat_slat = scene_kit.make_emissive_mat("Mat_White_Rim_Slat", (0.88, 0.92, 0.98, 1.0), strength=4.2)
    mat_mote = scene_kit.make_emissive_mat("Mat_Dust_Mote_Mono", (0.90, 0.94, 1.0, 1.0), strength=2.4)

    # Dark glossy studio floor disc
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=18.0, depth=0.10, location=(0.0, 0.0, -0.18))
    floor = bpy.context.active_object
    floor.name = "LookDev_Studio_Floor"
    floor.data.materials.append(mat_floor)
    scene_kit.link_to(floor, col_stage)

    _build_monochrome_light_slats(mat_slat, col_stage)

    # Turntable root holding pedestal, hero bust, armor silhouette kit, bow, and multi-arms
    turntable_root = bpy.data.objects.new("Hero_Bust_Turntable_Root", None)
    bpy.context.scene.collection.objects.link(turntable_root)
    scene_kit.link_to(turntable_root, col_hero)

    plinth = _build_turntable_plinth(mat_armor_dark, mat_silver_rim, col_hero)
    plinth.parent = turntable_root

    # Armored warrior hero (`karna` has crisp kavacha armor + crown silhouette)
    hero = scene_kit.import_hero(
        "karna",
        "LookDev_Hero_ArmorBust",
        loc=(0.0, 0.0, 0.19),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=1.84,
        ground=True,
        mat=mat_armor_dark,
        coll=col_hero,
    )
    if hero:
        hero.parent = turntable_root

    # Sculptural armor pauldrons, gorget & back quiver
    armor_kit = _build_armor_silhouette_kit(mat_armor_dark, mat_silver_rim, col_hero)
    armor_kit.parent = turntable_root
    armor_kit.location = (0.0, 0.0, 0.19)

    # Great bow held/mounted diagonally across back for full look-dev silhouette check
    bow = scene_kit.import_mesh(
        "SM_krk_great_bow",
        "LookDev_GreatBow",
        loc=(-0.12, 0.17, 1.36),
        rot_deg=(82.0, 28.0, 12.0),
        target_size=1.35,
        ground=False,
        mat=mat_silver_rim,
        coll=col_hero,
    )
    if bow:
        bow.parent = turntable_root

    # Synchronized multi-arm unfolding + punch reach
    hero_frame = _animate_multi_arms(turntable_root, mat_armor_dark, mat_silver_rim, frames, col_hero)

    # Turntable sweep: -36 deg -> front 0 deg at hero_frame -> +48 deg
    turntable_root.rotation_euler = Euler((0.0, 0.0, math.radians(-36.0)), "XYZ")
    turntable_root.keyframe_insert("rotation_euler", frame=1)
    turntable_root.rotation_euler = Euler((0.0, 0.0, math.radians(0.0)), "XYZ")
    turntable_root.keyframe_insert("rotation_euler", frame=hero_frame)
    turntable_root.rotation_euler = Euler((0.0, 0.0, math.radians(48.0)), "XYZ")
    turntable_root.keyframe_insert("rotation_euler", frame=frames)

    # Hard 2-point rim lights on pitch black (razor-sharp white/cool-silver edge separation)
    scene_kit.add_area_light(
        "Hard_Rim_Left",
        loc=(-2.35, 1.95, 2.35),
        target=(0.0, 0.0, 1.48),
        energy=1450.0,
        size=0.45,
        color=(0.98, 0.99, 1.0),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Hard_Rim_Right",
        loc=(2.35, 1.95, 2.35),
        target=(0.0, 0.0, 1.48),
        energy=1450.0,
        size=0.45,
        color=(0.90, 0.95, 1.0),
        coll=col_lit,
    )
    # Subtle low-intensity under-bounce to separate armor plates in shadow without killing black contrast
    scene_kit.add_area_light(
        "Subtle_Turntable_Bounce",
        loc=(0.0, -1.65, 0.35),
        target=(0.0, 0.0, 1.45),
        energy=65.0,
        size=1.4,
        color=(0.82, 0.88, 0.96),
        coll=col_lit,
    )

    # Subtle nocturnal dust motes floating in the rim beams
    scene_kit.add_animated_particles(
        "Nocturnal_Mote",
        count=32,
        origin_box=((-1.8, 1.8), (-1.0, 2.0), (0.6, 2.6)),
        vel_range=((-0.08, 0.08), (-0.06, 0.06), (0.12, 0.38)),
        radius=0.012,
        mat=mat_mote,
        frames=frames,
        seed=36,
        coll=col_vfx,
    )

    # Locked bust turntable camera (55mm portrait look-dev framing from chest to crown)
    scene_kit.add_animated_camera(
        "Locked_Bust_Cam_CON0036",
        loc_start=(0.0, -2.55, 1.48),
        loc_end=(0.0, -2.55, 1.48),
        target_start=(0.0, 0.0, 1.46),
        target_end=(0.0, 0.0, 1.46),
        lens_mm=55.0,
        frames=frames,
        fstop=4.0,
        coll=col_lit,
    )

    return hero_frame
