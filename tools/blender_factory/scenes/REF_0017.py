"""Bespoke Blender scene module for REF-0017: Oxidized-Bronze Horned Helmet & Armor Look-Dev.

Matches work/contact_sheets/REF-0017_DfecSr_p70o.jpg & manifest spec:
- Pure-black studio look-dev backdrop with soft directional overhead key light
  bringing out tactile anti-plastic realism: oxidized tarnished bronze, teal-green
  verdigris patina in recesses, raised temple-scroll filigree relief, matte
  terracotta-ochre skin, and deep crimson-gold woven cloth.
- Built over `shalya` hero base (turban stripped, muscular terracotta-ochre torso
  & charcoal beard retained) fitted dynamically with bespoke high-detail look-dev
  armor: cracked horned helmet with curved ribbed horns & filigree brow, sculpted
  collar/gorget, cross-chest harness straps with central Sun Medallion, asymmetric
  sculpted shoulder pauldron, and layered crimson-gold dhoti sash.
- Camera transitions from tight headshot helmet silhouette test (F1) -> sculpted
  collar/mask close-up (F2) -> medium upper-body armor breakdown (F3, hero_frame).
"""

from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _catmull_rom(pts: list[Vector], t: float) -> Vector:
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


def _smooth_mesh(obj: bpy.types.Object) -> None:
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def _make_oxidized_bronze_verdigris_mat(name: str = "Mat_Oxidized_Bronze_Verdigris") -> bpy.types.Material:
    """Fast, tactile oxidized bronze shader using Pointiness + Noise/Voronoi verdigris patina."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 22.0
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.68

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 26.0

    # Combine Pointiness + noise to drive verdigris cavities vs antique/burnished bronze
    mul_n = nt.nodes.new("ShaderNodeMath")
    mul_n.operation = "MULTIPLY"
    mul_n.inputs[1].default_value = 0.55
    add_mask = nt.nodes.new("ShaderNodeMath")
    add_mask.operation = "ADD"

    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], mul_n.inputs[0])
    nt.links.new(geom.outputs["Pointiness"], add_mask.inputs[0])
    nt.links.new(mul_n.outputs["Value"], add_mask.inputs[1])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.62
    ramp.color_ramp.elements[0].color = (0.045, 0.25, 0.20, 1.0)    # verdigris teal-green in recesses
    ramp.color_ramp.elements[1].position = 1.02
    ramp.color_ramp.elements[1].color = (0.58, 0.40, 0.16, 1.0)     # worn antique bronze highlight
    e1 = ramp.color_ramp.elements.new(0.74)
    e1.color = (0.10, 0.075, 0.04, 1.0)                             # deep tarnished bronze
    e2 = ramp.color_ramp.elements.new(0.88)
    e2.color = (0.28, 0.19, 0.08, 1.0)                              # oxidized bronze midtone
    nt.links.new(add_mask.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    # Metallic & Roughness coupling (matte verdigris vs metallic bronze)
    met_map = nt.nodes.new("ShaderNodeMapRange")
    met_map.inputs["From Min"].default_value = 0.65
    met_map.inputs["From Max"].default_value = 0.95
    met_map.inputs["To Min"].default_value = 0.08
    met_map.inputs["To Max"].default_value = 0.84
    nt.links.new(add_mask.outputs["Value"], met_map.inputs["Value"])
    nt.links.new(met_map.outputs["Result"], bsdf.inputs["Metallic"])

    rgh_map = nt.nodes.new("ShaderNodeMapRange")
    rgh_map.inputs["From Min"].default_value = 0.65
    rgh_map.inputs["From Max"].default_value = 1.02
    rgh_map.inputs["To Min"].default_value = 0.85
    rgh_map.inputs["To Max"].default_value = 0.34
    nt.links.new(add_mask.outputs["Value"], rgh_map.inputs["Value"])
    nt.links.new(rgh_map.outputs["Result"], bsdf.inputs["Roughness"])

    # Cracked metal relief bump combining Voronoi cracks + Noise pitting
    crk = nt.nodes.new("ShaderNodeMath")
    crk.operation = "MULTIPLY"
    nt.links.new(vor.outputs["Distance"], crk.inputs[0])
    nt.links.new(ns.outputs["Fac"], crk.inputs[1])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.42
    bmp.inputs["Distance"].default_value = 0.015
    nt.links.new(crk.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_horned_helmet(
    head_center: Vector,
    head_r: float,
    bronze_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    eye_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a cracked oxidized-bronze horned helmet with temple-scroll filigree & ribbed horns."""
    root = bpy.data.objects.new("LookDev_Horned_Helmet", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = head_center

    # Clean open-front sculpted bronze skull dome (upper cranium + rear neck guard, no pinched verts)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=head_r * 1.18, location=(0.0, 0.015, 0.035))
    dome = bpy.context.active_object
    dome.name = "Helmet_Cranium_Dome"
    dome.scale = (1.04, 1.12, 1.05)
    bm = bmesh.new()
    bm.from_mesh(dome.data)
    # Delete front-lower face polygons cleanly to frame glowing eyes, nose & beard
    to_del = [f for f in bm.faces if f.calc_center_median().y < -head_r * 0.42 and f.calc_center_median().z < 0.018]
    if to_del:
        bmesh.ops.delete(bm, geom=to_del, context="FACES")
    bm.normal_update()
    bm.to_mesh(dome.data)
    bm.free()
    _smooth_mesh(dome)
    dome.data.materials.append(bronze_mat)
    scene_kit.link_to(dome, coll)
    dome.parent = root

    # Heavy brow ridge visor band
    bpy.ops.mesh.primitive_torus_add(
        major_radius=head_r * 1.16,
        minor_radius=0.022,
        major_segments=32,
        minor_segments=10,
        location=(0.0, 0.0, 0.048),
        rotation=(math.radians(8.0), 0.0, 0.0),
    )
    brow = bpy.context.active_object
    brow.name = "Helmet_Brow_Visor"
    brow.scale = (1.02, 1.14, 1.0)
    _smooth_mesh(brow)
    brow.data.materials.append(bronze_mat)
    scene_kit.link_to(brow, coll)
    brow.parent = root

    # Cheek plate flanges flanking the beard
    for side in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side * head_r * 0.98, -head_r * 0.45, -0.04))
        cheek = bpy.context.active_object
        cheek.name = f"Helmet_CheekPlate_{'L' if side < 0 else 'R'}"
        cheek.scale = (0.035, 0.11, 0.13)
        cheek.rotation_euler = Euler((math.radians(12.0), math.radians(side * -14.0), math.radians(side * -18.0)), "XYZ")
        cheek.data.materials.append(bronze_mat)
        scene_kit.link_to(cheek, coll)
        cheek.parent = root

    # Heavy central nasal & brow ridge guard
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -head_r * 1.16, 0.03))
    nasal = bpy.context.active_object
    nasal.name = "Helmet_Nasal_Guard"
    nasal.scale = (0.032, 0.036, head_r * 0.92)
    nasal.data.materials.append(gold_mat)
    scene_kit.link_to(nasal, coll)
    nasal.parent = root

    # Central forehead crest ridge & top finial spike
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.045, radius2=0.008, depth=0.14, location=(0.0, 0.0, head_r * 1.38))
    finial = bpy.context.active_object
    finial.name = "Helmet_Crown_Finial"
    finial.data.materials.append(gold_mat)
    scene_kit.link_to(finial, coll)
    finial.parent = root

    # Glowing fierce warrior eyes peeking beneath the brow guard
    for side in (-1.0, 1.0):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.012, location=(side * head_r * 0.34, -head_r * 0.96, 0.015))
        eye = bpy.context.active_object
        eye.name = f"Helmet_EyeGlow_{'L' if side < 0 else 'R'}"
        eye.data.materials.append(eye_mat)
        scene_kit.link_to(eye, coll)
        eye.parent = root

    # Raised temple-scroll filigree relief curves along brow & cheeks
    for side in (-1.0, 1.0):
        for idx, pts in enumerate((
            [
                (side * 0.02, -head_r * 1.15, 0.07),
                (side * head_r * 0.65, -head_r * 1.05, 0.09),
                (side * head_r * 1.08, -head_r * 0.45, 0.06),
                (side * head_r * 1.12, -head_r * 0.15, -0.02),
            ],
            [
                (side * head_r * 0.55, -head_r * 1.02, 0.12),
                (side * head_r * 0.85, -head_r * 0.80, 0.16),
                (side * head_r * 0.72, -head_r * 0.52, 0.19),
            ],
        )):
            curve = bpy.data.curves.new(f"Helmet_Filigree_{side:+.0f}_{idx}", "CURVE")
            curve.dimensions = "3D"
            curve.bevel_depth = 0.011
            curve.bevel_resolution = 3
            sp = curve.splines.new("BEZIER")
            sp.bezier_points.add(len(pts) - 1)
            for bp, p in zip(sp.bezier_points, pts):
                bp.co = p
                bp.handle_left_type = "AUTO"
                bp.handle_right_type = "AUTO"
            fil = bpy.data.objects.new(f"Helmet_Filigree_{side:+.0f}_{idx}", curve)
            bpy.context.scene.collection.objects.link(fil)
            curve.materials.append(gold_mat)
            scene_kit.link_to(fil, coll)
            fil.parent = root

        # Sweeping massive ribbed ram/bull horns
        horn_curve = bpy.data.curves.new(f"Helmet_Horn_{side:+.0f}", "CURVE")
        horn_curve.dimensions = "3D"
        horn_curve.bevel_depth = 0.065
        horn_curve.bevel_resolution = 5
        sp = horn_curve.splines.new("BEZIER")
        horn_pts = [
            (side * head_r * 0.95, 0.0, 0.09, 1.00),
            (side * head_r * 1.95, 0.04, 0.19, 0.82),
            (side * head_r * 2.55, 0.18, 0.06, 0.64),
            (side * head_r * 2.30, -0.02, -0.11, 0.40),
            (side * head_r * 1.78, -0.18, -0.06, 0.14),
        ]
        sp.bezier_points.add(len(horn_pts) - 1)
        for bp, (hx, hy, hz, hrad) in zip(sp.bezier_points, horn_pts):
            bp.co = (hx, hy, hz)
            bp.radius = hrad
            bp.handle_left_type = "AUTO"
            bp.handle_right_type = "AUTO"
        horn = bpy.data.objects.new(f"Helmet_Horn_{side:+.0f}", horn_curve)
        bpy.context.scene.collection.objects.link(horn)
        horn_curve.materials.append(bronze_mat)
        scene_kit.link_to(horn, coll)
        horn.parent = root

        # Horn segment ridges along first half of horn curve
        for r_idx in range(6):
            u = r_idx / 5.0
            rx = side * head_r * (1.05 + u * 1.35)
            ry = 0.03 + u * 0.12
            rz = 0.10 + math.sin(u * math.pi) * 0.09
            bpy.ops.mesh.primitive_torus_add(
                major_radius=0.062 - u * 0.022,
                minor_radius=0.011,
                major_segments=20,
                minor_segments=6,
                location=(rx, ry, rz),
                rotation=(0.0, math.radians(side * (75.0 - u * 45.0)), 0.0),
            )
            hr = bpy.context.active_object
            hr.name = f"Horn_Ridge_{side:+.0f}_{r_idx}"
            hr.data.materials.append(gold_mat)
            scene_kit.link_to(hr, coll)
            hr.parent = root

    return root


