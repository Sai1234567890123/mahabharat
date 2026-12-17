"""Bespoke Blender scene module for CON-0035: Symmetrical Multi-Arm Vishwaroopa Unfold (S6E06).

Matches work/contact_sheets/REF-0012_DgKb_LXmiEr.jpg (stark monochrome silver/obsidian
rows) & manifest spec:
- Locked symmetrical medium-wide composition (`lens_mm=38.0`) dead-center on a single
  ascetic deity silhouette (`krishna` with liquid-silver obsidian shader) standing on a
  dark Cosmic Realm mirror floor.
- Crisp vertical white/silver pillars of light arrayed symmetrically behind the deity.
- Animation: meditative stillness (arms clasped inward) -> synchronized symmetrical
  unfolding of six luminous cosmic arms into an awe-inspiring Vishwaroopa fan ->
  synchronized multi-arm forward punch reach.
- Lighting: crisp monochrome silver rim/backlight + subtle nocturnal fog.
"""

from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_vertical_light_bars(
    bar_mat: bpy.types.Material,
    core_mat: bpy.types.Material,
    frames: int,
    f_fan: int,
    coll: bpy.types.Collection,
) -> None:
    """Build crisp symmetrical vertical monochrome light pillars behind the deity."""
    # Paired symmetrical vertical light bars receding in depth
    bar_specs = [
        (1.05, 3.6, 0.075, 9.5, core_mat),
        (2.05, 4.4, 0.11, 10.5, bar_mat),
        (3.25, 5.4, 0.14, 11.2, bar_mat),
        (4.65, 6.8, 0.18, 12.0, bar_mat),
    ]
    for idx, (px, py, width, height, mat_u) in enumerate(bar_specs):
        for side_lbl, side in (("L", -1.0), ("R", 1.0)):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side * px, py, height * 0.5))
            bar = bpy.context.active_object
            bar.name = f"Cosmic_LightBar_{idx}_{side_lbl}"
            bar.scale = (width, 0.06, height)
            bar.visible_shadow = False
            bar.data.materials.append(mat_u)
            scene_kit.link_to(bar, coll)
            # Subtle pulse widening as the 6 arms unfold
            for f, w_mul in ((1, 0.72), (f_fan, 1.15), (frames, 1.0)):
                fc = max(1, min(frames, f))
                bar.scale = (width * w_mul, 0.06, height)
                bar.keyframe_insert("scale", frame=fc)


