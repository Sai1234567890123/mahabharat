"""Bespoke Blender scene module for CON-0012: Fortress Parapet Cliffside Plunge (S4E08).

Matches work/contact_sheets/REF-0004_DgIYGMptlPV.jpg (Row 9 storm-sky plunge) & spec:
- Dark sandstone fortress parapet & jagged mountain cliff edge on the left-foreground
  plunging into vast negative blue-grey storm sky space.
- Sweeping layered blue-grey storm cloud banks radiating across the sky dome.
- Defeated sentinel (`shalya`) tumbling backward off the sandstone battlement in snappy
  acrobatic mid-air poses alongside spinning broken bow/arrows (`SM_krk_great_bow`,
  `BowArrow`) and billowing crimson/gold ribbons.
- Razor-sharp Sakuga crescent smear blade arc slashing across the parapet edge +
  falling golden-orange sparks.
- Low upward cliff-edge tilt camera looking into negative storm sky space.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_sandstone_battlement_cliff(
    stone_mat: bpy.types.Material,
    cliff_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build dark sandstone fortress parapet & sheer cliff drop on the left side."""
    bm = bmesh.new()
    # Main rampart wall angled slightly along left edge (x ~ -3.5 to -1.2)
    bmesh.ops.create_cube(
        bm,
        size=1.0,
        matrix=Matrix.Translation((-3.8, 0.5, -2.5)) @ Matrix.Rotation(math.radians(16.0), 4, "Z") @ Matrix.Diagonal((3.2, 11.0, 6.2, 1.0)),
    )
    # Crenellated sandstone merlons along the parapet top (z ~ 0.6 to 1.55)
    for my in (-3.2, -1.4, 0.4, 2.2, 4.0):
        mx = -2.35 - (my * 0.26)
        bmesh.ops.create_cube(
            bm,
            size=1.0,
            matrix=Matrix.Translation((mx, my, 1.05)) @ Matrix.Rotation(math.radians(16.0), 4, "Z") @ Matrix.Diagonal((0.72, 1.05, 0.95, 1.0)),
        )
    bm.normal_update()
    mesh = bpy.data.meshes.new("Sandstone_Parapet_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    parapet = bpy.data.objects.new("Sandstone_Parapet", mesh)
    bpy.context.scene.collection.objects.link(parapet)
    parapet.data.materials.append(stone_mat)
    scene_kit.link_to(parapet, coll)

    # Sheer jagged mountain cliff rock below parapet
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-5.8, 1.5, -9.0))
    cliff = bpy.context.active_object
    cliff.name = "Mountain_Cliff_Drop"
    scene_kit.link_to(cliff, coll)
    bm_c = bmesh.new()
    bm_c.from_mesh(cliff.data)
    bmesh.ops.subdivide_edges(bm_c, edges=bm_c.edges[:], cuts=4, use_grid_fill=True)
    rng = random.Random(408)
    for v in bm_c.verts:
        v.co = Vector((
            v.co.x * 5.5 + rng.uniform(-0.35, 0.35),
            v.co.y * 14.0 + rng.uniform(-0.35, 0.35),
            v.co.z * 16.0,
        ))
    bm_c.normal_update()
    bm_c.to_mesh(cliff.data)
    bm_c.free()
    cliff.data.materials.append(cliff_mat)

    # Fortress tower silhouette anchored behind parapet
    scene_kit.import_mesh(
        "SM_SFA_ArmoryBuilding_001",
        "Fortress_Bastion_Tower",
        loc=(-6.5, 4.5, -1.2),
        rot_deg=(0.0, 0.0, 22.0),
        target_height=8.5,
        ground=False,
        mat=stone_mat,
        coll=coll,
    )


