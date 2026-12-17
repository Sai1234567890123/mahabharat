"""Bespoke Blender scene module for CON-0037: Kiritamukuta & Pleated Silk Blueprint (Costume Bible).

Matches work/contact_sheets/REF-0013_Df4IwpEiCe6.jpg & manifest spec:
- Ajanta-revival classical Indian costume look-dev studio on warm diffused ivory
  parchment cyclorama backdrop.
- Central royal deity/hero (`krishna`) in graceful tribhanga stance atop a blooming
  pink-gold lotus pedestal, outfitted with sheer pleated ivory-gold silk dhoti,
  pearl mekhala hip-chain, coiled keyura armlets, and tapered Kiritamukuta crown.
- Flanking costume-bible inspection pedestals displaying an enlarged rotating
  Kiritamukuta crown study (left) and pearl mekhala + keyura jewelry/bow kit (right).
- Soft diffused ivory lighting, delicate golden aura halo behind the crown, and
  gentle medium look-dev inspection camera glide.
"""

from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Euler

import scene_kit


def _make_sheer_pleated_silk_mat(name: str = "Mat_Sheer_Pleated_Silk") -> bpy.types.Material:
    """Create a warm ivory-cream sheer silk shader with subtle golden-ochre weave & sheen."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.38)
    scene_kit._set_bsdf(bsdf, "Sheen Weight", 0.85)
    scene_kit._set_bsdf(bsdf, "Subsurface Weight", 0.25)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 14.0
    wave.inputs["Distortion"].default_value = 2.2

    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.20
    rmp.color_ramp.elements[0].color = (0.76, 0.64, 0.46, 1.0)
    rmp.color_ramp.elements[1].position = 0.82
    rmp.color_ramp.elements[1].color = (0.98, 0.94, 0.86, 1.0)

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22

    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(wave.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_kiritamukuta(
    name: str,
    loc: tuple[float, float, float],
    scale: float,
    gold_mat: bpy.types.Material,
    pearl_mat: bpy.types.Material,
    ruby_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build an authentic tapered multi-tiered Indian Kiritamukuta crown with pearl bands."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.scale = (scale, scale, scale)

    tiers = [
        (0.03, 0.145, 0.132, 0.07, gold_mat),
        (0.10, 0.125, 0.102, 0.10, gold_mat),
        (0.19, 0.096, 0.072, 0.10, ruby_mat),
        (0.28, 0.068, 0.038, 0.11, gold_mat),
        (0.37, 0.034, 0.008, 0.10, gold_mat),
    ]
    for idx, (z_c, r1, r2, h, mat_u) in enumerate(tiers):
        bpy.ops.mesh.primitive_cone_add(
            vertices=20,
            radius1=r1,
            radius2=r2,
            depth=h,
            location=(0.0, 0.0, z_c),
        )
        c = bpy.context.active_object
        c.name = f"{name}_Tier_{idx}"
        c.data.materials.append(mat_u)
        scene_kit.link_to(c, coll)
        c.parent = root

    # Pearl-encrusted tier rings & lotus bud finial
    for r_idx, (z_p, rad_p, count) in enumerate(((0.065, 0.135, 14), (0.15, 0.112, 12), (0.24, 0.084, 10))):
        for p in range(count):
            ang = (p / count) * math.tau
            bpy.ops.mesh.primitive_uv_sphere_add(
                segments=10,
                ring_count=6,
                radius=0.014,
                location=(math.cos(ang) * rad_p, math.sin(ang) * rad_p, z_p),
            )
            pearl = bpy.context.active_object
            pearl.name = f"{name}_Pearl_{r_idx}_{p}"
            pearl.data.materials.append(pearl_mat)
            scene_kit.link_to(pearl, coll)
            pearl.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.022, location=(0.0, 0.0, 0.435))
    finial = bpy.context.active_object
    finial.name = f"{name}_Kalasha_Finial"
    finial.scale = (1.0, 1.0, 1.45)
    finial.data.materials.append(gold_mat)
    scene_kit.link_to(finial, coll)
    finial.parent = root
    return root


def _build_pleated_dhoti_and_mekhala(
    silk_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    pearl_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build sculpted sheer pleated silk dhoti, pearl mekhala hip-chain & keyura armlets."""
    root = bpy.data.objects.new("Pleated_Silk_Costume_Kit", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    # Pleated silk dhoti skirt with deep classical flute folds
    bm = bmesh.new()
    segs = 36
    rings = 10
    grid = []
    for r in range(rings):
        u = r / (rings - 1)
        row = []
        rx = 0.165 + 0.095 * math.sin(u * math.pi * 0.7)
        ry = 0.125 + 0.065 * math.sin(u * math.pi * 0.7)
        z = 0.96 - u * 0.88
        for s in range(segs):
            ang = (s / segs) * math.tau
            pleat = 0.018 * math.sin(ang * 16.0) * (0.35 + u)
            row.append(bm.verts.new((math.cos(ang) * (rx + pleat), math.sin(ang) * (ry + pleat), z)))
        grid.append(row)
    for r in range(rings - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((grid[r][s], grid[r][sn], grid[r + 1][sn], grid[r + 1][s]))
    bm.normal_update()
    mesh = bpy.data.meshes.new("Pleated_Silk_Dhoti_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    dhoti = bpy.data.objects.new("Pleated_Silk_Dhoti", mesh)
    bpy.context.scene.collection.objects.link(dhoti)
    dhoti.data.materials.append(silk_mat)
    scene_kit.link_to(dhoti, coll)
    dhoti.parent = root

    # Ornate Mekhala hip-girdle + draped pearl swags
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.175,
        minor_radius=0.020,
        major_segments=32,
        minor_segments=8,
        location=(0.0, 0.0, 0.97),
    )
    girdle = bpy.context.active_object
    girdle.name = "Mekhala_Gold_Band"
    girdle.scale = (1.06, 0.82, 1.0)
    girdle.data.materials.append(gold_mat)
    scene_kit.link_to(girdle, coll)
    girdle.parent = root

    for swag_idx in range(18):
        ang = (swag_idx / 18.0) * math.tau
        drop = 0.045 * abs(math.sin(ang * 3.0))
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=8,
            ring_count=6,
            radius=0.016,
            location=(math.cos(ang) * 0.195, math.sin(ang) * 0.155, 0.92 - drop),
        )
        p = bpy.context.active_object
        p.name = f"Mekhala_Pearl_{swag_idx:02d}"
        p.data.materials.append(pearl_mat)
        scene_kit.link_to(p, coll)
        p.parent = root

    # Keyura coiled upper armlets
    for side, x_pos in (("L", -0.21), ("R", 0.21)):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.062,
            minor_radius=0.014,
            major_segments=20,
            minor_segments=8,
            location=(x_pos, 0.0, 1.32),
            rotation=(0.0, math.radians(16.0 if side == "L" else -16.0), 0.0),
        )
        armlet = bpy.context.active_object
        armlet.name = f"Keyura_Armlet_{side}"
        armlet.data.materials.append(gold_mat)
        scene_kit.link_to(armlet, coll)
        armlet.parent = root

    return root


