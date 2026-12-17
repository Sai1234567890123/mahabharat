"""Shared headless Blender 4.2/5.2 production toolkit for building & rendering bespoke Mahabharat scenes."""

from __future__ import annotations

import math
import os
import pathlib
import random
import shutil
import subprocess
from typing import Iterable, Sequence

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = pathlib.Path(__file__).resolve().parents[2]
ASSET_DIR = pathlib.Path(os.environ.get("BF_ASSET_DIR", str(ROOT / "work" / "real_assets")))
UE_MESH_DIR = ASSET_DIR / "ue_meshes"
HERO_GLB_DIR = ASSET_DIR / "heroes_glb"
KRISHNA_BLEND = pathlib.Path(
    os.environ.get("BF_KRISHNA_BLEND", str(ROOT / "work" / "agent1_v26" / "krishna_v27_clean.blend"))
)
SHALYA_BLEND = pathlib.Path(
    os.environ.get(
        "BF_SHALYA_BLEND",
        str(ROOT.parent / "mahabharat-studio-work" / "studio" / "cast" / "shalya" / "model" / "rig" / "shalya_hero_v1.blend"),
    )
)


def _enable_gpu_cycles(scene: bpy.types.Scene) -> str:
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons.get("cycles")
    backend_used = "CPU"
    if prefs:
        cprefs = prefs.preferences
        for dev_type in ("OPTIX", "CUDA"):
            try:
                cprefs.compute_device_type = dev_type
                cprefs.get_devices()
                gpus = [d for d in cprefs.devices if d.type == dev_type]
                if gpus:
                    for d in cprefs.devices:
                        d.use = (d.type == dev_type or d.type == "CPU")
                    scene.cycles.device = "GPU"
                    backend_used = dev_type
                    break
            except Exception:
                continue
    if backend_used == "CPU":
        scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.volume_bounces = 2
    scene.cycles.transparent_max_bounces = 6
    return backend_used


def reset_scene(
    engine: str = "CYCLES",
    res_x: int = 960,
    res_y: int = 540,
    fps: int = 24,
    frames: int = 48,
    samples: int = 24,
    view_transform: str = "AgX",
    exposure: float = -0.2,
) -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start = 1
    sc.frame_end = frames
    sc.render.fps = fps
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"

    if engine.upper() == "CYCLES":
        backend = _enable_gpu_cycles(sc)
        sc.cycles.samples = samples
        print(f"[scene_kit] Render engine: CYCLES ({backend}), samples={samples}, {res_x}x{res_y}, {frames}f")
    else:
        eevee_id = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [
            e.identifier for e in sc.render.bl_rna.properties["engine"].enum_items
        ] else "BLENDER_EEVEE"
        sc.render.engine = eevee_id
        if hasattr(sc, "eevee"):
            sc.eevee.taa_render_samples = samples
        print(f"[scene_kit] Render engine: {eevee_id}, samples={samples}, {res_x}x{res_y}, {frames}f")

    valid_vt = [e.identifier for e in sc.view_settings.bl_rna.properties["view_transform"].enum_items]
    sc.view_settings.view_transform = view_transform if view_transform in valid_vt else "Standard"
    sc.view_settings.exposure = exposure
    return sc


def make_collection(name: str) -> bpy.types.Collection:
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def link_to(obj: bpy.types.Object, coll: bpy.types.Collection | None) -> bpy.types.Object:
    if coll is None:
        return obj
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def _set_bsdf(bsdf: bpy.types.Node, name: str, val) -> None:
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = val


