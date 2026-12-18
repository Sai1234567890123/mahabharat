"""Bespoke Blender scene module for REF-0013: Ajanta-Revival Gaja-Lakshmi & Golden Coin Shower.

Matches work/contact_sheets/REF-0013_Df4IwpEiCe6.jpg & manifest spec:
- Warm sandstone parchment mural backdrop with soft luminous parchment wash and
  delicate golden aura rim halos behind the deities.
- Hierarchical mythic scale composition: towering Gaja-Lakshmi on the left atop a
  blooming rose-pink lotus pedestal, adorned with Kiritamukuta crown, pearl/gold
  mekhala belt, keyura armlets, and sheer pleated ivory silk drapery, with an
  auspicious white Gaja (elephant) silhouette above her raised lotus hand.
- Smaller mortal devotee (Adi Shankara) kneeling lower right holding an antique
  gold bowl (`Urli`) balanced by a dusty-lavender/ivory devotee attendant on the right.
- Curving stream of golden coins cascading from Gaja-Lakshmi's blessing hand into
  the bowl and overflowing into a golden mound below.
- Flat classical Indian mural camera (52mm) with gentle gallery Ken-Burns motion.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_lotus_pedestal(
    loc: tuple[float, float, float],
    scale: float,
    petal_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a multi-layered blooming rose-pink lotus pedestal (Padmapitha)."""
    root = bpy.data.objects.new("GajaLakshmi_Lotus_Pedestal", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.scale = (scale, scale, scale)

    bm = bmesh.new()
    for layer_idx, (count, r_ring, tilt_deg, z_off, p_len) in enumerate((
        (12, 0.58, 52.0, 0.08, 0.44),
        (10, 0.44, 34.0, 0.16, 0.38),
        (8,  0.30, 18.0, 0.22, 0.30),
    )):
        for i in range(count):
            ang = ((i + 0.5 * layer_idx) / count) * math.tau
            pos = Vector((math.cos(ang) * r_ring, math.sin(ang) * r_ring, z_off))
            rot = Euler((0.0, math.radians(tilt_deg), ang), "XYZ").to_matrix().to_4x4()
            res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.14)
            for v in res["verts"]:
                v.co.x *= p_len * 2.2
                v.co.y *= 0.85
                v.co.z *= 0.28
                v.co = pos + (rot.to_3x3() @ v.co)
    bm.normal_update()
    mesh = bpy.data.meshes.new("Lotus_Petals_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    petals = bpy.data.objects.new("Lotus_Petals", mesh)
    bpy.context.scene.collection.objects.link(petals)
    petals.data.materials.append(petal_mat)
    scene_kit.link_to(petals, coll)
    petals.parent = root

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.38, depth=0.14, location=(0.0, 0.0, 0.24))
    seed_pod = bpy.context.active_object
    seed_pod.name = "Lotus_Gold_Seat"
    seed_pod.data.materials.append(gold_mat)
    scene_kit.link_to(seed_pod, coll)
    seed_pod.parent = root
    return root


