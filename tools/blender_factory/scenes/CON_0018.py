"""Bespoke Blender scene module for CON-0018: Crimson Ash Ashwatthama Reveal (S10E01).

Matches REF-0006_Dfw1Loez37-.jpg & manifest spec:
- Low-angle slow pullback reveal of the cursed warrior Ashwatthama stepping through
  glowing red embers and low ground height fog while gripping a burning weapon.
- Burned Kurukshetra wasteland with scorched ember-cracked earth, jagged volcanic rock
  crags, and silhouetted shattered chariot wreckage (`SM_krk_chariot_wreck`,
  `SM_krk_arjuna_chariot`, `SM_krk_ape_banner`).
- Animated hero (`karna`) with hovering poise, glowing crimson Mani forehead gem,
  slow billowing tattered crimson-obsidian cloak, curling crimson-violet smoke wisps,
  burning war weapon, and drifting red-orange ash/ember Niagara-style particles.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


# ---------------------------------------------------------------------------
# Procedural Shaders (Scorched Ember Earth, Cursed Armor, Burning Blade)
# ---------------------------------------------------------------------------

def _make_scorched_ember_earth_mat(name: str = "Mat_Burned_Ember_Earth") -> bpy.types.Material:
    """Charred ash terrain veined with glowing crimson-orange molten ember cracks."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.90)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 9.0
    ns.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    # Ash/charcoal albedo
    ramp_ash = nt.nodes.new("ShaderNodeValToRGB")
    ramp_ash.color_ramp.elements[0].position = 0.25
    ramp_ash.color_ramp.elements[0].color = (0.015, 0.012, 0.014, 1.0)
    ramp_ash.color_ramp.elements[1].position = 0.85
    ramp_ash.color_ramp.elements[1].color = (0.095, 0.042, 0.038, 1.0)
    nt.links.new(ns.outputs["Fac"], ramp_ash.inputs["Fac"])
    nt.links.new(ramp_ash.outputs["Color"], bsdf.inputs["Base Color"])

    # Glowing ember fissure cracks via Voronoi DISTANCE_TO_EDGE
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 3.2
    vor.inputs["Randomness"].default_value = 0.92
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    crack_ramp = nt.nodes.new("ShaderNodeValToRGB")
    crack_ramp.color_ramp.elements[0].position = 0.0
    crack_ramp.color_ramp.elements[0].color = (1.0, 0.22, 0.03, 1.0)
    crack_ramp.color_ramp.elements[1].position = 0.065
    crack_ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(vor.outputs["Distance"], crack_ramp.inputs["Fac"])

    if "Emission Color" in bsdf.inputs:
        nt.links.new(crack_ramp.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 2.2

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.45
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------------------
# Custom Geometry Builders (Crags, Billowing Cloak, Burning Weapon)
# ---------------------------------------------------------------------------

def _build_jagged_crag(
    name: str,
    loc: tuple[float, float, float],
    scale_xyz: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    seed: int,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a dark jagged volcanic rock spire framing the cursed battlefield."""
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=1.0, radius2=0.14, depth=2.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale_xyz
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    scene_kit.link_to(obj, coll)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    rng = random.Random(seed)
    for v in bm.verts:
        v.co.x += rng.uniform(-0.18, 0.18)
        v.co.y += rng.uniform(-0.18, 0.18)
        v.co.z += rng.uniform(-0.10, 0.10)
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def _build_billowing_cloak(
    cloak_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a multi-ribbed tattered cloak that billows smoothly via shape keys."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=14, y_subdivisions=20, size=1.0)
    obj = bpy.context.active_object
    obj.name = "Ashwatthama_Billowing_Cloak"
    scene_kit.link_to(obj, coll)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for v in bm.verts:
        # u in [-0.5, 0.5] across shoulders->hem; v_y in [-0.5, 0.5] top->bottom
        u = v.co.x
        t = 0.5 - v.co.y  # 0 at shoulders, 1 at hem
        width = 0.36 + 0.95 * (t ** 0.85)
        x = u * width
        y = 0.18 + 0.68 * (t ** 1.15)
        z = 1.48 - 1.42 * t
        # Tattered hem notches
        if t > 0.88:
            z += math.sin(u * 26.0) * 0.08
        v.co = Vector((x, y, z))
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.materials.append(cloak_mat)
    for p in obj.data.polygons:
        p.use_smooth = True

    # Shape-key cloth billowing motion
    obj.shape_key_add(name="Basis", from_mix=False)
    for k_idx, phase in enumerate((0.0, 2.1, 4.2)):
        sk = obj.shape_key_add(name=f"Billow_{k_idx}", from_mix=False)
        for v in sk.data:
            t = max(0.0, min(1.0, (1.48 - v.co.z) / 1.42))
            wave = math.sin(v.co.z * 4.5 + v.co.x * 3.8 + phase) * 0.24 * (t ** 1.3)
            lift = math.cos(v.co.z * 3.2 - phase) * 0.12 * (t ** 1.4)
            v.co.y += wave
            v.co.z += lift

    # Keyframe smooth cyclic cloak undulation
    key_blocks = obj.data.shape_keys.key_blocks
    for f in range(1, frames + 1, max(1, frames // 12)):
        p = (f - 1) / max(1, frames - 1)
        key_blocks["Billow_0"].value = max(0.0, math.sin(p * math.tau))
        key_blocks["Billow_1"].value = max(0.0, math.sin(p * math.tau + 2.1))
        key_blocks["Billow_2"].value = max(0.0, math.sin(p * math.tau + 4.2))
        for kb in ("Billow_0", "Billow_1", "Billow_2"):
            key_blocks[kb].keyframe_insert("value", frame=f)

    return obj


def _build_burning_weapon(
    metal_mat: bpy.types.Material,
    flame_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create Ashwatthama's cursed burning war spear/gada held diagonally."""
    root = bpy.data.objects.new("Ashwatthama_Burning_Weapon", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    # Long obsidian-gold shaft
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.022, depth=2.10, location=(0.0, 0.0, 0.0))
    shaft = bpy.context.active_object
    shaft.name = "Weapon_Shaft"
    shaft.data.materials.append(metal_mat)
    scene_kit.link_to(shaft, coll)
    shaft.parent = root

    # Glowing magma spearhead / trident prong silhouette
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.068, radius2=0.006, depth=0.44, location=(0.0, 0.0, 1.24))
    head = bpy.context.active_object
    head.name = "Weapon_Flame_Head"
    head.data.materials.append(flame_mat)
    scene_kit.link_to(head, coll)
    head.parent = root

    # Tight helical crimson fire ribbons wrapping only the spear blade
    for idx in range(2):
        offset = idx * math.pi
        curve_data = bpy.data.curves.new(f"Weapon_Fire_Ribbon_{idx}", "CURVE")
        curve_data.dimensions = "3D"
        curve_data.bevel_depth = 0.008
        spline = curve_data.splines.new("BEZIER")
        pts = 6
        spline.bezier_points.add(pts - 1)
        for p_i in range(pts):
            t = p_i / (pts - 1)
            ang = offset + t * math.pi * 2.5
            rad = 0.045 * (1.0 - 0.55 * t)
            pt = spline.bezier_points[p_i]
            pt.co = Vector((math.cos(ang) * rad, math.sin(ang) * rad, 0.98 + t * 0.48))
            pt.handle_left_type = "AUTO"
            pt.handle_right_type = "AUTO"
        rib = bpy.data.objects.new(f"Weapon_Fire_Ribbon_{idx}", curve_data)
        bpy.context.scene.collection.objects.link(rib)
        curve_data.materials.append(flame_mat)
        scene_kit.link_to(rib, coll)
        rib.parent = root

    return root


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def build(spec: dict, frames: int = 48) -> int:
    """Build CON-0018: Crimson Ash Ashwatthama Reveal."""
    col_env = scene_kit.make_collection("CON0018_Env")
    col_hero = scene_kit.make_collection("CON0018_Ashwatthama")
    col_vfx = scene_kit.make_collection("CON0018_Embers_Fog")
    col_lit = scene_kit.make_collection("CON0018_Lights_Cam")

    # Dark mythic crimson-magenta horizon & abyssal violet zenith (matching REF-0006)
    scene_kit.setup_world_sky(
        horizon_col=(0.56, 0.032, 0.055, 1.0),
        mid_col=(0.18, 0.018, 0.085, 1.0),
        zenith_col=(0.025, 0.010, 0.045, 1.0),
        strength=1.15,
        sun_dir=(0.12, 0.92, 0.24),
        sun_col=(1.0, 0.28, 0.16, 1.0),
        sun_glow_power=16.0,
    )

    mat_earth = _make_scorched_ember_earth_mat("Mat_Burned_Ember_Earth")
    mat_crag = scene_kit.make_painterly_mat(
        "Mat_Obsidian_Crag",
        (0.015, 0.010, 0.018, 1.0),
        (0.055, 0.025, 0.035, 1.0),
        (0.14, 0.045, 0.045, 1.0),
        roughness=0.86,
        bump_strength=0.48,
        noise_scale=6.5,
    )
    mat_armor = scene_kit.make_painterly_mat(
        "Mat_Cursed_Bronze_Armor",
        (0.04, 0.015, 0.02, 1.0),
        (0.18, 0.05, 0.05, 1.0),
        (0.68, 0.24, 0.12, 1.0),
        roughness=0.35,
        metallic=0.84,
        bump_strength=0.22,
    )
    mat_cloak = scene_kit.make_painterly_mat(
        "Mat_Tattered_Crimson_Cloak",
        (0.04, 0.008, 0.012, 1.0),
        (0.28, 0.022, 0.028, 1.0),
        (0.72, 0.07, 0.06, 1.0),
        roughness=0.58,
        bump_strength=0.24,
        noise_scale=10.0,
    )
    mat_flame = scene_kit.make_emissive_mat("Mat_Cursed_Crimson_Flame", (1.0, 0.22, 0.04, 1.0), strength=6.5)
    mat_ember = scene_kit.make_emissive_mat("Mat_Floating_Ash_Ember", (1.0, 0.26, 0.05, 1.0), strength=10.0)
    mat_wisp = scene_kit.make_emissive_mat("Mat_Crimson_Smoke_Wisp", (0.58, 0.04, 0.16, 1.0), strength=1.4)

    # 1. Burned Kurukshetra plain + jagged volcanic crags + shattered chariot wreckage
    scene_kit.add_terrain("Burned_Field_Terrain", size=180.0, subdivisions=68, hill_amp=1.6, seed=108, mat=mat_earth, coll=col_env)

    crag_specs = [
        ("Crag_L_Near", (-4.8, 3.2, 1.1), (1.8, 1.5, 2.2), (6, -12, 22), 11),
        ("Crag_R_Near", (5.2, 4.0, 1.3), (2.1, 1.6, 2.6), (-8, 14, -18), 12),
        ("Crag_L_Mid", (-10.5, 13.0, 2.4), (3.4, 2.8, 4.8), (10, -8, 40), 13),
        ("Crag_R_Mid", (11.2, 14.5, 2.8), (3.8, 3.0, 5.2), (-6, 10, -35), 14),
        ("Crag_Center_Back", (0.8, 22.0, 2.0), (5.5, 3.5, 4.2), (4, 0, 15), 15),
    ]
    for cname, cloc, cscale, crot, cseed in crag_specs:
        _build_jagged_crag(cname, cloc, cscale, crot, cseed, mat_crag, col_env)

    scene_kit.import_mesh(
        "SM_krk_chariot_wreck",
        "Burned_Chariot_Wreck_L",
        loc=(-6.4, 7.8, 0.0),
        rot_deg=(12.0, -18.0, 42.0),
        target_height=2.8,
        mat=mat_crag,
        coll=col_env,
    )
    scene_kit.import_mesh(
        "SM_krk_arjuna_chariot",
        "Silhouetted_Chariot_R",
        loc=(7.8, 11.2, 0.0),
        rot_deg=(-8.0, 14.0, -125.0),
        target_height=4.4,
        mat=mat_crag,
        coll=col_env,
    )
    scene_kit.import_mesh(
        "SM_krk_ape_banner",
        "Tilted_War_Standard",
        loc=(-3.6, 9.5, 0.0),
        rot_deg=(18.0, -22.0, 15.0),
        target_height=5.2,
        mat=mat_crag,
        coll=col_env,
    )

    # 2. Ashwatthama Hero Rig (hovering poise stepping forward through embers)
    hero_root = bpy.data.objects.new("Ashwatthama_Hero_Root", None)
    bpy.context.scene.collection.objects.link(hero_root)
    scene_kit.link_to(hero_root, col_hero)

    warrior = scene_kit.import_hero(
        "karna",
        "Ashwatthama_Warrior",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=1.94,
        ground=True,
        coll=col_hero,
    )
    if warrior:
        warrior.parent = hero_root

    # Glowing cursed Mani forehead gem
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.032, location=(0.0, -0.11, 1.72))
    mani = bpy.context.active_object
    mani.name = "Ashwatthama_Cursed_Mani"
    mani.data.materials.append(mat_flame)
    scene_kit.link_to(mani, col_hero)
    mani.parent = hero_root

    cloak = _build_billowing_cloak(mat_cloak, frames=frames, coll=col_hero)
    cloak.parent = hero_root

    weapon = _build_burning_weapon(mat_armor, mat_flame, col_hero)
    weapon.parent = hero_root
    weapon.location = (0.42, -0.08, 0.88)
    weapon.rotation_euler = Euler((math.radians(14.0), math.radians(-22.0), math.radians(12.0)), "XYZ")

    # Slow menacing stride forward & subtle hovering poise lift
    scene_kit.key_transform(
        hero_root,
        1,
        frames,
        loc_start=(0.0, 2.2, 0.0),
        loc_end=(0.0, 0.25, 0.14),
        rot_start_deg=(0.0, 0.0, 4.0),
        rot_end_deg=(0.0, 0.0, -3.0),
    )

    # 3. Low Curling Crimson-Violet Smoke Wisps hugging ground + Ground Height Fog + Niagara Embers
    for idx, (x0, x1, y0, y1, lift) in enumerate([
        (-2.8, -0.6, 2.8, 0.6, 0.25),
        (2.8, 0.6, 2.9, 0.7, 0.28),
        (-1.8, 1.8, 3.6, 3.2, 0.18),
    ]):
        wisp = scene_kit.add_energy_trail(
            f"Curling_Smoke_Wisp_{idx}",
            p0=(x0, y0, 0.12),
            p1=(x1, y1, 0.35),
            arc_lift=lift,
            radius=0.012,
            mat=mat_wisp,
            coll=col_vfx,
        )
        scene_kit.key_transform(
            wisp,
            1,
            frames,
            loc_start=(0.0, 0.0, 0.0),
            loc_end=(0.25 * (-1 if idx % 2 else 1), -0.45, 0.20),
        )

    # Low ground height fog hugging z = 0..2.2m
    scene_kit.add_volumetric_box(
        name="Ground_Height_Fog",
        loc=(0.0, 4.0, 1.05),
        scale=(38.0, 42.0, 2.6),
        density=0.026,
        color=(0.68, 0.12, 0.16, 1.0),
        anisotropy=0.62,
        coll=col_vfx,
    )

    # Drifting red-orange ash & embers rising from scorched battlefield
    scene_kit.add_animated_particles(
        prefix="Crimson_Ash_Ember",
        count=130,
        origin_box=((-7.5, 7.5), (-3.5, 10.5), (0.05, 1.8)),
        vel_range=((-0.45, 0.45), (-0.65, 0.25), (0.65, 1.95)),
        radius=0.014,
        mat=mat_ember,
        frames=frames,
        seed=1818,
        streak_scale=(0.8, 0.8, 2.0),
        coll=col_vfx,
    )

    # 4. Dramatic Backlit Crimson/Magenta Rim + Weapon Fire Glow + Cool Violet Fill
    scene_kit.add_sun("Crimson_Horizon_Sun", rot_deg=(76.0, 6.0, 174.0), energy=4.8, color=(1.0, 0.24, 0.14), angle_deg=5.0, coll=col_lit)
    scene_kit.add_area_light(
        "Crimson_Rim_Backlight",
        loc=(0.0, 5.2, 2.4),
        target=(0.0, 0.5, 1.2),
        energy=2200.0,
        size=4.2,
        color=(1.0, 0.18, 0.22),
        coll=col_lit,
    )
    scene_kit.add_point_light(
        "Burning_Weapon_Glow",
        loc=(0.85, 0.15, 2.05),
        energy=420.0,
        color=(1.0, 0.34, 0.08),
        radius=0.35,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Cool_Violet_Shadow_Fill",
        loc=(-4.8, -4.5, 2.2),
        target=(0.0, 0.8, 1.2),
        energy=480.0,
        size=5.0,
        color=(0.38, 0.18, 0.72),
        coll=col_lit,
    )

    # 5. Slow Low Hero Pullback Camera
    scene_kit.add_animated_camera(
        name="CON0018_LowPullback_Cam",
        loc_start=(0.15, -3.4, 0.52),
        loc_end=(-0.18, -5.2, 0.84),
        target_start=(0.0, 1.2, 1.28),
        target_end=(0.0, 0.4, 1.38),
        lens_mm=30.0,
        frames=frames,
        roll_start_deg=-1.5,
        roll_end_deg=1.5,
        shake_amp=0.008,
        fstop=2.5,
        coll=col_lit,
    )

    hero_frame = max(1, min(frames, int(round(frames * 0.65))))
    return hero_frame