def _build_cosmic_halo_rings(
    silver_mat: bpy.types.Material,
    frames: int,
    f_fan: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build thin concentric Vishwaroopa halo rings behind the deity's shoulders."""
    root = bpy.data.objects.new("Vishwaroopa_Halo_Rings", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = (0.0, 0.35, 1.42)

    for idx, r in enumerate((0.95, 1.45)):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r,
            minor_radius=0.012,
            major_segments=64,
            minor_segments=8,
            location=(0.0, 0.0, 0.0),
            rotation=(math.radians(90.0), 0.0, 0.0),
        )
        ring = bpy.context.active_object
        ring.name = f"Cosmic_HaloRing_{idx}"
        ring.visible_shadow = False
        ring.data.materials.append(silver_mat)
        scene_kit.link_to(ring, coll)
        ring.parent = root

    for f, sc in ((1, 0.25), (f_fan, 1.05), (frames, 1.18)):
        fc = max(1, min(frames, f))
        root.scale = (sc, sc, sc)
        root.keyframe_insert("scale", frame=fc)
    return root


def _build_luminous_arm(
    name: str,
    side: float,
    chrome_mat: bpy.types.Material,
    trim_glow_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a sculpted articulated luminous cosmic arm with glowing silver rim seam."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bm = bmesh.new()
    for pos, rad, depth, rot in (
        (Vector((side * 0.23, 0.0, 0.0)), 0.076, 0.44, (0.0, math.radians(90.0), 0.0)),
        (Vector((side * 0.60, -0.05, 0.07)), 0.064, 0.42, (0.0, math.radians(74.0 * side), math.radians(-14.0 * side))),
    ):
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=12,
            radius1=rad,
            radius2=rad * 0.80,
            depth=depth,
            matrix=Matrix.Translation(pos) @ Euler(rot, "XYZ").to_matrix().to_4x4(),
        )
    # Sculpted fist/palm silhouette at end of forearm
    bmesh.ops.create_cube(
        bm,
        size=1.0,
        matrix=Matrix.Translation((side * 0.86, -0.09, 0.12)) @ Matrix.Diagonal((0.18, 0.06, 0.11, 1.0)),
    )
    bm.normal_update()
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    geo = bpy.data.objects.new(f"{name}_Geo", mesh)
    bpy.context.scene.collection.objects.link(geo)
    geo.data.materials.append(chrome_mat)
    scene_kit.link_to(geo, coll)
    geo.parent = root

    # Luminous wrist/forearm energy band
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.068,
        minor_radius=0.011,
        major_segments=24,
        minor_segments=8,
        location=(side * 0.72, -0.07, 0.10),
        rotation=(0.0, math.radians(74.0), 0.0),
    )
    cuff = bpy.context.active_object
    cuff.name = f"{name}_LuminousCuff"
    cuff.visible_shadow = False
    cuff.data.materials.append(trim_glow_mat)
    scene_kit.link_to(cuff, coll)
    cuff.parent = root

    return root


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.85
    col_env = scene_kit.make_collection("CON0035_CosmicVoid")
    col_hero = scene_kit.make_collection("CON0035_VishwaroopaDeity")
    col_vfx = scene_kit.make_collection("CON0035_LightPillars")
    col_lit = scene_kit.make_collection("CON0035_CamLights")

    f_hold = max(4, round(frames * 0.22))
    f_fan = max(f_hold + 4, round(frames * 0.56))
    hero_frame = f_fan

    # Pitch-black Cosmic Realm void
    scene_kit.setup_world_sky(
        horizon_col=(0.012, 0.014, 0.018, 1.0),
        mid_col=(0.004, 0.005, 0.007, 1.0),
        zenith_col=(0.001, 0.001, 0.002, 1.0),
        strength=0.10,
    )

    mat_floor = scene_kit.make_painterly_mat(
        "Mat_Cosmic_MirrorSlate",
        (0.004, 0.005, 0.006, 1.0),
        (0.015, 0.017, 0.020, 1.0),
        (0.038, 0.042, 0.048, 1.0),
        roughness=0.28,
        metallic=0.32,
        bump_strength=0.05,
    )
    mat_chrome = scene_kit.make_painterly_mat(
        "Mat_Vishwaroopa_SilverDark",
        (0.012, 0.014, 0.018, 1.0),
        (0.14, 0.16, 0.19, 1.0),
        (0.68, 0.72, 0.78, 1.0),
        roughness=0.15,
        metallic=0.95,
        bump_strength=0.05,
    )
    mat_bar_glow = scene_kit.make_emissive_mat("Mat_LightBar_Silver", (0.86, 0.90, 0.96, 1.0), strength=4.0)
    mat_bar_core = scene_kit.make_emissive_mat("Mat_LightBar_CoreWhite", (0.96, 0.98, 1.0, 1.0), strength=6.8)
    mat_cuff_glow = scene_kit.make_emissive_mat("Mat_Arm_LuminousSilver", (0.90, 0.95, 1.0, 1.0), strength=14.0)

    # Dark mirror plane reflecting vertical light pillars
    bpy.ops.mesh.primitive_plane_add(size=60.0, location=(0.0, 4.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Cosmic_Mirror_Floor"
    floor.data.materials.append(mat_floor)
    scene_kit.link_to(floor, col_env)

    _build_vertical_light_bars(mat_bar_glow, mat_bar_core, frames=frames, f_fan=f_fan, coll=col_vfx)
    _build_cosmic_halo_rings(mat_cuff_glow, frames=frames, f_fan=f_fan, coll=col_vfx)

    # Centered silhouette deity (`krishna`) with subtle levitation rise
    hero = scene_kit.import_hero(
        "krishna",
        "Vishwaroopa_Deity",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=1.86,
        ground=True,
        mat=mat_chrome,
        coll=col_hero,
    )
    arm_rig = bpy.data.objects.new("Vishwaroopa_SixArm_Rig", None)
    bpy.context.scene.collection.objects.link(arm_rig)
    scene_kit.link_to(arm_rig, col_hero)

    if hero is not None:
        scene_kit.key_transform(hero, 1, frames, loc_start=(0.0, 0.0, 0.0), loc_end=(0.0, 0.0, 0.18))
    scene_kit.key_transform(arm_rig, 1, frames, loc_start=(0.0, 0.0, 0.0), loc_end=(0.0, 0.0, 0.18))

    # Three symmetrical pairs of luminous arms (6 arms total) fanning out cleanly
    pair_specs = [
        ("Upper", 1.54, 48.0, 28.0),
        ("Mid",   1.36, 10.0, 0.0),
        ("Lower", 1.18, -26.0, -28.0),
    ]
    for tag, z_off, ang_open, ang_punch in pair_specs:
        for side_lbl, side in (("L", -1.0), ("R", 1.0)):
            arm = _build_luminous_arm(f"Vishwaroopa_Arm_{tag}_{side_lbl}", side, mat_chrome, mat_cuff_glow, col_hero)
            arm.parent = arm_rig
            arm.location = (side * 0.14, 0.08, z_off)

            # Meditative folded stillness -> symmetrical 6-arm unfold -> synchronized punch reach
            keys = [
                (1, (0.0, math.radians(-70.0 * side), math.radians(56.0 * side))),
                (f_hold, (0.0, math.radians(-64.0 * side), math.radians(50.0 * side))),
                (f_fan, (math.radians(-4.0), math.radians(ang_open * side), math.radians(-8.0 * side))),
                (frames, (math.radians(18.0), math.radians(ang_punch * side), math.radians(-52.0 * side))),
            ]
            for f, rot in keys:
                arm.rotation_euler = Euler(rot, "XYZ")
                arm.keyframe_insert("rotation_euler", frame=max(1, min(frames, f)))

    # Crisp monochrome backlight & bilateral rim lights + subtle cosmic fog
    scene_kit.add_area_light(
        "Monochrome_Backlight_Key",
        loc=(0.0, 4.2, 2.2),
        target=(0.0, 0.0, 1.35),
        energy=2200.0,
        size=4.5,
        color=(0.95, 0.97, 1.0),
        coll=col_lit,
    )
    for side_lbl, sx in (("L", -3.4), ("R", 3.4)):
        scene_kit.add_area_light(
            f"Monochrome_Rim_{side_lbl}",
            loc=(sx, 2.6, 2.5),
            target=(0.0, 0.0, 1.35),
            energy=1450.0,
            size=1.8,
            color=(0.92, 0.96, 1.0),
            coll=col_lit,
        )

    scene_kit.add_volumetric_box(
        "Cosmic_Subtle_Fog",
        loc=(0.0, 3.5, 4.5),
        scale=(18.0, 22.0, 12.0),
        density=0.0042,
        color=(0.76, 0.80, 0.86, 1.0),
        anisotropy=0.60,
        coll=col_vfx,
    )

    # Locked symmetrical medium-wide camera
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0035",
        loc_start=(0.0, -6.15, 1.32),
        loc_end=(0.0, -6.15, 1.32),
        target_start=(0.0, 0.0, 1.34),
        target_end=(0.0, 0.0, 1.34),
        lens_mm=38.0,
        frames=frames,
        roll_start_deg=0.0,
        roll_end_deg=0.0,
        shake_amp=0.0,
        fstop=3.2,
        coll=col_lit,
    )

    return hero_frame
