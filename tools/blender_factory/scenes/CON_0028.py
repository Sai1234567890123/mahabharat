"""Bespoke scene module for CON-0028: Garuda Banking Through Dawn Clouds (S1E01 / S5).

Matches REF-0010_Dflb6FNzBAf.jpg & manifest spec:
- 35mm upward chase track behind colossal winged Garuda banking upward into a
  luminous rose-gold dawn cloud break.
- Articulated two-joint feathered wings (inner coverts + splayed outer primary
  pinions) with backlit warm peach SSS / amber-orange translucent wingtip shader
  and powerful rhythmic wingbeat animation.
- Swirling organic boid swarm of 135 celestial birds trailing in layered cloud strata
  below, plus distant cloud-shrouded stone pillars (`selvF_tier_2`) and chariot
  (`SM_krk_arjuna_chariot`) peeking far below for mythic altitude scale.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_garuda_feather_sss_mat(name: str = "Mat_Garuda_Peach_SSS") -> bpy.types.Material:
    """Deep bronze-espresso covert feathers transitioning to warm backlit translucent amber-peach pinions."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 26.0
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.14
    ramp.color_ramp.elements[0].color = (0.045, 0.020, 0.015, 1.0)  # deep espresso coverts
    ramp.color_ramp.elements[1].position = 0.92
    ramp.color_ramp.elements[1].color = (0.94, 0.42, 0.14, 1.0)     # sunlit peach-amber tips
    e_mid = ramp.color_ramp.elements.new(0.58)
    e_mid.color = (0.30, 0.10, 0.04, 1.0)
    nt.links.new(sep.outputs["X"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    scene_kit._set_bsdf(bsdf, "Roughness", 0.52)
    scene_kit._set_bsdf(bsdf, "Subsurface Weight", 0.55)
    scene_kit._set_bsdf(bsdf, "Subsurface Scale", 0.22)

    # Warm translucent backlight glow concentrated along outer feather vanes (U -> 1)
    mul_em = nt.nodes.new("ShaderNodeMath")
    mul_em.operation = "POWER"
    mul_em.inputs[1].default_value = 1.6
    nt.links.new(sep.outputs["X"], mul_em.inputs[0])

    mul_str = nt.nodes.new("ShaderNodeMath")
    mul_str.operation = "MULTIPLY"
    mul_str.inputs[1].default_value = 1.35
    nt.links.new(mul_em.outputs["Value"], mul_str.inputs[0])

    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.48, 0.16, 1.0)
        nt.links.new(mul_str.outputs["Value"], bsdf.inputs["Emission Strength"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_dawn_cloud_mat(
    name: str,
    base_col: tuple[float, float, float, float],
    glow_col: tuple[float, float, float, float],
    glow_strength: float,
    alpha: float,
) -> bpy.types.Material:
    """Soft rose-gold backlit dawn cloud puff material."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Base Color", base_col)
    scene_kit._set_bsdf(bsdf, "Roughness", 0.96)
    scene_kit._set_bsdf(bsdf, "Subsurface Weight", 0.65)
    scene_kit._set_bsdf(bsdf, "Emission Color", glow_col)
    scene_kit._set_bsdf(bsdf, "Emission Strength", glow_strength)
    scene_kit._set_bsdf(bsdf, "Alpha", alpha)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_garuda_wing(
    side: int,
    feather_mat: bpy.types.Material,
    parent_root: bpy.types.Object,
    coll: bpy.types.Collection,
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Build articulated two-joint feathered Garuda wing (shoulder + outer pinion fan)."""
    tag = "L" if side < 0 else "R"
    shoulder = bpy.data.objects.new(f"Garuda_Wing_Shoulder_{tag}", None)
    bpy.context.scene.collection.objects.link(shoulder)
    scene_kit.link_to(shoulder, coll)
    shoulder.parent = parent_root
    shoulder.location = (side * 0.28, 0.06, 1.38)

    outer_hinge = bpy.data.objects.new(f"Garuda_Wing_Outer_{tag}", None)
    bpy.context.scene.collection.objects.link(outer_hinge)
    scene_kit.link_to(outer_hinge, coll)
    outer_hinge.parent = shoulder
    outer_hinge.location = (side * 2.15, 0.0, 0.22)

    def _feather_fan(name: str, count: int, span_x: float, len_base: float, fan_spread: float, parent_obj):
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        for i in range(count):
            t = i / max(1, count - 1)
            fx = side * (t * span_x)
            flen = len_base * (0.72 + 0.58 * math.sin(t * math.pi * 0.86))
            fw = 0.26 - 0.07 * t
            yaw = side * (t * fan_spread)
            pitch = -0.07 * t
            z_step = 0.014 * (i % 3)

            v0 = bm.verts.new((-fw * 0.5, 0.0, z_step))
            v1 = bm.verts.new(( fw * 0.5, 0.0, z_step))
            v2 = bm.verts.new(( fw * 0.34, -flen, z_step - 0.04))
            v3 = bm.verts.new((-fw * 0.34, -flen, z_step - 0.04))
            f = bm.faces.new((v0, v1, v2, v3))
            for lp, uv in zip(f.loops, [(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)]):
                lp[uv_layer].uv = uv

            rot_m = Matrix.Translation((fx, 0.0, 0.0)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "X")
            bmesh.ops.transform(bm, matrix=rot_m, verts=[v0, v1, v2, v3])

        mesh = bpy.data.meshes.new(f"{name}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.data.materials.append(feather_mat)
        obj.parent = parent_obj
        return obj

    _feather_fan(f"Garuda_InnerCoverts_{tag}", 14, 2.10, 1.80, 0.24, shoulder)
    _feather_fan(f"Garuda_OuterPinions_{tag}", 18, 3.15, 2.55, 0.68, outer_hinge)
    return shoulder, outer_hinge


def _build_garuda_hero(
    feather_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    ribbon_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Assemble winged Garuda banking upward through dawn clouds with rhythmic wingbeats."""
    flight_root = bpy.data.objects.new("Garuda_Flight_Rig", None)
    bpy.context.scene.collection.objects.link(flight_root)
    scene_kit.link_to(flight_root, coll)

    body = scene_kit.import_hero(
        "karna",
        "Garuda_Divine_Body",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 180.0),
        target_height=2.05,
        ground=True,
        coll=coll,
    )
    if body is not None:
        body.parent = flight_root
        inv_s = 1.0 / max(0.05, body.scale[2])
    else:
        inv_s = 1.0

    # Golden avian crown crest & swept tail feathers
    bm_crest = bmesh.new()
    bmesh.ops.create_cone(
        bm_crest, cap_ends=True, segments=6, radius1=0.12, radius2=0.01, depth=0.45,
        matrix=Matrix.Translation((0.0, 0.06, 2.15)) @ Matrix.Rotation(math.radians(-42.0), 4, "X"),
    )
    m_cr = bpy.data.meshes.new("Garuda_Crest_Mesh")
    bm_crest.to_mesh(m_cr)
    bm_crest.free()
    crest = bpy.data.objects.new("Garuda_Gold_Crest", m_cr)
    bpy.context.scene.collection.objects.link(crest)
    scene_kit.link_to(crest, coll)
    crest.data.materials.append(gold_mat)
    crest.parent = flight_root

    # Flowing divine golden silk ribbons trailing from Garuda's waist/shoulders
    for idx, (rx, phase) in enumerate([(-0.42, 0.0), (0.42, 1.4)]):
        trail = scene_kit.add_energy_trail(
            f"Garuda_Ribbon_{idx}",
            p0=(rx, -0.1, 1.25),
            p1=(rx * 1.4, -3.2, 0.15),
            arc_lift=0.35 * math.sin(phase + 0.5),
            radius=0.055,
            mat=ribbon_mat,
            coll=coll,
        )
        trail.parent = flight_root

    sh_l, out_l = _build_garuda_wing(-1, feather_mat, flight_root, coll)
    sh_r, out_r = _build_garuda_wing( 1, feather_mat, flight_root, coll)

    # Rhythmic powerful wingbeats + soaring climb & bank across frames
    steps = max(8, frames // 3)
    for idx in range(steps + 1):
        t = idx / steps
        f = 1 + round(t * (frames - 1))
        beat = math.sin(t * math.tau * 2.2)
        upstroke = 34.0 * beat + 6.0
        outer_lag = 26.0 * math.sin(t * math.tau * 2.2 - 0.65)
        sweep_y = 10.0 * math.cos(t * math.tau * 2.2)

        sh_l.rotation_euler = Euler((math.radians(-16.0), math.radians(upstroke), math.radians(-sweep_y)), "XYZ")
        sh_r.rotation_euler = Euler((math.radians(-16.0), math.radians(-upstroke), math.radians(sweep_y)), "XYZ")
        out_l.rotation_euler = Euler((0.0, math.radians(outer_lag), math.radians(-8.0)), "XYZ")
        out_r.rotation_euler = Euler((0.0, math.radians(-outer_lag), math.radians(8.0)), "XYZ")
        for obj in (sh_l, sh_r, out_l, out_r):
            obj.keyframe_insert("rotation_euler", frame=f)

        # Bank gracefully left-to-level while surging upward into the dawn cloud break
        pos = Vector((
            -1.4 * math.sin(t * math.pi * 0.85),
            2.0 + t * 18.0,
            6.5 + t * 11.5 + 0.45 * math.cos(t * math.tau * 2.2),
        ))
        bank_roll = -18.0 * (1.0 - t) + 5.0 * math.sin(t * math.pi)
        pitch_climb = -52.0 - 8.0 * t
        flight_root.location = pos
        flight_root.rotation_euler = Euler((math.radians(pitch_climb), math.radians(bank_roll), math.radians(8.0 * (1.0 - t))), "XYZ")
        flight_root.keyframe_insert("location", frame=f)
        flight_root.keyframe_insert("rotation_euler", frame=f)

    return flight_root


def _build_celestial_bird_swarm(
    bird_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Create 135 swirling celestial bird boids trailing behind and beneath Garuda."""
    bm = bmesh.new()
    v_n = bm.verts.new((0.0, 0.34, 0.0))
    v_t = bm.verts.new((0.0, -0.22, 0.0))
    v_l = bm.verts.new((-0.44, -0.06, 0.11))
    v_r = bm.verts.new((0.44, -0.06, 0.11))
    bm.faces.new((v_n, v_l, v_t))
    bm.faces.new((v_n, v_t, v_r))
    bird_mesh = bpy.data.meshes.new("Celestial_Bird_Mesh")
    bm.to_mesh(bird_mesh)
    bm.free()
    bird_mesh.materials.append(bird_mat)

    rng = random.Random(2810)
    for i in range(135):
        b = bpy.data.objects.new(f"Celestial_Bird_{i:03d}", bird_mesh)
        bpy.context.scene.collection.objects.link(b)
        scene_kit.link_to(b, coll)

        # Two swirling vortex streams trailing Garuda's wingtips & lower cloud deck
        stream = -1.0 if i % 2 == 0 else 1.0
        ang0 = rng.uniform(0.0, math.tau)
        rad = rng.uniform(3.2, 18.0)
        p0 = Vector((
            stream * rng.uniform(1.0, 6.0) + math.cos(ang0) * rad * 0.55,
            rng.uniform(-4.0, 18.0),
            rng.uniform(-2.0, 11.0),
        ))
        vel = Vector((
            rng.uniform(-1.2, 1.2) + stream * 0.6,
            rng.uniform(4.5, 9.5),
            rng.uniform(2.5, 5.5),
        ))
        sc = rng.uniform(0.55, 1.45)
        b.scale = (sc, sc, sc)

        b.location = p0
        b.rotation_euler = Euler((math.radians(-26.0), math.radians(rng.uniform(-22.0, 22.0)), math.radians(rng.uniform(-18.0, 18.0))), "XYZ")
        b.keyframe_insert("location", frame=1)
        b.keyframe_insert("rotation_euler", frame=1)

        b.location = p0 + vel * (frames / 24.0)
        b.rotation_euler = Euler((math.radians(-30.0), math.radians(rng.uniform(-18.0, 18.0)), math.radians(rng.uniform(-12.0, 12.0))), "XYZ")
        b.keyframe_insert("location", frame=frames)
        b.keyframe_insert("rotation_euler", frame=frames)


def _build_dawn_cloud_break(
    cloud_warm_mat: bpy.types.Material,
    cloud_rose_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Create sculpted rose-gold dawn cloud banks flanking a bright central cloud break."""
    rng = random.Random(2811)
    bm_w = bmesh.new()
    bm_r = bmesh.new()

    # Flanking rose-gold & lower cloud deck leaving a bright peach-gold window dead ahead (x=0, y=38, z=22)
    for i in range(44):
        side = -1.0 if i % 2 == 0 else 1.0
        cx = side * rng.uniform(7.5, 34.0)
        cy = rng.uniform(4.0, 56.0)
        cz = rng.uniform(-6.0, 22.0)
        if abs(cx) < 10.0 and cz > 10.0:
            cz -= 12.0  # keep central climb break open
        rx = rng.uniform(4.5, 11.0)
        ry = rng.uniform(4.0, 10.0)
        rz = rng.uniform(1.8, 4.2)
        mat_c = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((rx, ry, rz, 1.0))
        target_bm = bm_w if cz > 4.0 else bm_r
        bmesh.ops.create_icosphere(target_bm, subdivisions=2, radius=1.0, matrix=mat_c)

    for bm_c, name, mat in ((bm_w, "Dawn_Clouds_WarmBreak", cloud_warm_mat), (bm_r, "Dawn_Clouds_RoseDeck", cloud_rose_mat)):
        mesh = bpy.data.meshes.new(f"{name}_Mesh")
        bm_c.to_mesh(mesh)
        bm_c.free()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.data.materials.append(mat)


def build(spec: dict, frames: int = 48) -> int:
    col_sky = scene_kit.make_collection("CON0028_DawnClouds")
    col_hero = scene_kit.make_collection("CON0028_Garuda")
    col_flock = scene_kit.make_collection("CON0028_BirdSwarm")
    col_lit = scene_kit.make_collection("CON0028_LightsCam")

    # Luminous rose-gold & pale-peach dawn cloud break sky
    scene_kit.setup_world_sky(
        horizon_col=(1.0, 0.72, 0.56, 1.0),
        mid_col=(0.94, 0.62, 0.52, 1.0),
        zenith_col=(0.48, 0.42, 0.62, 1.0),
        strength=1.55,
        sun_dir=(0.04, 0.92, 0.38),
        sun_col=(1.0, 0.90, 0.72, 1.0),
        sun_glow_power=16.0,
    )

    mat_feather = _make_garuda_feather_sss_mat()
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Garuda_Gold",
        (0.28, 0.14, 0.03, 1.0),
        (0.78, 0.52, 0.12, 1.0),
        (1.0, 0.86, 0.38, 1.0),
        roughness=0.28,
        metallic=0.88,
    )
    mat_ribbon = scene_kit.make_emissive_mat("Mat_Garuda_SilkGlow", (1.0, 0.68, 0.34, 1.0), strength=2.4)
    mat_bird = scene_kit.make_flat_mat("Mat_Celestial_Bird", (0.14, 0.08, 0.09, 1.0), roughness=0.72)
    mat_cloud_warm = _make_dawn_cloud_mat("Mat_Cloud_Peach", (0.98, 0.76, 0.62, 1.0), (1.0, 0.66, 0.44, 1.0), 0.38, 0.88)
    mat_cloud_rose = _make_dawn_cloud_mat("Mat_Cloud_Rose", (0.68, 0.42, 0.48, 1.0), (0.85, 0.45, 0.38, 1.0), 0.18, 0.92)
    mat_pillar = scene_kit.make_painterly_mat(
        "Mat_Sky_Pillar",
        (0.18, 0.13, 0.15, 1.0),
        (0.34, 0.24, 0.26, 1.0),
        (0.56, 0.42, 0.38, 1.0),
        roughness=0.85,
    )

    # Distant monumental stone spires & tiny chariot peeking far below the cloud deck
    for idx, (px, py, pz, ph) in enumerate([
        (-16.0, 26.0, -18.0, 24.0),
        (18.0, 32.0, -20.0, 26.0),
        (-4.0, 44.0, -24.0, 28.0),
    ]):
        scene_kit.import_mesh(
            "selvF_tier_2",
            f"Cloud_Stone_Pillar_{idx}",
            loc=(px, py, pz),
            rot_deg=(0.0, 0.0, idx * 45.0),
            target_height=ph,
            ground=False,
            mat=mat_pillar,
            coll=col_sky,
        )
    scene_kit.import_mesh(
        "SM_krk_arjuna_chariot",
        "Distant_Below_Chariot",
        loc=(4.5, 16.0, -14.0),
        rot_deg=(0.0, 0.0, 35.0),
        target_height=3.6,
        ground=False,
        coll=col_sky,
    )

    _build_dawn_cloud_break(mat_cloud_warm, mat_cloud_rose, col_sky)
    _build_garuda_hero(mat_feather, mat_gold, mat_ribbon, frames, col_hero)
    _build_celestial_bird_swarm(mat_bird, frames, col_flock)

    # Warm peach sky backlight illuminating translucent Garuda feathers + soft rose sky bounce
    scene_kit.add_sun("Dawn_Break_Backlight", rot_deg=(66.0, 8.0, 174.0), energy=6.8, color=(1.0, 0.80, 0.56), angle_deg=4.5, coll=col_lit)
    back_area = scene_kit.add_area_light(
        "Wing_SSS_Translucency_Key",
        loc=(0.0, 28.0, 24.0),
        target=(0.0, 10.0, 12.0),
        energy=4200.0,
        size=16.0,
        color=(1.0, 0.64, 0.34),
        coll=col_lit,
    )
    back_area.visible_glossy = False

    under_fill = scene_kit.add_area_light(
        "Rose_Cloud_Bounce",
        loc=(-4.0, 6.0, -4.0),
        target=(0.0, 12.0, 12.0),
        energy=750.0,
        size=12.0,
        color=(0.94, 0.58, 0.62),
        coll=col_lit,
    )
    under_fill.visible_glossy = False

    scene_kit.add_volumetric_box(
        "Dawn_Cloud_Haze",
        loc=(0.0, 20.0, 12.0),
        scale=(68.0, 72.0, 34.0),
        density=0.0075,
        color=(1.0, 0.72, 0.60, 1.0),
        anisotropy=0.72,
        coll=col_sky,
    )

    # 35mm upward aerial chase track behind Garuda banking into the dawn cloud break
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0028",
        loc_start=(-2.4, -4.5, 4.2),
        loc_end=(-0.4, 11.2, 14.4),
        target_start=(-0.6, 4.2, 7.6),
        target_end=(0.0, 21.5, 18.8),
        lens_mm=35.0,
        frames=frames,
        roll_start_deg=-8.5,
        roll_end_deg=2.5,
        shake_amp=0.025,
        fstop=3.5,
        coll=col_lit,
    )

    return max(1, round(frames * 0.62))
