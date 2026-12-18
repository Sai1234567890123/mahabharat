"""REF-0002: High-altitude diagonal freefall plunge & plasma grapple.

Matches work/contact_sheets/REF-0002_Dd1uP50Pp18.jpg:
- Extreme chiaroscuro pitch-black storm sky vs blazing incandescent orange-amber
  plasma core, fiery diagonal re-entry trails, and electric cyan sparks/rim.
- Armored titan & spiked beast-tail silhouette locked in diagonal freefall
  slash across the frame, plunging above dark layered storm clouds.
- Dutch-tilted tumbling freefall tracking camera with impact vibration.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


def _build_beast_grapple_silhouette(
    name: str,
    mat_armor: bpy.types.Material,
    mat_glow: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build an articulated dark spiked kaiju/colossus shoulder & whip-tail silhouette."""
    root = bpy.data.objects.new(name, None)
    root.empty_display_type = "PLAIN_AXES"
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bm = bmesh.new()
    segs = 18
    for i in range(segs):
        t = i / (segs - 1)
        x = -0.25 + t * 3.6
        y = 0.35 + math.sin(t * math.pi * 1.35) * 0.65
        z = 0.55 - t * 2.5 + math.cos(t * math.pi * 1.1) * 0.40
        r = 0.40 * (1.0 - 0.70 * t) + 0.08
        offset = Vector((x, y, z))
        res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        for v in res["verts"]:
            v.co.x *= 1.3
            v.co.y *= 0.85
            v.co += offset
        spike = bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=5,
            radius1=r * 0.45,
            radius2=0.015,
            depth=r * 1.9,
        )
        for v in spike["verts"]:
            v.co.y += r * 0.55
            v.co.z += r * 0.8
            v.co += offset

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    tail_obj = bpy.data.objects.new(f"{name}_Body", mesh)
    bpy.context.scene.collection.objects.link(tail_obj)
    scene_kit.link_to(tail_obj, coll)
    tail_obj.parent = root
    tail_obj.data.materials.append(mat_armor)

    for idx, pos in enumerate(((-0.1, 0.25, 0.35), (0.4, 0.42, 0.05), (0.95, 0.52, -0.35))):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.11 - idx * 0.02, location=pos)
        vent = bpy.context.active_object
        vent.name = f"{name}_Vent_{idx}"
        vent.parent = root
        vent.data.materials.append(mat_glow)
        scene_kit.link_to(vent, coll)

    return root


def _build_storm_cloud_deck(coll: bpy.types.Collection, seed: int = 12) -> list[bpy.types.Object]:
    """Create dark turbulent storm cloud banks far below the high-altitude plunge."""
    rng = random.Random(seed)
    cloud_mat = scene_kit.make_painterly_mat(
        "Mat_StormCloud_Dark",
        dark_col=(0.004, 0.006, 0.014, 1.0),
        mid_col=(0.015, 0.020, 0.038, 1.0),
        bright_col=(0.12, 0.055, 0.020, 1.0),
        roughness=0.92,
        metallic=0.0,
        bump_strength=0.45,
        noise_scale=2.4,
    )
    clouds: list[bpy.types.Object] = []
    for i in range(10):
        cx = rng.uniform(-16.0, 16.0)
        cy = rng.uniform(3.0, 22.0)
        cz = -10.5 - i * 1.4 + rng.uniform(-0.8, 0.8)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rng.uniform(4.5, 7.5), location=(cx, cy, cz))
        c = bpy.context.active_object
        c.name = f"StormCloud_{i:02d}"
        c.scale = (rng.uniform(1.4, 2.2), rng.uniform(1.0, 1.6), rng.uniform(0.35, 0.55))
        bpy.ops.object.shade_smooth()
        bm = bmesh.new()
        bm.from_mesh(c.data)
        ox, oy = rng.uniform(0, 50), rng.uniform(0, 50)
        for v in bm.verts:
            disp = 1.0 + 0.28 * math.sin((v.co.x + ox) * 0.9) * math.cos((v.co.y + oy) * 0.9)
            v.co.x *= disp
            v.co.y *= disp
            v.co.z *= 1.0 + 0.35 * math.sin((v.co.x - v.co.y + ox) * 1.1)
        bm.normal_update()
        bm.to_mesh(c.data)
        bm.free()
        c.data.materials.append(cloud_mat)
        scene_kit.link_to(c, coll)
        clouds.append(c)
    return clouds


