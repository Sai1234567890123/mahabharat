"""Bespoke Blender scene module for CON-0039: Divine Apparition Scale Hierarchy (S1E06 Kunti Surya Mantra).

Matches work/contact_sheets/REF-0013_Df4IwpEiCe6.jpg & manifest spec:
- Towering luminous Surya (`karna` / solar deity, ~3.1m height) standing graciously
  on a blooming pink-gold lotus pedestal on the left in tribhanga stance, framed by
  a radiant golden solar halo & 12 carved sun-ray petals.
- Smaller kneeling mortal Kunti (`arjuna_bare` scaled to ~1.05m mortal scale in bowed
  reverent stance) on the lower right holding an antique gold `Urli` offering bowl.
- Radiant golden mantra light stream (`BEZIER` energy ribbons + descending golden
  mantra motes) arcing cleanly from Surya's blessing hand to Kunti's offering bowl.
- Warm Ajanta-revival sandstone parchment mural backdrop, warm gold aura key, and
  eye-level 50mm mural composition with gentle zoom-in.
"""

from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


def _build_solar_halo(
    loc: tuple[float, float, float],
    radius: float,
    ray_mat: bpy.types.Material,
    coll: bpy.types.Collection,
    frames: int,
) -> bpy.types.Object:
    """Build a luminous Ajanta solar aura disc ringed with 12 radiant sun petals."""
    root = bpy.data.objects.new("Surya_Solar_Halo_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    # Soft radial glow disc
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=radius, fill_type="NGON")
    disc = bpy.context.active_object
    disc.name = "Surya_Aura_Disc"
    disc.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
    disc.visible_shadow = False
    scene_kit.link_to(disc, coll)
    disc.parent = root

    m = bpy.data.materials.new("Mat_Surya_SoftAura")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.80, 0.34, 1.0)
    em.inputs["Strength"].default_value = 3.2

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

    # 12 slender golden solar rays rotating gently around the crown
    ray_ring = bpy.data.objects.new("Surya_Ray_Ring", None)
    bpy.context.scene.collection.objects.link(ray_ring)
    scene_kit.link_to(ray_ring, coll)
    ray_ring.parent = root

    for i in range(12):
        ang = (i / 12.0) * math.tau
        bpy.ops.mesh.primitive_cone_add(
            vertices=6,
            radius1=0.055,
            radius2=0.004,
            depth=radius * 0.65,
            location=(math.cos(ang) * radius * 0.88, 0.02, math.sin(ang) * radius * 0.88),
            rotation=(0.0, math.radians(90.0) - ang, 0.0),
        )
        ray = bpy.context.active_object
        ray.name = f"Surya_Ray_{i:02d}"
        ray.visible_shadow = False
        ray.data.materials.append(ray_mat)
        scene_kit.link_to(ray, coll)
        ray.parent = ray_ring

    scene_kit.key_transform(
        ray_ring,
        1,
        frames,
        rot_start_deg=(0.0, 0.0, 0.0),
        rot_end_deg=(0.0, 18.0, 0.0),
    )
    return root


