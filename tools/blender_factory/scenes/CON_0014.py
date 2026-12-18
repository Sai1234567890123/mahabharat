"""Bespoke Blender scene module for CON-0014: Burning Varanavata Parapet Rescue (S1E08).

Matches work/contact_sheets/REF-0005_De1pbGyBURN.jpg & manifest spec:
- Lac Palace (Lakshagriha) burning high terrace with charred sandstone & lacquered
  wood colonnade pillars, blazing fire pools along the terrace rim, and a cracked
  parapet balustrade overlooking a deep smoky courtyard.
- Hero Bhima (`arjuna_bare` scaled heroic broad build + golden `SM_krk_gada` war mace)
  sprinting across the smoky terrace, bracing powerfully at the crumbling parapet
  lifting his Gada overhead in fiery defiance, then looking down at the courtyard.
- Kaurava soldiers (`SM_krk_kaurava_soldier`) circling the burning palace courtyard
  below with blazing firebrands, casting fiery orange bounce lighting upward.
- Continuous 24mm orbital pan/tilt camera sweeping around Bhima's heroic mace lift
  and plunging over the burning parapet to reveal the circling torch army below.
"""

from __future__ import annotations

import math
import random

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


def _build_lac_palace_terrace(
    charred_stone_mat: bpy.types.Material,
    lac_wood_mat: bpy.types.Material,
    crack_glow_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build the burning Varanavata Lac Palace terrace, colonnade pillars & cracked parapet."""
    # High terrace deck & heavy substructure
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=10.4, depth=1.4, location=(0.0, 0.0, -0.7))
    deck = bpy.context.active_object
    deck.name = "LacPalace_Terrace_Deck"
    deck.data.materials.append(charred_stone_mat)
    scene_kit.link_to(deck, coll)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=9.6, depth=12.0, location=(0.0, 0.0, -6.7))
    base = bpy.context.active_object
    base.name = "LacPalace_Bastion_Base"
    base.data.materials.append(charred_stone_mat)
    scene_kit.link_to(base, coll)

    # Cracked parapet balustrade along the front arc (-170 to -10 deg)
    bm_p = bmesh.new()
    segs = 22
    a0, a1 = math.radians(-172.0), math.radians(-8.0)
    step = (a1 - a0) / segs
    rad = 10.05
    for i in range(segs):
        # Leave a dramatic broken gap near i == 13
        if i == 13:
            continue
        t0 = a0 + i * step
        tm = t0 + 0.5 * step
        seg_len = rad * abs(step) * 1.03
        for z_c, h_s, w_s in ((0.16, 0.32, 0.42), (0.98, 0.18, 0.46)):
            m_seg = (
                Matrix.Translation((rad * math.cos(tm), rad * math.sin(tm), z_c))
                @ Matrix.Rotation(tm + math.pi * 0.5, 4, "Z")
                @ Matrix.Diagonal((seg_len, w_s, h_s, 1.0))
            )
            bmesh.ops.create_cube(bm_p, size=1.0, matrix=m_seg)
        for sub in (0.25, 0.75):
            ts = t0 + sub * step
            m_b = (
                Matrix.Translation((rad * math.cos(ts), rad * math.sin(ts), 0.58))
                @ Matrix.Rotation(ts + math.pi * 0.5, 4, "Z")
                @ Matrix.Diagonal((0.18, 0.22, 0.58, 1.0))
            )
            bmesh.ops.create_cube(bm_p, size=1.0, matrix=m_b)

    bm_p.normal_update()
    m_p = bpy.data.meshes.new("LacPalace_Parapet_Mesh")
    bm_p.to_mesh(m_p)
    bm_p.free()
    parapet = bpy.data.objects.new("LacPalace_Parapet", m_p)
    bpy.context.scene.collection.objects.link(parapet)
    parapet.data.materials.append(charred_stone_mat)
    scene_kit.link_to(parapet, coll)

    # Burning lacquered-wood pavilion colonnade pillars & roof beams behind Bhima
    bm_w = bmesh.new()
    for deg in (160.0, 134.0, 108.0, 72.0, 46.0, 20.0):
        r_ang = math.radians(deg)
        px, py = 8.4 * math.cos(r_ang), 8.4 * math.sin(r_ang)
        bmesh.ops.create_cone(
            bm_w,
            cap_ends=True,
            cap_tris=False,
            segments=10,
            radius1=0.48,
            radius2=0.40,
            depth=8.6,
            matrix=Matrix.Translation((px, py, 4.3)),
        )
    # Charred overhanging timber rafters
    for bx in (-6.5, -2.5, 2.5, 6.5):
        bmesh.ops.create_cube(
            bm_w,
            size=1.0,
            matrix=Matrix.Translation((bx, 6.2, 8.8)) @ Matrix.Rotation(math.radians(8.0), 4, "X") @ Matrix.Diagonal((0.55, 7.5, 0.65, 1.0)),
        )
    bm_w.normal_update()
    m_w = bpy.data.meshes.new("LacPalace_Timber_Mesh")
    bm_w.to_mesh(m_w)
    bm_w.free()
    timber = bpy.data.objects.new("LacPalace_Timber_Colonnade", m_w)
    bpy.context.scene.collection.objects.link(timber)
    timber.data.materials.append(lac_wood_mat)
    scene_kit.link_to(timber, coll)

    # Palace pavilion architecture behind the burning terrace
    scene_kit.import_mesh("SM_Dwaraka_palace_0", "LacPalace_Hall_Backdrop", loc=(0.0, 14.0, -0.5), rot_deg=(0, 0, 0), target_height=18.5, ground=True, mat=charred_stone_mat, coll=coll)
    scene_kit.import_mesh("SM_SFA_ArmoryBuilding_001", "LacPalace_Flank_Wing_L", loc=(-12.5, 6.0, -0.8), rot_deg=(0, 0, 35), target_height=14.0, ground=True, mat=lac_wood_mat, coll=coll)
    scene_kit.import_mesh("SM_SFA_ArmoryBuilding_001", "LacPalace_Flank_Wing_R", loc=(12.5, 6.0, -0.8), rot_deg=(0, 0, -35), target_height=14.0, ground=True, mat=lac_wood_mat, coll=coll)

    # Molten glowing lac cracks on the terrace floor
    for idx, (p0, p1) in enumerate((
        ((-4.2, 1.2, 0.02), (-1.4, -0.4, 0.02)),
        ((1.8, 2.6, 0.02), (4.6, 0.5, 0.02)),
        ((-1.0, 3.8, 0.02), (1.2, 2.4, 0.02)),
    )):
        scene_kit.add_energy_trail(f"MoltenLac_Crack_{idx}", p0=p0, p1=p1, arc_lift=0.0, radius=0.055, mat=crack_glow_mat, coll=coll)


def _make_soft_fire_glow_mat(
    name: str,
    color: tuple[float, float, float, float],
    strength: float = 8.0,
) -> bpy.types.Material:
    """Fresnel-softened fire shader so flames blend atmospherically without hard polygon silhouettes."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.78, 0.78, 0.78, 1.0)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def _build_flame_tongue_mesh(name: str, seed: int) -> bpy.types.Mesh:
    """Create a smooth, curved organic flame tongue mesh instead of a rigid cone."""
    rng = random.Random(seed)
    bm = bmesh.new()
    rings, segs = 10, 10
    rows = []
    for r in range(rings):
        u = r / (rings - 1)
        rad = 0.36 * math.sin(max(0.08, u * 0.92) * math.pi) * (1.0 - 0.55 * u)
        bend_x = 0.18 * math.sin(u * 4.5 + rng.uniform(0, 2.0)) * u
        bend_y = 0.14 * math.cos(u * 3.8 + rng.uniform(0, 2.0)) * u
        z = u * 1.9
        row = []
        for s in range(segs):
            ang = (s / segs) * math.tau
            wob = 1.0 + 0.18 * math.sin(ang * 3.0 + u * 5.0)
            row.append(bm.verts.new((bend_x + math.cos(ang) * rad * wob, bend_y + math.sin(ang) * rad * wob, z)))
        rows.append(row)
    for r in range(rings - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rows[r][s], rows[r][sn], rows[r + 1][sn], rows[r + 1][s]))
    for f in bm.faces:
        f.smooth = True
    bm.normal_update()
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def _build_terrace_flames(
    frames: int,
    coll_fx: bpy.types.Collection,
    coll_lit: bpy.types.Collection,
) -> None:
    """Place organic soft-glow fire plumes along the Lac Palace colonnade bases."""
    flame_core = _make_soft_fire_glow_mat("Mat_LacFlame_Core", (1.0, 0.72, 0.18, 1.0), strength=11.0)
    flame_outer = _make_soft_fire_glow_mat("Mat_LacFlame_Outer", (1.0, 0.26, 0.03, 1.0), strength=7.5)

    m_outer = _build_flame_tongue_mesh("LacFlame_Outer_Mesh", seed=11)
    m_outer.materials.append(flame_outer)
    m_core = _build_flame_tongue_mesh("LacFlame_Core_Mesh", seed=29)
    m_core.materials.append(flame_core)

    rng = random.Random(108)
    fire_sites = [
        (-5.8, 5.6, 0.0, 1.35),
        (-2.8, 7.6, 0.0, 1.65),
        (2.8, 7.6, 0.0, 1.55),
        (5.8, 5.6, 0.0, 1.35),
        (-7.4, 1.4, 0.0, 1.05),
        (7.2, 1.8, 0.0, 1.05),
    ]
    for idx, (fx, fy, fz, sc) in enumerate(fire_sites):
        for sub in range(4):
            ox = fx + rng.uniform(-0.65, 0.65)
            oy = fy + rng.uniform(-0.55, 0.55)
            o_out = bpy.data.objects.new(f"LacFlame_Out_{idx}_{sub}", m_outer)
            o_in = bpy.data.objects.new(f"LacFlame_In_{idx}_{sub}", m_core)
            yaw = rng.uniform(0.0, math.tau)
            for obj, s_mul in ((o_out, sc), (o_in, sc * 0.72)):
                bpy.context.scene.collection.objects.link(obj)
                scene_kit.link_to(obj, coll_fx)
                obj.location = (ox, oy, fz)
                obj.rotation_euler = Euler((0.0, 0.0, yaw), "XYZ")
                obj.visible_shadow = False
                for fk in (1, max(2, frames // 3), max(3, (2 * frames) // 3), frames):
                    obj.scale = (s_mul * rng.uniform(0.8, 1.25), s_mul * rng.uniform(0.8, 1.25), s_mul * rng.uniform(0.85, 1.45))
                    obj.keyframe_insert("scale", frame=fk)

        if idx < 4:
            pt = scene_kit.add_point_light(f"LacFire_Light_{idx}", loc=(fx, fy - 0.6, fz + 1.8), energy=950.0, color=(1.0, 0.42, 0.08), radius=1.2, coll=coll_lit)
            for fk, mul in ((1, 0.88), (max(2, frames // 2), 1.22), (frames, 0.92)):
                pt.data.energy = 950.0 * mul
                pt.data.keyframe_insert("energy", frame=fk)


def _build_circling_torch_soldiers(
    plaza_z: float,
    frames: int,
    soldier_mat: bpy.types.Material,
    coll_fx: bpy.types.Collection,
    coll_lit: bpy.types.Collection,
) -> None:
    """Create Kaurava soldiers circling in the courtyard below holding firebrands."""
    flame_mat = scene_kit.make_emissive_mat("Mat_Firebrand_Flame", (1.0, 0.36, 0.05, 1.0), strength=22.0)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.14, radius2=0.02, depth=0.52)
    proto = bpy.context.active_object
    proto.data.materials.append(flame_mat)
    flame_mesh = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)

    # Ring of circling soldiers + firebrand torches around courtyard perimeter
    ring_count = 28
    for i in range(ring_count):
        ang0 = math.radians(-168.0 + (i / max(1, ring_count - 1)) * 156.0)
        dist = 16.5 + (i % 3) * 4.5
        sx = dist * math.cos(ang0)
        sy = dist * math.sin(ang0) - 2.0
        soldier = scene_kit.import_mesh(
            "SM_krk_kaurava_soldier",
            f"Circling_Soldier_{i:02d}",
            loc=(sx, sy, plaza_z),
            rot_deg=(0.0, 0.0, math.degrees(ang0) + 90.0),
            target_height=1.84,
            ground=True,
            mat=soldier_mat,
            coll=coll_fx,
        )
        # Subtle circling march along the perimeter arc
        ang1 = ang0 + math.radians(6.5)
        if soldier:
            scene_kit.key_transform(
                soldier,
                1,
                frames,
                loc_start=(sx, sy, plaza_z),
                loc_end=(dist * math.cos(ang1), dist * math.sin(ang1) - 2.0, plaza_z),
            )

        firebrand = bpy.data.objects.new(f"Soldier_Firebrand_{i:02d}", flame_mesh)
        bpy.context.scene.collection.objects.link(firebrand)
        scene_kit.link_to(firebrand, coll_fx)
        firebrand.visible_shadow = False
        scene_kit.key_transform(
            firebrand,
            1,
            frames,
            loc_start=(sx + 0.35, sy - 0.15, plaza_z + 1.55),
            loc_end=(dist * math.cos(ang1) + 0.35, dist * math.sin(ang1) - 2.15, plaza_z + 1.55),
        )

    # Additional scattered torch clusters in deep courtyard
    rng = random.Random(1088)
    for k in range(220):
        ang = rng.uniform(-math.pi * 0.94, -math.pi * 0.06)
        dist = rng.uniform(13.5, 42.0)
        t = bpy.data.objects.new(f"Courtyard_Firebrand_{k:03d}", flame_mesh)
        bpy.context.scene.collection.objects.link(t)
        scene_kit.link_to(t, coll_fx)
        t.location = (dist * math.cos(ang) * 1.15, dist * math.sin(ang) - 2.0, plaza_z + 1.35)
        s = rng.uniform(0.7, 1.35)
        t.scale = (s, s, s * 1.2)

    for idx, loc in enumerate(((-9.5, -18.0, plaza_z + 2.8), (0.0, -21.5, plaza_z + 3.0), (9.5, -18.0, plaza_z + 2.8))):
        scene_kit.add_point_light(f"GroundFlame_Bounce_{idx}", loc=loc, energy=3400.0, color=(1.0, 0.32, 0.05), radius=3.5, coll=coll_lit)


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.65
    col_arch = scene_kit.make_collection("CON0014_LacPalace")
    col_hero = scene_kit.make_collection("CON0014_Bhima")
    col_vfx = scene_kit.make_collection("CON0014_FireArmy")
    col_lit = scene_kit.make_collection("CON0014_CamLights")

    # Fiery nocturnal smoke horizon vs deep indigo upper sky
    scene_kit.setup_world_sky(
        horizon_col=(0.36, 0.085, 0.025, 1.0),
        mid_col=(0.065, 0.022, 0.048, 1.0),
        zenith_col=(0.010, 0.014, 0.045, 1.0),
        strength=0.48,
        sun_dir=(0.0, 0.85, 0.45),
        sun_col=(1.0, 0.48, 0.14, 1.0),
        sun_glow_power=16.0,
    )

    mat_charred = scene_kit.make_painterly_mat(
        "Mat_Charred_Sandstone",
        (0.025, 0.012, 0.010, 1.0),
        (0.11, 0.048, 0.032, 1.0),
        (0.28, 0.12, 0.065, 1.0),
        roughness=0.76,
        bump_strength=0.35,
        noise_scale=8.0,
    )
    mat_lac_wood = scene_kit.make_painterly_mat(
        "Mat_Burning_LacWood",
        (0.032, 0.010, 0.008, 1.0),
        (0.16, 0.042, 0.020, 1.0),
        (0.45, 0.14, 0.04, 1.0),
        roughness=0.58,
        bump_strength=0.32,
        emission_col=(1.0, 0.25, 0.03, 1.0),
        emission_strength=0.35,
    )
    mat_gold_gada = scene_kit.make_painterly_mat(
        "Mat_Bhima_GoldGada",
        (0.26, 0.14, 0.03, 1.0),
        (0.76, 0.52, 0.14, 1.0),
        (1.0, 0.85, 0.36, 1.0),
        roughness=0.28,
        metallic=0.88,
    )
    mat_crack_glow = scene_kit.make_emissive_mat("Mat_MoltenLac", (1.0, 0.36, 0.04, 1.0), strength=6.5)
    mat_soldier = scene_kit.make_flat_mat("Mat_Kaurava_Sil", (0.025, 0.015, 0.015, 1.0), roughness=0.72)

    _build_lac_palace_terrace(mat_charred, mat_lac_wood, mat_crack_glow, col_arch)
    _build_terrace_flames(frames=frames, coll_fx=col_vfx, coll_lit=col_lit)

    # Lower courtyard (z = -11.5m) with circling Kaurava soldiers & firebrands
    plaza_z = -11.5
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=56.0, depth=0.4, location=(0.0, -12.0, plaza_z - 0.2))
    courtyard = bpy.context.active_object
    courtyard.name = "Varanavata_Courtyard"
    courtyard.data.materials.append(mat_charred)
    scene_kit.link_to(courtyard, col_arch)
    _build_circling_torch_soldiers(plaza_z, frames=frames, soldier_mat=mat_soldier, coll_fx=col_vfx, coll_lit=col_lit)

    # Hero Bhima (`arjuna_bare` scaled broader & taller) wielding golden war mace `SM_krk_gada`
    bhima = scene_kit.import_hero("arjuna_bare", "Hero_Bhima", loc=(-4.4, -2.4, 0.0), rot_deg=(0, 0, 124), target_height=2.04, ground=True, coll=col_hero)
    gada = scene_kit.import_mesh("SM_krk_gada", "Bhima_Great_Gada", loc=(0, 0, 0), rot_deg=(0, 0, 0), target_size=1.35, ground=False, mat=mat_gold_gada, coll=col_hero)

    hero_frame = max(4, round(frames * 0.48))
    if bhima:
        # Broaden Bhima's silhouette slightly
        bhima.scale = (bhima.scale[0] * 1.12, bhima.scale[1] * 1.10, bhima.scale[2])
        waypoints = [
            (1,                    Vector((-4.4, -2.5, 0.02)), (12.0, 4.0, 126.0)),
            (round(frames * 0.22), Vector((-1.9, -0.3, 0.04)), (8.0, -2.0, 150.0)),
            (hero_frame,           Vector((0.0,   1.3, 0.04)), (-4.0, 0.0,   4.0)),
            (round(frames * 0.72), Vector((1.6,  -3.2, 0.04)), (10.0, 4.0, 152.0)),
            (frames,               Vector((2.1,  -8.0, -0.20)), (24.0, -3.0, 168.0)),
        ]
        for f, pos, rot_d in waypoints:
            fc = max(1, min(frames, f))
            bhima.location = pos
            bhima.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
            bhima.keyframe_insert("location", frame=fc)
            bhima.keyframe_insert("rotation_euler", frame=fc)

        if gada:
            inv_sx = 1.0 / max(0.05, bhima.scale[0])
            inv_sy = 1.0 / max(0.05, bhima.scale[1])
            inv_sz = 1.0 / max(0.05, bhima.scale[2])
            gada.parent = bhima
            gada.scale = (gada.scale[0] * inv_sx, gada.scale[1] * inv_sy, gada.scale[2] * inv_sz)
            for f, loc, rot_d in (
                (1,                    (0.35 * inv_sx, -0.15 * inv_sy, 1.12 * inv_sz), (30.0, -35.0, 15.0)),
                (hero_frame,           (0.22 * inv_sx, -0.05 * inv_sy, 1.98 * inv_sz), (-18.0, 74.0, 10.0)),
                (frames,               (0.36 * inv_sx, -0.25 * inv_sy, 1.08 * inv_sz), (42.0, -15.0, 12.0)),
            ):
                fc = max(1, min(frames, f))
                gada.location = loc
                gada.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
                gada.keyframe_insert("location", frame=fc)
                gada.keyframe_insert("rotation_euler", frame=fc)

    # Fiery orange bounce lighting from ground flames + terrace fire rim vs cool indigo sky fill
    scene_kit.add_sun("Indigo_Night_Rim", rot_deg=(55.0, 10.0, 165.0), energy=1.6, color=(0.30, 0.42, 0.90), angle_deg=8.0, coll=col_lit)
    scene_kit.add_area_light("Terrace_Fire_Backlight", loc=(0.0, 7.6, 3.8), target=(0.0, 0.2, 1.5), energy=1500.0, size=6.5, color=(1.0, 0.44, 0.08), coll=col_lit)
    for idx, x_p in enumerate((-5.8, 0.0, 5.8)):
        scene_kit.add_area_light(f"Ground_Flame_Bounce_{idx}", loc=(x_p, -12.0, -3.2), target=(x_p * 0.4, -3.2, 1.8), energy=1100.0, size=4.8, color=(1.0, 0.34, 0.06), coll=col_lit)

    # Smoky amber-charcoal volume + rising burning embers
    scene_kit.add_volumetric_box("LacPalace_Smoke_Vol", loc=(0.0, -3.5, 1.8), scale=(46.0, 52.0, 30.0), density=0.0042, color=(0.68, 0.30, 0.12, 1.0), anisotropy=0.66, coll=col_vfx)
    ember_mat = scene_kit.make_emissive_mat("Mat_Lac_Embers", (1.0, 0.52, 0.12, 1.0), strength=12.0)
    scene_kit.add_animated_particles("Lac_Embers", count=72, origin_box=((-12.0, 12.0), (-18.0, 8.0), (-6.0, 8.5)), vel_range=((-0.35, 0.35), (-0.35, 0.35), (1.1, 2.8)), radius=0.026, mat=ember_mat, frames=frames, seed=1080, streak_scale=(0.8, 0.8, 2.1), coll=col_vfx)

    # Continuous 24mm orbital pan/tilt crane camera sweeping around Bhima & tilting down to circling torch soldiers
    cam_data = bpy.data.cameras.new("Hero_Cam_CON0014")
    cam_data.lens = 24.0
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new("Hero_Cam_CON0014", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    cam_pts = [
        Vector((-7.4, -5.0, 1.50)),
        Vector((-3.8, -6.8, 1.25)),
        Vector((0.2,  -6.4, 1.22)),
        Vector((4.8,  -5.0, 2.85)),
        Vector((7.6,  -9.6, 6.20)),
        Vector((4.4, -13.2, 9.60)),
    ]
    tgt_pts = [
        Vector((-3.6, -1.8, 1.20)),
        Vector((-1.0,  0.4, 1.35)),
        Vector((0.0,   2.2, 2.25)),
        Vector((1.2,  -1.4, 1.35)),
        Vector((1.8,  -7.2, 0.30)),
        Vector((1.0, -14.0, -6.00)),
    ]
    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        pos = _catmull_rom(cam_pts, t)
        tgt = _catmull_rom(tgt_pts, t)
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        roll = math.radians(-3.0 + 7.5 * math.sin(t * math.pi))
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(roll, 3, "Z")).to_euler()
        cam_data.dof.focus_distance = max(1.5, (tgt - pos).length * 0.92)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return hero_frame