def _build_storm_clouds(
    cloud_light_mat: bpy.types.Material,
    cloud_dark_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Create sweeping blue-grey storm cloud formations in the deep sky space."""
    rng = random.Random(1204)
    cloud_clusters = [
        (5.5, 18.0, 8.5, 6.2, cloud_light_mat),
        (11.5, 22.0, 12.0, 7.8, cloud_dark_mat),
        (-3.5, 24.0, 14.5, 6.5, cloud_light_mat),
        (2.5, 26.0, 4.0, 7.0, cloud_dark_mat),
        (14.0, 16.0, 3.5, 5.8, cloud_light_mat),
    ]
    for idx, (cx, cy, cz, rad, mat_use) in enumerate(cloud_clusters):
        bm = bmesh.new()
        for p in range(6):
            off = Vector((rng.uniform(-rad * 0.45, rad * 0.45), rng.uniform(-1.5, 1.5), rng.uniform(-rad * 0.28, rad * 0.35)))
            r_sub = rad * rng.uniform(0.38, 0.65)
            res = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r_sub)
            for v in res["verts"]:
                v.co.x *= 1.45
                v.co.y *= 0.65
                v.co.z *= 0.85
                v.co += off
        for f_face in bm.faces:
            f_face.smooth = True
        bm.normal_update()
        mesh = bpy.data.meshes.new(f"StormCloud_{idx}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"StormCloud_{idx}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.location = (cx, cy, cz)
        obj.rotation_euler = Euler((0.0, math.radians(-22.0), 0.0), "XYZ")
        obj.visible_shadow = False
        obj.data.materials.append(mat_use)
        scene_kit.link_to(obj, coll)


def _build_crescent_smear_slash(
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a Sakuga razor-tapered crescent smear blade arc."""
    bm = bmesh.new()
    segs = 24
    half_rad = math.radians(75.0)
    rings = []
    for i in range(segs + 1):
        t = i / segs
        ang = -half_rad + t * 2.0 * half_rad
        taper = math.sin(math.pi * t) ** 0.72
        w = max(0.01, 0.55 * taper)
        z_t = max(0.005, 0.04 * taper)
        nx, ny = math.cos(ang), math.sin(ang)
        rings.append((
            bm.verts.new((nx * (2.6 + w * 0.5), ny * (2.6 + w * 0.5), z_t)),
            bm.verts.new((nx * (2.6 + w * 0.5), ny * (2.6 + w * 0.5), -z_t)),
            bm.verts.new((nx * (2.6 - w * 0.5), ny * (2.6 - w * 0.5), 0.0)),
        ))
    for i in range(segs):
        a_t, a_b, a_i = rings[i]
        b_t, b_b, b_i = rings[i + 1]
        bm.faces.new((a_t, b_t, b_b, a_b))
        bm.faces.new((a_i, b_i, b_t, a_t))
        bm.faces.new((a_b, b_b, b_i, a_i))
    bm.normal_update()
    mesh = bpy.data.meshes.new("Smear_Blade_Arc_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Smear_Blade_Arc", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.visible_shadow = False
    obj.data.materials.append(mat)
    scene_kit.link_to(obj, coll)
    return obj


def _build_billowing_ribbon(
    name: str,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a dynamic cloth ribbon trailing behind the plunging sentinel."""
    bm = bmesh.new()
    rows, cols = 12, 4
    grid = []
    for r in range(rows):
        u = r / (rows - 1)
        row = []
        w = 0.14 + 0.18 * math.sin(u * math.pi * 0.8)
        for c in range(cols):
            v = (c / (cols - 1)) - 0.5
            wave_x = 0.28 * math.sin(u * 5.2)
            wave_y = u * 1.95
            wave_z = 0.45 * u + 0.18 * math.cos(u * 4.5)
            row.append(bm.verts.new((v * w + wave_x, wave_y, wave_z)))
        grid.append(row)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bm.normal_update()
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    scene_kit.link_to(obj, coll)
    return obj


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0012_Parapet")
    col_hero = scene_kit.make_collection("CON0012_Sentinel")
    col_vfx = scene_kit.make_collection("CON0012_StormVFX")
    col_lit = scene_kit.make_collection("CON0012_CamLights")

    # Sweeping blue-grey storm sky dome
    scene_kit.setup_world_sky(
        horizon_col=(0.48, 0.58, 0.74, 1.0),
        mid_col=(0.18, 0.28, 0.48, 1.0),
        zenith_col=(0.05, 0.10, 0.22, 1.0),
        strength=1.35,
        sun_dir=(0.35, 0.82, 0.45),
        sun_col=(0.76, 0.86, 1.0, 1.0),
        sun_glow_power=16.0,
    )

    mat_sandstone = scene_kit.make_painterly_mat(
        "Mat_DarkSandstone",
        (0.025, 0.022, 0.026, 1.0),
        (0.075, 0.058, 0.052, 1.0),
        (0.16, 0.12, 0.095, 1.0),
        roughness=0.84,
        bump_strength=0.38,
        noise_scale=8.0,
    )
    mat_cliff = scene_kit.make_painterly_mat(
        "Mat_MountainCliff",
        (0.014, 0.016, 0.024, 1.0),
        (0.045, 0.050, 0.068, 1.0),
        (0.10, 0.11, 0.14, 1.0),
        roughness=0.90,
        bump_strength=0.45,
        noise_scale=5.0,
    )
    mat_cloud_light = scene_kit.make_painterly_mat(
        "Mat_StormCloud_Light",
        (0.28, 0.36, 0.50, 1.0),
        (0.55, 0.64, 0.78, 1.0),
        (0.84, 0.90, 0.98, 1.0),
        roughness=0.95,
        bump_strength=0.12,
        noise_scale=3.0,
    )
    mat_cloud_dark = scene_kit.make_painterly_mat(
        "Mat_StormCloud_Dark",
        (0.08, 0.12, 0.22, 1.0),
        (0.18, 0.25, 0.38, 1.0),
        (0.36, 0.46, 0.62, 1.0),
        roughness=0.95,
        bump_strength=0.14,
        noise_scale=2.5,
    )
    mat_ribbon = scene_kit.make_painterly_mat(
        "Mat_Sentinel_Ribbon",
        (0.18, 0.015, 0.025, 1.0),
        (0.56, 0.06, 0.05, 1.0),
        (0.88, 0.32, 0.10, 1.0),
        roughness=0.48,
    )
    mat_slash = scene_kit.make_emissive_mat("Mat_SmearSlash_Cyan", (0.76, 0.94, 1.0, 1.0), strength=20.0)
    mat_spark = scene_kit.make_emissive_mat("Mat_FallingSparks", (1.0, 0.56, 0.14, 1.0), strength=24.0)

    _build_sandstone_battlement_cliff(mat_sandstone, mat_cliff, col_env)
    _build_storm_clouds(mat_cloud_light, mat_cloud_dark, col_env)

    # Defeated sentinel (`shalya`) tumbling backward off the sandstone parapet into open storm sky
    sentinel = scene_kit.import_hero(
        "shalya",
        "Defeated_Sentinel",
        loc=(-1.2, 0.2, 1.45),
        rot_deg=(0.0, 0.0, -35.0),
        target_height=1.88,
        ground=False,
        coll=col_hero,
    )
    hero_frame = max(4, min(frames - 4, round(frames * 0.54)))

    if sentinel:
        # Snappy acrobatic backward plunge trajectory across frames
        plunge_keys = [
            (1,                    (-1.35, 0.2, 1.35),  (12.0, -14.0, -24.0)),
            (round(frames * 0.24), (-0.40, 0.5, 2.20),  (58.0, -28.0, -48.0)),
            (hero_frame,           (0.75,  0.4, 2.55),  (118.0, -34.0, -78.0)),
            (round(frames * 0.78), (2.10,  1.2, 1.35),  (172.0, -22.0, -105.0)),
            (frames,               (3.25,  2.2, -0.85), (228.0, -10.0, -135.0)),
        ]
        for f, pos, rot in plunge_keys:
            fc = max(1, min(frames, f))
            sentinel.location = pos
            sentinel.rotation_euler = Euler(tuple(math.radians(a) for a in rot), "XYZ")
            sentinel.keyframe_insert("location", frame=fc)
            sentinel.keyframe_insert("rotation_euler", frame=fc)

        # Billowing shoulder ribbons attached to tumbling sentinel
        inv_s = 1.0 / max(0.05, sentinel.scale[0])
        for idx, x_off in enumerate((-0.24, 0.24)):
            rib = _build_billowing_ribbon(f"Sentinel_Ribbon_{idx}", mat_ribbon, col_hero)
            rib.parent = sentinel
            rib.scale = (inv_s, inv_s, inv_s)
            rib.location = (x_off * inv_s, 0.1 * inv_s, 1.25 * inv_s)
            for k in range(5):
                fk = 1 + round((k / 4) * (frames - 1))
                rib.rotation_euler = Euler((math.radians(22.0 * math.sin(k * 1.6 + idx)), 0.0, math.radians(18.0 * math.cos(k * 1.4))), "XYZ")
                rib.keyframe_insert("rotation_euler", frame=fk)

    # Dislodged great bow & arrows spinning beside the plunging sentinel
    bow = scene_kit.import_mesh(
        "SM_krk_great_bow",
        "Tumbling_Great_Bow",
        loc=(-0.8, -0.1, 1.8),
        rot_deg=(15.0, 25.0, -30.0),
        target_size=1.35,
        ground=False,
        coll=col_hero,
    )
    if bow:
        scene_kit.key_transform(
            bow,
            1,
            frames,
            loc_start=(-1.1, 0.0, 1.6),
            loc_end=(4.1, 3.2, -0.6),
            rot_start_deg=(10.0, 20.0, -15.0),
            rot_end_deg=(260.0, 140.0, 80.0),
        )

    arrows = scene_kit.import_mesh(
        "BowArrow",
        "Tumbling_Arrows",
        loc=(-0.6, 0.4, 2.2),
        rot_deg=(0.0, 45.0, 10.0),
        target_size=0.95,
        ground=False,
        coll=col_hero,
    )
    if arrows:
        scene_kit.key_transform(
            arrows,
            1,
            frames,
            loc_start=(-1.3, 0.4, 1.8),
            loc_end=(2.9, 3.9, -1.2),
            rot_start_deg=(0.0, 45.0, 10.0),
            rot_end_deg=(-190.0, 220.0, -60.0),
        )

    # Snappy Sakuga smear blade arc whipping across the parapet impact zone
    slash = _build_crescent_smear_slash(mat_slash, col_vfx)
    slash.location = (-1.1, 0.2, 1.9)
    slash.scale = (0.15, 0.15, 0.15)
    slash.rotation_euler = Euler((math.radians(35.0), math.radians(-20.0), math.radians(-65.0)), "XYZ")
    slash.keyframe_insert("scale", frame=1)
    slash.keyframe_insert("rotation_euler", frame=1)
    f_slash = max(3, round(frames * 0.28))
    slash.scale = (1.15, 1.15, 1.15)
    slash.rotation_euler = Euler((math.radians(52.0), math.radians(-28.0), math.radians(15.0)), "XYZ")
    slash.keyframe_insert("scale", frame=f_slash)
    slash.keyframe_insert("rotation_euler", frame=f_slash)
    slash.scale = (0.08, 0.08, 0.08)
    slash.rotation_euler = Euler((math.radians(60.0), math.radians(-30.0), math.radians(85.0)), "XYZ")
    slash.keyframe_insert("scale", frame=min(frames, f_slash + 10))
    slash.keyframe_insert("rotation_euler", frame=min(frames, f_slash + 10))

    # Falling golden-orange sparks streaking from the parapet clash
    scene_kit.add_animated_particles(
        "Parapet_Falling_Sparks",
        count=64,
        origin_box=((-2.4, 2.2), (-0.8, 2.8), (0.8, 4.2)),
        vel_range=((0.8, 2.6), (0.4, 1.6), (-3.8, -1.2)),
        radius=0.036,
        mat=mat_spark,
        frames=frames,
        seed=909,
        streak_scale=(0.25, 0.25, 3.8),
        coll=col_vfx,
    )

    # Lighting: cool storm-sky sun rim + crisp ember spark key from parapet clash
    scene_kit.add_sun("Storm_Rim_Sun", rot_deg=(48.0, -24.0, 145.0), energy=4.5, color=(0.74, 0.86, 1.0), angle_deg=6.0, coll=col_lit)
    scene_kit.add_area_light(
        "Spark_Flash_Key",
        loc=(-2.0, -1.6, 2.6),
        target=(1.0, 1.5, 2.0),
        energy=1600.0,
        size=3.0,
        color=(1.0, 0.58, 0.20),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Storm_Sky_Bounce",
        loc=(5.5, -2.5, 4.5),
        target=(0.5, 1.2, 2.0),
        energy=1100.0,
        size=7.0,
        color=(0.45, 0.62, 0.92),
        coll=col_lit,
    )

    # Low upward cliff-edge tilt camera looking past dark parapet into vast storm sky
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0012",
        loc_start=(-0.45, -4.85, 0.05),
        loc_end=(0.35, -4.55, 0.15),
        target_start=(0.35, 0.8, 2.15),
        target_end=(1.05, 1.4, 1.85),
        lens_mm=24.0,
        frames=frames,
        roll_start_deg=-10.0,
        roll_end_deg=-15.0,
        shake_amp=0.022,
        fstop=4.0,
        coll=col_lit,
    )

    return hero_frame
