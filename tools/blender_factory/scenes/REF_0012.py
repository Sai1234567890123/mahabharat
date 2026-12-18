"""Bespoke Blender scene module for REF-0012: Guardian Hall Yantra & Six-Armed Cosmic Unfolding.

Matches work/contact_sheets/REF-0012_DgKb_LXmiEr.jpg & manifest spec:
- Symmetrical ancient carved stone guardian temple hall with monumental colonnade
  pillars and flanking guardian warrior monoliths on dark basalt plinths.
- Glossy obsidian temple floor anchored by a glowing emerald-cyan circular yantra
  ring & concentric sacred geometry casting cool upward teal bounce light.
- Liquid-chrome / monochrome rim-lit ascetic warrior (`arjuna_bare`) draped in a
  stark white billowing cape, transitioning from meditative stillness through
  symmetrical six-armed cosmic unfolding and forward punch reach.
- Crisp vertical white/cyan light pillars behind the silhouette, pitch-black shadow
  contrast, teal volumetric mist, and smooth orbital turntable camera.
"""

from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_yantra_floor_rings(
    center: tuple[float, float, float],
    emerald_mat: bpy.types.Material,
    cyan_mat: bpy.types.Material,
    coll: bpy.types.Collection,
    frames: int,
) -> bpy.types.Object:
    """Create luminous concentric emerald-cyan circular yantra floor rings & sacred lines."""
    root = bpy.data.objects.new("Floor_Yantra_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = center

    ring_specs = [
        (3.45, 0.085, emerald_mat, "OuterRing"),
        (2.85, 0.042, cyan_mat, "MidRing"),
        (1.95, 0.055, emerald_mat, "InnerRing"),
        (1.05, 0.028, cyan_mat, "CoreRing"),
    ]
    for radius, minor_r, mat_use, tag in ring_specs:
        bpy.ops.mesh.primitive_torus_add(
            major_radius=radius,
            minor_radius=minor_r,
            major_segments=64,
            minor_segments=10,
            location=(0.0, 0.0, 0.03),
        )
        ring = bpy.context.active_object
        ring.name = f"Yantra_{tag}"
        ring.visible_shadow = False
        ring.data.materials.append(mat_use)
        scene_kit.link_to(ring, coll)
        ring.parent = root

    # Eight-pointed sacred lotus/yantra radial bars inlaid on floor
    bm = bmesh.new()
    for i in range(8):
        ang = (i / 8.0) * math.tau
        mat_bar = (
            Matrix.Translation((math.cos(ang) * 2.25, math.sin(ang) * 2.25, 0.025))
            @ Matrix.Rotation(ang, 4, "Z")
            @ Matrix.Diagonal((2.35, 0.055, 0.02, 1.0))
        )
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_bar)
    mesh = bpy.data.meshes.new("Yantra_Spokes_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    spokes = bpy.data.objects.new("Yantra_Spokes", mesh)
    bpy.context.scene.collection.objects.link(spokes)
    spokes.visible_shadow = False
    spokes.data.materials.append(emerald_mat)
    scene_kit.link_to(spokes, coll)
    spokes.parent = root

    scene_kit.key_transform(
        root,
        1,
        frames,
        rot_start_deg=(0.0, 0.0, 0.0),
        rot_end_deg=(0.0, 0.0, 36.0),
    )
    return root


def _build_guardian_colonnade(
    stone_mat: bpy.types.Material,
    trim_mat: bpy.types.Material,
    guardian_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build symmetrical ancient carved stone temple colonnade & flanking guardian statues."""
    bm = bmesh.new()

    # Flanking colonnade bays extending along Y from -10 to +16
    bay_ys = (-7.5, -2.5, 2.5, 7.5, 12.5)
    for y in bay_ys:
        for side in (-1.0, 1.0):
            px = side * 6.2
            # Heavy stepped plinth
            bmesh.ops.create_cube(
                bm,
                size=1.0,
                matrix=Matrix.Translation((px, y, 0.55)) @ Matrix.Diagonal((2.0, 2.0, 1.1, 1.0)),
            )
            # Carved fluted square/octagonal temple column
            bmesh.ops.create_cone(
                bm,
                cap_ends=True,
                cap_tris=False,
                segments=8,
                radius1=0.68,
                radius2=0.56,
                depth=9.2,
                matrix=Matrix.Translation((px, y, 5.7)),
            )
            # Corbelled capital
            bmesh.ops.create_cube(
                bm,
                size=1.0,
                matrix=Matrix.Translation((px, y, 10.6)) @ Matrix.Diagonal((2.2, 2.2, 0.9, 1.0)),
            )

        # High overhead stone lintel beam spanning the nave
        bmesh.ops.create_cube(
            bm,
            size=1.0,
            matrix=Matrix.Translation((0.0, y, 11.45)) @ Matrix.Diagonal((14.4, 1.4, 1.1, 1.0)),
        )

    # Outer carved sanctuary side walls & rear monolithic wall
    for side in (-1.0, 1.0):
        bmesh.ops.create_cube(
            bm,
            size=1.0,
            matrix=Matrix.Translation((side * 8.4, 2.5, 6.2)) @ Matrix.Diagonal((1.4, 28.0, 12.6, 1.0)),
        )
    bmesh.ops.create_cube(
        bm,
        size=1.0,
        matrix=Matrix.Translation((0.0, 15.8, 6.2)) @ Matrix.Diagonal((18.0, 1.6, 12.6, 1.0)),
    )

    mesh = bpy.data.meshes.new("Temple_Colonnade_Mesh")
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    hall = bpy.data.objects.new("Temple_Colonnade", mesh)
    bpy.context.scene.collection.objects.link(hall)
    hall.data.materials.append(stone_mat)
    scene_kit.link_to(hall, coll)

    # Import carved architectural backdrop & flanking guardian warrior monoliths
    scene_kit.import_mesh(
        "SM_throne_hall",
        "Sanctuary_Rear_Backdrop",
        loc=(0.0, 14.5, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=12.5,
        ground=True,
        mat=stone_mat,
        coll=coll,
    )

    for idx, (gx, gy, yaw) in enumerate((
        (-4.5, 4.8, -42.0),
        (4.5, 4.8, 42.0),
        (-4.6, 9.6, -28.0),
        (4.6, 9.6, 28.0),
    )):
        scene_kit.import_mesh(
            "SM_colossal_plinth",
            f"Guardian_Plinth_{idx}",
            loc=(gx, gy, 0.0),
            rot_deg=(0.0, 0.0, yaw),
            target_height=1.55,
            ground=True,
            mat=trim_mat,
            coll=coll,
        )
        scene_kit.import_mesh(
            "SM_krk_kaurava_soldier",
            f"Guardian_Statue_{idx}",
            loc=(gx, gy, 1.50),
            rot_deg=(0.0, 0.0, yaw),
            target_height=3.65,
            ground=True,
            mat=guardian_mat,
            coll=coll,
        )


def _build_light_pillars(
    pillar_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build crisp vertical monochrome/cyan light pillars framing the 6-armed silhouette."""
    # Crisp vertical white/cyan light pillars framing the 6-armed silhouette
    for idx, (px, py, width, height) in enumerate((
        (-2.6, 5.2, 0.09, 11.5),
        (-1.4, 5.8, 0.14, 12.0),
        (1.4, 5.8, 0.14, 12.0),
        (2.6, 5.2, 0.09, 11.5),
        (-4.2, 8.8, 0.16, 12.0),
        (4.2, 8.8, 0.16, 12.0),
    )):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(px, py, height * 0.5))
        p = bpy.context.active_object
        p.name = f"Light_Pillar_{idx}"
        p.scale = (width, 0.08, height)
        p.visible_shadow = False
        p.data.materials.append(pillar_mat)
        scene_kit.link_to(p, coll)


def _build_white_cape(mat: bpy.types.Material, coll: bpy.types.Collection) -> bpy.types.Object:
    """Create a stark white sculpted flowing cape catching rim & emerald floor bounce."""
    bm = bmesh.new()
    rows, cols = 12, 8
    grid = []
    for r in range(rows):
        u = r / (rows - 1)
        row = []
        half_w = 0.22 + 0.52 * (u ** 0.85)
        y_back = 0.14 + u * 1.65
        z_drop = -u * 1.18 - 0.12 * math.sin(u * math.pi)
        for c in range(cols):
            v = (c / (cols - 1)) * 2.0 - 1.0
            ripple = 0.09 * math.sin(u * 5.0 + v * 2.8)
            row.append(bm.verts.new((v * half_w, y_back + ripple, z_drop)))
        grid.append(row)

    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))

    bm.normal_update()
    mesh = bpy.data.meshes.new("Ascetic_White_Cape_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Ascetic_White_Cape", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    scene_kit.link_to(obj, coll)
    return obj


def _build_arm_limb(
    name: str,
    side: float,
    chrome_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create an articulated cosmic arm segment for the six-armed unfolding showcase."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bm = bmesh.new()
    # Upper arm + bracer forearm + open palm silhouette extending along +X * side
    segs = [
        (Vector((side * 0.24, 0.0, 0.0)), 0.078, 0.44, (0.0, math.radians(90.0), 0.0)),
        (Vector((side * 0.62, -0.06, 0.08)), 0.066, 0.42, (0.0, math.radians(74.0 * side), math.radians(-16.0 * side))),
    ]
    for pos, rad, depth, rot in segs:
        mat_s = Matrix.Translation(pos) @ Euler(rot, "XYZ").to_matrix().to_4x4()
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=12,
            radius1=rad,
            radius2=rad * 0.82,
            depth=depth,
            matrix=mat_s,
        )
    # Sculpted palm / fingers silhouette
    bmesh.ops.create_cube(
        bm,
        size=1.0,
        matrix=Matrix.Translation((side * 0.88, -0.11, 0.14)) @ Matrix.Diagonal((0.18, 0.05, 0.11, 1.0)),
    )

    bm.normal_update()
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    arm_obj = bpy.data.objects.new(f"{name}_Geo", mesh)
    bpy.context.scene.collection.objects.link(arm_obj)
    arm_obj.data.materials.append(chrome_mat)
    scene_kit.link_to(arm_obj, coll)
    arm_obj.parent = root
    return root


def _animate_cosmic_arms(
    hero_root: bpy.types.Object,
    chrome_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Animate 6 cosmic arms unfolding symmetrically from meditative stillness."""
    inv_s = 1.0 / max(0.05, hero_root.scale[0])
    f_unfold = max(4, round(frames * 0.56))

    # 3 pairs (upper, middle, lower) behind hero shoulders
    pair_specs = [
        ("Upper", 1.54, 48.0, 32.0),
        ("Mid",   1.36, 12.0, 2.0),
        ("Lower", 1.18, -24.0, -28.0),
    ]
    for tag, z_off, ang_open, ang_reach in pair_specs:
        for side_lbl, side in (("L", -1.0), ("R", 1.0)):
            arm = _build_arm_limb(f"CosmicArm_{tag}_{side_lbl}", side, chrome_mat, coll)
            arm.parent = hero_root
            arm.scale = (inv_s, inv_s, inv_s)
            arm.location = (side * 0.14 * inv_s, 0.12 * inv_s, z_off * inv_s)

            # Folded inward in meditation -> symmetrical six-armed fan -> dynamic forward reach
            keys = [
                (1, (0.0, math.radians(-68.0 * side), math.radians(52.0 * side))),
                (round(frames * 0.25), (0.0, math.radians(-42.0 * side), math.radians(38.0 * side))),
                (f_unfold, (math.radians(-6.0), math.radians(ang_open * side), math.radians(-8.0 * side))),
                (frames, (math.radians(18.0), math.radians(ang_reach * side), math.radians(-42.0 * side))),
            ]
            for f, rot in keys:
                fc = max(1, min(frames, f))
                arm.rotation_euler = Euler(rot, "XYZ")
                arm.keyframe_insert("rotation_euler", frame=fc)


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.55
    col_env = scene_kit.make_collection("REF0012_TempleHall")
    col_hero = scene_kit.make_collection("REF0012_AsceticHero")
    col_vfx = scene_kit.make_collection("REF0012_YantraLight")
    col_lit = scene_kit.make_collection("REF0012_CamLights")

    # Nocturnal obsidian temple void
    scene_kit.setup_world_sky(
        horizon_col=(0.008, 0.032, 0.030, 1.0),
        mid_col=(0.003, 0.012, 0.014, 1.0),
        zenith_col=(0.001, 0.002, 0.004, 1.0),
        strength=0.14,
    )

    mat_floor = scene_kit.make_painterly_mat(
        "Mat_ObsidianFloor",
        (0.006, 0.010, 0.012, 1.0),
        (0.018, 0.028, 0.030, 1.0),
        (0.042, 0.062, 0.064, 1.0),
        roughness=0.18,
        metallic=0.38,
        bump_strength=0.08,
        noise_scale=9.0,
    )
    mat_stone = scene_kit.make_painterly_mat(
        "Mat_TempleBasalt",
        (0.012, 0.014, 0.016, 1.0),
        (0.038, 0.044, 0.048, 1.0),
        (0.085, 0.095, 0.105, 1.0),
        roughness=0.68,
        metallic=0.12,
        bump_strength=0.34,
        noise_scale=7.0,
    )
    mat_guardian = scene_kit.make_painterly_mat(
        "Mat_GuardianMonolith",
        (0.015, 0.018, 0.020, 1.0),
        (0.055, 0.062, 0.068, 1.0),
        (0.14, 0.16, 0.18, 1.0),
        roughness=0.42,
        metallic=0.35,
        bump_strength=0.25,
    )
    mat_chrome_dark = scene_kit.make_painterly_mat(
        "Mat_LiquidChromeDark",
        (0.015, 0.018, 0.022, 1.0),
        (0.12, 0.14, 0.16, 1.0),
        (0.55, 0.60, 0.66, 1.0),
        roughness=0.16,
        metallic=0.94,
        bump_strength=0.06,
        noise_scale=12.0,
    )
    mat_white_cape = scene_kit.make_painterly_mat(
        "Mat_StarkWhiteCape",
        (0.62, 0.68, 0.70, 1.0),
        (0.88, 0.92, 0.94, 1.0),
        (1.0, 1.0, 1.0, 1.0),
        roughness=0.52,
        bump_strength=0.12,
    )
    mat_emerald = scene_kit.make_emissive_mat("Mat_YantraEmerald", (0.04, 1.0, 0.68, 1.0), strength=8.5)
    mat_cyan = scene_kit.make_emissive_mat("Mat_YantraCyan", (0.28, 0.96, 1.0, 1.0), strength=11.0)
    mat_pillar_glow = scene_kit.make_emissive_mat("Mat_MonochromePillar", (0.86, 0.96, 0.98, 1.0), strength=4.2)

    # Glossy obsidian temple floor
    bpy.ops.mesh.primitive_plane_add(size=64.0, location=(0.0, 2.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Temple_Obsidian_Floor"
    floor.data.materials.append(mat_floor)
    scene_kit.link_to(floor, col_env)

    _build_guardian_colonnade(mat_stone, mat_stone, mat_guardian, col_env)
    _build_yantra_floor_rings((0.0, 0.0, 0.0), mat_emerald, mat_cyan, col_vfx, frames=frames)
    _build_light_pillars(mat_pillar_glow, col_vfx)

    # Central meditating ascetic figure (`arjuna_bare`) rising slightly as 6 arms unfold
    hero = scene_kit.import_hero(
        "arjuna_bare",
        "Ascetic_Hero",
        loc=(0.0, 0.0, 0.05),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=1.84,
        ground=True,
        mat=mat_chrome_dark,
        coll=col_hero,
    )
    hero_frame = max(4, round(frames * 0.56))
    if hero:
        scene_kit.key_transform(
            hero,
            1,
            frames,
            loc_start=(0.0, 0.0, 0.04),
            loc_end=(0.0, 0.0, 0.24),
            rot_start_deg=(0.0, 0.0, 0.0),
            rot_end_deg=(2.0, 0.0, -18.0),
        )
        cape = _build_white_cape(mat_white_cape, col_hero)
        inv_s = 1.0 / max(0.05, hero.scale[0])
        cape.parent = hero
        cape.scale = (inv_s, inv_s, inv_s)
        cape.location = (0.0, 0.12 * inv_s, 1.48 * inv_s)
        for idx in range(5):
            f = 1 + round((idx / 4) * (frames - 1))
            sway_x = 10.0 + 14.0 * math.sin(idx * 1.35)
            sway_z = 12.0 * math.cos(idx * 1.1)
            cape.rotation_euler = Euler((math.radians(sway_x), 0.0, math.radians(sway_z)), "XYZ")
            cape.keyframe_insert("rotation_euler", frame=f)

        _animate_cosmic_arms(hero, mat_chrome_dark, frames=frames, coll=col_hero)

    # Lighting: emerald-cyan floor yantra bounce + crisp monochrome silver rim lights
    scene_kit.add_area_light(
        "Yantra_Floor_UpBounce",
        loc=(0.0, -0.4, 0.18),
        target=(0.0, 0.0, 2.5),
        energy=360.0,
        size=4.0,
        color=(0.06, 1.0, 0.72),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Monochrome_Rim_Left",
        loc=(-3.6, 3.2, 2.8),
        target=(0.0, 0.0, 1.35),
        energy=1800.0,
        size=2.0,
        color=(0.94, 0.98, 1.0),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Monochrome_Rim_Right",
        loc=(3.6, 3.2, 2.8),
        target=(0.0, 0.0, 1.35),
        energy=1800.0,
        size=2.0,
        color=(0.90, 0.98, 0.96),
        coll=col_lit,
    )
    scene_kit.add_point_light(
        "Hall_Guardian_BackGlow",
        loc=(0.0, 7.8, 4.5),
        energy=420.0,
        color=(0.12, 0.85, 0.75),
        radius=2.5,
        coll=col_lit,
    )

    # Cool teal volumetric mist inside stone guardian hall + subtle spirit motes
    scene_kit.add_volumetric_box(
        "Temple_Teal_Mist",
        loc=(0.0, 3.0, 5.5),
        scale=(20.0, 28.0, 13.0),
        density=0.0032,
        color=(0.08, 0.58, 0.50, 1.0),
        anisotropy=0.62,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Yantra_Mote",
        count=36,
        origin_box=((-3.6, 3.6), (-3.0, 3.2), (0.15, 3.4)),
        vel_range=((-0.12, 0.12), (-0.12, 0.12), (0.30, 0.95)),
        radius=0.013,
        mat=mat_cyan,
        frames=frames,
        seed=12,
        streak_scale=(0.9, 0.9, 1.6),
        coll=col_vfx,
    )

    # Smooth orbital turntable showcase camera: starts symmetrical wide -> smooth 3/4 orbit
    cam_data = bpy.data.cameras.new("Hero_Cam_REF0012")
    cam_data.lens = 32.0
    cam_data.clip_end = 400.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.8
    cam = bpy.data.objects.new("Hero_Cam_REF0012", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    for idx in range(17):
        t = idx / 16.0
        f = 1 + round(t * (frames - 1))
        # Smoothly sweep from straight symmetrical (-90 deg) through dynamic 3/4 cape & 6-arm view
        ang = math.radians(-90.0 + 46.0 * math.sin(t * math.pi * 0.85))
        dist = 6.4 - 2.1 * t
        z_cam = 1.02 + 0.35 * math.sin(t * math.pi)
        pos = Vector((dist * math.cos(ang), dist * math.sin(ang), z_cam))
        tgt = Vector((0.0, 0.0, 1.25 + 0.10 * t))
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.dof.focus_distance = (tgt - pos).length
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return hero_frame
