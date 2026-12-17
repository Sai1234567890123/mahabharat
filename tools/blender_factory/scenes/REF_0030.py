"""Bespoke scene module for REF-0030: Sakuga Gold Impact Silhouette & Macro Eye ECU.

Matches REF-0030_DgGICr2t6cB.jpg & manifest spec:
- F1: Dark spiky silhouette charges a blazing anamorphic horizontal/vertical
  magenta-crimson cross-lens flare from outstretched hand inside a dark energy ring arena.
- F2 (hero_frame): Snap smash-cut to pure flat molten-gold impact silhouette exploding
  with sharp gold spark shards, radial flash blades, and pitch-black rocky debris.
- F3: Snap smash-cut to extreme macro close-up (ECU) on a fiery ruby-red & gold
  luminous iris beneath intense golden brow/rim glow.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_spiky_aura_crown(
    name: str,
    loc: tuple[float, float, float],
    spike_count: int,
    radius_base: float,
    spike_len: float,
    mat: bpy.types.Material,
    seed: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create sharp sakuga spiky silhouette hair/aura spikes."""
    rng = random.Random(seed)
    bm = bmesh.new()
    for i in range(spike_count):
        ang = (i / spike_count) * math.tau + rng.uniform(-0.12, 0.12)
        tilt = rng.uniform(-0.35, 0.45)
        length = spike_len * rng.uniform(0.75, 1.35)
        w = rng.uniform(0.06, 0.13)
        dir_v = Vector((math.cos(ang), math.sin(tilt) * 0.35, math.sin(ang) * 0.85 + 0.35)).normalized()
        side_v = dir_v.cross(Vector((0.0, 1.0, 0.0)))
        if side_v.length < 1e-4:
            side_v = Vector((1.0, 0.0, 0.0))
        side_v.normalize()
        depth_v = Vector((0.0, w * 0.7, 0.0))

        base_c = dir_v * radius_base
        v0 = bm.verts.new(base_c - side_v * w)
        v1 = bm.verts.new(base_c + side_v * w)
        v2 = bm.verts.new(base_c + depth_v)
        v3 = bm.verts.new(base_c - depth_v)
        v_tip = bm.verts.new(dir_v * (radius_base + length))
        bm.faces.new((v0, v1, v_tip))
        bm.faces.new((v1, v2, v_tip))
        bm.faces.new((v2, v3, v_tip))
        bm.faces.new((v3, v0, v_tip))

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.location = loc
    obj.data.materials.append(mat)
    return obj


