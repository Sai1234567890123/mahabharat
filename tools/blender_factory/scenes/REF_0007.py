"""Bespoke Blender scene module for REF-0007: Lotus Palace Stalk to Cosmic Solar Levitation.

Matches REF-0007_Dc1BUYGPC9V.jpg & manifest spec:
- Beat 1 (F1): Ornate carved bronze-gold Indian lotus/petal palace columns framing fierce
  hero (`hanuman`) with glowing fiery orange-amber mane aura & specular pillar catch-lights.
- Beat 2 (F2): Low-key midnight-indigo shadowy palace corridor stalk (`arjuna_bare`)
  accented with vermilion-red silk dhoti wrap & burnished gold armlets.
- Beat 3 (F3, hero_frame): Multi-armed cosmic divine form (`krishna` + 4 sculpted cosmic
  arms) levitating weightlessly in starry violet/indigo cosmos with orbiting Chakra,
  `SM_krk_gada`, `SM_krk_conch`, & `SM_krk_great_bow` before a blinding Surya sun halo.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_starfield_cosmos_mat(name: str = "Mat_Starry_Cosmos") -> bpy.types.Material:
    """Procedural midnight-indigo & starry violet cosmic backdrop shader."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.6

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.8
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    neb_ramp = nt.nodes.new("ShaderNodeValToRGB")
    neb_ramp.color_ramp.elements[0].position = 0.25
    neb_ramp.color_ramp.elements[0].color = (0.010, 0.010, 0.045, 1.0)
    neb_ramp.color_ramp.elements[1].position = 0.85
    neb_ramp.color_ramp.elements[1].color = (0.14, 0.035, 0.24, 1.0)
    nt.links.new(ns.outputs["Fac"], neb_ramp.inputs["Fac"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 34.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    star_ramp = nt.nodes.new("ShaderNodeValToRGB")
    star_ramp.color_ramp.elements[0].position = 0.0
    star_ramp.color_ramp.elements[0].color = (1.0, 0.90, 0.65, 1.0)
    star_ramp.color_ramp.elements[1].position = 0.085
    star_ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(vor.outputs["Distance"], star_ramp.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "ADD"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(neb_ramp.outputs["Color"], mix.inputs[6])
    nt.links.new(star_ramp.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def _make_solar_halo_mat(name: str = "Mat_Surya_Solar_Halo") -> bpy.types.Material:
    """Blinding radial sun-amber & molten-gold solar halo disc shader."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 18.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    vlen = nt.nodes.new("ShaderNodeVectorMath")
    vlen.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
    nt.links.new(comb.outputs["Vector"], vlen.inputs[0])

    # Radial rays
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "RADIAL"
    nt.links.new(comb.outputs["Vector"], grad.inputs["Vector"])
    mul_r = nt.nodes.new("ShaderNodeMath")
    mul_r.operation = "MULTIPLY"
    mul_r.inputs[1].default_value = 24.0 * math.tau
    cos_r = nt.nodes.new("ShaderNodeMath")
    cos_r.operation = "COSINE"
    nt.links.new(grad.outputs["Fac"], mul_r.inputs[0])
    nt.links.new(mul_r.outputs["Value"], cos_r.inputs[0])

    # Radial falloff from center
    falloff = nt.nodes.new("ShaderNodeMapRange")
    falloff.inputs["From Min"].default_value = 0.0
    falloff.inputs["From Max"].default_value = 6.5
    falloff.inputs["To Min"].default_value = 1.0
    falloff.inputs["To Max"].default_value = 0.0
    nt.links.new(vlen.outputs["Value"], falloff.inputs["Value"])

    # Combine core glow + rays
    ray_mix = nt.nodes.new("ShaderNodeMath")
    ray_mix.operation = "MULTIPLY_ADD"
    ray_mix.inputs[1].default_value = 0.22
    nt.links.new(cos_r.outputs["Value"], ray_mix.inputs[0])
    nt.links.new(falloff.outputs["Result"], ray_mix.inputs[2])

    col_ramp = nt.nodes.new("ShaderNodeValToRGB")
    col_ramp.color_ramp.elements[0].position = 0.08
    col_ramp.color_ramp.elements[0].color = (0.78, 0.22, 0.02, 1.0)
    col_ramp.color_ramp.elements[1].position = 0.85
    col_ramp.color_ramp.elements[1].color = (1.0, 0.92, 0.62, 1.0)
    nt.links.new(falloff.outputs["Result"], col_ramp.inputs["Fac"])

    clamp_a = nt.nodes.new("ShaderNodeClamp")
    nt.links.new(ray_mix.outputs["Value"], clamp_a.inputs["Value"])
    nt.links.new(clamp_a.outputs["Result"], mix_sh.inputs["Fac"])
    nt.links.new(col_ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(em.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _build_lotus_pillar(
    name: str,
    loc: tuple[float, float, float],
    height: float,
    bronze_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Sculpt an ornate Indian lotus/petal palace column with specular catch-light ridges."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    bm = bmesh.new()
    # Stepped octagonal plinth
    for z_c, rad, d in ((0.25, 0.88, 0.50), (0.65, 0.72, 0.30)):
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=8,
            radius1=rad, radius2=rad * 0.94, depth=d,
            matrix=Matrix.Translation((0.0, 0.0, z_c)),
        )

    # Fluted column shaft (16 ridges via modulated radius)
    segs = 24
    rings = 14
    shaft_base = 0.80
    shaft_top = height - 1.15
    ring_verts = []
    for r in range(rings + 1):
        u = r / rings
        z = shaft_base + u * (shaft_top - shaft_base)
        # Subtle entasis + lotus collar bulges at 0.25 and 0.78
        collar = 0.08 * math.exp(-((u - 0.25) * 12.0) ** 2) + 0.10 * math.exp(-((u - 0.78) * 14.0) ** 2)
        base_r = 0.46 - 0.06 * u + collar
        row = []
        for s in range(segs):
            ang = (s / segs) * math.tau
            flute = 0.028 * math.cos(ang * 12.0)
            rad = base_r + flute
            row.append(bm.verts.new((rad * math.cos(ang), rad * math.sin(ang), z)))
        ring_verts.append(row)

    for r in range(rings):
        for s in range(segs):
            s_next = (s + 1) % segs
            bm.faces.new((
                ring_verts[r][s],
                ring_verts[r][s_next],
                ring_verts[r + 1][s_next],
                ring_verts[r + 1][s],
            ))

    # Lotus-petal capital flare (12 sculpted upturned petals)
    cap_z = shaft_top
    for p in range(12):
        ang = (p / 12.0) * math.tau
        mat_p = (
            Matrix.Translation((math.cos(ang) * 0.52, math.sin(ang) * 0.52, cap_z + 0.32))
            @ Matrix.Rotation(ang, 4, "Z")
            @ Matrix.Rotation(math.radians(-26.0), 4, "Y")
            @ Matrix.Diagonal((0.24, 0.32, 0.68, 1.0))
        )
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.5, matrix=mat_p)

    # Heavy corbel abacus block
    bmesh.ops.create_cube(
        bm, size=1.0,
        matrix=Matrix.Translation((0.0, 0.0, height - 0.25)) @ Matrix.Diagonal((1.45, 1.45, 0.50, 1.0)),
    )

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    col_obj = bpy.data.objects.new(f"{name}_Shaft", mesh)
    bpy.context.scene.collection.objects.link(col_obj)
    scene_kit.link_to(col_obj, coll)
    col_obj.data.materials.append(bronze_mat)
    col_obj.parent = root

    # Raised burnished gold lotus-ring bands for bright specular catch-lights
    for idx, z_ring in enumerate((1.15, shaft_base + (shaft_top - shaft_base) * 0.25, shaft_top - 0.15)):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.53 if idx != 1 else 0.55,
            minor_radius=0.055,
            major_segments=28,
            minor_segments=10,
            location=(0.0, 0.0, z_ring),
        )
        band = bpy.context.active_object
        band.name = f"{name}_GoldBand_{idx}"
        scene_kit.link_to(band, coll)
        band.data.materials.append(gold_mat)
        band.parent = root

    return root


def _build_sudarshana_chakra(
    name: str,
    loc: tuple[float, float, float],
    radius: float,
    gold_mat: bpy.types.Material,
    glow_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a serrated rotating Sudarshana Chakra disc weapon."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius,
        minor_radius=radius * 0.09,
        major_segments=36,
        minor_segments=10,
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    rim = bpy.context.active_object
    rim.name = f"{name}_Rim"
    scene_kit.link_to(rim, coll)
    rim.data.materials.append(glow_mat)
    rim.parent = root

    for i in range(12):
        ang = (i / 12.0) * math.tau
        bpy.ops.mesh.primitive_cone_add(
            vertices=4,
            radius1=radius * 0.09,
            radius2=0.005,
            depth=radius * 0.34,
            location=(math.cos(ang) * radius * 1.14, 0.0, math.sin(ang) * radius * 1.14),
            rotation=(0.0, math.radians(90.0) - ang, 0.0),
        )
        tooth = bpy.context.active_object
        tooth.name = f"{name}_Blade_{i:02d}"
        scene_kit.link_to(tooth, coll)
        tooth.data.materials.append(gold_mat)
        tooth.parent = root

        if i % 2 == 0:
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=8,
                radius=radius * 0.035,
                depth=radius * 1.85,
                rotation=(0.0, ang, 0.0),
            )
            sp = bpy.context.active_object
            sp.name = f"{name}_Spoke_{i:02d}"
            scene_kit.link_to(sp, coll)
            sp.data.materials.append(gold_mat)
            sp.parent = root

    return root


def _build_cosmic_arms(
    hero_root: bpy.types.Object,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> list[bpy.types.Object]:
    """Attach 4 symmetrical sculpted golden cosmic extra arms radiating from hero's shoulders."""
    inv_s = 1.0 / max(0.05, hero_root.scale[0])
    arms: list[bpy.types.Object] = []
    arm_specs = [
        ("CosmicArm_UL", (-0.28, 0.10, 1.38), (12.0, -36.0, 10.0), -1.0),
        ("CosmicArm_UR", (0.28, 0.10, 1.38), (12.0, 36.0, -10.0), 1.0),
        ("CosmicArm_LL", (-0.25, 0.12, 1.18), (6.0, -76.0, 14.0), -1.0),
        ("CosmicArm_LR", (0.25, 0.12, 1.18), (6.0, 76.0, -14.0), 1.0),
    ]
    for a_name, loc, rot_deg, side in arm_specs:
        curve = bpy.data.curves.new(a_name, "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.055 * inv_s
        curve.bevel_resolution = 4
        sp = curve.splines.new("BEZIER")
        sp.bezier_points.add(2)
        pts = [
            Vector((0.0, 0.0, 0.0)),
            Vector((side * 0.42 * inv_s, -0.05 * inv_s, 0.22 * inv_s)),
            Vector((side * 0.78 * inv_s, -0.14 * inv_s, 0.56 * inv_s)),
        ]
        rads = [1.0, 0.78, 0.55]
        for pt, p, r in zip(sp.bezier_points, pts, rads):
            pt.co = p
            pt.radius = r
            pt.handle_left_type = "AUTO"
            pt.handle_right_type = "AUTO"
        obj = bpy.data.objects.new(a_name, curve)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        curve.materials.append(gold_mat)
        obj.parent = hero_root
        obj.location = (loc[0] * inv_s, loc[1] * inv_s, loc[2] * inv_s)
        obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
        arms.append(obj)
    return arms


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("REF0007_Env")
    col_hero = scene_kit.make_collection("REF0007_Hero")
    col_vfx = scene_kit.make_collection("REF0007_VFX")
    col_lit = scene_kit.make_collection("REF0007_Lights")

    # Midnight indigo & burnished amber sky
    scene_kit.setup_world_sky(
        horizon_col=(0.14, 0.06, 0.04, 1.0),
        mid_col=(0.028, 0.022, 0.085, 1.0),
        zenith_col=(0.008, 0.008, 0.032, 1.0),
        strength=0.65,
        sun_dir=(0.0, 0.90, 0.42),
        sun_col=(1.0, 0.72, 0.28, 1.0),
        sun_glow_power=20.0,
    )

    mat_bronze = scene_kit.make_painterly_mat(
        "Mat_Lotus_Bronze",
        (0.10, 0.055, 0.02, 1.0),
        (0.36, 0.21, 0.07, 1.0),
        (0.76, 0.52, 0.18, 1.0),
        roughness=0.28,
        metallic=0.78,
        bump_strength=0.24,
        noise_scale=12.0,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Burnished_Gold",
        (0.28, 0.16, 0.03, 1.0),
        (0.84, 0.58, 0.15, 1.0),
        (1.0, 0.90, 0.45, 1.0),
        roughness=0.18,
        metallic=0.94,
    )
    mat_vermilion = scene_kit.make_painterly_mat(
        "Mat_Vermilion_Silk",
        (0.18, 0.012, 0.015, 1.0),
        (0.62, 0.045, 0.035, 1.0),
        (0.92, 0.16, 0.08, 1.0),
        roughness=0.42,
    )
    mat_dark_stone = scene_kit.make_painterly_mat(
        "Mat_Corridor_Stone",
        (0.015, 0.014, 0.035, 1.0),
        (0.045, 0.038, 0.085, 1.0),
        (0.12, 0.085, 0.14, 1.0),
        roughness=0.52,
        bump_strength=0.28,
    )
    mat_mane = scene_kit.make_emissive_mat("Mat_Fiery_Mane", (1.0, 0.42, 0.06, 1.0), strength=14.0)
    mat_sun_glow = scene_kit.make_emissive_mat("Mat_Sun_Amber_Glow", (1.0, 0.72, 0.20, 1.0), strength=22.0)

    # -------------------------------------------------------------------------
    # Zone A (F1 & F2, x=0): Ornate Indian Lotus-Petal Palace Hall & Corridor
    # -------------------------------------------------------------------------
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=20, y_subdivisions=36, size=36.0, location=(0.0, 4.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Palace_Floor"
    scene_kit.link_to(floor, col_env)
    floor.data.materials.append(mat_dark_stone)

    # Background Dwaraka palace facade
    scene_kit.import_mesh(
        "SM_Dwaraka_palace_0",
        "Palace_Backdrop",
        loc=(0.0, 26.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=18.0,
        mat=mat_bronze,
        coll=col_env,
    )

    # Twin rows of ornate lotus-petal carved columns framing the corridor
    for py in (-2.0, 3.0, 8.0, 13.0):
        for side, px in (("L", -2.85), ("R", 2.85)):
            _build_lotus_pillar(f"Lotus_Pillar_{side}_{int(py)}", (px, py, 0.0), height=6.8, bronze_mat=mat_bronze, gold_mat=mat_gold, coll=col_env)

    # F1 Fierce Hero with glowing orange mane against golden lotus pillars (y = 3.0)
    hero_f1 = scene_kit.import_hero(
        "hanuman",
        "Hero_Mane_Pillar",
        loc=(0.0, 3.0, 0.0),
        rot_deg=(0.0, 0.0, 180.0),
        target_height=1.95,
        coll=col_hero,
    )
    if hero_f1:
        inv_s = 1.0 / max(0.05, hero_f1.scale[0])
        for m_idx in range(10):
            ang = (m_idx / 10.0) * math.tau
            bpy.ops.mesh.primitive_cone_add(
                vertices=5, radius1=0.14 * inv_s, radius2=0.01 * inv_s, depth=0.58 * inv_s,
                location=(math.cos(ang) * 0.24 * inv_s, 0.12 * inv_s, (1.58 + 0.22 * math.sin(ang)) * inv_s),
                rotation=(math.radians(22.0), math.cos(ang) * math.radians(48.0), 0.0),
            )
            mane_sp = bpy.context.active_object
            mane_sp.name = f"Mane_Flame_{m_idx:02d}"
            scene_kit.link_to(mane_sp, col_vfx)
            mane_sp.data.materials.append(mat_mane)
            mane_sp.parent = hero_f1

    # F2 Shadowy corridor stalker in red dhoti & gold armlets (y = 8.5 -> 5.8)
    hero_f2 = scene_kit.import_hero(
        "arjuna_bare",
        "Hero_Corridor_Stalk",
        loc=(0.2, 8.8, 0.0),
        rot_deg=(6.0, 0.0, 175.0),
        target_height=1.88,
        coll=col_hero,
    )
    if hero_f2:
        inv_s = 1.0 / max(0.05, hero_f2.scale[0])
        # Vermilion silk dhoti sash + gold armlet rings
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.22 * inv_s, depth=0.45 * inv_s, location=(0.0, 0.0, 0.85 * inv_s))
        dhoti = bpy.context.active_object
        dhoti.name = "Stalk_Vermilion_Dhoti"
        scene_kit.link_to(dhoti, col_hero)
        dhoti.data.materials.append(mat_vermilion)
        dhoti.parent = hero_f2

        for side_x in (-0.24, 0.24):
            bpy.ops.mesh.primitive_torus_add(
                major_radius=0.075 * inv_s, minor_radius=0.018 * inv_s,
                location=(side_x * inv_s, 0.0, 1.32 * inv_s),
                rotation=(0.0, math.radians(70.0), 0.0),
            )
            armlet = bpy.context.active_object
            armlet.name = f"Stalk_Gold_Armlet_{side_x:+.2f}"
            scene_kit.link_to(armlet, col_hero)
            armlet.data.materials.append(mat_gold)
            armlet.parent = hero_f2

        f_cut1 = max(2, round(frames * 0.24))
        f_cut2 = max(f_cut1 + 2, round(frames * 0.50))
        scene_kit.key_transform(hero_f2, f_cut1, f_cut2, loc_start=(0.2, 9.2, 0.0), loc_end=(0.0, 6.2, 0.0))

    # Zone A Lighting: warm molten gold pillar bounce (F1) + cool indigo corridor rim (F2)
    scene_kit.add_area_light("Palace_Gold_Bounce", loc=(1.6, 0.6, 2.4), target=(0.0, 3.0, 1.6), energy=1400.0, size=3.5, color=(1.0, 0.66, 0.22), coll=col_lit)
    scene_kit.add_area_light("Corridor_Indigo_Shadow", loc=(-2.2, 11.5, 4.2), target=(0.0, 7.2, 1.3), energy=1200.0, size=4.5, color=(0.24, 0.34, 0.96), coll=col_lit)

    # -------------------------------------------------------------------------
    # Zone B (F3, x=140): Multi-Armed Cosmic Levitation Before Blazing Sun Halo
    # -------------------------------------------------------------------------
    cx, cy, cz = 140.0, 0.0, 0.0
    mat_cosmos = _make_starfield_cosmos_mat("Mat_REF0007_Cosmos")
    mat_halo = _make_solar_halo_mat("Mat_REF0007_SolarHalo")

    # Starry violet-indigo cosmic dome enclosing Zone B
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=20, radius=38.0, location=(cx, cy, cz + 2.0))
    dome = bpy.context.active_object
    dome.name = "Cosmic_Starfield_Dome"
    scene_kit.link_to(dome, col_env)
    dome.data.materials.append(mat_cosmos)

    # Blazing Surya Solar Halo disc directly behind levitating hero
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64, radius=6.8, depth=0.06,
        location=(cx, cy + 4.8, cz + 2.6),
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    halo_disc = bpy.context.active_object
    halo_disc.name = "Cosmic_Solar_Halo_Disc"
    scene_kit.link_to(halo_disc, col_vfx)
    halo_disc.data.materials.append(mat_halo)

    # Rotating concentric golden halo rings behind hero
    for r_idx, (rad, thick, spd) in enumerate(((2.2, 0.045, 25.0), (3.6, 0.055, -18.0), (5.2, 0.04, 12.0))):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rad, minor_radius=thick,
            major_segments=48, minor_segments=10,
            location=(cx, cy + 2.6 + r_idx * 0.35, cz + 2.5),
            rotation=(math.radians(90.0), 0.0, 0.0),
        )
        ring = bpy.context.active_object
        ring.name = f"Solar_Halo_Ring_{r_idx}"
        scene_kit.link_to(ring, col_vfx)
        ring.data.materials.append(mat_sun_glow if r_idx == 0 else mat_gold)
        scene_kit.key_transform(ring, 1, frames, rot_start_deg=(90.0, 0.0, 0.0), rot_end_deg=(90.0, spd, 0.0))

    # Multi-armed cosmic levitating hero
    cosmic_hero = scene_kit.import_hero(
        "krishna",
        "Hero_Cosmic_Vishwaroopa",
        loc=(cx, cy, cz + 1.55),
        rot_deg=(0.0, 0.0, 180.0),
        target_height=2.05,
        ground=False,
        coll=col_hero,
    )
    if cosmic_hero:
        _build_cosmic_arms(cosmic_hero, mat_gold, col_hero)
        f_beat3 = max(1, round(frames * 0.50))
        scene_kit.key_transform(
            cosmic_hero,
            f_beat3,
            frames,
            loc_start=(cx, cy, cz + 1.35),
            loc_end=(cx, cy, cz + 1.78),
            rot_start_deg=(0.0, 0.0, 176.0),
            rot_end_deg=(0.0, 0.0, 184.0),
        )

    # Symmetrical floating Chakra, Gada, Conch, & Great Bow orbiting cosmic hero
    chakra = _build_sudarshana_chakra("Cosmic_Sudarshana_Chakra", (cx - 1.55, cy - 0.15, cz + 3.15), radius=0.52, gold_mat=mat_gold, glow_mat=mat_sun_glow, coll=col_vfx)
    scene_kit.key_transform(chakra, 1, frames, rot_start_deg=(0.0, 0.0, 0.0), rot_end_deg=(0.0, 220.0, 0.0))

    scene_kit.import_mesh("SM_krk_gada", "Cosmic_Floating_Gada", loc=(cx + 1.65, cy - 0.10, cz + 3.05), rot_deg=(12.0, -28.0, 0.0), target_height=1.25, ground=False, mat=mat_gold, coll=col_hero)
    scene_kit.import_mesh("SM_krk_conch", "Cosmic_Floating_Conch", loc=(cx - 1.45, cy - 0.25, cz + 1.85), rot_deg=(0.0, 20.0, 180.0), target_height=0.55, ground=False, mat=mat_gold, coll=col_hero)
    scene_kit.import_mesh("SM_krk_great_bow", "Cosmic_Floating_Bow", loc=(cx + 1.50, cy - 0.20, cz + 1.90), rot_deg=(10.0, 22.0, 180.0), target_height=1.45, ground=False, mat=mat_gold, coll=col_hero)

    # Orbiting golden solar embers & volumetric haze inside cosmic zone
    scene_kit.add_animated_particles(
        "Cosmic_Solar_Embers",
        count=80,
        origin_box=((cx - 5.5, cx + 5.5), (cy - 3.5, cy + 4.5), (cz + 0.2, cz + 5.2)),
        vel_range=((-0.25, 0.25), (-0.2, 0.2), (0.45, 1.35)),
        radius=0.042,
        mat=mat_sun_glow,
        frames=frames,
        seed=707,
        streak_scale=(0.8, 0.8, 1.5),
        coll=col_vfx,
    )
    scene_kit.add_volumetric_box(
        "Cosmic_Solar_Mist",
        loc=(cx, cy + 2.0, cz + 2.5),
        scale=(18.0, 16.0, 12.0),
        density=0.015,
        color=(1.0, 0.72, 0.24, 1.0),
        anisotropy=0.72,
        coll=col_vfx,
    )
    scene_kit.add_area_light("Cosmic_Sun_Backlight", loc=(cx, cy + 4.2, cz + 2.6), target=(cx, cy, cz + 2.2), energy=8500.0, size=5.5, color=(1.0, 0.78, 0.30), coll=col_lit)
    scene_kit.add_area_light("Cosmic_Violet_FrontRim", loc=(cx - 2.5, cy - 4.5, cz + 1.8), target=(cx, cy, cz + 2.2), energy=950.0, size=3.5, color=(0.56, 0.36, 1.0), coll=col_lit)

    # -------------------------------------------------------------------------
    # Multi-beat Push-in Camera (F1 Pillar Mane -> F2 Corridor Stalk -> F3 Cosmic Sun)
    # -------------------------------------------------------------------------
    cam_data = bpy.data.cameras.new("Ref0007_Cam")
    cam_data.clip_end = 400.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.8
    cam = bpy.data.objects.new("Ref0007_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    f_cut1 = max(2, round(frames * 0.24))
    f_cut2 = max(f_cut1 + 2, round(frames * 0.50))
    hero_frame = max(f_cut2 + 1, min(frames, round(frames * 0.80)))

    for f in range(1, frames + 1):
        if f <= f_cut1:
            t = (f - 1) / max(1, f_cut1 - 1)
            pos = Vector((0.0, -1.6 + 0.9 * t, 1.25))
            tgt = Vector((0.0, 3.0, 1.45))
            lens = 35.0
        elif f <= f_cut2:
            t = (f - f_cut1 - 1) / max(1, f_cut2 - f_cut1 - 1)
            pos = Vector((-0.4 + 0.4 * t, 1.8 + 1.1 * t, 1.15))
            tgt = Vector((0.0, 7.6 - 1.2 * t, 1.25))
            lens = 32.0
        else:
            t = (f - f_cut2 - 1) / max(1, frames - f_cut2 - 1)
            pos = Vector((cx, cy - 7.8 + 1.8 * t, cz + 1.75 + 0.35 * t))
            tgt = Vector((cx, cy + 0.8, cz + 2.55))
            lens = 28.0

        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        cam_data.dof.focus_distance = max(1.0, (tgt - pos).length)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.keyframe_insert("lens", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return hero_frame