def make_painterly_mat(
    name: str,
    dark_col: tuple[float, float, float, float],
    mid_col: tuple[float, float, float, float],
    bright_col: tuple[float, float, float, float],
    roughness: float = 0.58,
    metallic: float = 0.0,
    bump_strength: float = 0.22,
    noise_scale: float = 8.0,
    emission_col: tuple[float, float, float, float] | None = None,
    emission_strength: float = 0.0,
) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    _set_bsdf(bsdf, "Roughness", roughness)
    _set_bsdf(bsdf, "Metallic", metallic)
    if emission_col and emission_strength > 0:
        _set_bsdf(bsdf, "Emission Color", emission_col)
        _set_bsdf(bsdf, "Emission Strength", emission_strength)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 6.0
    vr = nt.nodes.new("ShaderNodeTexVoronoi")
    vr.inputs["Scale"].default_value = noise_scale * 2.2
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.22
    rmp.color_ramp.elements[0].color = dark_col
    rmp.color_ramp.elements[1].position = 0.84
    rmp.color_ramp.elements[1].color = bright_col
    mid_el = rmp.color_ramp.elements.new(0.54)
    mid_el.color = mid_col

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_strength

    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], vr.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(vr.outputs["Distance"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_emissive_mat(name: str, color: tuple[float, float, float, float], strength: float = 8.0) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_flat_mat(
    name: str,
    color: tuple[float, float, float, float],
    roughness: float = 0.5,
    metallic: float = 0.0,
) -> bpy.types.Material:
    m = bpy.data.materials.new(name)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        _set_bsdf(bsdf, "Base Color", color)
        _set_bsdf(bsdf, "Roughness", roughness)
        _set_bsdf(bsdf, "Metallic", metallic)
    return m


def apply_material(obj: bpy.types.Object, mat: bpy.types.Material) -> None:
    targets = [obj] + list(obj.children_recursive)
    for o in targets:
        if o.type == "MESH" and o.data:
            o.data.materials.clear()
            o.data.materials.append(mat)


def world_bounds(objs: Sequence[bpy.types.Object]) -> tuple[Vector, Vector]:
    pts: list[Vector] = []
    for o in objs:
        if o.type == "MESH" and o.data and len(o.data.vertices) > 0:
            for corner in o.bound_box:
                pts.append(o.matrix_world @ Vector(corner))
    if not pts:
        return Vector((0, 0, 0)), Vector((0, 0, 0))
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def _normalize_group(
    imported: list[bpy.types.Object],
    label: str,
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    target_height: float | None = None,
    target_size: float | None = None,
    ground: bool = True,
    mat: bpy.types.Material | None = None,
    coll: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    root = bpy.data.objects.new(label, None)
    root.empty_display_type = "PLAIN_AXES"
    bpy.context.scene.collection.objects.link(root)
    link_to(root, coll)

    top_objs = [o for o in imported if o.parent is None]
    for o in imported:
        link_to(o, coll)
    for o in top_objs:
        o.parent = root

    bpy.context.view_layer.update()
    mn, mx = world_bounds(imported)
    dims = mx - mn
    scale = 1.0
    if target_height and dims.z > 1e-4:
        scale = target_height / dims.z
    elif target_size and max(dims.x, dims.y, dims.z) > 1e-4:
        scale = target_size / max(dims.x, dims.y, dims.z)

    root.scale = (scale, scale, scale)
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    bpy.context.view_layer.update()

    mn2, mx2 = world_bounds(imported)
    cx = (mn2.x + mx2.x) * 0.5
    cy = (mn2.y + mx2.y) * 0.5
    z_base = mn2.z if ground else (mn2.z + mx2.z) * 0.5
    root.location = (loc[0] - cx, loc[1] - cy, loc[2] - z_base)
    bpy.context.view_layer.update()

    if mat is not None:
        apply_material(root, mat)
    return root


def import_mesh(
    fbx_stem: str,
    label: str,
    loc: tuple[float, float, float] = (0, 0, 0),
    rot_deg: tuple[float, float, float] = (0, 0, 0),
    target_height: float | None = None,
    target_size: float | None = None,
    ground: bool = True,
    mat: bpy.types.Material | None = None,
    coll: bpy.types.Collection | None = None,
) -> bpy.types.Object | None:
    fbx_path = UE_MESH_DIR / (fbx_stem if fbx_stem.endswith(".fbx") else f"{fbx_stem}.fbx")
    if not fbx_path.exists():
        print(f"[scene_kit] WARN: missing FBX {fbx_path}")
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(fbx_path), use_anim=False)
    imported = [o for o in bpy.data.objects if o not in before]
    if not imported:
        return None
    return _normalize_group(imported, label, loc, rot_deg, target_height, target_size, ground, mat, coll)


def import_hero(
    hero_key: str,
    label: str,
    loc: tuple[float, float, float] = (0, 0, 0),
    rot_deg: tuple[float, float, float] = (0, 0, 0),
    target_height: float = 1.80,
    ground: bool = True,
    mat: bpy.types.Material | None = None,
    coll: bpy.types.Collection | None = None,
) -> bpy.types.Object | None:
    glb_map = {
        "krishna": HERO_GLB_DIR / "Hero_Krishna.glb",
        "arjuna": HERO_GLB_DIR / "Hero_Arjuna.glb",
        "arjuna_bare": HERO_GLB_DIR / "Hero_Arjuna_Bare.glb",
        "karna": HERO_GLB_DIR / "Hero_Karna.glb",
        "karna_fulldraw": HERO_GLB_DIR / "Hero_Karna_FullDraw.glb",
        "hanuman": HERO_GLB_DIR / "Hero_Hanuman.glb",
        "shalya": HERO_GLB_DIR / "Hero_Shalya.glb",
    }
    glb_path = glb_map.get(hero_key.lower())
    if glb_path and glb_path.exists():
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(glb_path))
        imported = [o for o in bpy.data.objects if o not in before]
        if imported:
            return _normalize_group(imported, label, loc, rot_deg, target_height, None, ground, mat, coll)
    print(f"[scene_kit] WARN: missing hero GLB for {hero_key}")
    return None


def setup_world_sky(
    horizon_col: tuple[float, float, float, float],
    mid_col: tuple[float, float, float, float],
    zenith_col: tuple[float, float, float, float],
    strength: float = 1.2,
    sun_dir: tuple[float, float, float] | None = None,
    sun_col: tuple[float, float, float, float] = (1.0, 0.82, 0.55, 1.0),
    sun_glow_power: float = 32.0,
) -> bpy.types.World:
    w = bpy.data.worlds.new("SceneWorld")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.0
    rmp.color_ramp.elements[0].color = horizon_col
    rmp.color_ramp.elements[1].position = 0.65
    rmp.color_ramp.elements[1].color = zenith_col
    m_el = rmp.color_ramp.elements.new(0.18)
    m_el.color = mid_col

    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], rmp.inputs["Fac"])

    if sun_dir is not None:
        sd = Vector(sun_dir).normalized()
        dot = nt.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = (sd.x, sd.y, sd.z)
        clamp = nt.nodes.new("ShaderNodeClamp")
        pw = nt.nodes.new("ShaderNodeMath")
        pw.operation = "POWER"
        pw.inputs[1].default_value = sun_glow_power
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[7].default_value = sun_col
        nt.links.new(tc.outputs["Generated"], dot.inputs[0])
        nt.links.new(dot.outputs["Value"], clamp.inputs["Value"])
        nt.links.new(clamp.outputs["Result"], pw.inputs[0])
        nt.links.new(pw.outputs["Value"], mix.inputs["Factor"])
        nt.links.new(rmp.outputs["Color"], mix.inputs[6])
        nt.links.new(mix.outputs[2], bg.inputs["Color"])
    else:
        nt.links.new(rmp.outputs["Color"], bg.inputs["Color"])

    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return w