def _build_anamorphic_cross_flare(
    center: tuple[float, float, float],
    magenta_mat: bpy.types.Material,
    white_mat: bpy.types.Material,
    ring_mat: bpy.types.Material,
    f_end_f1: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build F1 anamorphic horizontal/vertical cross-lens flare & energy rings."""
    root = bpy.data.objects.new("F1_Anamorphic_CrossFlare", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = center

    # Ultra-wide horizontal flare blade + vertical cross beam
    for tag, sx, sy, sz, mat_use in (
        ("Horiz_Core", 9.5, 0.04, 0.05, white_mat),
        ("Horiz_Magenta", 13.0, 0.06, 0.22, magenta_mat),
        ("Vert_Core", 0.05, 0.04, 5.2, white_mat),
        ("Vert_Magenta", 0.16, 0.06, 7.6, magenta_mat),
    ):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
        blade = bpy.context.active_object
        blade.name = f"Flare_{tag}"
        blade.scale = (sx, sy, sz)
        blade.data.materials.append(mat_use)
        scene_kit.link_to(blade, coll)
        blade.parent = root

    # Blazing core orb
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.22, location=(0.0, -0.05, 0.0))
    core = bpy.context.active_object
    core.name = "Flare_Core_Orb"
    core.data.materials.append(white_mat)
    scene_kit.link_to(core, coll)
    core.parent = root

    # Concentric expanding energy shock rings
    for idx, (r_maj, r_min, tilt_x) in enumerate(((1.1, 0.025, 82.0), (1.8, 0.032, 76.0), (2.6, 0.02, 88.0))):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r_maj,
            minor_radius=r_min,
            major_segments=48,
            minor_segments=8,
            rotation=(math.radians(tilt_x), math.radians(idx * 18.0 - 15.0), 0.0),
        )
        ring = bpy.context.active_object
        ring.name = f"Flare_EnergyRing_{idx}"
        ring.data.materials.append(ring_mat if idx % 2 == 0 else magenta_mat)
        scene_kit.link_to(ring, coll)
        ring.parent = root

    # Pulse scale rapidly up to F1 climax
    for f, sc in ((1, 0.55), (max(2, f_end_f1 // 2), 0.95), (f_end_f1, 1.38)):
        root.scale = (sc, sc, sc)
        root.keyframe_insert("scale", frame=f)
    return root


def _build_f2_impact_burst(
    origin: tuple[float, float, float],
    gold_mat: bpy.types.Material,
    white_gold_mat: bpy.types.Material,
    black_debris_mat: bpy.types.Material,
    f_start: int,
    f_end: int,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Build F2 solid-gold impact starburst blades, gold spark shards, and pitch-black rocky debris."""
    ox, oy, oz = origin

    # Radial jagged solid-gold starburst blades behind the hero silhouette
    rng = random.Random(3030)
    bm = bmesh.new()
    for i in range(28):
        ang = (i / 28.0) * math.tau + rng.uniform(-0.08, 0.08)
        r_in = rng.uniform(0.3, 0.7)
        r_out = rng.uniform(3.2, 8.8)
        w = rng.uniform(0.08, 0.34)
        dv = Vector((math.cos(ang), 0.0, math.sin(ang)))
        pv = Vector((-math.sin(ang), 0.0, math.cos(ang))) * w
        v0 = bm.verts.new(dv * r_in - pv)
        v1 = bm.verts.new(dv * r_in + pv)
        v2 = bm.verts.new(dv * r_out)
        bm.faces.new((v0, v1, v2))
    sb_mesh = bpy.data.meshes.new("F2_Gold_Starburst_Mesh")
    bm.to_mesh(sb_mesh)
    bm.free()

    sb_obj = bpy.data.objects.new("F2_Gold_Starburst", sb_mesh)
    bpy.context.scene.collection.objects.link(sb_obj)
    scene_kit.link_to(sb_obj, coll)
    sb_obj.location = (ox, oy + 1.4, oz + 1.25)
    sb_obj.data.materials.append(white_gold_mat)

    for f, sc in ((1, 0.01), (f_start, 1.25), (min(f_end, f_start + 2), 0.92), (f_end, 1.15)):
        sb_obj.scale = (sc, sc, sc)
        sb_obj.keyframe_insert("scale", frame=f)

    # 1-frame solid-gold flash wall at f_start for true sakuga impact frame hit
    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(ox, oy + 3.2, oz + 1.2), rotation=(math.radians(90.0), 0.0, 0.0))
    flash_wall = bpy.context.active_object
    flash_wall.name = "F2_Gold_Flash_Backdrop"
    flash_wall.data.materials.append(gold_mat)
    scene_kit.link_to(flash_wall, coll)
    for f, sc in ((1, 0.001), (max(2, f_start - 1), 0.001), (f_start, 1.0), (f_start + 1, 0.65), (min(f_end, f_start + 2), 0.001)):
        flash_wall.scale = (sc, sc, sc)
        flash_wall.keyframe_insert("scale", frame=f)

    # Sharp flying gold spark shards
    scene_kit.add_animated_particles(
        prefix="F2_Gold_Spark",
        count=64,
        origin_box=((ox - 1.2, ox + 1.2), (oy - 0.8, oy + 1.2), (oz + 0.3, oz + 2.2)),
        vel_range=((-5.5, 5.5), (-1.5, 1.5), (-2.5, 6.0)),
        radius=0.045,
        mat=white_gold_mat,
        frames=frames,
        seed=301,
        streak_scale=(0.22, 0.22, 3.8),
        coll=coll,
    )

    # Pitch-black jagged rocky debris chunks exploding radially outward (clear of hero center)
    bm_rock = bmesh.new()
    bmesh.ops.create_icosphere(bm_rock, subdivisions=1, radius=0.14)
    for v in bm_rock.verts:
        v.co.x *= rng.uniform(0.6, 1.5)
        v.co.y *= rng.uniform(0.5, 1.2)
        v.co.z *= rng.uniform(0.6, 1.8)
    rock_mesh = bpy.data.meshes.new("F2_Black_Debris_Mesh")
    bm_rock.to_mesh(rock_mesh)
    bm_rock.free()
    rock_mesh.materials.append(black_debris_mat)

    for i in range(42):
        d = bpy.data.objects.new(f"F2_Black_Debris_{i:02d}", rock_mesh)
        bpy.context.scene.collection.objects.link(d)
        scene_kit.link_to(d, coll)
        ang = rng.uniform(0.0, math.tau)
        rad0 = rng.uniform(1.65, 3.1)
        rad1 = rad0 + rng.uniform(2.0, 5.2)
        p0 = (ox + math.cos(ang) * rad0, oy + rng.uniform(-0.3, 0.9), oz + 1.25 + math.sin(ang) * rad0 * 0.68)
        p1 = (ox + math.cos(ang) * rad1, oy + rng.uniform(-0.8, 1.2), oz + 1.25 + math.sin(ang) * rad1 * 0.82)
        sc = rng.uniform(0.45, 1.35)
        d.scale = (sc, sc * 0.7, sc * 1.25)
        scene_kit.key_transform(
            d,
            f_start,
            f_end,
            loc_start=p0,
            loc_end=p1,
            rot_start_deg=(rng.uniform(0, 180), rng.uniform(0, 180), 0.0),
            rot_end_deg=(rng.uniform(180, 540), rng.uniform(180, 540), rng.uniform(90, 360)),
        )