def _build_kiritamukuta_crown(
    gold_mat: bpy.types.Material,
    crimson_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create an ornate classical Indian tiered Kiritamukuta crown."""
    root = bpy.data.objects.new("Kiritamukuta_Crown", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    tiers = [
        (0.0, 0.135, 0.125, 0.08, gold_mat),
        (0.08, 0.115, 0.095, 0.11, gold_mat),
        (0.18, 0.088, 0.068, 0.11, crimson_mat),
        (0.28, 0.062, 0.032, 0.12, gold_mat),
        (0.38, 0.028, 0.005, 0.10, gold_mat),
    ]
    for idx, (z_c, r1, r2, h, mat_u) in enumerate(tiers):
        bpy.ops.mesh.primitive_cone_add(
            vertices=16,
            radius1=r1,
            radius2=r2,
            depth=h,
            location=(0.0, 0.0, z_c),
        )
        t = bpy.context.active_object
        t.name = f"Crown_Tier_{idx}"
        t.data.materials.append(mat_u)
        scene_kit.link_to(t, coll)
        t.parent = root
    return root


def _build_classical_drapery_and_ornaments(
    silk_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    crimson_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build classical Indian pleated silk dhoti folds, mekhala belt & keyura armlets."""
    root = bpy.data.objects.new("Classical_Ornaments_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    # Pleated sheer ivory silk dhoti / saree wrap skirt
    bm = bmesh.new()
    segs = 24
    rings = 8
    verts = []
    for r in range(rings):
        u = r / (rings - 1)
        row = []
        rad_x = 0.17 + 0.09 * math.sin(u * math.pi * 0.65)
        rad_y = 0.13 + 0.06 * math.sin(u * math.pi * 0.65)
        z = 0.96 - u * 0.86
        for s in range(segs):
            ang = (s / segs) * math.tau
            pleat = 0.014 * math.sin(ang * 12.0) * (0.4 + u)
            row.append(bm.verts.new((math.cos(ang) * (rad_x + pleat), math.sin(ang) * (rad_y + pleat), z)))
        verts.append(row)
    for r in range(rings - 1):
        for s in range(segs):
            s_next = (s + 1) % segs
            bm.faces.new((verts[r][s], verts[r][s_next], verts[r + 1][s_next], verts[r + 1][s]))
    bm.normal_update()
    m_silk = bpy.data.meshes.new("Pleated_Silk_Dhoti_Mesh")
    bm.to_mesh(m_silk)
    bm.free()
    skirt = bpy.data.objects.new("Pleated_Silk_Dhoti", m_silk)
    bpy.context.scene.collection.objects.link(skirt)
    skirt.data.materials.append(silk_mat)
    scene_kit.link_to(skirt, coll)
    skirt.parent = root

    # Ornate Mekhala waist girdle & pearl tassels
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.175,
        minor_radius=0.022,
        major_segments=32,
        minor_segments=8,
        location=(0.0, 0.0, 0.98),
    )
    belt = bpy.context.active_object
    belt.name = "Mekhala_Belt"
    belt.scale = (1.05, 0.82, 1.0)
    belt.data.materials.append(gold_mat)
    scene_kit.link_to(belt, coll)
    belt.parent = root

    # Keyura armlets + gold necklace
    for side, x_pos in (("L", -0.22), ("R", 0.22)):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.065,
            minor_radius=0.014,
            major_segments=20,
            minor_segments=8,
            location=(x_pos, 0.0, 1.32),
            rotation=(0.0, math.radians(15.0 if side == "L" else -15.0), 0.0),
        )
        armlet = bpy.context.active_object
        armlet.name = f"Keyura_Armlet_{side}"
        armlet.data.materials.append(gold_mat)
        scene_kit.link_to(armlet, coll)
        armlet.parent = root

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.095,
        minor_radius=0.012,
        major_segments=24,
        minor_segments=8,
        location=(0.0, -0.02, 1.36),
        rotation=(math.radians(24.0), 0.0, 0.0),
    )
    neck = bpy.context.active_object
    neck.name = "Hara_Necklace"
    neck.data.materials.append(crimson_mat)
    scene_kit.link_to(neck, coll)
    neck.parent = root

    return root


