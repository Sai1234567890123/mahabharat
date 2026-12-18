"""Bespoke Blender scene module for REF-0005: Sanctuary Colonnade & Mandala Sweep.

Matches REF-0005_De1pbGyBURN.jpg & manifest spec:
- Grand vaulted circular colonnade sanctuary (`SM_throne_hall` + procedural ringed
  colonnade piers, pointed arches, vaulted ribs, and carved stone balustrade parapet).
- Custom procedural circular Surya mandala mosaic floor shader + towering circular
  stained-glass rose mandala window backdrop behind the hero climax.
- Lower burgundy-indigo courtyard plaza carpeted with hundreds of flickering
  orange-crimson torches & rising ember particles visible beyond the parapet drop.
- Animated hero (`arjuna_bare`) with billowing crimson-gold angavastram cloak &
  `SM_krk_great_bow`: sprints along the balustrade (F1), rises into a triumphant
  overhead lift centered before the circular rose mandala (F2, hero_frame), and
  drops into a braced parapet lookout over the sea of torches (F3).
- Continuous 24mm 3D crane/arc orbital camera glide across the circular mosaic floor
  and up over the parapet into a vertiginous downward plunge.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


# ---------------------------------------------------------------------------
# Procedural Materials (Circular Mandala Mosaic + Stained-Glass Rose Window)
# ---------------------------------------------------------------------------

def _make_mandala_mosaic_mat(
    name: str = "Mat_Mandala_Mosaic",
    scale_radius: float = 0.36,
    petals: int = 16,
    tile_scale: float = 22.0,
) -> bpy.types.Material:
    """Create a concentric radial Surya mandala mosaic tile shader."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Metallic", 0.08)
    scene_kit._set_bsdf(bsdf, "Specular IOR Level", 0.55)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb_xy = nt.nodes.new("ShaderNodeCombineXYZ")
    vec_len = nt.nodes.new("ShaderNodeVectorMath")
    vec_len.operation = "LENGTH"

    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], comb_xy.inputs["X"])
    nt.links.new(sep.outputs["Y"], comb_xy.inputs["Y"])
    nt.links.new(comb_xy.outputs["Vector"], vec_len.inputs[0])

    # Concentric rings from radial distance
    mul_r = nt.nodes.new("ShaderNodeMath")
    mul_r.operation = "MULTIPLY"
    mul_r.inputs[1].default_value = scale_radius * math.tau
    sin_r = nt.nodes.new("ShaderNodeMath")
    sin_r.operation = "SINE"
    nt.links.new(vec_len.outputs["Value"], mul_r.inputs[0])
    nt.links.new(mul_r.outputs["Value"], sin_r.inputs[0])

    # Radial petals via RADIAL gradient
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "RADIAL"
    mul_a = nt.nodes.new("ShaderNodeMath")
    mul_a.operation = "MULTIPLY"
    mul_a.inputs[1].default_value = float(petals) * math.tau
    cos_a = nt.nodes.new("ShaderNodeMath")
    cos_a.operation = "COSINE"
    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Fac"], mul_a.inputs[0])
    nt.links.new(mul_a.outputs["Value"], cos_a.inputs[0])

    # Combine rings + petals + subtle painterly noise
    mul_pat = nt.nodes.new("ShaderNodeMath")
    mul_pat.operation = "MULTIPLY"
    nt.links.new(sin_r.outputs["Value"], mul_pat.inputs[0])
    nt.links.new(cos_a.outputs["Value"], mul_pat.inputs[1])

    map_01 = nt.nodes.new("ShaderNodeMapRange")
    map_01.inputs["From Min"].default_value = -1.0
    map_01.inputs["From Max"].default_value = 1.0
    nt.links.new(mul_pat.outputs["Value"], map_01.inputs["Value"])

    # Outer secondary ring modulation
    mul_r2 = nt.nodes.new("ShaderNodeMath")
    mul_r2.operation = "MULTIPLY"
    mul_r2.inputs[1].default_value = scale_radius * 2.5
    sin_r2 = nt.nodes.new("ShaderNodeMath")
    sin_r2.operation = "SINE"
    nt.links.new(vec_len.outputs["Value"], mul_r2.inputs[0])
    nt.links.new(mul_r2.outputs["Value"], sin_r2.inputs[0])

    mix_pat = nt.nodes.new("ShaderNodeMath")
    mix_pat.operation = "ADD"
    mul_w = nt.nodes.new("ShaderNodeMath")
    mul_w.operation = "MULTIPLY"
    mul_w.inputs[1].default_value = 0.30
    nt.links.new(sin_r2.outputs["Value"], mul_w.inputs[0])
    nt.links.new(map_01.outputs["Result"], mix_pat.inputs[0])
    nt.links.new(mul_w.outputs["Value"], mix_pat.inputs[1])

    # Voronoi tile grid & grout seams
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = tile_scale
    vor.inputs["Randomness"].default_value = 0.35
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    grout_ramp = nt.nodes.new("ShaderNodeValToRGB")
    grout_ramp.color_ramp.elements[0].position = 0.02
    grout_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    grout_ramp.color_ramp.elements[1].position = 0.09
    grout_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(vor.outputs["Distance"], grout_ramp.inputs["Fac"])

    # Rich cathedral indigo / burgundy / gold mosaic palette
    pal = nt.nodes.new("ShaderNodeValToRGB")
    pal.color_ramp.elements[0].position = 0.08
    pal.color_ramp.elements[0].color = (0.028, 0.032, 0.115, 1.0)  # deep indigo
    pal.color_ramp.elements[1].position = 0.92
    pal.color_ramp.elements[1].color = (0.68, 0.38, 0.11, 1.0)     # antique gold inlay
    e1 = pal.color_ramp.elements.new(0.36)
    e1.color = (0.16, 0.032, 0.055, 1.0)                           # deep burgundy
    e2 = pal.color_ramp.elements.new(0.64)
    e2.color = (0.065, 0.095, 0.28, 1.0)                           # sapphire slate
    e3 = pal.color_ramp.elements.new(0.78)
    e3.color = (0.38, 0.085, 0.065, 1.0)                           # burnt terracotta
    nt.links.new(mix_pat.outputs["Value"], pal.inputs["Fac"])

    # Darken grout seams
    mix_grout = nt.nodes.new("ShaderNodeMix")
    mix_grout.data_type = "RGBA"
    mix_grout.inputs[6].default_value = (0.015, 0.010, 0.022, 1.0)
    nt.links.new(grout_ramp.outputs["Color"], mix_grout.inputs["Factor"])
    nt.links.new(pal.outputs["Color"], mix_grout.inputs[7])
    nt.links.new(mix_grout.outputs[2], bsdf.inputs["Base Color"])

    # Tile sheen vs matte grout roughness
    r_map = nt.nodes.new("ShaderNodeMapRange")
    r_map.inputs["From Min"].default_value = 0.0
    r_map.inputs["From Max"].default_value = 1.0
    r_map.inputs["To Min"].default_value = 0.78
    r_map.inputs["To Max"].default_value = 0.26
    nt.links.new(grout_ramp.outputs["Color"], r_map.inputs["Value"])
    nt.links.new(r_map.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.28
    bmp.inputs["Distance"].default_value = 0.03
    nt.links.new(grout_ramp.outputs["Color"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_rose_mandala_glass_mat(name: str = "Mat_Rose_Mandala_Glass") -> bpy.types.Material:
    """Glowing sapphire, violet, ruby, and amber stained-glass mandala backdrop."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.18)
    scene_kit._set_bsdf(bsdf, "Metallic", 0.05)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb_xy = nt.nodes.new("ShaderNodeCombineXYZ")
    vec_len = nt.nodes.new("ShaderNodeVectorMath")
    vec_len.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], comb_xy.inputs["X"])
    nt.links.new(sep.outputs["Y"], comb_xy.inputs["Y"])
    nt.links.new(comb_xy.outputs["Vector"], vec_len.inputs[0])

    # Radial spokes in cylinder local XY face
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "RADIAL"
    nt.links.new(comb_xy.outputs["Vector"], grad.inputs["Vector"])

    mul_sp = nt.nodes.new("ShaderNodeMath")
    mul_sp.operation = "MULTIPLY"
    mul_sp.inputs[1].default_value = 16.0 * math.tau
    cos_sp = nt.nodes.new("ShaderNodeMath")
    cos_sp.operation = "COSINE"
    nt.links.new(grad.outputs["Fac"], mul_sp.inputs[0])
    nt.links.new(mul_sp.outputs["Value"], cos_sp.inputs[0])

    mul_rg = nt.nodes.new("ShaderNodeMath")
    mul_rg.operation = "MULTIPLY"
    mul_rg.inputs[1].default_value = 2.4
    sin_rg = nt.nodes.new("ShaderNodeMath")
    sin_rg.operation = "SINE"
    nt.links.new(vec_len.outputs["Value"], mul_rg.inputs[0])
    nt.links.new(mul_rg.outputs["Value"], sin_rg.inputs[0])

    comb_f = nt.nodes.new("ShaderNodeMath")
    comb_f.operation = "MULTIPLY"
    nt.links.new(cos_sp.outputs["Value"], comb_f.inputs[0])
    nt.links.new(sin_rg.outputs["Value"], comb_f.inputs[1])

    m_range = nt.nodes.new("ShaderNodeMapRange")
    m_range.inputs["From Min"].default_value = -1.0
    m_range.inputs["From Max"].default_value = 1.0
    nt.links.new(comb_f.outputs["Value"], m_range.inputs["Value"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.12
    ramp.color_ramp.elements[0].color = (0.018, 0.055, 0.38, 1.0)   # deep sapphire
    ramp.color_ramp.elements[1].position = 0.88
    ramp.color_ramp.elements[1].color = (0.85, 0.38, 0.09, 1.0)    # warm amber gold core
    el_v = ramp.color_ramp.elements.new(0.42)
    el_v.color = (0.14, 0.025, 0.28, 1.0)                           # nocturnal indigo-violet
    el_r = ramp.color_ramp.elements.new(0.68)
    el_r.color = (0.52, 0.035, 0.08, 1.0)                           # deep ruby crimson
    nt.links.new(m_range.outputs["Result"], ramp.inputs["Fac"])

    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.65
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------------------
# Procedural Architecture Builders (Colonnade Arches, Balustrade, Rose Wheel)
# ---------------------------------------------------------------------------

def _build_circular_terrace(
    radius: float,
    thickness: float,
    floor_mat: bpy.types.Material,
    stone_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Create the elevated circular sanctuary terrace and inlaid mandala floor disc."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=radius, depth=thickness, location=(0, 0, -thickness * 0.5))
    terrace = bpy.context.active_object
    terrace.name = "Sanctuary_Terrace_Body"
    scene_kit.link_to(terrace, coll)
    terrace.data.materials.append(stone_mat)

    # Outer carved cornice ring around terrace lip
    bpy.ops.mesh.primitive_torus_add(
        major_segments=72, minor_segments=12,
        major_radius=radius + 0.12, minor_radius=0.22,
        location=(0, 0, -0.18),
    )
    cornice = bpy.context.active_object
    cornice.name = "Sanctuary_Cornice_Ring"
    scene_kit.link_to(cornice, coll)
    cornice.data.materials.append(stone_mat)

    # Inlaid circular mosaic floor disc slightly proud of the stone slab
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=radius - 0.55, depth=0.04, location=(0, 0, 0.0))
    floor_disc = bpy.context.active_object
    floor_disc.name = "Sanctuary_Mandala_Floor"
    scene_kit.link_to(floor_disc, coll)
    floor_disc.data.materials.append(floor_mat)


def _build_parapet_balustrade(
    radius: float,
    angle_start_deg: float,
    angle_end_deg: float,
    segments: int,
    stone_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build a curved carved stone parapet balustrade with open lancet balusters."""
    bm = bmesh.new()
    rail_h = 1.08
    wall_t = 0.36
    base_h = 0.28

    a0 = math.radians(angle_start_deg)
    a1 = math.radians(angle_end_deg)
    step = (a1 - a0) / segments

    for i in range(segments):
        t0 = a0 + i * step
        t1 = a0 + (i + 1) * step
        tm = 0.5 * (t0 + t1)

        # Low plinth segment
        seg_len = radius * abs(step) * 1.03
        for z_c, h_seg, w_seg in ((base_h * 0.5, base_h, wall_t), (rail_h - 0.09, 0.18, wall_t * 1.25)):
            mat_xform = (
                Matrix.Translation((radius * math.cos(tm), radius * math.sin(tm), z_c))
                @ Matrix.Rotation(tm + math.pi * 0.5, 4, "Z")
                @ Matrix.Diagonal((seg_len, w_seg, h_seg, 1.0))
            )
            bmesh.ops.create_cube(bm, size=1.0, matrix=mat_xform)

        # Vertical carved balusters between plinth and coping rail
        for sub in (0.25, 0.75):
            ts = t0 + sub * step
            post_h = rail_h - base_h - 0.16
            mat_p = (
                Matrix.Translation((radius * math.cos(ts), radius * math.sin(ts), base_h + post_h * 0.5))
                @ Matrix.Rotation(ts + math.pi * 0.5, 4, "Z")
                @ Matrix.Diagonal((0.18, 0.22, post_h, 1.0))
            )
            bmesh.ops.create_cube(bm, size=1.0, matrix=mat_p)

        # Heavier corner pier every 3 segments
        if i % 3 == 0:
            mat_pier = (
                Matrix.Translation((radius * math.cos(t0), radius * math.sin(t0), (rail_h + 0.12) * 0.5))
                @ Matrix.Rotation(t0 + math.pi * 0.5, 4, "Z")
                @ Matrix.Diagonal((0.46, 0.46, rail_h + 0.12, 1.0))
            )
            bmesh.ops.create_cube(bm, size=1.0, matrix=mat_pier)

    mesh = bpy.data.meshes.new("Parapet_Balustrade_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Parapet_Balustrade", mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.data.materials.append(stone_mat)


def _build_ringed_colonnade_arches(
    radius: float,
    pillar_angles_deg: list[float],
    pillar_h: float,
    stone_mat: bpy.types.Material,
    trim_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build towering ringed colonnade piers connected by pointed vaulted stone arches."""
    bm_stone = bmesh.new()
    bm_trim = bmesh.new()

    pts: list[tuple[float, Vector]] = []
    for deg in pillar_angles_deg:
        rad = math.radians(deg)
        p = Vector((radius * math.cos(rad), radius * math.sin(rad), 0.0))
        pts.append((rad, p))

        # Fluted pier shaft + stepped plinth + carved capital
        mat_plinth = (
            Matrix.Translation((p.x, p.y, 0.45))
            @ Matrix.Rotation(rad, 4, "Z")
            @ Matrix.Diagonal((1.35, 1.35, 0.90, 1.0))
        )
        bmesh.ops.create_cube(bm_stone, size=1.0, matrix=mat_plinth)

        mat_shaft = (
            Matrix.Translation((p.x, p.y, 0.90 + pillar_h * 0.5))
            @ Matrix.Rotation(rad, 4, "Z")
        )
        bmesh.ops.create_cone(
            bm_stone,
            cap_ends=True,
            cap_tris=False,
            segments=12,
            radius1=0.52,
            radius2=0.44,
            depth=pillar_h,
            matrix=mat_shaft,
        )

        mat_cap = (
            Matrix.Translation((p.x, p.y, 0.90 + pillar_h + 0.35))
            @ Matrix.Rotation(rad, 4, "Z")
            @ Matrix.Diagonal((1.45, 1.45, 0.70, 1.0))
        )
        bmesh.ops.create_cube(bm_trim, size=1.0, matrix=mat_cap)

    # Vaulted arches spanning consecutive pillars (skip the wide center gap for the rose mandala)
    for idx in range(len(pts) - 1):
        rad0, p0 = pts[idx]
        rad1, p1 = pts[idx + 1]
        span = (p1 - p0).length
        if span > 7.5:
            continue
        mid = (p0 + p1) * 0.5
        tangent = (p1 - p0).normalized()
        yaw = math.atan2(tangent.y, tangent.x)
        arch_base_z = 0.90 + pillar_h + 0.35
        arch_rise = span * 0.62

        arch_steps = 10
        for s in range(arch_steps):
            u0 = s / arch_steps
            u1 = (s + 1) / arch_steps
            um = 0.5 * (u0 + u1)
            # Pointed cathedral/temple arch profile
            x_off = (um - 0.5) * span
            z_off = arch_rise * math.sin(um * math.pi) ** 0.75
            slope_angle = math.atan2(
                arch_rise * (math.sin(u1 * math.pi) ** 0.75 - math.sin(u0 * math.pi) ** 0.75),
                span / arch_steps,
            )
            seg_len = (span / arch_steps) / max(0.35, math.cos(slope_angle))
            pos = Vector((mid.x, mid.y, arch_base_z + z_off)) + tangent * x_off
            mat_seg = (
                Matrix.Translation(pos)
                @ Matrix.Rotation(yaw, 4, "Z")
                @ Matrix.Rotation(-slope_angle, 4, "Y")
                @ Matrix.Diagonal((seg_len * 1.12, 0.78, 0.62, 1.0))
            )
            bmesh.ops.create_cube(bm_stone, size=1.0, matrix=mat_seg)

    # Upper continuous entablature / vaulted ring beam above arches
    for idx in range(len(pts) - 1):
        _, p0 = pts[idx]
        _, p1 = pts[idx + 1]
        span = (p1 - p0).length
        if span > 7.5:
            continue
        mid = (p0 + p1) * 0.5
        yaw = math.atan2(p1.y - p0.y, p1.x - p0.x)
        beam_z = 0.90 + pillar_h + span * 0.62 + 0.95
        mat_beam = (
            Matrix.Translation((mid.x, mid.y, beam_z))
            @ Matrix.Rotation(yaw, 4, "Z")
            @ Matrix.Diagonal((span + 0.8, 1.10, 0.85, 1.0))
        )
        bmesh.ops.create_cube(bm_trim, size=1.0, matrix=mat_beam)

    m1 = bpy.data.meshes.new("Colonnade_Arches_Mesh")
    bm_stone.to_mesh(m1)
    bm_stone.free()
    o1 = bpy.data.objects.new("Colonnade_Arches", m1)
    bpy.context.scene.collection.objects.link(o1)
    scene_kit.link_to(o1, coll)
    o1.data.materials.append(stone_mat)

    m2 = bpy.data.meshes.new("Colonnade_Trim_Mesh")
    bm_trim.to_mesh(m2)
    bm_trim.free()
    o2 = bpy.data.objects.new("Colonnade_Trim", m2)
    bpy.context.scene.collection.objects.link(o2)
    scene_kit.link_to(o2, coll)
    o2.data.materials.append(trim_mat)


def _build_rose_mandala_window(
    center: tuple[float, float, float],
    radius: float,
    glass_mat: bpy.types.Material,
    tracery_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Create the colossal circular stained-glass Surya rose window & carved tracery."""
    cx, cy, cz = center

    # Glowing stained-glass disc facing -Y
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64,
        radius=radius,
        depth=0.14,
        location=(cx, cy + 0.25, cz),
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    disc = bpy.context.active_object
    disc.name = "Rose_Mandala_Glass"
    scene_kit.link_to(disc, coll)
    disc.data.materials.append(glass_mat)

    # Stone tracery rings & radial spokes
    bm = bmesh.new()
    for ring_r, thick in ((radius, 0.42), (radius * 0.66, 0.22), (radius * 0.32, 0.18)):
        segs = 48
        for s in range(segs):
            a0 = (s / segs) * math.tau
            a1 = ((s + 1) / segs) * math.tau
            am = 0.5 * (a0 + a1)
            seg_len = ring_r * (math.tau / segs) * 1.15
            pos = Vector((cx + ring_r * math.cos(am), cy, cz + ring_r * math.sin(am)))
            mat_r = (
                Matrix.Translation(pos)
                @ Matrix.Rotation(-(am + math.pi * 0.5), 4, "Y")
                @ Matrix.Diagonal((seg_len, 0.48, thick, 1.0))
            )
            bmesh.ops.create_cube(bm, size=1.0, matrix=mat_r)

    spokes = 16
    for i in range(spokes):
        ang = (i / spokes) * math.tau
        mid_r = radius * 0.5
        pos = Vector((cx + mid_r * math.cos(ang), cy, cz + mid_r * math.sin(ang)))
        mat_s = (
            Matrix.Translation(pos)
            @ Matrix.Rotation(-ang, 4, "Y")
            @ Matrix.Diagonal((radius * 0.98, 0.32, 0.13, 1.0))
        )
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_s)

    mesh = bpy.data.meshes.new("Rose_Mandala_Tracery_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    tracery = bpy.data.objects.new("Rose_Mandala_Tracery", mesh)
    bpy.context.scene.collection.objects.link(tracery)
    scene_kit.link_to(tracery, coll)
    tracery.data.materials.append(tracery_mat)


def _build_courtyard_torches(
    plaza_z: float,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Populate the deep courtyard below with flickering red-orange torch clusters."""
    flame_mat = scene_kit.make_emissive_mat("Mat_Torch_Flame", (1.0, 0.28, 0.04, 1.0), strength=18.0)
    ember_mat = scene_kit.make_emissive_mat("Mat_Torch_Core", (1.0, 0.62, 0.14, 1.0), strength=24.0)

    # Tiny sleek flickering torch flames in dense crowd arcs
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.11, radius2=0.015, depth=0.42)
    proto = bpy.context.active_object
    proto.data.materials.append(flame_mat)
    mesh_flame = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)

    rng = random.Random(5005)
    # Dense curving carpet of 360 torches visible over the parapet edge (y < -8.0)
    for i in range(360):
        ang = rng.uniform(-math.pi * 0.94, -math.pi * 0.06)
        dist = rng.uniform(12.2, 42.0)
        tx = dist * math.cos(ang) * 1.15
        ty = dist * math.sin(ang) - 2.0
        tz = plaza_z + 0.35 + rng.uniform(-0.05, 0.15)

        t_obj = bpy.data.objects.new(f"Torch_Flame_{i:03d}", mesh_flame)
        bpy.context.scene.collection.objects.link(t_obj)
        scene_kit.link_to(t_obj, coll)
        t_obj.location = (tx, ty, tz)
        base_s = rng.uniform(0.65, 1.35)
        t_obj.scale = (base_s, base_s, base_s * rng.uniform(0.9, 1.5))

        for f in (1, frames // 3, (2 * frames) // 3, frames):
            flicker = base_s * rng.uniform(0.75, 1.35)
            t_obj.scale = (base_s, base_s, flicker * 1.2)
            t_obj.keyframe_insert("scale", frame=f)

    # Focused fiery orange-red pools rising from the torch sea (moderate energy to preserve indigo contrast)
    torch_lights = [
        ((-10.0, -19.0, plaza_z + 2.2), 1800.0),
        ((0.0, -22.0, plaza_z + 2.5), 2400.0),
        ((9.5, -18.5, plaza_z + 2.2), 1900.0),
        ((2.5, -30.0, plaza_z + 3.0), 2600.0),
        ((-6.5, -28.0, plaza_z + 2.8), 2100.0),
    ]
    for idx, (loc, energy) in enumerate(torch_lights):
        pt = scene_kit.add_point_light(
            f"Courtyard_Torch_Glow_{idx}",
            loc=loc,
            energy=energy,
            color=(1.0, 0.26, 0.05),
            radius=3.5,
            coll=coll,
        )
        # Subtle pulse on torch glow
        pt.data.energy = energy * 0.9
        pt.data.keyframe_insert("energy", frame=1)
        pt.data.energy = energy * 1.18
        pt.data.keyframe_insert("energy", frame=max(2, frames // 2))
        pt.data.energy = energy * 0.95
        pt.data.keyframe_insert("energy", frame=frames)

    # Small glowing ember cluster sphere accents
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.09)
    p2 = bpy.context.active_object
    p2.data.materials.append(ember_mat)
    m2 = p2.data
    bpy.data.objects.remove(p2, do_unlink=True)
    for j in range(110):
        ang = rng.uniform(-math.pi * 0.92, -math.pi * 0.08)
        dist = rng.uniform(12.5, 36.0)
        o = bpy.data.objects.new(f"Torch_Core_{j:03d}", m2)
        bpy.context.scene.collection.objects.link(o)
        scene_kit.link_to(o, coll)
        o.location = (dist * math.cos(ang), dist * math.sin(ang) - 2.0, plaza_z + 0.35)


# ---------------------------------------------------------------------------
# Hero Rig / Cloak / Motion Choreography
# ---------------------------------------------------------------------------

def _build_hero_cloak(mat: bpy.types.Material, coll: bpy.types.Collection) -> bpy.types.Object:
    """Create a sculpted flowing crimson-gold angavastram cloak ribbon for silhouette motion."""
    bm = bmesh.new()
    rows, cols = 10, 6
    verts_grid = []
    for r in range(rows):
        u = r / (rows - 1)
        row_v = []
        width = 0.28 + 0.36 * u
        y_back = 0.12 + u * 1.45  # +Y is the hero's back in Hero_Arjuna_Bare local space
        z_drop = -u * 0.85 - 0.15 * math.sin(u * math.pi)
        for c in range(cols):
            v = (c / (cols - 1)) - 0.5
            x_off = v * width
            wave = 0.08 * math.sin(u * 4.2 + v * 3.0)
            row_v.append(bm.verts.new((x_off, y_back + wave, z_drop)))
        verts_grid.append(row_v)

    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((
                verts_grid[r][c],
                verts_grid[r][c + 1],
                verts_grid[r + 1][c + 1],
                verts_grid[r + 1][c],
            ))

    mesh = bpy.data.meshes.new("Hero_Cloak_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Hero_Angavastram", mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.data.materials.append(mat)
    return obj


def _animate_hero_choreography(
    hero_root: bpy.types.Object,
    bow_obj: bpy.types.Object | None,
    cloak_obj: bpy.types.Object,
    frames: int,
) -> int:
    """Animate Arjuna across the circular mandala floor: sprint -> lift -> parapet kneel."""
    hero_frame = max(1, min(frames, round(frames * 0.48)))

    # Key waypoints matching REF-0005 3-act choreography:
    # Phase 1 (F1): Running along curved stone balustrade & circular mosaic floor
    # Phase 2 (F2, hero_frame): Centered on inner mandala before giant circular rose window, heroic lift
    # Phase 3 (F3): Vaults to parapet rim, braced kneeling lookout over the torch-lit courtyard
    waypoints = [
        (1,                    Vector((-4.8, -2.8, 0.02)), (10.0,  4.0, 128.0)),
        (round(frames * 0.22), Vector((-2.2, -0.3, 0.04)), (8.0,  -3.0, 152.0)),
        (hero_frame,           Vector((0.0,   1.4, 0.04)), (-4.0,  0.0,   4.0)),
        (round(frames * 0.68), Vector((1.5,  -2.8, 0.06)), (10.0,  4.0, 145.0)),
        (frames,               Vector((2.1,  -8.2, -0.35)), (24.0, -4.0, 168.0)),
    ]

    for f, pos, rot_deg in waypoints:
        f_clamped = max(1, min(frames, f))
        hero_root.location = pos
        hero_root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
        hero_root.keyframe_insert("location", frame=f_clamped)
        hero_root.keyframe_insert("rotation_euler", frame=f_clamped)

    # Animate bow held diagonally -> raised triumphantly at hero_frame -> braced low at parapet
    # Account for hero_root's normalization scale so bow keeps true ~1.45m physical length
    if bow_obj is not None:
        inv_s = 1.0 / max(0.05, hero_root.scale[0])
        bow_obj.parent = hero_root
        bow_obj.scale = (bow_obj.scale[0] * inv_s, bow_obj.scale[1] * inv_s, bow_obj.scale[2] * inv_s)
        bow_keys = [
            (1,                    (0.32 * inv_s, 0.14 * inv_s, 1.05 * inv_s), (25.0, -35.0, 15.0)),
            (hero_frame,           (0.30 * inv_s, 0.12 * inv_s, 1.62 * inv_s), (-18.0, 68.0, 12.0)),
            (round(frames * 0.72), (0.34 * inv_s, 0.20 * inv_s, 1.18 * inv_s), (30.0, -20.0, 10.0)),
            (frames,               (0.36 * inv_s, 0.28 * inv_s, 0.92 * inv_s), (48.0, -12.0, 8.0)),
        ]
        for f, loc, rot_deg in bow_keys:
            fc = max(1, min(frames, f))
            bow_obj.location = loc
            bow_obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
            bow_obj.keyframe_insert("location", frame=fc)
            bow_obj.keyframe_insert("rotation_euler", frame=fc)

    # Parent billowing cloak at hero shoulder height and keyframe flutter
    inv_s = 1.0 / max(0.05, hero_root.scale[0])
    cloak_obj.parent = hero_root
    cloak_obj.scale = (inv_s, inv_s, inv_s)
    cloak_obj.location = (0.0, 0.08 * inv_s, 1.46 * inv_s)
    for idx in range(6):
        f = 1 + round((idx / 5) * (frames - 1))
        flutter_x = 12.0 + 16.0 * math.sin(idx * 1.4)
        flutter_z = 8.0 * math.cos(idx * 1.1)
        cloak_obj.rotation_euler = Euler((math.radians(flutter_x), 0.0, math.radians(flutter_z)), "XYZ")
        cloak_obj.keyframe_insert("rotation_euler", frame=f)

    return hero_frame


# ---------------------------------------------------------------------------
# Sweeping 24mm 3D Crane / Arc Orbital Camera
# ---------------------------------------------------------------------------

def _catmull_rom(pts: list[Vector], t: float) -> Vector:
    """Smooth Catmull-Rom spline evaluation across control points for t in [0, 1]."""
    n = len(pts) - 1
    u = max(0.0, min(1.0, t)) * n
    i = min(n - 1, int(u))
    f = u - i
    p0 = pts[max(0, i - 1)]
    p1 = pts[i]
    p2 = pts[min(n, i + 1)]
    p3 = pts[min(n, i + 2)]
    f2 = f * f
    f3 = f2 * f
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * f
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * f2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * f3
    )


def _setup_sweeping_crane_camera(frames: int, coll: bpy.types.Collection) -> bpy.types.Object:
    """24mm continuous 3D crane/arc orbital camera tracking hero -> rose halo -> torch abyss."""
    cam_data = bpy.data.cameras.new("Ref0005_Crane_Cam")
    cam_data.lens = 24.0
    cam_data.clip_start = 0.2
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.2

    cam = bpy.data.objects.new("Ref0005_Crane_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, coll)
    bpy.context.scene.camera = cam

    # Curved 3D crane arc around the circular sanctuary & rising smoothly over the parapet
    cam_pts = [
        Vector((-7.4, -5.4, 1.55)),   # F1: Low balustrade side-track across mosaic floor
        Vector((-4.2, -7.0, 1.25)),   # F1->F2: Sweeping low across mandala foreground
        Vector((0.2,  -6.6, 1.18)),   # F2 (hero_frame): Heroic low angle centered before rose mandala
        Vector((4.8,  -5.4, 2.85)),   # F2->F3: Rising orbital crane swing
        Vector((7.6,  -9.6, 6.20)),   # F3 climb: Clearing the stone parapet railing
        Vector((4.6, -13.4, 9.80)),   # F3 climax: Steep bird's-eye plunge over parapet into torches
    ]

    tgt_pts = [
        Vector((-3.8, -1.8, 1.15)),   # F1: Track sprinting hero along colonnade
        Vector((-1.2,  0.4, 1.25)),   # F1->F2: Lead hero toward mandala center
        Vector((0.0,   2.8, 2.35)),   # F2: Frame hero against giant circular rose mandala & arches
        Vector((1.2,  -1.2, 1.35)),   # F2->F3: Pivot with hero toward parapet edge
        Vector((1.8,  -7.2, 0.20)),   # F3: Look past kneeling hero at parapet edge
        Vector((1.5, -13.5, -6.20)),  # F3 climax: Plunge gaze into flickering torch carpet below
    ]

    roll_keys = [
        (0.00, -3.5),
        (0.28, -5.0),
        (0.48,  1.5),
        (0.75,  4.5),
        (1.00, -2.0),
    ]

    def _eval_roll(t: float) -> float:
        for idx in range(len(roll_keys) - 1):
            t0, r0 = roll_keys[idx]
            t1, r1 = roll_keys[idx + 1]
            if t0 <= t <= t1:
                u = (t - t0) / max(1e-5, t1 - t0)
                return r0 + (r1 - r0) * u
        return roll_keys[-1][1]

    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        pos = _catmull_rom(cam_pts, t)
        tgt = _catmull_rom(tgt_pts, t)
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        roll_rad = math.radians(_eval_roll(t))
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(roll_rad, 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

        cam_data.dof.focus_distance = max(1.5, (tgt - pos).length * 0.92)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return cam


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def build(spec: dict, frames: int = 48) -> int:
    """Build the REF-0005 vaulted circular colonnade & mandala sweep scene."""
    coll_arch = scene_kit.make_collection("Architecture")
    coll_hero = scene_kit.make_collection("Hero")
    coll_fx = scene_kit.make_collection("Torches_Atmosphere")
    coll_lgt = scene_kit.make_collection("Lighting_Camera")

    # 1. Deep nocturnal indigo & fiery burgundy horizon sky
    scene_kit.setup_world_sky(
        horizon_col=(0.20, 0.032, 0.025, 1.0),
        mid_col=(0.035, 0.016, 0.058, 1.0),
        zenith_col=(0.008, 0.012, 0.042, 1.0),
        strength=0.45,
        sun_dir=(0.0, 0.85, 0.52),
        sun_col=(0.85, 0.38, 0.18, 1.0),
        sun_glow_power=18.0,
    )

    # 2. Painterly & Procedural Shaders
    stone_mat = scene_kit.make_painterly_mat(
        "Mat_Sanctuary_Stone",
        dark_col=(0.038, 0.014, 0.024, 1.0),
        mid_col=(0.145, 0.048, 0.042, 1.0),
        bright_col=(0.34, 0.145, 0.095, 1.0),
        roughness=0.68,
        bump_strength=0.30,
        noise_scale=6.5,
    )
    trim_mat = scene_kit.make_painterly_mat(
        "Mat_Carved_Trim",
        dark_col=(0.06, 0.022, 0.035, 1.0),
        mid_col=(0.24, 0.09, 0.065, 1.0),
        bright_col=(0.52, 0.26, 0.14, 1.0),
        roughness=0.48,
        metallic=0.18,
        bump_strength=0.22,
        noise_scale=10.0,
    )
    cloak_mat = scene_kit.make_painterly_mat(
        "Mat_Crimson_Gold_Cloak",
        dark_col=(0.22, 0.015, 0.02, 1.0),
        mid_col=(0.62, 0.06, 0.05, 1.0),
        bright_col=(0.92, 0.56, 0.14, 1.0),
        roughness=0.42,
        bump_strength=0.14,
        noise_scale=12.0,
    )
    mandala_floor_mat = _make_mandala_mosaic_mat("Mat_Sanctuary_Mandala", scale_radius=0.34, petals=16, tile_scale=24.0)
    courtyard_mosaic_mat = scene_kit.make_painterly_mat(
        "Mat_Courtyard_Deep_Mosaic",
        dark_col=(0.012, 0.010, 0.032, 1.0),
        mid_col=(0.038, 0.014, 0.045, 1.0),
        bright_col=(0.095, 0.025, 0.035, 1.0),
        roughness=0.72,
        bump_strength=0.32,
        noise_scale=9.5,
    )
    rose_glass_mat = _make_rose_mandala_glass_mat("Mat_Rose_Mandala_Glass")

    # 3. Grand Vaulted Sanctuary (`SM_throne_hall` + circular stone drum substructure)
    hall = scene_kit.import_mesh(
        "SM_throne_hall",
        "Sanctuary_Throne_Hall",
        loc=(0.0, 22.8, -0.6),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=22.0,
        ground=True,
        mat=stone_mat,
        coll=coll_arch,
    )
    if hall is not None:
        hall.scale = (hall.scale[0] * 1.15, hall.scale[1] * 1.05, hall.scale[2])

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=9.8, depth=12.0, location=(0.0, 0.0, -6.4))
    drum = bpy.context.active_object
    drum.name = "Sanctuary_Tower_Drum"
    scene_kit.link_to(drum, coll_arch)
    drum.data.materials.append(stone_mat)

    # 4. Circular Sanctuary Terrace, Inlaid Mandala Floor, Balustrade, Ringed Arches & Rose Window
    _build_circular_terrace(
        radius=10.8,
        thickness=1.6,
        floor_mat=mandala_floor_mat,
        stone_mat=stone_mat,
        coll=coll_arch,
    )
    _build_parapet_balustrade(
        radius=10.35,
        angle_start_deg=-176.0,
        angle_end_deg=-4.0,
        segments=24,
        stone_mat=stone_mat,
        coll=coll_arch,
    )
    # Symmetrical ringed colonnade piers flanking the central rose mandala opening at +90 deg
    pillar_angles = [-168.0, 165.0, 146.0, 127.0, 108.0, 72.0, 53.0, 34.0, 15.0, -15.0, -38.0]
    pillar_angles = sorted(pillar_angles)
    _build_ringed_colonnade_arches(
        radius=9.85,
        pillar_angles_deg=pillar_angles,
        pillar_h=9.6,
        stone_mat=stone_mat,
        trim_mat=trim_mat,
        coll=coll_arch,
    )
    _build_rose_mandala_window(
        center=(0.0, 10.2, 5.4),
        radius=4.5,
        glass_mat=rose_glass_mat,
        tracery_mat=stone_mat,
        coll=coll_arch,
    )

    # 5. Deep Lower Courtyard Floor (`z = -12.0m`) + Flickering Torch Carpet
    plaza_z = -12.0
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=56.0, depth=0.4, location=(0.0, -12.0, plaza_z - 0.2))
    courtyard = bpy.context.active_object
    courtyard.name = "Lower_Courtyard_Floor"
    scene_kit.link_to(courtyard, coll_arch)
    courtyard.data.materials.append(courtyard_mosaic_mat)

    _build_courtyard_torches(plaza_z=plaza_z, frames=frames, coll=coll_fx)

    # 6. Hero (`arjuna_bare`) + `SM_krk_great_bow` + Flowing Cloak
    hero = scene_kit.import_hero(
        "arjuna_bare",
        "Hero_Arjuna_Sanctuary",
        loc=(-5.2, -3.2, 0.0),
        rot_deg=(0.0, 0.0, -52.0),
        target_height=1.88,
        ground=True,
        coll=coll_hero,
    )
    if hero is None:
        hero = scene_kit.import_hero(
            "krishna",
            "Hero_Krishna_Sanctuary",
            loc=(-5.2, -3.2, 0.0),
            rot_deg=(0.0, 0.0, -52.0),
            target_height=1.88,
            ground=True,
            coll=coll_hero,
        )

    bow = scene_kit.import_mesh(
        "SM_krk_great_bow",
        "Hero_Great_Bow",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_size=1.45,
        ground=False,
        mat=trim_mat,
        coll=coll_hero,
    )
    cloak = _build_hero_cloak(cloak_mat, coll_hero)
    hero_frame = _animate_hero_choreography(hero, bow, cloak, frames=frames) if hero else max(1, frames // 2)

    # 7. Deep Burgundy-Indigo Shadow Lighting + Warm Amber Shaft Spotlights + Volumetric Dust
    # Cool nocturnal indigo directional moon/sky rim from behind rose window
    scene_kit.add_sun(
        "Nocturnal_Indigo_Sun",
        rot_deg=(58.0, 12.0, 165.0),
        energy=1.8,
        color=(0.24, 0.34, 0.92),
        angle_deg=8.0,
        coll=coll_lgt,
    )

    # Warm amber diagonal light shafts slicing through the colonnade arches onto the mandala floor
    shaft_specs = [
        ("Amber_Shaft_Center", (2.8, 8.6, 11.8), (0.0, 1.2, 0.2), 26000.0, (1.0, 0.62, 0.22), 26.0),
        ("Amber_Shaft_Left", (-6.2, 7.2, 11.4), (-3.2, -1.6, 0.0), 18000.0, (1.0, 0.54, 0.18), 24.0),
        ("Crimson_Shaft_Right", (6.5, 6.4, 11.2), (2.0, -5.8, 0.0), 16000.0, (1.0, 0.36, 0.14), 28.0),
    ]
    for s_name, s_loc, s_tgt, s_energy, s_col, s_deg in shaft_specs:
        lt = bpy.data.lights.new(s_name, "SPOT")
        lt.energy = s_energy
        lt.color = s_col
        lt.spot_size = math.radians(s_deg)
        lt.spot_blend = 0.45
        lt.shadow_soft_size = 0.65
        obj = bpy.data.objects.new(s_name, lt)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll_lgt)
        obj.location = s_loc
        obj.rotation_euler = (Vector(s_tgt) - Vector(s_loc)).to_track_quat("-Z", "Y").to_euler()

    # Sapphire-violet stained-glass area fill radiating forward from the rose mandala window
    scene_kit.add_area_light(
        "Rose_Mandala_Backlight",
        loc=(0.0, 9.2, 5.4),
        target=(0.0, 0.0, 1.2),
        energy=4800.0,
        size=6.5,
        color=(0.30, 0.42, 1.0),
        coll=coll_lgt,
    )

    # Fiery orange-crimson up-lighting from the courtyard below grazing the balustrade & hero
    for idx, pos in enumerate(((-6.0, -11.8, -3.8), (0.0, -12.6, -3.5), (6.5, -11.4, -3.8))):
        scene_kit.add_area_light(
            f"Parapet_Ember_Uplight_{idx}",
            loc=pos,
            target=(pos[0] * 0.4, -3.5, 1.8),
            energy=3600.0,
            size=4.5,
            color=(1.0, 0.28, 0.06),
            coll=coll_lgt,
        )

    # Faint atmospheric volumetric dust box spanning sanctuary & courtyard plunge
    scene_kit.add_volumetric_box(
        name="Sanctuary_Dust_Volume",
        loc=(0.0, -4.0, 1.0),
        scale=(46.0, 52.0, 30.0),
        density=0.0055,
        color=(0.78, 0.42, 0.36, 1.0),
        anisotropy=0.66,
        coll=coll_fx,
    )

    # Rising glowing embers & drifting golden dust motes in the light shafts
    ember_mote_mat = scene_kit.make_emissive_mat("Mat_Drifting_Ember", (1.0, 0.48, 0.12, 1.0), strength=14.0)
    scene_kit.add_animated_particles(
        prefix="Sanctuary_Ember",
        count=85,
        origin_box=((-12.0, 12.0), (-20.0, 6.0), (-8.0, 7.5)),
        vel_range=((-0.25, 0.25), (-0.25, 0.25), (0.85, 2.2)),
        radius=0.042,
        mat=ember_mote_mat,
        frames=frames,
        seed=505,
        streak_scale=(0.8, 0.8, 1.8),
        coll=coll_fx,
    )

    # 8. Sweeping 24mm 3D Crane / Arc Camera Glide
    _setup_sweeping_crane_camera(frames=frames, coll=coll_lgt)

    return hero_frame