def _make_fiery_iris_mat() -> bpy.types.Material:
    """Create luminous ruby-red & molten-gold radial iris shader for F3 ECU."""
    m = bpy.data.materials.new("Mat_Fiery_Ruby_Iris")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 7.5

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb_xz = nt.nodes.new("ShaderNodeCombineXYZ")
    vec_len = nt.nodes.new("ShaderNodeVectorMath")
    vec_len.operation = "LENGTH"

    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], comb_xz.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb_xz.inputs["Y"])
    nt.links.new(comb_xz.outputs["Vector"], vec_len.inputs[0])

    # Radial iris striations
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "RADIAL"
    nt.links.new(comb_xz.outputs["Vector"], grad.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 18.0
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(grad.outputs["Color"], ns.inputs["Vector"])

    # Combine radial distance + iris fiber noise
    mix_f = nt.nodes.new("ShaderNodeMath")
    mix_f.operation = "ADD"
    mul_n = nt.nodes.new("ShaderNodeMath")
    mul_n.operation = "MULTIPLY"
    mul_n.inputs[1].default_value = 0.24
    nt.links.new(ns.outputs["Fac"], mul_n.inputs[0])
    nt.links.new(vec_len.outputs["Value"], mix_f.inputs[0])
    nt.links.new(mul_n.outputs["Value"], mix_f.inputs[1])

    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.14
    rmp.color_ramp.elements[0].color = (1.0, 0.85, 0.18, 1.0)  # golden inner ring around pupil
    rmp.color_ramp.elements[1].position = 0.50
    rmp.color_ramp.elements[1].color = (0.12, 0.005, 0.01, 1.0)  # dark outer limbal ring
    el_mid = rmp.color_ramp.elements.new(0.28)
    el_mid.color = (1.0, 0.08, 0.03, 1.0)  # blazing ruby-crimson iris
    nt.links.new(mix_f.outputs["Value"], rmp.inputs["Fac"])

    nt.links.new(rmp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def _build_macro_eye_ecu(
    origin: tuple[float, float, float],
    f_start: int,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Build F3 extreme macro eye ECU rig with glowing ruby-gold iris & golden brow rim."""
    ox, oy, oz = origin

    mat_skin_gold = scene_kit.make_painterly_mat(
        "Mat_F3_Golden_Skin",
        (0.28, 0.12, 0.02, 1.0),
        (0.88, 0.56, 0.14, 1.0),
        (1.0, 0.90, 0.48, 1.0),
        roughness=0.35,
        emission_col=(1.0, 0.65, 0.14, 1.0),
        emission_strength=0.45,
    )
    mat_sclera = scene_kit.make_emissive_mat("Mat_F3_Warm_Sclera", (1.0, 0.94, 0.78, 1.0), strength=1.4)
    mat_iris = _make_fiery_iris_mat()
    mat_pupil = scene_kit.make_flat_mat("Mat_F3_Pupil", (0.005, 0.002, 0.003, 1.0), roughness=0.1)
    mat_lash = scene_kit.make_flat_mat("Mat_F3_Lash_Shadow", (0.02, 0.008, 0.005, 1.0), roughness=0.8)
    mat_glint = scene_kit.make_emissive_mat("Mat_F3_Catchlight", (1.0, 0.99, 0.92, 1.0), strength=24.0)

    # Sclera backdrop curved plane/sphere
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.45, location=(ox, oy + 0.95, oz))
    sclera = bpy.context.active_object
    sclera.name = "F3_Eye_Sclera"
    sclera.data.materials.append(mat_sclera)
    scene_kit.link_to(sclera, coll)

    # Luminous ruby-gold iris disc slightly forward on eyeball
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=48,
        radius=0.52,
        depth=0.08,
        location=(ox, oy - 0.48, oz),
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    iris = bpy.context.active_object
    iris.name = "F3_Eye_Iris"
    iris.data.materials.append(mat_iris)
    scene_kit.link_to(iris, coll)

    # Sharp black pupil + glowing specular catchlights
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=0.19,
        depth=0.06,
        location=(ox, oy - 0.52, oz),
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    pupil = bpy.context.active_object
    pupil.name = "F3_Eye_Pupil"
    pupil.data.materials.append(mat_pupil)
    scene_kit.link_to(pupil, coll)
    for f, psc in ((f_start, 1.15), (min(frames, f_start + 3), 0.85), (frames, 0.95)):
        pupil.scale = (psc, 1.0, psc)
        pupil.keyframe_insert("scale", frame=f)

    for g_idx, (gx, gz, gr) in enumerate(((-0.18, 0.16, 0.055), (0.22, -0.14, 0.032))):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=gr, location=(ox + gx, oy - 0.56, oz + gz))
        glint = bpy.context.active_object
        glint.name = f"F3_Eye_Catchlight_{g_idx}"
        glint.data.materials.append(mat_glint)
        scene_kit.link_to(glint, coll)

    # Upper & lower sculpted golden-lit eyelids + dark anime lash arch
    for tag, z_off, arc_sign, thick, mat_use in (
        ("Upper_Lid_Shadow", 0.52, 1.0, 0.12, mat_lash),
        ("Upper_Brow_Gold", 0.88, 0.65, 0.42, mat_skin_gold),
        ("Lower_Lid_Rim", -0.46, -0.65, 0.08, mat_lash),
        ("Lower_Cheek_Gold", -0.82, -0.45, 0.44, mat_skin_gold),
    ):
        bm = bmesh.new()
        segs = 20
        for i in range(segs):
            u0 = -1.0 + 2.0 * (i / segs)
            u1 = -1.0 + 2.0 * ((i + 1) / segs)
            z0 = z_off + arc_sign * (0.18 * (1.0 - u0 * u0))
            z1 = z_off + arc_sign * (0.18 * (1.0 - u1 * u1))
            y_curve0 = oy - 0.58 + 0.35 * (u0 * u0)
            y_curve1 = oy - 0.58 + 0.35 * (u1 * u1)
            v0 = bm.verts.new((ox + u0 * 1.65, y_curve0, z0 - thick * 0.5))
            v1 = bm.verts.new((ox + u1 * 1.65, y_curve1, z1 - thick * 0.5))
            v2 = bm.verts.new((ox + u1 * 1.65, y_curve1, z1 + thick * 0.5))
            v3 = bm.verts.new((ox + u0 * 1.65, y_curve0, z0 + thick * 0.5))
            bm.faces.new((v0, v1, v2, v3))
        mesh = bpy.data.meshes.new(f"F3_{tag}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"F3_{tag}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.data.materials.append(mat_use)

    # Golden aura rim glow light bathing the macro eye
    scene_kit.add_area_light(
        "F3_MacroEye_Golden_Glow",
        loc=(ox - 1.4, oy - 2.2, oz + 0.8),
        target=(ox, oy - 0.4, oz),
        energy=180.0,
        size=2.2,
        color=(1.0, 0.78, 0.25),
        coll=coll,
    )


def build(spec: dict, frames: int = 48) -> int:
    col_f1 = scene_kit.make_collection("REF0030_F1_Flare")
    col_f2 = scene_kit.make_collection("REF0030_F2_GoldImpact")
    col_f3 = scene_kit.make_collection("REF0030_F3_MacroEye")
    col_lit = scene_kit.make_collection("REF0030_Lights_Cam")

    f_f2 = max(4, round(frames * 0.36))
    f_f3 = max(f_f2 + 5, round(frames * 0.72))
    hero_frame = min(f_f3 - 1, f_f2 + 2)

    # Deep nocturnal void sky for maximum silhouette & emissive impact contrast
    scene_kit.setup_world_sky(
        horizon_col=(0.035, 0.008, 0.015, 1.0),
        mid_col=(0.012, 0.005, 0.018, 1.0),
        zenith_col=(0.004, 0.002, 0.008, 1.0),
        strength=0.30,
    )

    # Materials
    mat_dark_arena = scene_kit.make_painterly_mat(
        "Mat_F1_Dark_Arena",
        (0.008, 0.004, 0.012, 1.0),
        (0.025, 0.010, 0.022, 1.0),
        (0.06, 0.018, 0.032, 1.0),
        roughness=0.65,
    )
    mat_pitch_silhouette = scene_kit.make_flat_mat("Mat_Pitch_Silhouette", (0.006, 0.005, 0.010, 1.0), roughness=0.85)
    mat_magenta_flare = scene_kit.make_emissive_mat("Mat_Anamorphic_Magenta", (1.0, 0.12, 0.68, 1.0), strength=28.0)
    mat_white_flare = scene_kit.make_emissive_mat("Mat_Flare_WhiteCore", (1.0, 0.92, 0.98, 1.0), strength=42.0)
    mat_cyan_ring = scene_kit.make_emissive_mat("Mat_Flare_CyanRing", (0.18, 0.88, 1.0, 1.0), strength=16.0)
    mat_solid_gold = scene_kit.make_emissive_mat("Mat_F2_PureSolidGold", (1.0, 0.70, 0.06, 1.0), strength=4.5)
    mat_white_gold = scene_kit.make_emissive_mat("Mat_F2_WhiteGoldFlash", (1.0, 0.82, 0.18, 1.0), strength=8.5)
    mat_black_debris = scene_kit.make_emissive_mat("Mat_F2_PitchBlackDebris", (0.0, 0.0, 0.0, 1.0), strength=0.0)

    # ------------------------------------------------------------------
    # F1 ZONE (0, 0, 0): Spiky Silhouette + Anamorphic Cross-Lens Flare
    # ------------------------------------------------------------------
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=14.0, depth=0.3, location=(0.0, 0.0, -0.15))
    f1_floor = bpy.context.active_object
    f1_floor.name = "F1_Arena_Floor"
    f1_floor.data.materials.append(mat_dark_arena)
    scene_kit.link_to(f1_floor, col_f1)

    for r_ring in (2.4, 4.6, 7.2):
        bpy.ops.mesh.primitive_torus_add(major_radius=r_ring, minor_radius=0.045, major_segments=64, location=(0.0, 0.0, 0.03))
        ar = bpy.context.active_object
        ar.name = f"F1_Floor_Ring_{r_ring:.1f}"
        ar.data.materials.append(mat_magenta_flare if r_ring < 5.0 else mat_cyan_ring)
        scene_kit.link_to(ar, col_f1)

    hero_f1 = scene_kit.import_hero(
        "arjuna_bare",
        "F1_Dark_Silhouette_Hero",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, -28.0),
        target_height=1.86,
        ground=True,
        mat=mat_pitch_silhouette,
        coll=col_f1,
    )
    spikes_f1 = _build_spiky_aura_crown(
        "F1_Spiky_Hair_Crown",
        loc=(0.02, -0.05, 1.66),
        spike_count=16,
        radius_base=0.08,
        spike_len=0.46,
        mat=mat_pitch_silhouette,
        seed=30,
        coll=col_f1,
    )
    if hero_f1:
        spikes_f1.parent = hero_f1

    _build_anamorphic_cross_flare(
        center=(0.68, -0.62, 1.32),
        magenta_mat=mat_magenta_flare,
        white_mat=mat_white_flare,
        ring_mat=mat_cyan_ring,
        f_end_f1=f_f2 - 1,
        coll=col_f1,
    )

    scene_kit.add_point_light("F1_Magenta_Flare_Light", loc=(0.68, -0.8, 1.32), energy=950.0, color=(1.0, 0.22, 0.72), radius=0.4, coll=col_lit)
    scene_kit.add_area_light("F1_Rim_Backlight", loc=(0.0, 3.5, 2.8), target=(0.0, 0.0, 1.2), energy=650.0, size=3.5, color=(0.85, 0.25, 1.0), coll=col_lit)

    # ------------------------------------------------------------------
    # F2 ZONE (32, 0, 0): Pure Flat Solid-Gold Impact Silhouette + Debris
    # ------------------------------------------------------------------
    f2_ox = 32.0
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=16.0, depth=0.3, location=(f2_ox, 0.0, -0.15))
    f2_floor = bpy.context.active_object
    f2_floor.name = "F2_Impact_Floor"
    f2_floor.data.materials.append(mat_dark_arena)
    scene_kit.link_to(f2_floor, col_f2)

    hero_f2 = scene_kit.import_hero(
        "karna",
        "F2_Gold_Impact_Silhouette",
        loc=(f2_ox, 0.0, 0.28),
        rot_deg=(-12.0, 0.0, 18.0),
        target_height=1.96,
        ground=False,
        mat=mat_solid_gold,
        coll=col_f2,
    )
    spikes_f2 = _build_spiky_aura_crown(
        "F2_Gold_Spiky_Crown",
        loc=(0.0, 0.0, 1.72),
        spike_count=20,
        radius_base=0.10,
        spike_len=0.58,
        mat=mat_white_gold,
        seed=302,
        coll=col_f2,
    )
    if hero_f2:
        spikes_f2.parent = hero_f2
        # Trembling golden aura vibration across F2
        for f in range(f_f2, f_f3):
            jit_x = 0.05 * math.sin(f * 3.1)
            jit_z = 0.28 + 0.05 * math.cos(f * 4.3)
            hero_f2.location = (f2_ox + jit_x, 0.0, jit_z)
            hero_f2.keyframe_insert("location", frame=f)

    _build_f2_impact_burst(
        origin=(f2_ox, 0.0, 0.28),
        gold_mat=mat_solid_gold,
        white_gold_mat=mat_white_gold,
        black_debris_mat=mat_black_debris,
        f_start=f_f2,
        f_end=f_f3 - 1,
        frames=frames,
        coll=col_f2,
    )
    scene_kit.add_point_light("F2_Gold_Flash_Light", loc=(f2_ox, -1.8, 1.6), energy=420.0, color=(1.0, 0.74, 0.16), radius=0.8, coll=col_lit)

    # ------------------------------------------------------------------
    # F3 ZONE (-32, 0, 0): Extreme Macro Eye ECU
    # ------------------------------------------------------------------
    _build_macro_eye_ecu(origin=(-32.0, 0.0, 1.5), f_start=f_f3, frames=frames, coll=col_f3)

    # ------------------------------------------------------------------
    # Snap Smash-Cut Camera (F1 -> F2 -> F3)
    # ------------------------------------------------------------------
    cam_data = bpy.data.cameras.new("Hero_Cam_REF0030")
    cam_data.clip_end = 400.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.4
    cam = bpy.data.objects.new("Hero_Cam_REF0030", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    def _set_cam(frame: int, loc: tuple[float, float, float], tgt: tuple[float, float, float], lens: float, roll_deg: float) -> None:
        cam.location = loc
        rot = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_deg), 3, "Z")).to_euler()
        cam_data.lens = lens
        cam_data.dof.focus_distance = (Vector(tgt) - Vector(loc)).length
        cam.keyframe_insert("location", frame=frame)
        cam.keyframe_insert("rotation_euler", frame=frame)
        cam_data.keyframe_insert("lens", frame=frame)
        cam_data.dof.keyframe_insert("focus_distance", frame=frame)

    # F1: Wide dynamic power tilt pushing toward outstretched hand cross-flare
    _set_cam(1, (0.35, -5.2, 0.72), (0.35, 0.0, 1.25), 24.0, -8.0)
    _set_cam(f_f2 - 1, (0.42, -4.3, 0.85), (0.45, 0.0, 1.28), 26.0, -6.0)

    # F2: Snap smash-cut to wide graphic solid-gold impact frame
    _set_cam(f_f2, (f2_ox - 0.35, -5.8, 0.92), (f2_ox, 0.0, 1.35), 22.0, 9.0)
    _set_cam(f_f3 - 1, (f2_ox + 0.15, -6.2, 1.10), (f2_ox, 0.0, 1.40), 22.0, 6.0)

    # F3: Snap smash-cut to flat eye-level 85mm macro ECU on fiery ruby-gold iris
    _set_cam(f_f3, (-32.0, -3.15, 1.50), (-32.0, -0.48, 1.50), 85.0, 0.0)
    _set_cam(frames, (-32.0, -2.95, 1.50), (-32.0, -0.48, 1.50), 88.0, 0.0)

    return hero_frame