def _build_armor_harness_and_sash(
    neck_z: float,
    chest_z: float,
    waist_z: float,
    shoulder_w: float,
    bronze_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    sash_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build sculpted collar, cross-chest harness, central Sun Medallion, pauldron & dhoti sash."""
    root = bpy.data.objects.new("LookDev_UpperBody_Harness", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    # 1. Sculpted bronze collar / gorget around neck base
    bpy.ops.mesh.primitive_torus_add(
        major_radius=shoulder_w * 0.36,
        minor_radius=0.042,
        major_segments=36,
        minor_segments=12,
        location=(0.0, -0.02, neck_z - 0.03),
        rotation=(math.radians(14.0), 0.0, 0.0),
    )
    collar = bpy.context.active_object
    collar.name = "Armor_Bronze_Collar"
    collar.scale = (1.12, 0.95, 1.35)
    _smooth_mesh(collar)
    collar.data.materials.append(bronze_mat)
    scene_kit.link_to(collar, coll)
    collar.parent = root

    for idx in range(7):
        ang = math.radians(-145.0 + idx * 18.0)
        mx = math.cos(ang) * shoulder_w * 0.39
        my = math.sin(ang) * shoulder_w * 0.34 - 0.02
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16,
            radius=0.026,
            depth=0.024,
            location=(mx, my, neck_z - 0.055),
            rotation=(math.radians(78.0), 0.0, ang + math.radians(90.0)),
        )
        stud = bpy.context.active_object
        stud.name = f"Collar_Medallion_{idx}"
        _smooth_mesh(stud)
        stud.data.materials.append(gold_mat)
        scene_kit.link_to(stud, coll)
        stud.parent = root

    # 2. Cross-chest harness straps converging at sternum
    med_pos = Vector((0.0, -0.185, chest_z))
    for side in (-1.0, 1.0):
        for target_z, tag in ((neck_z + 0.02, "Upper"), (waist_z + 0.04, "Lower")):
            p0 = med_pos
            p1 = Vector((side * shoulder_w * 0.56, -0.02, target_z))
            mid = (p0 + p1) * 0.5 + Vector((0.0, -0.035, 0.0))
            curve = bpy.data.curves.new(f"Harness_Strap_{side:+.0f}_{tag}", "CURVE")
            curve.dimensions = "3D"
            curve.bevel_depth = 0.022
            curve.bevel_resolution = 3
            sp = curve.splines.new("BEZIER")
            sp.bezier_points.add(2)
            for bp, pt in zip(sp.bezier_points, (p0, mid, p1)):
                bp.co = pt
                bp.handle_left_type = "AUTO"
                bp.handle_right_type = "AUTO"
            strap = bpy.data.objects.new(f"Harness_Strap_{side:+.0f}_{tag}", curve)
            bpy.context.scene.collection.objects.link(strap)
            curve.materials.append(bronze_mat)
            scene_kit.link_to(strap, coll)
            strap.parent = root

    # 3. Large embossed Central Sun Medallion at sternum
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=0.095,
        depth=0.036,
        location=med_pos,
        rotation=(math.radians(82.0), 0.0, 0.0),
    )
    med = bpy.context.active_object
    med.name = "Central_Sun_Medallion"
    _smooth_mesh(med)
    med.data.materials.append(bronze_mat)
    scene_kit.link_to(med, coll)
    med.parent = root

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.088,
        minor_radius=0.014,
        major_segments=32,
        minor_segments=10,
        location=(med_pos.x, med_pos.y - 0.015, med_pos.z),
        rotation=(math.radians(82.0), 0.0, 0.0),
    )
    med_ring = bpy.context.active_object
    med_ring.name = "Sun_Medallion_Rim"
    _smooth_mesh(med_ring)
    med_ring.data.materials.append(gold_mat)
    scene_kit.link_to(med_ring, coll)
    med_ring.parent = root

    for i in range(12):
        ang = (math.tau * i) / 12.0
        bpy.ops.mesh.primitive_cone_add(
            vertices=6,
            radius1=0.018,
            radius2=0.003,
            depth=0.055,
            location=(med_pos.x + math.cos(ang) * 0.11, med_pos.y - 0.01, med_pos.z + math.sin(ang) * 0.11),
            rotation=(0.0, math.radians(-90.0), ang),
        )
        ray = bpy.context.active_object
        ray.name = f"Sun_Ray_{i:02d}"
        ray.data.materials.append(gold_mat)
        scene_kit.link_to(ray, coll)
        ray.parent = root

    # 4. Asymmetric sculpted bronze shoulder pauldron (prominent left shoulder + lighter right brace)
    for side, scale_f, layers in ((-1.0, 1.0, 3), (1.0, 0.72, 2)):
        for l_idx in range(layers):
            bpy.ops.mesh.primitive_uv_sphere_add(
                segments=24,
                ring_count=16,
                radius=(0.14 - l_idx * 0.018) * scale_f,
                location=(side * (shoulder_w * 0.86 + l_idx * 0.03), 0.0, neck_z - 0.06 - l_idx * 0.055),
            )
            pauld = bpy.context.active_object
            pauld.name = f"Shoulder_Pauldron_{side:+.0f}_{l_idx}"
            pauld.scale = (1.15, 1.25, 0.62)
            pauld.rotation_euler = Euler((0.0, math.radians(side * (24.0 + l_idx * 10.0)), 0.0), "XYZ")
            _smooth_mesh(pauld)
            pauld.data.materials.append(bronze_mat if l_idx % 2 == 0 else gold_mat)
            scene_kit.link_to(pauld, coll)
            pauld.parent = root

    # 5. Ornate bronze waist belt & layered crimson-gold dhoti sash
    bpy.ops.mesh.primitive_torus_add(
        major_radius=shoulder_w * 0.56,
        minor_radius=0.036,
        major_segments=36,
        minor_segments=12,
        location=(0.0, 0.0, waist_z),
    )
    belt = bpy.context.active_object
    belt.name = "Armor_Waist_Belt"
    belt.scale = (1.08, 0.88, 1.4)
    _smooth_mesh(belt)
    belt.data.materials.append(bronze_mat)
    scene_kit.link_to(belt, coll)
    belt.parent = root

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=shoulder_w * 0.62,
        depth=0.38,
        location=(0.0, 0.0, waist_z - 0.16),
    )
    sash = bpy.context.active_object
    sash.name = "Crimson_Gold_Dhoti_Sash"
    sash.scale = (1.10, 0.90, 1.0)
    _smooth_mesh(sash)
    sash.data.materials.append(sash_mat)
    scene_kit.link_to(sash, coll)
    sash.parent = root

    return root


def build(spec: dict, frames: int = 48) -> int:
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.05

    col_studio = scene_kit.make_collection("REF0017_Studio_Void")
    col_char = scene_kit.make_collection("REF0017_Warrior_LookDev")
    col_lit = scene_kit.make_collection("REF0017_Cam_Lights")

    # Pure black studio look-dev world
    scene_kit.setup_world_sky(
        horizon_col=(0.002, 0.002, 0.003, 1.0),
        mid_col=(0.001, 0.001, 0.002, 1.0),
        zenith_col=(0.0, 0.0, 0.0, 1.0),
        strength=0.05,
    )

    mat_backdrop = scene_kit.make_flat_mat("Mat_Studio_PureBlack", (0.002, 0.002, 0.002, 1.0), roughness=0.98)
    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.0, 3.2, 1.5), rotation=(math.radians(90.0), 0.0, 0.0))
    bg_plane = bpy.context.active_object
    bg_plane.name = "Studio_Black_Backdrop"
    bg_plane.data.materials.append(mat_backdrop)
    scene_kit.link_to(bg_plane, col_studio)

    mat_bronze = _make_oxidized_bronze_verdigris_mat("Mat_Oxidized_Bronze_Verdigris")
    mat_gold_filigree = scene_kit.make_painterly_mat(
        "Mat_Filigree_BronzeGold",
        dark_col=(0.14, 0.18, 0.14, 1.0),
        mid_col=(0.56, 0.38, 0.14, 1.0),
        bright_col=(0.94, 0.72, 0.30, 1.0),
        roughness=0.28,
        metallic=0.90,
        bump_strength=0.22,
    )
    mat_terracotta = scene_kit.make_painterly_mat(
        "Mat_Terracotta_Ochre_Skin",
        dark_col=(0.24, 0.08, 0.04, 1.0),
        mid_col=(0.48, 0.18, 0.09, 1.0),
        bright_col=(0.64, 0.28, 0.14, 1.0),
        roughness=0.56,
        bump_strength=0.16,
        noise_scale=28.0,
    )
    mat_charcoal = scene_kit.make_painterly_mat(
        "Mat_Charcoal_Beard",
        dark_col=(0.015, 0.015, 0.018, 1.0),
        mid_col=(0.04, 0.038, 0.042, 1.0),
        bright_col=(0.09, 0.085, 0.09, 1.0),
        roughness=0.84,
    )
    mat_sash = scene_kit.make_painterly_mat(
        "Mat_Crimson_Gold_Sash",
        dark_col=(0.16, 0.015, 0.02, 1.0),
        mid_col=(0.48, 0.045, 0.04, 1.0),
        bright_col=(0.88, 0.54, 0.16, 1.0),
        roughness=0.58,
        bump_strength=0.26,
        noise_scale=18.0,
    )
    mat_eye = scene_kit.make_emissive_mat("Mat_Warrior_FierceEye", (1.0, 0.42, 0.08, 1.0), strength=4.5)

    # 1. Import Shalya Warrior Base, remove turban meshes, apply terracotta-ochre look-dev skin
    warrior_root = bpy.data.objects.new("LookDev_Warrior_Turntable", None)
    bpy.context.scene.collection.objects.link(warrior_root)
    scene_kit.link_to(warrior_root, col_char)

    shalya = scene_kit.import_hero(
        "shalya",
        "Warrior_Body_Base",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=1.90,
        ground=True,
        coll=col_char,
    )
    head_center = Vector((0.0, 0.0, 1.72))
    head_r = 0.115
    neck_z, chest_z, waist_z, shoulder_w = 1.54, 1.34, 1.02, 0.28

    if shalya:
        shalya.parent = warrior_root
        head_objs = []
        body_objs = []
        for o in list(shalya.children_recursive):
            if o.type != "MESH":
                continue
            nm = o.name.lower()
            if "turban" in nm:
                o.hide_render = True
                o.hide_viewport = True
            elif "beard" in nm or "moustache" in nm:
                scene_kit.apply_material(o, mat_charcoal)
            elif "head" in nm:
                scene_kit.apply_material(o, mat_terracotta)
                head_objs.append(o)
            else:
                scene_kit.apply_material(o, mat_terracotta)
                body_objs.append(o)

        bpy.context.view_layer.update()
        if head_objs:
            hmn, hmx = scene_kit.world_bounds(head_objs)
            head_center = Vector(((hmn.x + hmx.x) * 0.5, (hmn.y + hmx.y) * 0.5, (hmn.z + hmx.z) * 0.5))
            # Clamp to true cranium radius (excluding side hair locks) so helmet fits snugly
            head_r = min(0.118, max(0.098, (hmx.x - hmn.x) * 0.34))
            neck_z = hmn.z - 0.04
        if body_objs:
            bmn, bmx = scene_kit.world_bounds(body_objs)
            chest_z = bmn.z + (bmx.z - bmn.z) * 0.72
            waist_z = bmn.z + (bmx.z - bmn.z) * 0.50
            shoulder_w = max(0.24, (bmx.x - bmn.x) * 0.38)

    # 2. Fit Bespoke Cracked Oxidized-Bronze Horned Helmet & Upper-Body Armor Breakdown
    helmet = _build_horned_helmet(head_center, head_r, mat_bronze, mat_gold_filigree, mat_eye, col_char)
    helmet.parent = warrior_root

    harness = _build_armor_harness_and_sash(
        neck_z=neck_z,
        chest_z=chest_z,
        waist_z=waist_z,
        shoulder_w=shoulder_w,
        bronze_mat=mat_bronze,
        gold_mat=mat_gold_filigree,
        sash_mat=mat_sash,
        coll=col_char,
    )
    harness.parent = warrior_root

    # Subtle look-dev turntable sway + snarling armor-fitting breath
    turntable_keys = [
        (1,                    (0.0, 0.0,  -8.0)),
        (round(frames * 0.34), (0.0, 0.0,   8.0)),
        (round(frames * 0.64), (-2.0, 0.0, -4.0)),
        (frames,               (0.0, 0.0,   3.0)),
    ]
    for f, rdeg in turntable_keys:
        fc = max(1, min(frames, f))
        warrior_root.rotation_euler = Euler(tuple(math.radians(a) for a in rdeg), "XYZ")
        warrior_root.keyframe_insert("rotation_euler", frame=fc)

    # 3. Soft Directional Overhead Studio Key + Cool Slate Rim + Warm Terracotta Bounce
    scene_kit.add_area_light(
        "Overhead_Studio_Key",
        loc=(-0.9, -1.35, 2.75),
        target=(0.0, 0.0, 1.52),
        energy=220.0,
        size=1.35,
        color=(1.0, 0.94, 0.86),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Cool_Edge_Rim",
        loc=(1.45, 1.15, 2.05),
        target=(0.0, 0.0, 1.55),
        energy=140.0,
        size=1.1,
        color=(0.58, 0.72, 0.88),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Warm_Bounce_Fill",
        loc=(0.55, -1.65, 0.75),
        target=(0.0, 0.0, 1.35),
        energy=45.0,
        size=1.6,
        color=(1.0, 0.68, 0.44),
        coll=col_lit,
    )

    # 4. Studio Look-Dev Camera: Tight Headshot (F1) -> Collar Close-Up (F2) -> Upper-Body Breakdown (F3)
    hero_frame = max(1, min(frames, round(frames * 0.78)))

    cam_data = bpy.data.cameras.new("Ref0017_LookDev_Cam")
    cam_data.lens = 42.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 100.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 4.5

    cam = bpy.data.objects.new("Ref0017_LookDev_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    cam_pts = [
        Vector((0.0, -1.18, head_center.z + 0.08)),    # F1: Tight symmetrical horned helmet silhouette over black
        Vector((-0.08, -1.12, head_center.z - 0.04)),  # F2: Backstage close-up on brow relief & sculpted collar
        Vector((0.04, -2.25, chest_z + 0.22)),         # F3 pullback
        Vector((0.0, -2.85, chest_z + 0.24)),          # F3 (hero_frame): Full upper-body armor + horned helmet + sash
    ]
    tgt_pts = [
        Vector((0.0, 0.0, head_center.z + 0.05)),
        Vector((0.0, 0.0, neck_z + 0.08)),
        Vector((0.0, 0.0, chest_z + 0.18)),
        Vector((0.0, 0.0, chest_z + 0.18)),
    ]

    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        pos = _catmull_rom(cam_pts, t)
        tgt = _catmull_rom(tgt_pts, t)
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.dof.focus_distance = max(0.4, (tgt - pos).length * 0.96)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return hero_frame
