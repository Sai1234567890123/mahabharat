"""Bespoke Blender scene module for CON-0041: Divyastra Ground Shockwave Pulse (EP01 / Forest).

Matches work/contact_sheets/REF-0014_DfhVg4GBH4I.jpg & manifest spec:
- Wide 20mm low-horizon camera skimming just above dense tall grass blades toward a hero
  (`arjuna`) invoking a luminous Divyastra with `SM_krk_great_bow` & `BowArrow` beneath dark
  gnarled twilight trees (`SM_Vrindavan_banyan`).
- Rhythmic expanding horizontal shockwave torus rings skimming low over the tall grass
  (z = 0.22m .. 0.95m) from radius 0.9m out to 15.5m, with dynamic synced point lights
  riding each wave front to cast neon magenta, electric-violet, and cyan rim bounce
  across the curved grass tips, hero armor, and gnarled banyan roots.
- Twilight indigo-plum volumetric ground mist and rising Astra spark motes.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


def _build_tall_grass_scatter(
    count: int,
    grass_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Create dense curved tall grass blade tufts scattered across the low horizon."""
    bm = bmesh.new()
    # Build a 3-blade curved clump mesh so each instance reads richly at 20mm grass height
    blade_offsets = [
        (0.0, 0.0, 0.0, 0.72),
        (-0.07, 0.04, 115.0, 0.58),
        (0.06, -0.05, -125.0, 0.64),
    ]
    for bx, by, yaw_deg, height in blade_offsets:
        yaw = math.radians(yaw_deg)
        cy, sy = math.cos(yaw), math.sin(yaw)
        segs = 5
        rows = []
        for s in range(segs + 1):
            t = s / segs
            w = 0.026 * (1.0 - 0.88 * t)
            bend = 0.22 * (t ** 1.8)
            z = t * height
            lx0, ly0 = -w, bend
            lx1, ly1 = w, bend
            p0 = Vector((bx + lx0 * cy - ly0 * sy, by + lx0 * sy + ly0 * cy, z))
            p1 = Vector((bx + lx1 * cy - ly1 * sy, by + lx1 * sy + ly1 * cy, z))
            rows.append((bm.verts.new(p0), bm.verts.new(p1)))
        for s in range(segs):
            v00, v01 = rows[s]
            v10, v11 = rows[s + 1]
            bm.faces.new((v00, v01, v11, v10))

    bm.normal_update()
    mesh = bpy.data.meshes.new("TallGrass_Clump_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(grass_mat)

    rng = random.Random(4101)
    for i in range(count):
        # Bias denser grass between camera (y = -13) and hero clearing (y = 2)
        gx = rng.uniform(-14.0, 14.0)
        gy = rng.uniform(-13.2, 8.5)
        if math.hypot(gx, gy + 0.5) < 1.1:
            continue
        gz = 0.35 * math.exp(-(gx * gx + gy * gy) / 26.0) - 0.04
        obj = bpy.data.objects.new(f"TallGrass_{i:03d}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.location = (gx, gy, gz)
        obj.rotation_euler = Euler(
            (rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22), rng.uniform(0.0, math.tau)),
            "XYZ",
        )
        sc_xy = rng.uniform(0.85, 1.55)
        sc_z = rng.uniform(0.75, 1.35)
        obj.scale = (sc_xy, sc_xy, sc_z)


def _add_shockwave_ring(
    name: str,
    color: tuple[float, float, float, float],
    strength: float,
    light_energy: float,
    minor_radius: float,
    radius_keys: list[tuple[float, float, float]],
    frames: int,
    coll_vfx: bpy.types.Collection,
    coll_lit: bpy.types.Collection,
) -> None:
    """Create a horizontal expanding shockwave torus ring with synced grass-bounce lights."""
    mat = scene_kit.make_emissive_mat(f"Mat_{name}", color, strength=strength)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.0,
        minor_radius=minor_radius,
        major_segments=80,
        minor_segments=12,
        location=(0.0, 0.0, radius_keys[0][1]),
    )
    ring = bpy.context.active_object
    ring.name = name
    ring.visible_shadow = False
    ring.data.materials.append(mat)
    scene_kit.link_to(ring, coll_vfx)

    # Dual bounce lights riding the front & flank arc of the expanding wave to illuminate grass tips
    pt_front = scene_kit.add_point_light(
        f"{name}_FrontBounce",
        loc=(0.0, -radius_keys[0][2], radius_keys[0][1] + 0.35),
        energy=light_energy,
        color=color[:3],
        radius=1.6,
        coll=coll_lit,
    )
    pt_core = scene_kit.add_point_light(
        f"{name}_CoreBounce",
        loc=(0.0, -0.6, radius_keys[0][1] + 0.8),
        energy=light_energy * 0.75,
        color=color[:3],
        radius=1.4,
        coll=coll_lit,
    )

    for t_norm, z_val, r_val in radius_keys:
        f = max(1, min(frames, 1 + round(t_norm * (frames - 1))))
        ring.location = (0.0, 0.0, z_val)
        ring.scale = (r_val, r_val, 0.65)
        ring.keyframe_insert("location", frame=f)
        ring.keyframe_insert("scale", frame=f)

        pt_front.location = (0.0, -max(1.2, r_val * 0.85), z_val + 0.40)
        pt_front.keyframe_insert("location", frame=f)
        pt_core.location = (0.0, -0.65, z_val + 0.85)
        pt_core.keyframe_insert("location", frame=f)


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.75

    col_env = scene_kit.make_collection("CON0041_TwilightForest")
    col_hero = scene_kit.make_collection("CON0041_AstraHero")
    col_vfx = scene_kit.make_collection("CON0041_Shockwaves")
    col_lit = scene_kit.make_collection("CON0041_LightsCam")

    # Deep twilight indigo-violet & crimson-plum sky matching REF-0014
    scene_kit.setup_world_sky(
        horizon_col=(0.16, 0.025, 0.095, 1.0),
        mid_col=(0.042, 0.015, 0.095, 1.0),
        zenith_col=(0.006, 0.005, 0.024, 1.0),
        strength=0.22,
    )

    mat_bark = scene_kit.make_painterly_mat(
        "Mat_CON0041_Bark",
        (0.008, 0.007, 0.014, 1.0),
        (0.026, 0.022, 0.036, 1.0),
        (0.072, 0.056, 0.088, 1.0),
        roughness=0.44,
        metallic=0.06,
        bump_strength=0.45,
        noise_scale=9.5,
    )
    mat_grass = scene_kit.make_painterly_mat(
        "Mat_CON0041_Grass",
        (0.010, 0.016, 0.024, 1.0),
        (0.028, 0.042, 0.056, 1.0),
        (0.075, 0.085, 0.110, 1.0),
        roughness=0.38,
        metallic=0.05,
        bump_strength=0.26,
        noise_scale=14.0,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_CON0041_BowGold",
        (0.18, 0.10, 0.03, 1.0),
        (0.65, 0.44, 0.14, 1.0),
        (1.0, 0.85, 0.42, 1.0),
        roughness=0.28,
        metallic=0.88,
    )
    mat_astra_cyan = scene_kit.make_emissive_mat("Mat_CON0041_AstraCyan", (0.28, 0.92, 1.0, 1.0), strength=6.0)
    mat_astra_magenta = scene_kit.make_emissive_mat("Mat_CON0041_AstraMagenta", (1.0, 0.18, 0.56, 1.0), strength=8.0)

    # Undulating twilight clearing mound + dense tall grass scatter
    terrain = scene_kit.add_terrain(
        "CON0041_ClearingTerrain",
        size=150.0,
        subdivisions=68,
        hill_amp=0.65,
        seed=41,
        mat=mat_grass,
        coll=col_env,
    )
    for v in terrain.data.vertices:
        d2 = v.co.x * v.co.x + v.co.y * v.co.y
        v.co.z += 0.40 * math.exp(-d2 / 24.0)
    terrain.data.update()
    _build_tall_grass_scatter(850, mat_grass, col_env)

    # Central ancient banyan tree + flanking dark forest trees framing wide horizon
    banyan = scene_kit.import_mesh(
        "SM_Vrindavan_banyan",
        "Astra_Sacred_Banyan",
        loc=(0.4, 2.2, 0.25),
        rot_deg=(0.0, 0.0, 16.0),
        target_height=12.5,
        ground=True,
        mat=mat_bark,
        coll=col_env,
    )
    if banyan:
        for o in banyan.children_recursive:
            if o.type == "MESH" and o.data:
                for p in o.data.polygons:
                    p.use_smooth = True

    for idx, (tx, ty, yaw, th) in enumerate((
        (-13.5, 9.5, 42.0, 13.0),
        (14.0, 10.5, -55.0, 13.8),
        (-18.5, -2.5, 105.0, 11.5),
        (18.0, -1.5, -95.0, 12.0),
        (-7.5, 19.0, 160.0, 14.5),
        (9.0, 21.0, -140.0, 14.5),
    )):
        dt = scene_kit.import_mesh(
            "SM_Vrindavan_banyan",
            f"Twilight_Tree_{idx:02d}",
            loc=(tx, ty, -0.1),
            rot_deg=(0.0, 0.0, yaw),
            target_height=th,
            ground=True,
            mat=mat_bark,
            coll=col_env,
        )
        if dt:
            for o in dt.children_recursive:
                if o.type == "MESH" and o.data:
                    for p in o.data.polygons:
                        p.use_smooth = True

    # Hero invoking Astra beneath the banyan canopy
    hero = scene_kit.import_hero(
        "arjuna",
        "Hero_Arjuna_Invoker",
        loc=(-0.45, -0.65, 0.35),
        rot_deg=(0.0, 0.0, -12.0),
        target_height=1.82,
        ground=True,
        coll=col_hero,
    )
    if hero:
        scene_kit.key_transform(
            hero,
            1,
            frames,
            loc_start=(-0.45, -0.65, 0.35),
            loc_end=(-0.45, -0.65, 0.45),
            rot_start_deg=(4.0, 0.0, -16.0),
            rot_end_deg=(-3.0, 0.0, -8.0),
        )

    # Great Bow & Astra Arrow Cluster planted/raised beside hero as sacred ritual focus
    bow = scene_kit.import_mesh(
        "SM_krk_great_bow",
        "Divyastra_GreatBow",
        loc=(0.42, -0.82, 0.42),
        rot_deg=(78.0, 0.0, -25.0),
        target_size=1.85,
        ground=True,
        mat=mat_gold,
        coll=col_hero,
    )
    if bow:
        scene_kit.key_transform(
            bow,
            1,
            frames,
            loc_start=(0.42, -0.82, 0.42),
            loc_end=(0.42, -0.82, 0.55),
            rot_start_deg=(78.0, 0.0, -25.0),
            rot_end_deg=(74.0, 4.0, -18.0),
        )

    scene_kit.import_mesh(
        "BowArrow",
        "Astra_Charged_Arrow",
        loc=(0.35, -0.92, 1.25),
        rot_deg=(0.0, -18.0, -90.0),
        target_size=0.95,
        ground=False,
        mat=mat_astra_cyan,
        coll=col_hero,
    )
    scene_kit.import_mesh(
        "SM_krk_arrow_cluster",
        "Astra_Quiver_Cluster",
        loc=(-1.05, -0.45, 0.35),
        rot_deg=(12.0, 6.0, 28.0),
        target_size=1.05,
        ground=True,
        mat=mat_gold,
        coll=col_hero,
    )

    # Expanding luminous horizontal shockwave rings skimming low over the tall grass
    _add_shockwave_ring(
        "Shockwave_Crimson_Skim",
        color=(1.0, 0.14, 0.36, 1.0),
        strength=12.0,
        light_energy=300.0,
        minor_radius=0.036,
        radius_keys=[
            (0.00, 0.45, 0.90),
            (0.45, 0.36, 6.20),
            (1.00, 0.28, 15.20),
        ],
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )
    _add_shockwave_ring(
        "Shockwave_Cyan_GroundPulse",
        color=(0.22, 0.92, 1.0, 1.0),
        strength=13.0,
        light_energy=340.0,
        minor_radius=0.032,
        radius_keys=[
            (0.00, 0.58, 3.80),
            (0.42, 0.42, 11.40),
            (0.48, 0.72, 1.00),
            (1.00, 0.34, 8.80),
        ],
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )
    _add_shockwave_ring(
        "Shockwave_Violet_CanopyRise",
        color=(0.58, 0.16, 1.0, 1.0),
        strength=11.5,
        light_energy=280.0,
        minor_radius=0.038,
        radius_keys=[
            (0.00, 0.95, 1.40),
            (0.50, 2.80, 4.80),
            (1.00, 5.40, 7.20),
        ],
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )
    _add_shockwave_ring(
        "Shockwave_Coral_OuterWave",
        color=(1.0, 0.28, 0.62, 1.0),
        strength=10.5,
        light_energy=240.0,
        minor_radius=0.030,
        radius_keys=[
            (0.00, 0.32, 7.60),
            (0.36, 0.26, 14.80),
            (0.42, 0.62, 1.15),
            (1.00, 0.30, 11.80),
        ],
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )

    # Astra invocation core glow & upward-spiraling sparks around hero
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.14, location=(0.20, -0.88, 1.40))
    core = bpy.context.active_object
    core.name = "Astra_Core_Orb"
    core.data.materials.append(mat_astra_cyan)
    scene_kit.link_to(core, col_vfx)

    scene_kit.add_animated_particles(
        "Astra_Grass_Sparks",
        count=54,
        origin_box=((-5.5, 5.5), (-5.5, 4.0), (0.2, 4.2)),
        vel_range=((-0.45, 0.45), (-0.45, 0.45), (0.4, 1.4)),
        radius=0.022,
        mat=mat_astra_magenta,
        frames=frames,
        seed=4141,
        streak_scale=(0.6, 0.6, 2.2),
        coll=col_vfx,
    )

    # Volumetric twilight mist hugging the grass horizon
    scene_kit.add_volumetric_box(
        "CON0041_TwilightMist",
        loc=(0.0, 0.0, 4.2),
        scale=(42.0, 42.0, 12.0),
        density=0.0046,
        color=(0.40, 0.20, 0.56, 1.0),
        anisotropy=0.66,
        coll=col_vfx,
    )

    # Cool twilight moonlight rim on canopy & hero shoulders
    scene_kit.add_sun("CON0041_MoonRim", rot_deg=(68.0, 0.0, 172.0), energy=0.72, color=(0.45, 0.42, 0.95), angle_deg=9.0, coll=col_lit)
    scene_kit.add_point_light("Hero_Astra_FaceGlow", loc=(0.1, -1.35, 1.45), energy=220.0, color=(0.35, 0.90, 1.0), radius=0.45, coll=col_lit)

    # Wide 20mm low-horizon camera skimming right across tall grass tips
    scene_kit.add_animated_camera(
        "Cam_CON0041",
        loc_start=(-1.6, -13.6, 0.54),
        loc_end=(0.9, -9.8, 0.72),
        target_start=(0.0, 0.0, 2.15),
        target_end=(0.0, 0.0, 2.40),
        lens_mm=20.0,
        frames=frames,
        fstop=2.8,
        coll=col_lit,
    )

    return max(1, round(frames * 0.52))