def build(spec: dict, frames: int = 48) -> int:
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.35

    env_coll = scene_kit.make_collection("ENV_ChiaroscuroSky")
    hero_coll = scene_kit.make_collection("HERO_FreefallGrapple")
    vfx_coll = scene_kit.make_collection("VFX_PlasmaAndSparks")
    cam_coll = scene_kit.make_collection("CAM_And_Lights")

    # Pitch-black chiaroscuro sky
    scene_kit.setup_world_sky(
        horizon_col=(0.010, 0.004, 0.002, 1.0),
        mid_col=(0.002, 0.003, 0.008, 1.0),
        zenith_col=(0.0, 0.0, 0.002, 1.0),
        strength=0.14,
        sun_dir=(-0.4, 0.6, 0.65),
        sun_col=(1.0, 0.32, 0.04, 1.0),
        sun_glow_power=22.0,
    )

    # Subtle localized thermal haze around cloud tops (keeps upper sky obsidian-black)
    scene_kit.add_volumetric_box(
        name="Thermal_CloudHaze_Vol",
        loc=(0.0, 6.0, -9.0),
        scale=(36.0, 26.0, 14.0),
        density=0.0035,
        color=(1.0, 0.42, 0.10, 1.0),
        anisotropy=0.68,
        coll=env_coll,
    )

    # Storm cloud deck rushing upward relative to falling heroes
    clouds = _build_storm_cloud_deck(env_coll, seed=7)
    for idx, cld in enumerate(clouds):
        z0 = cld.location.z
        scene_kit.key_transform(
            cld,
            1,
            frames,
            loc_start=(cld.location.x, cld.location.y, z0),
            loc_end=(cld.location.x - 1.5, cld.location.y, z0 + 6.5 + (idx % 3) * 1.2),
        )

    # Materials
    mat_obsidian_armor = scene_kit.make_painterly_mat(
        "Mat_Obsidian_Armor",
        dark_col=(0.012, 0.015, 0.022, 1.0),
        mid_col=(0.05, 0.06, 0.08, 1.0),
        bright_col=(0.24, 0.22, 0.20, 1.0),
        roughness=0.26,
        metallic=0.90,
        bump_strength=0.18,
        noise_scale=12.0,
    )
    mat_plasma_orange = scene_kit.make_emissive_mat("Mat_Plasma_Orange", (1.0, 0.34, 0.03, 1.0), strength=10.0)
    mat_plasma_core = scene_kit.make_emissive_mat("Mat_Plasma_Core", (1.0, 0.78, 0.32, 1.0), strength=16.0)
    mat_plasma_red = scene_kit.make_emissive_mat("Mat_Molten_Red", (0.95, 0.10, 0.01, 1.0), strength=8.0)
    mat_spark_cyan = scene_kit.make_emissive_mat("Mat_Spark_Cyan", (0.14, 0.82, 1.0, 1.0), strength=18.0)
    mat_spark_orange = scene_kit.make_emissive_mat("Mat_Spark_Orange", (1.0, 0.45, 0.05, 1.0), strength=18.0)

    # Plunging grapple assembly parented to a shared plunge root
    grapple_root = bpy.data.objects.new("Grapple_Plunge_Root", None)
    bpy.context.scene.collection.objects.link(grapple_root)
    scene_kit.link_to(grapple_root, hero_coll)

    # Armored warrior/titan silhouette (Karna) in diagonal freefall slash
    hero = scene_kit.import_hero(
        "karna",
        "Titan_Warrior",
        loc=(-0.45, -0.25, 0.25),
        rot_deg=(54.0, -34.0, -24.0),
        target_height=3.6,
        ground=False,
        coll=hero_coll,
    )
    if hero:
        hero.parent = grapple_root
        for o in hero.children_recursive:
            if o.type == "MESH" and o.data:
                for m in o.data.materials:
                    if m and m.use_nodes:
                        bsdf = m.node_tree.nodes.get("Principled BSDF")
                        if bsdf and "Roughness" in bsdf.inputs:
                            bsdf.inputs["Roughness"].default_value = min(0.35, bsdf.inputs["Roughness"].default_value)

    # Spiked grappling Kaiju / demon-beast whip silhouette behind hero
    beast = _build_beast_grapple_silhouette("Kaiju_Grapple", mat_obsidian_armor, mat_plasma_orange, hero_coll)
    beast.parent = grapple_root
    beast.location = (0.35, 0.55, -0.15)
    scene_kit.key_transform(
        beast,
        1,
        frames,
        rot_start_deg=(-12.0, 8.0, 15.0),
        rot_end_deg=(6.0, -10.0, 32.0),
    )

    # Incandescent chest/impact plasma core + thin outer corona ring
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.26, location=(-0.10, -0.15, 0.35))
    core = bpy.context.active_object
    core.name = "Plasma_Core_Center"
    core.parent = grapple_root
    core.data.materials.append(mat_plasma_core)
    scene_kit.link_to(core, vfx_coll)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.72,
        minor_radius=0.032,
        location=(-0.10, -0.12, 0.35),
        rotation=(math.radians(52), math.radians(-28), 0),
    )
    corona = bpy.context.active_object
    corona.name = "Plasma_Corona_Ring"
    corona.parent = grapple_root
    corona.data.materials.append(mat_plasma_orange)
    scene_kit.link_to(corona, vfx_coll)
    scene_kit.key_transform(
        corona,
        1,
        frames,
        rot_start_deg=(52.0, -28.0, 0.0),
        rot_end_deg=(52.0, -28.0, 180.0),
    )

    scene_kit.key_transform(
        grapple_root,
        1,
        frames,
        loc_start=(-1.1, 0.4, 1.8),
        loc_end=(1.0, -0.3, -1.4),
        rot_start_deg=(-6.0, -10.0, -6.0),
        rot_end_deg=(8.0, 6.0, 10.0),
    )

    # Sleek diagonal fire/energy trails behind the grappling pair (Y >= 1.5 so hero silhouette reads cleanly)
    trail_specs = [
        ("FireCol_Main", (-1.4, 3.2, 11.0), (1.2, 2.2, -9.0), 0.4, 0.16, mat_plasma_orange),
        ("FireCol_Core", (-1.35, 3.0, 11.0), (1.15, 2.0, -9.0), 0.3, 0.055, mat_plasma_core),
        ("FireTrail_WhipA", (-4.8, 1.8, 6.8), (3.8, 1.6, -5.2), 1.4, 0.065, mat_plasma_orange),
        ("FireTrail_WhipB", (-5.2, 2.2, 5.2), (4.2, 1.4, -5.8), -1.1, 0.052, mat_plasma_red),
        ("FireTrail_SlashC", (-3.2, 1.4, 6.2), (2.8, 1.8, -4.4), 0.7, 0.036, mat_plasma_core),
        ("CyanPlasma_Arc", (-3.6, 1.1, 4.4), (2.2, 1.6, -3.2), -0.6, 0.028, mat_spark_cyan),
    ]
    for tname, p0, p1, lift, rad, mat in trail_specs:
        tr = scene_kit.add_energy_trail(tname, p0, p1, arc_lift=lift, radius=rad, mat=mat, coll=vfx_coll)
        scene_kit.key_transform(tr, 1, frames, loc_start=(-0.5, 0.0, 1.0), loc_end=(0.7, 0.0, -1.0))

    # High-velocity cyan + orange spark streaks shooting upward-left past the plunging heroes
    # Centered so peak density crosses the frame around hero_frame (t ~ 0.5)
    scene_kit.add_animated_particles(
        prefix="Spark_Orange",
        count=72,
        origin_box=((-1.5, 6.5), (-3.0, 2.5), (-14.0, -3.0)),
        vel_range=((-5.5, -2.5), (-0.8, 0.8), (7.5, 13.5)),
        radius=0.022,
        mat=mat_spark_orange,
        frames=frames,
        seed=101,
        streak_scale=(0.24, 0.24, 5.4),
        coll=vfx_coll,
    )
    scene_kit.add_animated_particles(
        prefix="Spark_Cyan",
        count=54,
        origin_box=((-1.0, 6.0), (-2.8, 2.2), (-13.5, -2.5)),
        vel_range=((-5.0, -2.0), (-0.8, 0.8), (8.0, 14.5)),
        radius=0.019,
        mat=mat_spark_cyan,
        frames=frames,
        seed=202,
        streak_scale=(0.22, 0.22, 4.8),
        coll=vfx_coll,
    )

    # Chiaroscuro lighting: intense fiery orange key + plasma core + crisp cyan rim
    key_fire = scene_kit.add_area_light(
        "Key_FirePlunge",
        loc=(4.5, -3.5, 2.6),
        target=(0.0, 0.0, 0.2),
        energy=1800.0,
        size=3.2,
        color=(1.0, 0.36, 0.04),
        coll=cam_coll,
    )
    scene_kit.key_transform(key_fire, 1, frames, loc_start=(3.8, -3.5, 4.0), loc_end=(5.0, -3.5, 0.6))

    rim_cyan = scene_kit.add_area_light(
        "Rim_ElectricCyan",
        loc=(-4.5, 2.6, 3.2),
        target=(0.0, 0.0, 0.0),
        energy=1400.0,
        size=2.6,
        color=(0.10, 0.72, 1.0),
        coll=cam_coll,
    )
    scene_kit.key_transform(rim_cyan, 1, frames, loc_start=(-5.0, 2.6, 4.4), loc_end=(-3.6, 2.6, 1.0))

    core_pt = scene_kit.add_point_light(
        "Core_Plasma_Light",
        loc=(-0.15, -0.55, 0.38),
        energy=650.0,
        color=(1.0, 0.48, 0.08),
        radius=0.4,
        coll=cam_coll,
    )
    core_pt.parent = grapple_root

    scene_kit.add_point_light(
        "Cloud_Thermal_Underglow",
        loc=(0.5, 4.5, -7.5),
        energy=2200.0,
        color=(1.0, 0.30, 0.03),
        radius=2.2,
        coll=cam_coll,
    )

    # Dutch-tilted tumbling freefall camera with impact vibration
    scene_kit.add_animated_camera(
        name="Hero_Cam",
        loc_start=(-3.6, -8.4, 0.6),
        loc_end=(-1.8, -7.0, -2.0),
        target_start=(-0.5, 0.0, 0.9),
        target_end=(0.5, -0.1, -0.8),
        lens_mm=24.0,
        frames=frames,
        roll_start_deg=-26.0,
        roll_end_deg=-12.0,
        shake_amp=0.14,
        fstop=2.8,
        coll=cam_coll,
    )

    return max(1, min(frames, round(frames * 0.52)))