def add_volumetric_box(
    name: str = "Atmosphere_Vol",
    loc: tuple[float, float, float] = (0, 0, 12),
    scale: tuple[float, float, float] = (80, 80, 26),
    density: float = 0.014,
    color: tuple[float, float, float, float] = (0.95, 0.72, 0.45, 1.0),
    anisotropy: float = 0.55,
    coll: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    link_to(obj, coll)

    m = bpy.data.materials.new(f"Mat_{name}")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = color
    pv.inputs["Density"].default_value = density
    pv.inputs["Anisotropy"].default_value = anisotropy
    nt.links.new(pv.outputs["Volume"], out.inputs["Volume"])
    obj.data.materials.append(m)
    return obj


def add_terrain(
    name: str = "Terrain",
    size: float = 180.0,
    subdivisions: int = 72,
    hill_amp: float = 1.6,
    seed: int = 1,
    mat: bpy.types.Material | None = None,
    coll: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=subdivisions, y_subdivisions=subdivisions, size=size, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = name
    link_to(obj, coll)

    rng = random.Random(seed)
    ox, oy = rng.uniform(0, 100), rng.uniform(0, 100)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.y)
        # keep central staging zone mostly level, raise undulating mounds further out
        falloff = min(1.0, max(0.0, (r - 6.0) / 18.0))
        h = (
            math.sin((v.co.x + ox) * 0.08) * math.cos((v.co.y + oy) * 0.07) * 0.65
            + math.sin((v.co.x - v.co.y + ox) * 0.035) * 0.45
        ) * hill_amp * falloff
        v.co.z = h
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()

    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def add_sun(
    name: str,
    rot_deg: tuple[float, float, float],
    energy: float = 5.5,
    color: tuple[float, float, float] = (1.0, 0.78, 0.45),
    angle_deg: float = 2.5,
    coll: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    lt = bpy.data.lights.new(name, "SUN")
    lt.energy = energy
    lt.color = color
    lt.angle = math.radians(angle_deg)
    obj = bpy.data.objects.new(name, lt)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    return link_to(obj, coll)


def add_area_light(
    name: str,
    loc: tuple[float, float, float],
    target: tuple[float, float, float],
    energy: float = 800.0,
    size: float = 3.0,
    color: tuple[float, float, float] = (1.0, 0.65, 0.25),
    coll: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    lt = bpy.data.lights.new(name, "AREA")
    lt.energy = energy
    lt.size = size
    lt.color = color
    obj = bpy.data.objects.new(name, lt)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    direction = Vector(target) - Vector(loc)
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return link_to(obj, coll)


def add_point_light(
    name: str,
    loc: tuple[float, float, float],
    energy: float = 250.0,
    color: tuple[float, float, float] = (1.0, 0.55, 0.18),
    radius: float = 0.25,
    coll: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    lt = bpy.data.lights.new(name, "POINT")
    lt.energy = energy
    lt.color = color
    lt.shadow_soft_size = radius
    obj = bpy.data.objects.new(name, lt)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    return link_to(obj, coll)


def add_animated_particles(
    prefix: str,
    count: int,
    origin_box: tuple[tuple[float, float], tuple[float, float], tuple[float, float]],
    vel_range: tuple[tuple[float, float], tuple[float, float], tuple[float, float]],
    radius: float,
    mat: bpy.types.Material,
    frames: int = 48,
    seed: int = 42,
    streak_scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
    coll: bpy.types.Collection | None = None,
) -> list[bpy.types.Object]:
    rng = random.Random(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=radius)
    proto = bpy.context.active_object
    proto.data.materials.append(mat)
    mesh_data = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)

    objs: list[bpy.types.Object] = []
    for i in range(count):
        o = bpy.data.objects.new(f"{prefix}_{i:03d}", mesh_data)
        bpy.context.scene.collection.objects.link(o)
        link_to(o, coll)
        p0 = Vector((
            rng.uniform(*origin_box[0]),
            rng.uniform(*origin_box[1]),
            rng.uniform(*origin_box[2]),
        ))
        v = Vector((
            rng.uniform(*vel_range[0]),
            rng.uniform(*vel_range[1]),
            rng.uniform(*vel_range[2]),
        ))
        s = rng.uniform(0.5, 1.45)
        o.scale = (streak_scale[0] * s, streak_scale[1] * s, streak_scale[2] * s)
        if v.length > 1e-4:
            o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
        o.location = p0
        o.keyframe_insert("location", frame=1)
        o.location = p0 + v * (frames / 24.0)
        o.keyframe_insert("location", frame=frames)
        objs.append(o)
    return objs


def add_energy_trail(
    name: str,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    arc_lift: float = 0.0,
    radius: float = 0.06,
    mat: bpy.types.Material | None = None,
    coll: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    curve_data = bpy.data.curves.new(name, "CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 3
    spline = curve_data.splines.new("BEZIER")
    spline.bezier_points.add(2)
    v0, v2 = Vector(p0), Vector(p1)
    v1 = (v0 + v2) * 0.5 + Vector((0, 0, arc_lift))
    for pt, pos in zip(spline.bezier_points, (v0, v1, v2)):
        pt.co = pos
        pt.handle_left_type = "AUTO"
        pt.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.scene.collection.objects.link(obj)
    if mat:
        curve_data.materials.append(mat)
    return link_to(obj, coll)


def add_animated_camera(
    name: str = "Hero_Cam",
    loc_start: tuple[float, float, float] = (0, -6, 2),
    loc_end: tuple[float, float, float] = (0, -4.5, 2.2),
    target_start: tuple[float, float, float] = (0, 0, 1.5),
    target_end: tuple[float, float, float] = (0, 0, 1.5),
    lens_mm: float = 28.0,
    frames: int = 48,
    roll_start_deg: float = 0.0,
    roll_end_deg: float = 0.0,
    shake_amp: float = 0.0,
    fstop: float = 2.8,
    coll: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_data.clip_end = 600.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = fstop
    cam_data.dof.focus_distance = (Vector(target_start) - Vector(loc_start)).length

    cam = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam)
    link_to(cam, coll)
    bpy.context.scene.camera = cam

    rng = random.Random(hash(name) & 0xFFFF)
    steps = max(2, frames // 4)
    for idx in range(steps + 1):
        t = idx / steps
        f = 1 + round(t * (frames - 1))
        pos = Vector(loc_start).lerp(Vector(loc_end), t)
        tgt = Vector(target_start).lerp(Vector(target_end), t)
        if shake_amp > 0:
            pos += Vector((rng.uniform(-shake_amp, shake_amp), rng.uniform(-shake_amp, shake_amp), rng.uniform(-shake_amp, shake_amp)))
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        roll = math.radians(roll_start_deg + (roll_end_deg - roll_start_deg) * t)
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(roll, 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    return cam


def key_transform(
    obj: bpy.types.Object,
    frame_start: int,
    frame_end: int,
    loc_start: tuple[float, float, float] | None = None,
    loc_end: tuple[float, float, float] | None = None,
    rot_start_deg: tuple[float, float, float] | None = None,
    rot_end_deg: tuple[float, float, float] | None = None,
) -> None:
    if loc_start is not None:
        obj.location = loc_start
        obj.keyframe_insert("location", frame=frame_start)
    if loc_end is not None:
        obj.location = loc_end
        obj.keyframe_insert("location", frame=frame_end)
    if rot_start_deg is not None:
        obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_start_deg), "XYZ")
        obj.keyframe_insert("rotation_euler", frame=frame_start)
    if rot_end_deg is not None:
        obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_end_deg), "XYZ")
        obj.keyframe_insert("rotation_euler", frame=frame_end)


def finalize_and_render(
    target_id: str,
    out_dir: pathlib.Path,
    hero_frame: int | None = None,
    render_anim: bool = True,
) -> dict:
    sc = bpy.context.scene
    out_dir.mkdir(parents=True, exist_ok=True)
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    blend_path = out_dir / "scene.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    f_start, f_end = sc.frame_start, sc.frame_end
    if hero_frame is None:
        hero_frame = (f_start + f_end) // 2

    if render_anim:
        for f in range(f_start, f_end + 1):
            sc.frame_set(f)
            sc.render.filepath = str(frames_dir / f"f_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
        hero_src = frames_dir / f"f_{hero_frame:04d}.png"
        hero_dst = out_dir / "hero_still.png"
        if hero_src.exists():
            shutil.copyfile(hero_src, hero_dst)
        mp4_path = out_dir / "anim.mp4"
        ffmpeg = shutil.which("ffmpeg")
        if ffmpeg:
            subprocess.run(
                [
                    ffmpeg, "-y", "-framerate", str(sc.render.fps),
                    "-i", str(frames_dir / "f_%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                    str(mp4_path),
                ],
                check=False,
            )
    else:
        sc.frame_set(hero_frame)
        sc.render.filepath = str(out_dir / "hero_still.png")
        bpy.ops.render.render(write_still=True)

    return {
        "target_id": target_id,
        "blend": str(blend_path),
        "hero_still": str(out_dir / "hero_still.png"),
        "frames_dir": str(frames_dir),
    }
