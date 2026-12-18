"""Bespoke scene module for CON-0026: Curse Crack Propagation on Stone (S2E14 — Sabha Floor).

Matches REF-0009_Dcvw9xGz6lh.jpg (Row 5 cols 5-9) & manifest spec:
- Steep 60-degree static overhead danger reveal looking down across pale carved sandstone
  Sabha floor tiles beneath standing feet (`krishna` + `arjuna`).
- Procedural multi-octave spiderwebbing crack-mask shader (`Mat_Sabha_Curse_Sandstone`)
  animating pitch-black jagged fissures racing outward from beneath the standing feet
  across the warm sandstone slabs, accompanied by subtle dusty shadow wisps & dark
  atmospheric dread creeping over idyllic warmth.
- Peripheral architectural Sabha floor anchors: `SM_Dwaraka_palace_0` column pedestals,
  `Urli` lotus bowls, and `SM_krk_conch` resting on a cracked tile corner.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_spiderweb_crack_sandstone_mat(
    frames: int,
    crack_origin: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> bpy.types.Material:
    """Pale Sabha sandstone tiles with animated spiderwebbing dark curse fissures racing outward."""
    m = bpy.data.materials.new("Mat_Sabha_Curse_Sandstone")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Warm pale sandstone grain
    ns_stone = nt.nodes.new("ShaderNodeTexNoise")
    ns_stone.inputs["Scale"].default_value = 5.5
    ns_stone.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns_stone.inputs["Vector"])

    stone_ramp = nt.nodes.new("ShaderNodeValToRGB")
    stone_ramp.color_ramp.elements[0].position = 0.25
    stone_ramp.color_ramp.elements[0].color = (0.38, 0.30, 0.21, 1.0)
    stone_ramp.color_ramp.elements[1].position = 0.85
    stone_ramp.color_ramp.elements[1].color = (0.72, 0.62, 0.46, 1.0)
    nt.links.new(ns_stone.outputs["Fac"], stone_ramp.inputs["Fac"])

    # Warp coordinates with organic noise so Voronoi edges look like spiderwebbing cracks
    ns_warp = nt.nodes.new("ShaderNodeTexNoise")
    ns_warp.inputs["Scale"].default_value = 1.8
    ns_warp.inputs["Detail"].default_value = 5.0
    ns_warp.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns_warp.inputs["Vector"])

    mix_vec = nt.nodes.new("ShaderNodeMix")
    mix_vec.data_type = "VECTOR"
    mix_vec.inputs["Factor"].default_value = 0.32
    nt.links.new(tc.outputs["Object"], mix_vec.inputs[4])
    nt.links.new(ns_warp.outputs["Color"], mix_vec.inputs[5])

    # Primary jagged major cracks + secondary fine web cracks
    vor_major = nt.nodes.new("ShaderNodeTexVoronoi")
    vor_major.feature = "DISTANCE_TO_EDGE"
    vor_major.inputs["Scale"].default_value = 1.65
    vor_major.inputs["Randomness"].default_value = 0.96
    nt.links.new(mix_vec.outputs[1], vor_major.inputs["Vector"])

    vor_fine = nt.nodes.new("ShaderNodeTexVoronoi")
    vor_fine.feature = "DISTANCE_TO_EDGE"
    vor_fine.inputs["Scale"].default_value = 4.6
    vor_fine.inputs["Randomness"].default_value = 0.95
    nt.links.new(mix_vec.outputs[1], vor_fine.inputs["Vector"])

    r_major = nt.nodes.new("ShaderNodeValToRGB")
    r_major.color_ramp.elements[0].position = 0.015
    r_major.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    r_major.color_ramp.elements[1].position = 0.095
    r_major.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(vor_major.outputs["Distance"], r_major.inputs["Fac"])

    r_fine = nt.nodes.new("ShaderNodeValToRGB")
    r_fine.color_ramp.elements[0].position = 0.012
    r_fine.color_ramp.elements[0].color = (0.75, 0.75, 0.75, 1.0)
    r_fine.color_ramp.elements[1].position = 0.065
    r_fine.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(vor_fine.outputs["Distance"], r_fine.inputs["Fac"])

    comb_crack = nt.nodes.new("ShaderNodeMath")
    comb_crack.operation = "MAXIMUM"
    nt.links.new(r_major.outputs["Color"], comb_crack.inputs[0])
    nt.links.new(r_fine.outputs["Color"], comb_crack.inputs[1])

    # Radial spread mask racing outward from standing feet
    sub_orig = nt.nodes.new("ShaderNodeVectorMath")
    sub_orig.operation = "SUBTRACT"
    sub_orig.inputs[1].default_value = crack_origin
    nt.links.new(tc.outputs["Object"], sub_orig.inputs[0])

    dist_node = nt.nodes.new("ShaderNodeVectorMath")
    dist_node.operation = "LENGTH"
    nt.links.new(sub_orig.outputs["Vector"], dist_node.inputs[0])

    anim_rad = nt.nodes.new("ShaderNodeValue")
    anim_rad.label = "Curse_Crack_Radius"
    anim_rad.outputs[0].default_value = 0.12
    anim_rad.outputs[0].keyframe_insert("default_value", frame=1)
    anim_rad.outputs[0].default_value = 1.6
    anim_rad.outputs[0].keyframe_insert("default_value", frame=max(2, round(frames * 0.35)))
    anim_rad.outputs[0].default_value = 3.8
    anim_rad.outputs[0].keyframe_insert("default_value", frame=max(3, round(frames * 0.72)))
    anim_rad.outputs[0].default_value = 7.8
    anim_rad.outputs[0].keyframe_insert("default_value", frame=frames)

    sub_rad = nt.nodes.new("ShaderNodeMath")
    sub_rad.operation = "SUBTRACT"
    nt.links.new(anim_rad.outputs[0], sub_rad.inputs[0])
    nt.links.new(dist_node.outputs["Value"], sub_rad.inputs[1])

    rad_mask = nt.nodes.new("ShaderNodeMapRange")
    rad_mask.inputs["From Min"].default_value = 0.0
    rad_mask.inputs["From Max"].default_value = 1.6
    nt.links.new(sub_rad.outputs["Value"], rad_mask.inputs["Value"])

    final_crack = nt.nodes.new("ShaderNodeMath")
    final_crack.operation = "MULTIPLY"
    nt.links.new(comb_crack.outputs["Value"], final_crack.inputs[0])
    nt.links.new(rad_mask.outputs["Result"], final_crack.inputs[1])

    # Mix pale sandstone with pitch-black creeping curse fissure
    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs[7].default_value = (0.005, 0.004, 0.008, 1.0)
    nt.links.new(final_crack.outputs["Value"], mix_col.inputs["Factor"])
    nt.links.new(stone_ramp.outputs["Color"], mix_col.inputs[6])
    nt.links.new(mix_col.outputs[2], bsdf.inputs["Base Color"])

    mix_rough = nt.nodes.new("ShaderNodeMix")
    mix_rough.data_type = "FLOAT"
    mix_rough.inputs[2].default_value = 0.56
    mix_rough.inputs[3].default_value = 0.96
    nt.links.new(final_crack.outputs["Value"], mix_rough.inputs["Factor"])
    nt.links.new(mix_rough.outputs[0], bsdf.inputs["Roughness"])

    # Deep crack bump indentation
    sub_h = nt.nodes.new("ShaderNodeMath")
    sub_h.operation = "SUBTRACT"
    nt.links.new(ns_stone.outputs["Fac"], sub_h.inputs[0])
    mul_d = nt.nodes.new("ShaderNodeMath")
    mul_d.operation = "MULTIPLY"
    mul_d.inputs[1].default_value = 2.2
    nt.links.new(final_crack.outputs["Value"], mul_d.inputs[0])
    nt.links.new(mul_d.outputs["Value"], sub_h.inputs[1])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.65
    bmp.inputs["Distance"].default_value = 0.10
    nt.links.new(sub_h.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_sabha_tiled_floor(
    tile_mat: bpy.types.Material,
    trim_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build geometric pale sandstone Sabha floor tiles with recessed mortar seams & border."""
    bm = bmesh.new()
    tile_sz = 1.45
    rng = random.Random(2626)
    for ix in range(-6, 7):
        for iy in range(-6, 7):
            tz = rng.uniform(-0.008, 0.010)
            bmesh.ops.create_cube(
                bm,
                size=1.0,
                matrix=Matrix.Translation((ix * tile_sz, iy * tile_sz, -0.08 + tz))
                @ Matrix.Diagonal((tile_sz * 0.96, tile_sz * 0.96, 0.16, 1.0)),
            )
    m = bpy.data.meshes.new("Sabha_Sandstone_Tiles_Mesh")
    bm.to_mesh(m)
    bm.free()
    tiles = bpy.data.objects.new("Sabha_Sandstone_Tiles", m)
    bpy.context.scene.collection.objects.link(tiles)
    scene_kit.link_to(tiles, coll)
    tiles.data.materials.append(tile_mat)

    # Dark stone subfloor visible in tile seams & outer Sabha curb
    bpy.ops.mesh.primitive_plane_add(size=40.0, location=(0.0, 0.0, -0.09))
    sub = bpy.context.active_object
    sub.name = "Sabha_Subfloor_Seam"
    scene_kit.link_to(sub, coll)
    sub.data.materials.append(trim_mat)


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0026_SabhaFloor")
    col_hero = scene_kit.make_collection("CON0026_StandingFeet")
    col_vfx = scene_kit.make_collection("CON0026_CurseWisps")
    col_lit = scene_kit.make_collection("CON0026_Lights")

    # Warm serene golden daylight sky shifting slightly cooler/moodier as curse spreads
    scene_kit.setup_world_sky(
        horizon_col=(0.94, 0.72, 0.42, 1.0),
        mid_col=(0.48, 0.42, 0.48, 1.0),
        zenith_col=(0.14, 0.16, 0.28, 1.0),
        strength=1.15,
        sun_dir=(0.35, 0.65, 0.55),
        sun_col=(1.0, 0.84, 0.56, 1.0),
        sun_glow_power=22.0,
    )

    mat_curse_stone = _make_spiderweb_crack_sandstone_mat(frames, crack_origin=(0.0, 0.0, 0.0))
    mat_seam = scene_kit.make_flat_mat("Mat_Tile_Seam", (0.04, 0.03, 0.025, 1.0), roughness=0.92)
    mat_gold = scene_kit.make_painterly_mat("Mat_Sabha_BronzeGold", (0.24, 0.14, 0.03, 1.0), (0.70, 0.48, 0.14, 1.0), (0.96, 0.80, 0.34, 1.0), roughness=0.34, metallic=0.82)

    # Translucent dusty shadow wisp shader (avoid opaque dark spheres)
    mat_wisp = bpy.data.materials.new("Mat_Dark_Curse_Wisp")
    nt_w = mat_wisp.node_tree
    nt_w.nodes.clear()
    out_w = nt_w.nodes.new("ShaderNodeOutputMaterial")
    mix_w = nt_w.nodes.new("ShaderNodeMixShader")
    tr_w = nt_w.nodes.new("ShaderNodeBsdfTransparent")
    dif_w = nt_w.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(dif_w, "Base Color", (0.04, 0.03, 0.07, 1.0))
    scene_kit._set_bsdf(dif_w, "Roughness", 0.95)
    mix_w.inputs["Fac"].default_value = 0.24
    nt_w.links.new(tr_w.outputs["BSDF"], mix_w.inputs[1])
    nt_w.links.new(dif_w.outputs["BSDF"], mix_w.inputs[2])
    nt_w.links.new(mix_w.outputs["Shader"], out_w.inputs["Surface"])

    _build_sabha_tiled_floor(mat_curse_stone, mat_seam, col_env)

    # Sabha architectural context around tile perimeter
    scene_kit.import_mesh("SM_Dwaraka_palace_0", "Sabha_Perimeter_Pillar_L", loc=(-8.5, 4.5, 0.0), rot_deg=(0, 0, 20), target_height=8.5, coll=col_env)
    scene_kit.import_mesh("Urli", "Sabha_Floor_Urli", loc=(-2.8, 2.4, 0.0), rot_deg=(0, 0, 15), target_size=1.05, coll=col_env)
    scene_kit.import_mesh("SM_krk_conch", "Dropped_Sabha_Conch", loc=(2.4, -1.6, 0.02), rot_deg=(12, -8, 48), target_height=0.38, mat=mat_gold, coll=col_env)

    # Standing feet on the pale sandstone tiles: Krishna & Arjuna bracing as fissures erupt beneath them
    krishna = scene_kit.import_hero("krishna", "Krishna_Standing_Tile", loc=(-0.42, 0.15, 0.0), rot_deg=(0, 0, -24.0), target_height=1.78, ground=True, coll=col_hero)
    arjuna = scene_kit.import_hero("arjuna", "Arjuna_Standing_Tile", loc=(0.82, -0.35, 0.0), rot_deg=(0, 0, 145.0), target_height=1.84, ground=True, coll=col_hero)

    # Subtle startled recoil weight-shift mid-to-late shot as cracks reach peak
    f_recoil = max(4, round(frames * 0.56))
    if krishna:
        scene_kit.key_transform(krishna, 1, f_recoil, loc_start=(-0.42, 0.15, 0.0), loc_end=(-0.42, 0.15, 0.0))
        scene_kit.key_transform(krishna, f_recoil, frames, loc_start=(-0.42, 0.15, 0.0), loc_end=(-0.56, 0.28, 0.02), rot_start_deg=(0, 0, -24.0), rot_end_deg=(0, 0, -34.0))
    if arjuna:
        scene_kit.key_transform(arjuna, 1, f_recoil, loc_start=(0.82, -0.35, 0.0), loc_end=(0.82, -0.35, 0.0))
        scene_kit.key_transform(arjuna, f_recoil, frames, loc_start=(0.82, -0.35, 0.0), loc_end=(0.98, -0.45, 0.02), rot_start_deg=(0, 0, 145.0), rot_end_deg=(0, 0, 132.0))

    # Subtle dusty curse wisps curling out of the opening fissures
    scene_kit.add_animated_particles(
        "Curse_Dust_Wisps",
        count=42,
        origin_box=((-3.2, 3.2), (-3.2, 3.2), (0.04, 0.18)),
        vel_range=((-0.25, 0.25), (-0.25, 0.25), (0.35, 0.95)),
        radius=0.055,
        mat=mat_wisp,
        frames=frames,
        seed=2614,
        streak_scale=(1.4, 1.4, 0.65),
        coll=col_vfx,
    )
    scene_kit.add_volumetric_box("Sabha_Dusty_Haze", loc=(0.0, 0.0, 2.2), scale=(18.0, 18.0, 6.0), density=0.010, color=(0.55, 0.48, 0.44, 1.0), anisotropy=0.60, coll=col_vfx)

    # Lighting: warm afternoon courtyard sun slowly dimming slightly as dread settles
    sun = scene_kit.add_sun("Sabha_Afternoon_Sun", rot_deg=(46.0, 22.0, -38.0), energy=4.8, color=(1.0, 0.84, 0.58), angle_deg=3.0, coll=col_lit)
    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        sun.data.energy = 4.8 - 1.8 * t
        sun.data.keyframe_insert("energy", frame=f)

    scene_kit.add_area_light("Cool_Curse_Overhead_Fill", loc=(0.0, 2.0, 6.5), target=(0.0, 0.0, 0.0), energy=260.0, size=6.0, color=(0.44, 0.50, 0.78), coll=col_lit)

    # Static steep 60-degree overhead danger reveal looking down across sandstone tiles & standing feet
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0026",
        loc_start=(0.15, -4.45, 7.65),
        loc_end=(0.15, -4.45, 7.65),
        target_start=(0.10, -0.05, 0.10),
        target_end=(0.10, -0.05, 0.10),
        lens_mm=32.0,
        frames=frames,
        fstop=4.0,
        coll=col_lit,
    )

    return max(2, round(frames * 0.72))
