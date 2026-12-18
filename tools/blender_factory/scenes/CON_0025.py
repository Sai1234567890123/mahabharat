"""Bespoke scene module for CON-0025: Sunset Yamuna Stone Causeway (S1E03 — Yamuna / Ashram).

Matches REF-0009_Dcvw9xGz6lh.jpg & manifest spec:
- Low gentle 35mm rear dolly behind Krishna (`krishna`) and a sculpted spotted calf
  walking along a narrow weathered mossy stone causeway cutting across mirror-still
  Yamuna river water reflecting violet-gold sunset clouds.
- Far riverbank silhouetted with `SM_Vrindavan_banyan` banyan trees, `SM_Dwaraka_palace_0`,
  `SM_Dwaraka_gold_shikhara_0`, and riverside `Urli` lotus urn + `SM_krk_conch`.
- Calm walking cadence across frames 1..32 (`hero_frame = 20`) transitioning into a
  startled pause & subtle recoil at frames 33..48 as eerie dark ripples stir in the water.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _setup_violet_gold_sunset_sky() -> bpy.types.World:
    """Create a golden-hour horizon with swirling violet-plum & amber dusk clouds for river reflection."""
    w = bpy.data.worlds.new("YamunaSunsetWorld")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.45

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    # Sky vertical gradient: molten gold horizon -> warm rose-amber -> deep dusk violet zenith
    sky_ramp = nt.nodes.new("ShaderNodeValToRGB")
    sky_ramp.color_ramp.elements[0].position = 0.0
    sky_ramp.color_ramp.elements[0].color = (1.0, 0.66, 0.24, 1.0)
    sky_ramp.color_ramp.elements[1].position = 0.58
    sky_ramp.color_ramp.elements[1].color = (0.09, 0.07, 0.18, 1.0)
    el_m = sky_ramp.color_ramp.elements.new(0.16)
    el_m.color = (0.86, 0.42, 0.30, 1.0)
    el_u = sky_ramp.color_ramp.elements.new(0.32)
    el_u.color = (0.34, 0.18, 0.36, 1.0)
    nt.links.new(sep.outputs["Z"], sky_ramp.inputs["Fac"])

    # Procedural dusk cloud bands catching warm amber-gold sunset highlights
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.2
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.62
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 4.5)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    cloud_ramp = nt.nodes.new("ShaderNodeValToRGB")
    cloud_ramp.color_ramp.elements[0].position = 0.46
    cloud_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cloud_ramp.color_ramp.elements[1].position = 0.72
    cloud_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns.outputs["Fac"], cloud_ramp.inputs["Fac"])

    mix_clouds = nt.nodes.new("ShaderNodeMix")
    mix_clouds.data_type = "RGBA"
    mix_clouds.inputs[7].default_value = (1.0, 0.58, 0.28, 1.0)  # golden sunset cloud underside
    nt.links.new(cloud_ramp.outputs["Color"], mix_clouds.inputs["Factor"])
    nt.links.new(sky_ramp.outputs["Color"], mix_clouds.inputs[6])

    # Sun disc glow low on the horizon (+Y)
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = Vector((0.06, 0.98, 0.14)).normalized()
    nt.links.new(tc.outputs["Generated"], dot.inputs[0])
    clamp = nt.nodes.new("ShaderNodeClamp")
    nt.links.new(dot.outputs["Value"], clamp.inputs["Value"])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 36.0
    nt.links.new(clamp.outputs["Result"], pw.inputs[0])

    mix_sun = nt.nodes.new("ShaderNodeMix")
    mix_sun.data_type = "RGBA"
    mix_sun.inputs[7].default_value = (1.0, 0.88, 0.58, 1.0)
    nt.links.new(pw.outputs["Value"], mix_sun.inputs["Factor"])
    nt.links.new(mix_clouds.outputs[2], mix_sun.inputs[6])

    nt.links.new(mix_sun.outputs[2], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return w


def _make_mirror_river_mat(name: str = "Mat_Yamuna_Mirror") -> bpy.types.Material:
    """Mirror-still sunset river shader reflecting violet-gold clouds."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Base Color", (0.015, 0.016, 0.032, 1.0))
    scene_kit._set_bsdf(bsdf, "Roughness", 0.024)
    scene_kit._set_bsdf(bsdf, "Metallic", 0.14)
    scene_kit._set_bsdf(bsdf, "IOR", 1.333)
    scene_kit._set_bsdf(bsdf, "Specular IOR Level", 0.92)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 20.0
    ns.inputs["Detail"].default_value = 4.0
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.025
    bmp.inputs["Distance"].default_value = 0.015

    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_spotted_calf_mat(name: str = "Mat_Spotted_Calf") -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.72)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.4
    ns.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.interpolation = "EASE"
    rmp.color_ramp.elements[0].position = 0.44
    rmp.color_ramp.elements[0].color = (0.36, 0.15, 0.055, 1.0)
    rmp.color_ramp.elements[1].position = 0.56
    rmp.color_ramp.elements[1].color = (0.95, 0.87, 0.74, 1.0)
    nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_weathered_causeway(
    stone_mat: bpy.types.Material,
    moss_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build narrow weathered stone causeway slabs, mossy curbs, and submerged piers."""
    bm = bmesh.new()
    rng = random.Random(2509)
    bridge_w = 2.55
    y = -12.0
    slab_len = 1.22
    while y < 38.0:
        jz = rng.uniform(-0.025, 0.025)
        jw = rng.uniform(-0.08, 0.08)
        mat_s = (
            Matrix.Translation((rng.uniform(-0.03, 0.03), y + slab_len * 0.5, 0.15 + jz))
            @ Matrix.Rotation(rng.uniform(-0.018, 0.018), 4, "Z")
            @ Matrix.Diagonal((bridge_w + jw, slab_len * 0.93, 0.34, 1.0))
        )
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_s)

        for side in (-1.0, 1.0):
            if rng.random() > 0.22:
                ch = rng.uniform(0.16, 0.26)
                mat_c = Matrix.Translation((side * (bridge_w * 0.5 - 0.14), y + slab_len * 0.5, 0.32 + ch * 0.5)) @ Matrix.Diagonal((0.26, slab_len * 0.84, ch, 1.0))
                bmesh.ops.create_cube(bm, size=1.0, matrix=mat_c)
        y += slab_len

    for py in range(-8, 36, 4):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.0, float(py), -0.42)) @ Matrix.Diagonal((bridge_w * 0.84, 0.85, 0.95, 1.0)))

    m = bpy.data.meshes.new("Yamuna_Causeway_Mesh")
    bm.to_mesh(m)
    bm.free()
    obj = bpy.data.objects.new("Weathered_Stone_Causeway", m)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.data.materials.append(stone_mat)

    # Moss cushions along slab edges
    bm_m = bmesh.new()
    for _ in range(44):
        sx = rng.choice((-1.0, 1.0)) * rng.uniform(0.95, 1.30)
        sy = rng.uniform(-4.0, 26.0)
        bmesh.ops.create_icosphere(
            bm_m,
            subdivisions=1,
            radius=rng.uniform(0.14, 0.28),
            matrix=Matrix.Translation((sx, sy, 0.33)) @ Matrix.Diagonal((1.0, 1.5, 0.45, 1.0)),
        )
    m_moss = bpy.data.meshes.new("Causeway_Moss_Mesh")
    bm_m.to_mesh(m_moss)
    bm_m.free()
    moss = bpy.data.objects.new("Causeway_Moss_Tufts", m_moss)
    bpy.context.scene.collection.objects.link(moss)
    scene_kit.link_to(moss, coll)
    moss.data.materials.append(moss_mat)


def _build_spotted_calf(
    loc: tuple[float, float, float],
    coat_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build stylized spotted calf walking beside Krishna on the stone causeway."""
    root = bpy.data.objects.new("Spotted_Calf_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.28, matrix=Matrix.Translation((0.0, 0.0, 0.55)) @ Matrix.Diagonal((0.88, 1.58, 0.95, 1.0)))
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.17, matrix=Matrix.Translation((0.0, 0.42, 0.72)) @ Matrix.Diagonal((0.88, 1.20, 0.96, 1.0)))
    for side in (-1.0, 1.0):
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=0.055, radius2=0.02, depth=0.20, matrix=Matrix.Translation((side * 0.16, 0.36, 0.80)) @ Matrix.Rotation(side * math.radians(65.0), 4, "Y"))
    for lx, ly in ((-0.12, 0.26), (0.12, 0.26), (-0.12, -0.26), (0.12, -0.26)):
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=0.042, radius2=0.032, depth=0.44, matrix=Matrix.Translation((lx, ly, 0.22)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.025, radius2=0.012, depth=0.38, matrix=Matrix.Translation((0.0, -0.48, 0.42)) @ Matrix.Rotation(math.radians(-26.0), 4, "X"))

    mesh = bpy.data.meshes.new("Spotted_Calf_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    body = bpy.data.objects.new("Spotted_Calf_Body", mesh)
    bpy.context.scene.collection.objects.link(body)
    scene_kit.link_to(body, coll)
    body.data.materials.append(coat_mat)
    body.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.04, location=(0.0, 0.34, 0.56))
    bell = bpy.context.active_object
    bell.name = "Calf_Gold_Bell"
    scene_kit.link_to(bell, coll)
    bell.data.materials.append(gold_mat)
    bell.parent = root

    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0025_YamunaRiver")
    col_walk = scene_kit.make_collection("CON0025_CausewayWalkers")
    col_vfx = scene_kit.make_collection("CON0025_DreadRipple")
    col_lit = scene_kit.make_collection("CON0025_Lights")

    _setup_violet_gold_sunset_sky()

    mat_river = _make_mirror_river_mat()
    mat_stone = scene_kit.make_painterly_mat("Mat_Weathered_Causeway", (0.06, 0.05, 0.04, 1.0), (0.18, 0.15, 0.12, 1.0), (0.34, 0.28, 0.21, 1.0), roughness=0.52, bump_strength=0.36)
    mat_moss = scene_kit.make_painterly_mat("Mat_Causeway_Moss", (0.025, 0.045, 0.02, 1.0), (0.06, 0.11, 0.04, 1.0), (0.12, 0.18, 0.07, 1.0), roughness=0.88)
    mat_calf = _make_spotted_calf_mat()
    mat_gold = scene_kit.make_painterly_mat("Mat_Ashram_Gold", (0.24, 0.14, 0.03, 1.0), (0.72, 0.50, 0.14, 1.0), (0.98, 0.82, 0.34, 1.0), roughness=0.30, metallic=0.82)
    mat_foliage = scene_kit.make_painterly_mat("Mat_Riverbank_Banyan", (0.02, 0.03, 0.018, 1.0), (0.05, 0.07, 0.04, 1.0), (0.10, 0.12, 0.06, 1.0), roughness=0.90)
    mat_ripple = scene_kit.make_emissive_mat("Mat_Shadow_Ripple", (0.06, 0.04, 0.14, 1.0), strength=0.4)

    # Mirror-still Yamuna river plane + far riverbank + weathered stone causeway
    bpy.ops.mesh.primitive_plane_add(size=300.0, location=(0.0, 50.0, 0.0))
    river = bpy.context.active_object
    river.name = "Yamuna_Mirror_Water"
    scene_kit.link_to(river, col_env)
    river.data.materials.append(mat_river)

    _build_weathered_causeway(mat_stone, mat_moss, col_env)

    # Far riverbank shoreline with Dwaraka/Ashram silhouettes & Vrindavan banyans
    for bx, by, sc, rot_z in ((-16.0, 44.0, 14.0, 18.0), (18.0, 48.0, 15.0, -32.0), (-26.0, 56.0, 16.0, 55.0)):
        scene_kit.import_mesh("SM_Vrindavan_banyan", f"Yamuna_Banyan_{bx:+.0f}", loc=(bx, by, -0.2), rot_deg=(0, 0, rot_z), target_height=sc, mat=mat_foliage, coll=col_env)

    scene_kit.import_mesh("SM_Dwaraka_palace_0", "Far_Ashram_Palace", loc=(13.5, 54.0, 0.0), rot_deg=(0, 0, -165), target_height=9.5, coll=col_env)
    scene_kit.import_mesh("SM_Dwaraka_gold_shikhara_0", "Far_Ashram_Shikhara", loc=(-8.5, 52.0, 0.0), rot_deg=(0, 0, 15), target_height=11.0, mat=mat_gold, coll=col_env)
    scene_kit.import_mesh("Urli", "Causeway_Urli_Vessel", loc=(0.88, 16.0, 0.31), rot_deg=(0, 0, 22), target_size=0.55, mat=mat_gold, coll=col_env)

    # Walkers: Krishna + Spotted Calf walking forward (+Y) along the narrow stone causeway
    walkers_root = bpy.data.objects.new("Causeway_Walkers_Root", None)
    bpy.context.scene.collection.objects.link(walkers_root)
    scene_kit.link_to(walkers_root, col_walk)

    krishna = scene_kit.import_hero("krishna", "Krishna_Causeway_Walk", loc=(0.24, 0.0, 0.30), rot_deg=(0, 0, 180.0), target_height=1.52, ground=True, coll=col_walk)
    if krishna:
        krishna.parent = walkers_root

    conch = scene_kit.import_mesh("SM_krk_conch", "Krishna_Hand_Conch", loc=(0.50, 0.08, 1.00), rot_deg=(18, -22, 40), target_height=0.28, ground=False, mat=mat_gold, coll=col_walk)
    if conch:
        conch.parent = walkers_root

    calf = _build_spotted_calf((-0.44, 0.65, 0.30), mat_calf, mat_gold, col_walk)
    calf.parent = walkers_root

    # Animate calm walking cadence (frames 1..32) -> startled recoil halt (frames 33..48)
    f_halt = max(8, round(frames * 0.68))
    for f in range(1, frames + 1):
        if f <= f_halt:
            t = (f - 1) / max(1, f_halt - 1)
            wy = t * 4.8
            bob = 0.025 * abs(math.sin(t * math.pi * 5.0))
            yaw = 3.0 * math.sin(t * math.pi * 5.0)
        else:
            t2 = (f - f_halt) / max(1, frames - f_halt)
            wy = 4.8 + 0.35 * (1.0 - (1.0 - t2) ** 2)
            bob = 0.0
            yaw = -18.0 * t2  # startled head/shoulder turn toward creeping ripple
        walkers_root.location = (0.0, wy, bob)
        walkers_root.rotation_euler = Euler((0.0, 0.0, math.radians(yaw * 0.25)), "XYZ")
        walkers_root.keyframe_insert("location", frame=f)
        walkers_root.keyframe_insert("rotation_euler", frame=f)

        if krishna:
            krishna.rotation_euler = Euler((0.0, 0.0, math.radians(180.0 + yaw)), "XYZ")
            krishna.keyframe_insert("rotation_euler", frame=f)

    # Eerie dark curse ripple expanding in the mirror river at frames f_halt..frames
    bpy.ops.mesh.primitive_torus_add(major_radius=0.8, minor_radius=0.04, major_segments=40, minor_segments=8, location=(-2.4, 8.2, 0.02))
    ripple = bpy.context.active_object
    ripple.name = "Yamuna_Dark_Ripple"
    scene_kit.link_to(ripple, col_vfx)
    ripple.data.materials.append(mat_ripple)
    ripple.scale = (0.05, 0.05, 0.05)
    ripple.keyframe_insert("scale", frame=1)
    ripple.keyframe_insert("scale", frame=max(2, f_halt - 3))
    ripple.scale = (3.4, 3.4, 0.3)
    ripple.keyframe_insert("scale", frame=frames)

    # Golden-hour lighting + warm sunset rim + gentle haze
    scene_kit.add_sun("Yamuna_Sunset_Sun", rot_deg=(81.0, 4.0, 176.0), energy=5.8, color=(1.0, 0.68, 0.28), angle_deg=3.5, coll=col_lit)
    scene_kit.add_area_light("Violet_Dusk_Fill", loc=(0.0, -5.0, 6.0), target=(0.0, 6.0, 1.0), energy=450.0, size=8.0, color=(0.45, 0.36, 0.78), coll=col_lit)
    scene_kit.add_volumetric_box("Yamuna_Golden_Haze", loc=(0.0, 20.0, 4.0), scale=(56.0, 72.0, 12.0), density=0.004, color=(0.95, 0.64, 0.42, 1.0), anisotropy=0.68, coll=col_vfx)

    # Low gentle 35mm rear dolly tracking behind the walkers
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0025",
        loc_start=(0.12, -3.45, 1.28),
        loc_end=(0.08, 1.25, 1.32),
        target_start=(-0.05, 3.2, 1.15),
        target_end=(-0.10, 7.8, 1.18),
        lens_mm=35.0,
        frames=frames,
        fstop=2.8,
        coll=col_lit,
    )

    return max(2, round(frames * 0.45))