def _build_lotus_pedestal(
    loc: tuple[float, float, float],
    scale: float,
    petal_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build an Ajanta blooming lotus pedestal supporting Surya."""
    root = bpy.data.objects.new("Surya_Lotus_Pedestal", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.scale = (scale, scale, scale)

    bm = bmesh.new()
    for ring_i, (count, r_ring, tilt_deg, z_off) in enumerate((
        (12, 0.56, 50.0, 0.08),
        (10, 0.42, 30.0, 0.16),
    )):
        for i in range(count):
            ang = ((i + 0.5 * ring_i) / count) * math.tau
            rot = Euler((0.0, math.radians(tilt_deg), ang), "XYZ").to_matrix()
            res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.14)
            for v in res["verts"]:
                v.co.x *= 0.95
                v.co.y *= 0.68
                v.co.z *= 0.25
                v.co = rot @ v.co
                v.co.x += math.cos(ang) * r_ring
                v.co.y += math.sin(ang) * r_ring
                v.co.z += z_off
    bm.normal_update()
    mesh = bpy.data.meshes.new("Surya_Lotus_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    petals = bpy.data.objects.new("Surya_Lotus_Petals", mesh)
    bpy.context.scene.collection.objects.link(petals)
    petals.data.materials.append(petal_mat)
    scene_kit.link_to(petals, coll)
    petals.parent = root

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.38, depth=0.14, location=(0.0, 0.0, 0.22))
    seat = bpy.context.active_object
    seat.name = "Surya_Lotus_Seat"
    seat.data.materials.append(gold_mat)
    scene_kit.link_to(seat, coll)
    seat.parent = root
    return root


def _build_surya_crown(
    loc: tuple[float, float, float],
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a towering tapered golden Kiritamukuta crown atop Surya."""
    root = bpy.data.objects.new("Surya_Crown", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    for idx, (z_c, r1, r2, h) in enumerate((
        (0.04, 0.22, 0.19, 0.12),
        (0.16, 0.18, 0.13, 0.16),
        (0.32, 0.12, 0.06, 0.18),
        (0.47, 0.05, 0.01, 0.15),
    )):
        bpy.ops.mesh.primitive_cone_add(vertices=18, radius1=r1, radius2=r2, depth=h, location=(0.0, 0.0, z_c))
        c = bpy.context.active_object
        c.name = f"Surya_Crown_Tier_{idx}"
        c.data.materials.append(gold_mat)
        scene_kit.link_to(c, coll)
        c.parent = root
    return root


def _build_mantra_light_stream(
    p_hand: tuple[float, float, float],
    p_bowl: tuple[float, float, float],
    mantra_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Create radiant golden mantra light ribbons & motes linking Surya and kneeling Kunti."""
    for idx, (dx, lift, rad) in enumerate((
        (0.0, 0.35, 0.032),
        (-0.08, 0.55, 0.018),
        (0.09, 0.18, 0.016),
    )):
        p0 = (p_hand[0] + dx * 0.5, p_hand[1], p_hand[2])
        p1 = (p_bowl[0] + dx, p_bowl[1], p_bowl[2])
        strand = scene_kit.add_energy_trail(
            f"Mantra_Light_Ribbon_{idx}",
            p0=p0,
            p1=p1,
            arc_lift=lift,
            radius=rad,
            mat=mantra_mat,
            coll=coll,
        )
        strand.visible_shadow = False

    # Radiant mantra motes cascading from Surya's blessing palm toward Kunti's offering Urli
    scene_kit.add_animated_particles(
        "Mantra_Gold_Mote",
        count=42,
        origin_box=(
            (p_hand[0] - 0.18, p_hand[0] + 0.25),
            (p_hand[1] - 0.15, p_hand[1] + 0.15),
            (p_hand[2] - 0.25, p_hand[2] + 0.20),
        ),
        vel_range=((0.42, 0.72), (-0.04, 0.04), (-0.42, -0.18)),
        radius=0.024,
        mat=mantra_mat,
        frames=frames,
        seed=39,
        streak_scale=(0.8, 0.8, 1.8),
        coll=coll,
    )


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -1.15

    col_mural = scene_kit.make_collection("CON0039_MuralBackdrop")
    col_deity = scene_kit.make_collection("CON0039_SuryaApparition")
    col_mortal = scene_kit.make_collection("CON0039_KuntiMortal")
    col_vfx = scene_kit.make_collection("CON0039_MantraLight")
    col_lit = scene_kit.make_collection("CON0039_Lights")

    # Warm Ajanta sandstone parchment ambient sky
    scene_kit.setup_world_sky(
        horizon_col=(0.82, 0.66, 0.44, 1.0),
        mid_col=(0.86, 0.72, 0.52, 1.0),
        zenith_col=(0.76, 0.60, 0.40, 1.0),
        strength=0.40,
    )

    mat_sandstone = scene_kit.make_painterly_mat(
        "Mat_Ajanta_Sandstone",
        (0.68, 0.50, 0.32, 1.0),
        (0.86, 0.70, 0.48, 1.0),
        (0.95, 0.84, 0.66, 1.0),
        roughness=0.88,
        bump_strength=0.16,
        noise_scale=5.0,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Surya_SolarGold",
        (0.32, 0.18, 0.03, 1.0),
        (0.82, 0.56, 0.14, 1.0),
        (1.0, 0.86, 0.40, 1.0),
        roughness=0.26,
        metallic=0.84,
        emission_col=(1.0, 0.72, 0.24, 1.0),
        emission_strength=0.14,
    )
    mat_lotus = scene_kit.make_painterly_mat(
        "Mat_Surya_PinkLotus",
        (0.56, 0.22, 0.28, 1.0),
        (0.88, 0.48, 0.52, 1.0),
        (0.98, 0.78, 0.80, 1.0),
        roughness=0.52,
    )
    mat_mortal_silk = scene_kit.make_painterly_mat(
        "Mat_Kunti_IvoryLavender",
        (0.46, 0.42, 0.50, 1.0),
        (0.76, 0.72, 0.78, 1.0),
        (0.92, 0.88, 0.86, 1.0),
        roughness=0.68,
    )
    mat_mantra = scene_kit.make_emissive_mat("Mat_Golden_Mantra_Light", (1.0, 0.78, 0.26, 1.0), strength=3.0)

    # Sandstone mural floor & textured background wall
    bpy.ops.mesh.primitive_plane_add(size=18.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Mural_Sandstone_Floor"
    floor.data.materials.append(mat_sandstone)
    scene_kit.link_to(floor, col_mural)

    bpy.ops.mesh.primitive_plane_add(
        size=16.0,
        location=(0.0, 2.2, 4.0),
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    wall = bpy.context.active_object
    wall.name = "Mural_Sandstone_Wall"
    wall.data.materials.append(mat_sandstone)
    scene_kit.link_to(wall, col_mural)

    # Towering luminous Surya on the left atop blooming pink-gold lotus pedestal (~3.1m)
    _build_lotus_pedestal((-1.05, 0.10, 0.0), 1.35, mat_lotus, mat_gold, col_deity)

    surya_root = bpy.data.objects.new("Surya_Deity_Root", None)
    bpy.context.scene.collection.objects.link(surya_root)
    scene_kit.link_to(surya_root, col_deity)
    surya_root.location = (-1.05, 0.10, 0.30)

    surya = scene_kit.import_hero(
        "karna",
        "Towering_Luminous_Surya",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, -32.0),
        target_height=2.95,
        ground=True,
        mat=mat_gold,
        coll=col_deity,
    )
    if surya:
        surya.parent = surya_root

    surya_crown = _build_surya_crown((0.0, 0.0, 2.86), mat_gold, col_deity)
    surya_crown.parent = surya_root

    # Graceful tribhanga blessing sway
    scene_kit.key_transform(
        surya_root,
        1,
        frames,
        rot_start_deg=(0.0, -2.0, -3.0),
        rot_end_deg=(0.0, 2.5, 4.0),
    )

    _build_solar_halo((-1.05, 0.72, 2.95), 1.25, mat_mantra, col_deity, frames)

    # Smaller kneeling mortal Kunti on lower right (~1.05m scale hierarchy)
    kunti_root = bpy.data.objects.new("Kunti_Mortal_Root", None)
    bpy.context.scene.collection.objects.link(kunti_root)
    scene_kit.link_to(kunti_root, col_mortal)
    kunti_root.location = (1.15, -0.05, 0.0)

    kunti = scene_kit.import_hero(
        "arjuna_bare",
        "Kneeling_Mortal_Kunti",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(16.0, 0.0, 46.0),
        target_height=1.08,
        ground=True,
        mat=mat_mortal_silk,
        coll=col_mortal,
    )
    if kunti:
        kunti.parent = kunti_root

    # Sacred offering Urli vessel held forward by kneeling Kunti
    urli = scene_kit.import_mesh(
        "Urli",
        "Kunti_Mantra_Urli",
        loc=(0.82, -0.18, 0.62),
        rot_deg=(0.0, 0.0, 0.0),
        target_size=0.34,
        ground=False,
        mat=mat_gold,
        coll=col_mortal,
    )

    # Soft halo behind Kunti showing mantra receptivity
    _build_solar_halo((1.18, 0.55, 1.02), 0.52, mat_mantra, col_mortal, frames)

    # Radiant golden mantra light linking Surya's blessing hand to Kunti's offering bowl
    _build_mantra_light_stream(
        p_hand=(-0.38, -0.12, 1.88),
        p_bowl=(0.82, -0.18, 0.70),
        mantra_mat=mat_mantra,
        frames=frames,
        coll=col_vfx,
    )

    # Warm gold aura key centered on the mantra apparition + soft mural fill
    scene_kit.add_area_light(
        "Warm_Gold_Aura_Key",
        loc=(-1.4, -3.2, 3.4),
        target=(-0.4, 0.0, 1.7),
        energy=380.0,
        size=4.5,
        color=(1.0, 0.82, 0.42),
        coll=col_lit,
    )
    scene_kit.add_point_light(
        "Mantra_Stream_Glow",
        loc=(0.25, -0.35, 1.45),
        energy=120.0,
        color=(1.0, 0.78, 0.30),
        radius=0.55,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Sandstone_Mural_Fill",
        loc=(2.8, -3.8, 2.2),
        target=(0.1, 0.0, 1.4),
        energy=220.0,
        size=6.5,
        color=(0.98, 0.90, 0.76),
        coll=col_lit,
    )

    # Eye-level mural composition (40mm) framing full lotus-to-crown scale hierarchy
    scene_kit.add_animated_camera(
        "Mural_EyeLevel_Cam_CON0039",
        loc_start=(0.14, -6.95, 1.78),
        loc_end=(0.08, -6.35, 1.72),
        target_start=(0.02, 0.10, 1.72),
        target_end=(0.02, 0.10, 1.68),
        lens_mm=40.0,
        frames=frames,
        fstop=4.5,
        coll=col_lit,
    )

    return max(1, round(frames * 0.56))