def _build_lotus_plinth(
    loc: tuple[float, float, float],
    scale: float,
    petal_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build an Ajanta-style blooming pink lotus pedestal."""
    root = bpy.data.objects.new("Ajanta_Lotus_Plinth", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.scale = (scale, scale, scale)

    bm = bmesh.new()
    for ring_i, (count, r_ring, tilt_deg, z_off) in enumerate((
        (12, 0.56, 48.0, 0.08),
        (10, 0.40, 28.0, 0.15),
    )):
        for i in range(count):
            ang = ((i + 0.5 * ring_i) / count) * math.tau
            pos = (math.cos(ang) * r_ring, math.sin(ang) * r_ring, z_off)
            rot = Euler((0.0, math.radians(tilt_deg), ang), "XYZ").to_matrix()
            res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.14)
            for v in res["verts"]:
                v.co.x *= 0.92
                v.co.y *= 0.68
                v.co.z *= 0.24
                v.co = (rot @ v.co)
                v.co.x += pos[0]
                v.co.y += pos[1]
                v.co.z += pos[2]
    bm.normal_update()
    mesh = bpy.data.meshes.new("Lotus_Plinth_Petals_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    petals = bpy.data.objects.new("Lotus_Plinth_Petals", mesh)
    bpy.context.scene.collection.objects.link(petals)
    petals.data.materials.append(petal_mat)
    scene_kit.link_to(petals, coll)
    petals.parent = root

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.36, depth=0.12, location=(0.0, 0.0, 0.20))
    cap = bpy.context.active_object
    cap.name = "Lotus_Gold_Top"
    cap.data.materials.append(gold_mat)
    scene_kit.link_to(cap, coll)
    cap.parent = root
    return root


def _add_ivory_halo(loc: tuple[float, float, float], radius: float, coll: bpy.types.Collection) -> None:
    """Add a soft luminous ivory-gold Ajanta halo behind the figure's crown."""
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=radius, fill_type="NGON", location=loc)
    disc = bpy.context.active_object
    disc.name = "Ajanta_Crown_Halo"
    disc.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
    disc.visible_shadow = False
    scene_kit.link_to(disc, coll)

    m = bpy.data.materials.new("Mat_Soft_Ivory_Halo")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.88, 0.56, 1.0)
    em.inputs["Strength"].default_value = 1.8

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    inv_r = 1.0 / max(0.01, radius)
    mp.inputs["Scale"].default_value = (inv_r, inv_r, inv_r)
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.0
    rmp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rmp.color_ramp.elements[1].position = 0.90
    rmp.color_ramp.elements[1].color = (0.85, 0.85, 0.85, 1.0)

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    disc.data.materials.append(m)


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -1.15

    col_stage = scene_kit.make_collection("CON0037_ParchmentStage")
    col_hero = scene_kit.make_collection("CON0037_CostumeHero")
    col_kit = scene_kit.make_collection("CON0037_BlueprintKit")
    col_lit = scene_kit.make_collection("CON0037_Lights")

    # Soft diffused ivory & sandstone parchment atmosphere
    scene_kit.setup_world_sky(
        horizon_col=(0.86, 0.76, 0.60, 1.0),
        mid_col=(0.90, 0.82, 0.68, 1.0),
        zenith_col=(0.82, 0.72, 0.58, 1.0),
        strength=0.45,
    )

    mat_parchment = scene_kit.make_painterly_mat(
        "Mat_Ivory_Parchment",
        (0.76, 0.64, 0.48, 1.0),
        (0.88, 0.78, 0.62, 1.0),
        (0.96, 0.90, 0.78, 1.0),
        roughness=0.88,
        bump_strength=0.14,
        noise_scale=5.0,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Antique_Jewelry_Gold",
        (0.32, 0.20, 0.04, 1.0),
        (0.82, 0.60, 0.16, 1.0),
        (1.0, 0.88, 0.46, 1.0),
        roughness=0.26,
        metallic=0.86,
        bump_strength=0.12,
        noise_scale=16.0,
    )
    mat_pearl = scene_kit.make_painterly_mat(
        "Mat_Lustrous_Pearl",
        (0.78, 0.76, 0.72, 1.0),
        (0.94, 0.92, 0.88, 1.0),
        (1.0, 0.99, 0.97, 1.0),
        roughness=0.20,
        metallic=0.05,
        bump_strength=0.04,
    )
    mat_ruby = scene_kit.make_painterly_mat(
        "Mat_Crimson_Jewel",
        (0.24, 0.02, 0.03, 1.0),
        (0.58, 0.06, 0.08, 1.0),
        (0.85, 0.16, 0.14, 1.0),
        roughness=0.22,
        metallic=0.12,
    )
    mat_lotus = scene_kit.make_painterly_mat(
        "Mat_Ajanta_Lotus",
        (0.58, 0.24, 0.28, 1.0),
        (0.88, 0.50, 0.54, 1.0),
        (0.98, 0.78, 0.80, 1.0),
        roughness=0.55,
    )
    mat_silk = _make_sheer_pleated_silk_mat()

    # Smooth curved parchment backdrop + floor
    bpy.ops.mesh.primitive_plane_add(size=18.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Parchment_Studio_Floor"
    floor.data.materials.append(mat_parchment)
    scene_kit.link_to(floor, col_stage)

    bpy.ops.mesh.primitive_plane_add(
        size=16.0,
        location=(0.0, 2.8, 3.8),
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    wall = bpy.context.active_object
    wall.name = "Parchment_Mural_Backdrop"
    wall.data.materials.append(mat_parchment)
    scene_kit.link_to(wall, col_stage)

    # Central hero on blooming lotus pedestal in graceful tribhanga stance
    lotus = _build_lotus_plinth((0.0, 0.0, 0.0), 1.05, mat_lotus, mat_gold, col_hero)

    hero_root = bpy.data.objects.new("Tribhanga_Costume_Root", None)
    bpy.context.scene.collection.objects.link(hero_root)
    scene_kit.link_to(hero_root, col_hero)
    hero_root.location = (0.0, 0.0, 0.24)

    hero = scene_kit.import_hero(
        "krishna",
        "Hero_Costume_Model",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 6.0),
        target_height=1.82,
        ground=True,
        coll=col_hero,
    )
    if hero:
        hero.parent = hero_root

    # Sheer pleated ivory silk dhoti, pearl mekhala hip-chain & keyura armlets
    costume_kit = _build_pleated_dhoti_and_mekhala(mat_silk, mat_gold, mat_pearl, col_hero)
    costume_kit.parent = hero_root

    # Crown mounted gracefully atop hero head
    hero_crown = _build_kiritamukuta(
        "Hero_Kiritamukuta",
        loc=(0.0, -0.01, 1.72),
        scale=0.88,
        gold_mat=mat_gold,
        pearl_mat=mat_pearl,
        ruby_mat=mat_ruby,
        coll=col_hero,
    )
    hero_crown.parent = hero_root

    # Gentle tribhanga S-curve sway + graceful blessing flow
    scene_kit.key_transform(
        hero_root,
        1,
        frames,
        rot_start_deg=(0.0, -2.5, -5.0),
        rot_end_deg=(0.0, 2.5, 8.0),
    )

    _add_ivory_halo((0.0, 0.55, 1.98), 0.72, col_hero)

    # Left blueprint inspection pedestal: Enlarged rotating Kiritamukuta Crown study
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.42, depth=0.65, location=(-1.45, 0.15, 0.325))
    ped_l = bpy.context.active_object
    ped_l.name = "Blueprint_Pedestal_Crown"
    ped_l.data.materials.append(mat_parchment)
    scene_kit.link_to(ped_l, col_kit)

    crown_study = _build_kiritamukuta(
        "Blueprint_Kiritamukuta_Study",
        loc=(-1.45, 0.15, 0.70),
        scale=1.65,
        gold_mat=mat_gold,
        pearl_mat=mat_pearl,
        ruby_mat=mat_ruby,
        coll=col_kit,
    )
    scene_kit.key_transform(
        crown_study,
        1,
        frames,
        rot_start_deg=(0.0, 0.0, -20.0),
        rot_end_deg=(0.0, 0.0, 65.0),
    )

    # Right blueprint inspection pedestal: Royal armor/bow & mekhala jewelry detail
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.42, depth=0.65, location=(1.45, 0.15, 0.325))
    ped_r = bpy.context.active_object
    ped_r.name = "Blueprint_Pedestal_Jewelry"
    ped_r.data.materials.append(mat_parchment)
    scene_kit.link_to(ped_r, col_kit)

    bow_prop = scene_kit.import_mesh(
        "SM_krk_great_bow",
        "Blueprint_Royal_Bow",
        loc=(1.45, 0.15, 0.72),
        rot_deg=(90.0, 0.0, -18.0),
        target_size=0.95,
        ground=True,
        mat=mat_gold,
        coll=col_kit,
    )
    if bow_prop:
        scene_kit.key_transform(
            bow_prop,
            1,
            frames,
            rot_start_deg=(90.0, 0.0, -18.0),
            rot_end_deg=(90.0, 0.0, 42.0),
        )

    # Soft diffused ivory lighting (balanced painterly Ajanta exposure)
    scene_kit.add_area_light(
        "Soft_Ivory_Key",
        loc=(-2.6, -4.2, 3.6),
        target=(0.0, 0.0, 1.25),
        energy=320.0,
        size=5.5,
        color=(1.0, 0.96, 0.88),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Soft_Parchment_Fill",
        loc=(3.2, -3.6, 2.4),
        target=(0.0, 0.0, 1.2),
        energy=210.0,
        size=6.5,
        color=(0.98, 0.92, 0.82),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Warm_Gold_Crown_Rim",
        loc=(0.0, 1.8, 3.2),
        target=(0.0, 0.0, 1.5),
        energy=160.0,
        size=3.0,
        color=(1.0, 0.86, 0.56),
        coll=col_lit,
    )

    # Medium look-dev inspection camera gliding gently across the costume blueprint
    scene_kit.add_animated_camera(
        "Costume_Inspection_Cam_CON0037",
        loc_start=(-0.38, -4.85, 1.42),
        loc_end=(0.38, -4.65, 1.46),
        target_start=(0.0, 0.0, 1.22),
        target_end=(0.0, 0.0, 1.25),
        lens_mm=45.0,
        frames=frames,
        fstop=4.5,
        coll=col_lit,
    )

    return max(1, round(frames * 0.5))