def _add_soft_aura_halo(
    name: str,
    loc: tuple[float, float, float],
    radius: float,
    color: tuple[float, float, float, float],
    strength: float,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a soft spherical-gradient golden mural aura disc behind a figure."""
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=radius, fill_type="NGON", location=loc)
    disc = bpy.context.active_object
    disc.name = name
    disc.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
    disc.visible_shadow = False
    scene_kit.link_to(disc, coll)

    m = bpy.data.materials.new(f"Mat_{name}")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    inv_r = 1.0 / max(0.01, radius)
    mp.inputs["Scale"].default_value = (inv_r, inv_r, inv_r)
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.0
    rmp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rmp.color_ramp.elements[1].position = 0.88
    rmp.color_ramp.elements[1].color = (0.78, 0.78, 0.78, 1.0)

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    disc.data.materials.append(m)
    return disc


def _build_coin_cascade(
    p_start: Vector,
    p_bowl: Vector,
    p_ground: Vector,
    coin_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Animate golden coins showering along a curved arc into Adi Shankara's bowl and spilling down."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.032, depth=0.008)
    proto = bpy.context.active_object
    proto.data.materials.append(coin_mat)
    coin_mesh = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)

    rng = random.Random(1313)
    count = 62
    for i in range(count):
        c = bpy.data.objects.new(f"Gold_Coin_{i:02d}", coin_mesh)
        bpy.context.scene.collection.objects.link(c)
        scene_kit.link_to(c, coll)
        phase = i / count
        spread = Vector((rng.uniform(-0.08, 0.08), rng.uniform(-0.05, 0.05), rng.uniform(-0.04, 0.04)))

        for step in range(9):
            t_anim = step / 8.0
            f = 1 + round(t_anim * (frames - 1))
            u = (phase + t_anim * 0.85) % 1.0
            if u < 0.55:
                s = u / 0.55
                pos = p_start.lerp(p_bowl, s) + Vector((0.0, 0.0, 0.14 * math.sin(s * math.pi))) + spread * (0.4 + s)
            else:
                s = (u - 0.55) / 0.45
                pos = p_bowl.lerp(p_ground, s) + Vector((0.08 * math.sin(s * math.pi), 0.0, 0.06 * math.sin(s * math.pi))) + spread * 1.4
            c.location = pos
            c.rotation_euler = Euler((math.radians(u * 540.0 + i * 25.0), math.radians(65.0), math.radians(u * 270.0)), "XYZ")
            c.keyframe_insert("location", frame=f)
            c.keyframe_insert("rotation_euler", frame=f)

    # Shimmering gold coin pile at the foot of the bowl
    for j in range(28):
        p = bpy.data.objects.new(f"Coin_Mound_{j:02d}", coin_mesh)
        bpy.context.scene.collection.objects.link(p)
        scene_kit.link_to(p, coll)
        p.location = p_ground + Vector((rng.uniform(-0.22, 0.22), rng.uniform(-0.10, 0.10), rng.uniform(0.0, 0.08)))
        p.rotation_euler = Euler((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0.0, 3.14)), "XYZ")


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -1.25
    col_bg = scene_kit.make_collection("REF0013_Parchment")
    col_figs = scene_kit.make_collection("REF0013_Deities")
    col_vfx = scene_kit.make_collection("REF0013_GoldCascade")
    col_lit = scene_kit.make_collection("REF0013_CamLights")

    # Warm sandstone parchment Ajanta wash (controlled luminance so colors stay rich)
    scene_kit.setup_world_sky(
        horizon_col=(0.82, 0.64, 0.44, 1.0),
        mid_col=(0.76, 0.58, 0.39, 1.0),
        zenith_col=(0.68, 0.52, 0.34, 1.0),
        strength=0.45,
    )

    mat_parchment = scene_kit.make_painterly_mat(
        "Mat_Sandstone_Parchment",
        (0.68, 0.52, 0.34, 1.0),
        (0.84, 0.68, 0.48, 1.0),
        (0.95, 0.84, 0.66, 1.0),
        roughness=0.88,
        bump_strength=0.14,
        noise_scale=14.0,
    )
    mat_ivory_silk = scene_kit.make_painterly_mat(
        "Mat_Ivory_Silk",
        (0.68, 0.60, 0.48, 1.0),
        (0.90, 0.84, 0.72, 1.0),
        (0.99, 0.96, 0.88, 1.0),
        roughness=0.52,
        bump_strength=0.10,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Antique_Gold",
        (0.45, 0.28, 0.06, 1.0),
        (0.86, 0.64, 0.18, 1.0),
        (1.0, 0.88, 0.42, 1.0),
        roughness=0.26,
        metallic=0.88,
        bump_strength=0.12,
    )
    mat_lotus_pink = scene_kit.make_painterly_mat(
        "Mat_Lotus_RosePink",
        (0.62, 0.20, 0.28, 1.0),
        (0.90, 0.46, 0.54, 1.0),
        (0.99, 0.76, 0.78, 1.0),
        roughness=0.56,
        bump_strength=0.08,
    )
    mat_lavender = scene_kit.make_painterly_mat(
        "Mat_Dusty_Lavender",
        (0.44, 0.40, 0.52, 1.0),
        (0.68, 0.64, 0.76, 1.0),
        (0.88, 0.84, 0.92, 1.0),
        roughness=0.62,
        bump_strength=0.10,
    )
    mat_crimson = scene_kit.make_painterly_mat(
        "Mat_Crimson_Accent",
        (0.32, 0.04, 0.06, 1.0),
        (0.68, 0.10, 0.12, 1.0),
        (0.90, 0.24, 0.20, 1.0),
        roughness=0.58,
    )
    mat_ivory_gaja = scene_kit.make_painterly_mat(
        "Mat_White_Gaja",
        (0.70, 0.64, 0.56, 1.0),
        (0.92, 0.88, 0.82, 1.0),
        (1.0, 0.98, 0.94, 1.0),
        roughness=0.48,
    )
    mat_coin_glow = scene_kit.make_painterly_mat(
        "Mat_Luminous_Coin",
        (0.55, 0.36, 0.06, 1.0),
        (0.92, 0.70, 0.18, 1.0),
        (1.0, 0.88, 0.44, 1.0),
        roughness=0.24,
        metallic=0.90,
        emission_col=(1.0, 0.78, 0.24, 1.0),
        emission_strength=0.45,
    )

    # Sandstone parchment floor & curved mural backdrop
    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.0, 0.0, 0.0))
    ground = bpy.context.active_object
    ground.name = "Mural_Ground"
    ground.data.materials.append(mat_parchment)
    scene_kit.link_to(ground, col_bg)

    bpy.ops.mesh.primitive_plane_add(size=18.0, location=(0.0, 2.2, 2.5), rotation=(math.radians(90.0), 0.0, 0.0))
    wall = bpy.context.active_object
    wall.name = "Mural_Parchment_Backdrop"
    wall.data.materials.append(mat_parchment)
    scene_kit.link_to(wall, col_bg)

    # 1. Left: Towering Gaja-Lakshmi (hierarchical mythic scale ~2.45m) atop blooming pink lotus
    _build_lotus_pedestal(loc=(-1.08, 0.2, 0.0), scale=1.22, petal_mat=mat_lotus_pink, gold_mat=mat_gold, coll=col_figs)
    lakshmi = scene_kit.import_hero(
        "krishna",
        "Gaja_Lakshmi_Figure",
        loc=(-1.08, 0.2, 0.28),
        rot_deg=(0.0, -4.0, -24.0),
        target_height=2.25,
        ground=True,
        coll=col_figs,
    )
    if lakshmi:
        inv_s = 1.0 / max(0.05, lakshmi.scale[0])
        ornaments = _build_classical_drapery_and_ornaments(mat_ivory_silk, mat_gold, mat_crimson, col_figs)
        ornaments.parent = lakshmi
        ornaments.scale = (inv_s * 1.15, inv_s * 1.15, inv_s * 1.15)
        ornaments.location = (0.0, 0.0, 0.0)

        crown = _build_kiritamukuta_crown(mat_gold, mat_crimson, col_figs)
        crown.parent = lakshmi
        crown.scale = (inv_s * 1.05, inv_s * 1.05, inv_s * 1.10)
        crown.location = (0.0, 0.0, 1.84 * inv_s)

        scene_kit.key_transform(
            lakshmi,
            1,
            frames,
            loc_start=(-1.08, 0.2, 0.28),
            loc_end=(-1.08, 0.2, 0.33),
            rot_start_deg=(0.0, -4.0, -24.0),
            rot_end_deg=(0.0, -2.0, -20.0),
        )

    # Auspicious white elephant (Gaja) & upper lotus beside Gaja-Lakshmi's crown
    _build_lotus_pedestal(loc=(-1.62, 0.45, 2.75), scale=0.48, petal_mat=mat_lotus_pink, gold_mat=mat_gold, coll=col_figs)
    scene_kit.import_mesh(
        "SM_krk_war_elephant",
        "Auspicious_White_Gaja",
        loc=(-1.62, 0.45, 2.88),
        rot_deg=(0.0, 0.0, -68.0),
        target_height=0.58,
        ground=True,
        mat=mat_ivory_gaja,
        coll=col_figs,
    )

    # 2. Lower Center-Right: Smaller mortal devotee (Adi Shankara) holding golden begging bowl (`Urli`)
    devotee = scene_kit.import_hero(
        "arjuna_bare",
        "Adi_Shankara_Devotee",
        loc=(0.12, -0.05, 0.0),
        rot_deg=(12.0, 0.0, 52.0),
        target_height=1.22,
        ground=True,
        mat=mat_crimson,
        coll=col_figs,
    )
    if devotee:
        scene_kit.key_transform(
            devotee,
            1,
            frames,
            rot_start_deg=(12.0, 0.0, 52.0),
            rot_end_deg=(15.0, 0.0, 48.0),
        )

    bowl = scene_kit.import_mesh(
        "Urli",
        "Devotee_Golden_Bowl",
        loc=(-0.18, -0.18, 0.68),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=0.09,
        ground=False,
        mat=mat_gold,
        coll=col_figs,
    )
    if bowl:
        scene_kit.key_transform(
            bowl,
            1,
            frames,
            loc_start=(-0.18, -0.18, 0.68),
            loc_end=(-0.18, -0.18, 0.71),
        )

    # 3. Right: Attendant figure in dusty lavender-ivory saree
    attendant = scene_kit.import_hero(
        "arjuna",
        "Mural_Attendant",
        loc=(1.18, 0.25, 0.0),
        rot_deg=(0.0, 0.0, 42.0),
        target_height=1.62,
        ground=True,
        mat=mat_lavender,
        coll=col_figs,
    )
    if attendant:
        scene_kit.key_transform(
            attendant,
            1,
            frames,
            rot_start_deg=(0.0, 0.0, 42.0),
            rot_end_deg=(0.0, 0.0, 38.0),
        )

    # Golden mural halos behind Gaja-Lakshmi and attendant
    _add_soft_aura_halo("Lakshmi_Aura_Halo", (-1.08, 0.55, 2.18), radius=0.85, color=(1.0, 0.85, 0.45, 1.0), strength=0.85, coll=col_vfx)
    _add_soft_aura_halo("Attendant_Aura_Halo", (1.18, 0.58, 1.42), radius=0.52, color=(1.0, 0.82, 0.48, 1.0), strength=0.70, coll=col_vfx)

    # Curving golden coin cascade + gentle aura trail ribbons
    p_hand = Vector((-0.48, -0.08, 1.48))
    p_bowl = Vector((-0.18, -0.18, 0.74))
    p_ground = Vector((0.38, -0.16, 0.04))
    _build_coin_cascade(p_hand, p_bowl, p_ground, mat_coin_glow, frames=frames, coll=col_vfx)

    mat_aura_ribbon = scene_kit.make_emissive_mat("Mat_Aura_Ribbon", (1.0, 0.86, 0.44, 1.0), strength=0.85)
    scene_kit.add_energy_trail(
        "Blessing_Aura_Stream",
        p0=(-0.55, -0.05, 1.52),
        p1=(0.35, -0.14, 0.12),
        arc_lift=0.22,
        radius=0.022,
        mat=mat_aura_ribbon,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Parchment_Gold_Motes",
        count=28,
        origin_box=((-1.8, 1.6), (-0.5, 0.8), (0.2, 2.8)),
        vel_range=((-0.08, 0.08), (-0.04, 0.04), (0.12, 0.35)),
        radius=0.015,
        mat=mat_coin_glow,
        frames=frames,
        seed=130,
        coll=col_vfx,
    )

    # Soft luminous parchment lighting + warm golden aura rim strokes
    scene_kit.add_area_light(
        "Parchment_Soft_Key",
        loc=(-1.2, -5.5, 3.2),
        target=(0.0, 0.1, 1.45),
        energy=260.0,
        size=6.5,
        color=(1.0, 0.90, 0.74),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Golden_Aura_Rim",
        loc=(-2.6, 1.4, 2.8),
        target=(-0.8, 0.2, 1.6),
        energy=180.0,
        size=3.5,
        color=(1.0, 0.82, 0.42),
        coll=col_lit,
    )
    scene_kit.add_point_light(
        "Coin_Bowl_Glow",
        loc=(-0.12, -0.35, 0.85),
        energy=35.0,
        color=(1.0, 0.78, 0.25),
        radius=0.35,
        coll=col_lit,
    )

    # Flat classical mural camera (52mm) with gentle Ken-Burns push toward ornament & coin cascade
    scene_kit.add_animated_camera(
        "Hero_Cam_REF0013",
        loc_start=(-0.05, -6.15, 1.55),
        loc_end=(-0.22, -4.65, 1.72),
        target_start=(-0.05, 0.15, 1.55),
        target_end=(-0.22, 0.15, 1.65),
        lens_mm=52.0,
        frames=frames,
        fstop=5.6,
        coll=col_lit,
    )

    return max(1, round(frames * 0.50))
