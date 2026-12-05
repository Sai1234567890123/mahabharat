"""Build, render, and export the 4-Shot Mahabharata Style-Bible Concept Demo in Blender 5.2.

Implements the Master Art & Animation Style Bible synthesized from 330 Instagram
visual references (Arcane-painterly normal breakup, golden #FFAD5C sunset vs cool
indigo battle mist, stepped 2s hero poses + fluid low-angle camera, 2D FX ribbon
cards, and 2-frame B&W inversion impact flashes).

Usage:
  & "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b --python-exit-code 1 --python studio/tools/blender/style_bible_concept_demo.py -- --mode preview
  & "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b --python-exit-code 1 --python studio/tools/blender/style_bible_concept_demo.py -- --mode full
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Euler, Vector

FPS = 24
TOTAL_FRAMES = 384  # 4 shots x 96 frames (16.0s @ 24fps)

SHOT_RANGES = [
    ("S01_Establish", 1, 96, "CAM_S01_Establish"),
    ("S02_Chariot", 97, 192, "CAM_S02_Chariot"),
    ("S03_Chakra", 193, 288, "CAM_S03_Chakra"),
    ("S04_Astra", 289, 384, "CAM_S04_Astra"),
]


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["keyframes", "preview", "full"], default="keyframes")
    ap.add_argument("--out", default="", help="Output directory (defaults to work/demo_concept)")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--skip-export", action="store_true", help="Skip FBX export for faster render iteration")
    return ap.parse_args(argv)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name: str, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = bpy.data.collections.new(name)
        target = parent if parent is not None else bpy.context.scene.collection
        target.children.link(coll)
    return coll


def link_obj(obj: bpy.types.Object, coll: bpy.types.Collection) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def make_painterly_material(
    name: str,
    dark_col: tuple[float, float, float, float],
    mid_col: tuple[float, float, float, float],
    bright_col: tuple[float, float, float, float],
    roughness: float = 0.62,
    metallic: float = 0.0,
    bump_strength: float = 0.28,
    emission_col: tuple[float, float, float, float] | None = None,
    emission_strength: float = 0.0,
) -> bpy.types.Material:
    """Create Arcane-inspired painterly stepped PBR shader with Voronoi brushstroke bump."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission_col is not None and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = emission_col
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.65

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 18.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = dark_col
    e_mid = ramp.color_ramp.elements.new(0.54)
    e_mid.color = mid_col
    ramp.color_ramp.elements[-1].position = 0.80
    ramp.color_ramp.elements[-1].color = bright_col

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.04

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(tex_coord.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_emissive_material(name: str, color: tuple[float, float, float, float], strength: float) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def setup_world_and_lighting(coll: bpy.types.Collection) -> None:
    """Setup golden sunset key + cool indigo/slate fill matching Style Bible LUT."""
    sc = bpy.context.scene
    world = bpy.data.worlds.new("KurukshetraWorld")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.35

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    # Horizon warm sunset amber bleeding upward into cool stormy slate-indigo sky
    ramp.color_ramp.elements[0].position = 0.02
    ramp.color_ramp.elements[0].color = (0.95, 0.42, 0.14, 1.0)
    e1 = ramp.color_ramp.elements.new(0.18)
    e1.color = (0.62, 0.34, 0.22, 1.0)
    ramp.color_ramp.elements[-1].position = 0.52
    ramp.color_ramp.elements[-1].color = (0.045, 0.085, 0.18, 1.0)

    nt.links.new(tex_coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Warm Sunset Key Sun (#FFC27A) from front-right horizon
    sun_data = bpy.data.lights.new("Sun_SunsetKey", "SUN")
    sun_data.energy = 6.5
    sun_data.angle = math.radians(2.5)
    sun_data.color = (1.0, 0.68, 0.36)
    sun = link_obj(bpy.data.objects.new("Sun_SunsetKey", sun_data), coll)
    sun.rotation_euler = (math.radians(76), math.radians(12), math.radians(155))

    # Cool Slate-Blue Shadow Fill Sun (keeps shadow faces cool indigo instead of mud)
    fill_data = bpy.data.lights.new("Sun_CoolFill", "SUN")
    fill_data.energy = 1.6
    fill_data.angle = math.radians(18.0)
    fill_data.color = (0.32, 0.56, 0.95)
    fill = link_obj(bpy.data.objects.new("Sun_CoolFill", fill_data), coll)
    fill.rotation_euler = (math.radians(52), 0.0, math.radians(-30))

    # Volumetric golden dust slab floating low over Kurukshetra ground
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 8.0, 2.2))
    fog = link_obj(bpy.context.active_object, coll)
    fog.name = "Kurukshetra_DustVolume"
    fog.scale = (90.0, 120.0, 5.5)
    vol_mat = bpy.data.materials.new("Mat_DustVolume")
    vol_mat.use_nodes = True
    vnt = vol_mat.node_tree
    vnt.nodes.clear()
    vout = vnt.nodes.new("ShaderNodeOutputMaterial")
    pvol = vnt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (0.95, 0.72, 0.48, 1.0)
    pvol.inputs["Density"].default_value = 0.012
    pvol.inputs["Anisotropy"].default_value = 0.55
    vnt.links.new(pvol.outputs["Volume"], vout.inputs["Volume"])
    fog.data.materials.append(vol_mat)


def add_mesh_box(
    name: str,
    loc: tuple[float, float, float],
    scale: tuple[float, float, float],
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
    rot: tuple[float, float, float] = (0.0, 0.0, 0.0),
    bevel: float = 0.04,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = link_obj(bpy.context.active_object, coll)
    obj.name = name
    obj.scale = scale
    if bevel > 0:
        bv = obj.modifiers.new("Bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 2
    obj.data.materials.append(mat)
    return obj


def add_sculpted_capsule(
    name: str,
    loc: tuple[float, float, float],
    radius: float,
    depth: float,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
    rot: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = link_obj(bpy.context.active_object, coll)
    obj.name = name
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.materials.append(mat)
    return obj


def build_environment(coll: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    """Build sculpted Kurukshetra ground, horizon monoliths, banner ranks, and golden sun orb."""
    # Ground plane with subtle procedural war-ridge displacement
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=64, size=140.0, location=(0.0, 10.0, 0.0))
    ground = link_obj(bpy.context.active_object, coll)
    ground.name = "Kurukshetra_Ground"
    bm = bmesh.new()
    bm.from_mesh(ground.data)
    rnd = random.Random(42)
    for v in bm.verts:
        dist_center = abs(v.co.x)
        if dist_center > 7.5:
            v.co.z += 0.28 * math.sin(v.co.x * 0.16) * math.cos(v.co.y * 0.12) + rnd.uniform(-0.04, 0.06)
        else:
            v.co.z += rnd.uniform(-0.015, 0.015)
    bm.to_mesh(ground.data)
    bm.free()
    ground.data.materials.append(mats["earth"])

    # Glowing setting Sun Disc positioned off-axis right so hero silhouettes & Chakra read cleanly
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=5.8, location=(22.0, 95.0, 16.0))
    sun_disc = link_obj(bpy.context.active_object, coll)
    sun_disc.name = "Horizon_SunDisc"
    sun_disc.data.materials.append(mats["sun_glow"])

    # Shot S01 Carved Kurukshetra Gateway Monoliths & Shattered Flag Plinths
    pillar_coords = [(-4.2, -16.0, 3.2), (4.2, -16.0, 3.4), (-6.4, -9.0, 2.4), (6.4, -9.0, 2.7)]
    for i, (px, py, ph) in enumerate(pillar_coords):
        add_mesh_box(f"S01_Plinth_{i}", (px, py, 0.35), (1.8, 1.8, 0.7), mats["stone"], coll)
        add_mesh_box(f"S01_Monolith_{i}", (px, py, 0.7 + ph * 0.5), (1.05, 1.05, ph), mats["stone"], coll, rot=(0.03 * (i % 2), -0.04, i * 0.2))
        add_mesh_box(f"S01_GoldCap_{i}", (px, py, 0.7 + ph + 0.12), (1.22, 1.22, 0.24), mats["gold"], coll)

    # Flanking Pandava (Saffron) & Kaurava (Crimson) Army Banners stretching down corridor
    for side in (-1, 1):
        mat_flag = mats["saffron"] if side < 0 else mats["crimson"]
        for row in range(8):
            bx = side * (9.5 + (row % 2) * 3.5)
            by = -18.0 + row * 8.5
            add_mesh_box(f"Banner_Pole_{side}_{row}", (bx, by, 2.4), (0.10, 0.10, 4.8), mats["wood"], coll)
            flag = add_mesh_box(
                f"Banner_Cloth_{side}_{row}",
                (bx - side * 0.55, by + 0.2, 4.0),
                (1.1, 0.06, 1.6),
                mat_flag,
                coll,
                rot=(0.08, 0.14 * side, 0.18),
            )
            # Subtle banner wind sway
            for f_i, ang in ((1, 0.08), (48, 0.24), (96, 0.10), (144, 0.30), (192, 0.12), (288, 0.26), (384, 0.10)):
                flag.rotation_euler = (0.08, 0.14 * side + ang, 0.18 + ang * 0.4)
                flag.keyframe_insert("rotation_euler", frame=f_i)


def make_spoked_wheel(name: str, radius: float, mat_wood: bpy.types.Material, mat_gold: bpy.types.Material, coll: bpy.types.Collection) -> bpy.types.Object:
    """Create stylized 8-spoked war chariot wheel centered at local origin (axis along X)."""
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
    hub = link_obj(bpy.context.active_object, coll)
    hub.name = name

    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=radius * 0.085, rotation=(0, math.radians(90), 0))
    rim = link_obj(bpy.context.active_object, coll)
    rim.name = f"{name}_Rim"
    rim.data.materials.append(mat_gold)
    rim.parent = hub

    bpy.ops.mesh.primitive_cylinder_add(radius=radius * 0.18, depth=0.22, rotation=(0, math.radians(90), 0))
    boss = link_obj(bpy.context.active_object, coll)
    boss.name = f"{name}_Boss"
    boss.data.materials.append(mat_gold)
    boss.parent = hub

    for s in range(8):
        ang = s * math.pi / 4.0
        bpy.ops.mesh.primitive_cylinder_add(radius=radius * 0.045, depth=radius * 1.9, rotation=(ang, 0.0, 0.0))
        spoke = link_obj(bpy.context.active_object, coll)
        spoke.name = f"{name}_Spoke_{s}"
        spoke.data.materials.append(mat_wood)
        spoke.parent = hub

    return hub


def build_s02_chariot(coll: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> bpy.types.Object:
    """Build animated 4-horse war chariot surging frames 97-192 with wheel spin & rear-up."""
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, -14.0, 0.0))
    root = link_obj(bpy.context.active_object, coll)
    root.name = "Hero_Chariot_Root"

    # Chariot Cabin
    hull = add_mesh_box("Chariot_Hull", (0.0, 0.0, 1.05), (1.75, 2.2, 0.95), mats["gold"], coll)
    hull.parent = root
    shield_front = add_mesh_box("Chariot_FrontShield", (0.0, 1.12, 1.38), (1.82, 0.16, 1.15), mats["crimson"], coll, rot=(math.radians(-12), 0, 0))
    shield_front.parent = root
    canopy = add_mesh_box("Chariot_Canopy", (0.0, -0.1, 3.1), (1.9, 2.3, 0.18), mats["gold"], coll)
    canopy.parent = root
    for px in (-0.75, 0.75):
        for py in (-0.9, 0.8):
            p = add_mesh_box(f"Chariot_Pillar_{px}_{py}", (px, py, 2.15), (0.1, 0.1, 1.9), mats["gold"], coll)
            p.parent = root
    pole = add_mesh_box("Chariot_YokePole", (0.0, 2.5, 0.82), (0.12, 3.8, 0.12), mats["wood"], coll)
    pole.parent = root

    # War pennant trailing from chariot roof
    pennant = add_mesh_box("Chariot_Pennant", (0.0, -1.6, 3.55), (0.06, 1.8, 0.65), mats["saffron"], coll)
    pennant.parent = root

    # Spinning Chariot Wheels
    wheels = []
    for side, wx in (("L", -1.05), ("R", 1.05)):
        w = make_spoked_wheel(f"Chariot_Wheel_{side}", 0.75, mats["wood"], mats["gold"], coll)
        w.location = (wx, -0.15, 0.75)
        w.parent = root
        wheels.append(w)

    # 4 Stylized Articulated Warhorse Proxies + Rider Silhouette
    horses = []
    for i, hx in enumerate((-1.25, -0.45, 0.45, 1.25)):
        bpy.ops.object.empty_add(type="PLAIN_AXES", location=(hx, 3.6, 0.0))
        h_root = link_obj(bpy.context.active_object, coll)
        h_root.name = f"Chariot_Horse_{i}"
        h_root.parent = root
        torso = add_sculpted_capsule(f"Horse_Body_{i}", (0.0, 0.0, 1.28), 0.30, 1.45, mats["ivory"], coll, rot=(math.radians(90), 0, 0))
        torso.scale = (0.85, 1.15, 1.0)
        torso.parent = h_root
        neck = add_sculpted_capsule(f"Horse_Neck_{i}", (0.0, 0.72, 1.72), 0.16, 0.88, mats["ivory"], coll, rot=(math.radians(-30), 0, 0))
        neck.parent = h_root
        head = add_sculpted_capsule(f"Horse_Head_{i}", (0.0, 1.08, 2.02), 0.12, 0.56, mats["ivory"], coll, rot=(math.radians(65), 0, 0))
        head.parent = h_root
        armor = add_mesh_box(f"Horse_GoldChamfron_{i}", (0.0, 1.10, 2.12), (0.24, 0.44, 0.12), mats["gold"], coll, rot=(math.radians(22), 0, 0), bevel=0.02)
        armor.parent = h_root
        for lx, ly in ((-0.15, 0.52), (0.15, 0.52), (-0.15, -0.52), (0.15, -0.52)):
            leg = add_sculpted_capsule(f"Horse_Leg_{i}_{lx}_{ly}", (lx, ly, 0.55), 0.065, 1.05, mats["ivory"], coll)
            leg.parent = h_root
        horses.append(h_root)

    # Stylized Hero Silhouettes standing inside Chariot
    rider = add_sculpted_capsule("Chariot_HeroSilhouette", (0.0, -0.1, 1.95), 0.22, 1.15, mats["sapphire"], coll)
    rider.parent = root

    # Dust plume puffs kicked up behind wheels during charge (frames 97-192)
    for d in range(6):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.45 + 0.1 * (d % 3), location=((d % 2 - 0.5) * 2.2, -1.6 - d * 0.45, 0.35))
        puff = link_obj(bpy.context.active_object, coll)
        puff.name = f"Chariot_Dust_{d}"
        puff.data.materials.append(mats["dust"])
        puff.parent = root
        puff.scale = (1.2, 1.4, 0.75)
        puff.keyframe_insert("scale", frame=97)
        puff.scale = (1.9, 2.3, 1.15)
        puff.keyframe_insert("scale", frame=165)

    # Hide chariot during Shot 1 (frames 1-96) so Shot 1 dawn establish vista stays clean
    root.hide_render = True
    root.keyframe_insert("hide_render", frame=1)
    root.hide_render = False
    root.keyframe_insert("hide_render", frame=96)
    for ch in list(root.children_recursive):
        ch.hide_render = True
        ch.keyframe_insert("hide_render", frame=1)
        ch.hide_render = False
        ch.keyframe_insert("hide_render", frame=96)

    # Keyframe Chariot Surge (frames 97 -> 192): fast forward gallop + dramatic rear-up at frame 165-192
    root.location = (0.0, -14.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.keyframe_insert("location", frame=97)
    root.keyframe_insert("rotation_euler", frame=97)

    root.location = (0.0, 2.5, 0.12)
    root.rotation_euler = (math.radians(-4), 0.0, 0.0)
    root.keyframe_insert("location", frame=152)
    root.keyframe_insert("rotation_euler", frame=152)

    # Rear-up climax!
    root.location = (0.0, 5.5, 0.35)
    root.rotation_euler = (math.radians(18), 0.0, 0.0)
    root.keyframe_insert("location", frame=174)
    root.keyframe_insert("rotation_euler", frame=174)
    root.keyframe_insert("location", frame=192)
    root.keyframe_insert("rotation_euler", frame=192)

    for w in wheels:
        w.rotation_euler = (0.0, 0.0, 0.0)
        w.keyframe_insert("rotation_euler", frame=97)
        w.rotation_euler = (math.radians(-1350), 0.0, 0.0)
        w.keyframe_insert("rotation_euler", frame=174)

    for idx, h in enumerate(horses):
        h.rotation_euler = (0.0, 0.0, 0.0)
        h.keyframe_insert("rotation_euler", frame=97)
        for f_g in range(104, 152, 8):
            phase = ((f_g // 8 + idx) % 2) * 2 - 1
            h.rotation_euler = (math.radians(8 * phase), 0.0, 0.0)
            h.keyframe_insert("rotation_euler", frame=f_g)
        h.rotation_euler = (math.radians(28), 0.0, 0.0)
        h.keyframe_insert("rotation_euler", frame=172)
        h.rotation_euler = (math.radians(34), 0.0, 0.0)
        h.keyframe_insert("rotation_euler", frame=192)

    return root


def build_stylized_hero(
    name: str,
    loc: tuple[float, float, float],
    skin_mat: bpy.types.Material,
    dhoti_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> dict[str, bpy.types.Object]:
    """Build clean sculpted stylized heroic figure hierarchy (torso, neck, head, arms, cloth)."""
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=loc)
    root = link_obj(bpy.context.active_object, coll)
    root.name = f"{name}_Root"

    dhoti = add_sculpted_capsule(f"{name}_Dhoti", (0.0, 0.0, 0.62), 0.25, 1.05, dhoti_mat, coll)
    dhoti.scale = (1.1, 0.85, 1.0)
    dhoti.parent = root
    torso = add_sculpted_capsule(f"{name}_Torso", (0.0, 0.0, 1.38), 0.24, 0.62, skin_mat, coll)
    torso.scale = (1.15, 0.72, 1.0)
    torso.parent = root
    chest_gold = add_sculpted_capsule(f"{name}_KavachTrim", (0.0, 0.01, 1.44), 0.255, 0.24, gold_mat, coll)
    chest_gold.scale = (1.16, 0.75, 1.0)
    chest_gold.parent = root
    neck = add_sculpted_capsule(f"{name}_Neck", (0.0, 0.0, 1.72), 0.085, 0.16, skin_mat, coll)
    neck.parent = root
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.14, location=(0.0, 0.0, 1.88))
    head = link_obj(bpy.context.active_object, coll)
    head.name = f"{name}_Head"
    head.scale = (0.95, 1.0, 1.15)
    for p in head.data.polygons:
        p.use_smooth = True
    head.data.materials.append(skin_mat)
    head.parent = root
    crown = add_sculpted_capsule(f"{name}_Mukut", (0.0, 0.0, 2.09), 0.11, 0.24, gold_mat, coll)
    crown.parent = root

    arm_L = add_sculpted_capsule(f"{name}_ArmL", (-0.34, 0.0, 1.40), 0.07, 0.58, skin_mat, coll)
    arm_L.parent = root
    arm_R = add_sculpted_capsule(f"{name}_ArmR", (0.34, 0.0, 1.40), 0.07, 0.58, skin_mat, coll)
    arm_R.parent = root

    return {"root": root, "torso": torso, "arm_L": arm_L, "arm_R": arm_R, "dhoti": dhoti, "head": head}


def build_s03_krishna_chakra(coll: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    """Build Krishna hoisting overhead spinning golden Chariot Wheel / Chakra + Mandala Rings (193-288)."""
    hero = build_stylized_hero("Krishna_S03", (0.0, 18.0, 0.0), mats["sapphire"], mats["saffron"], mats["gold"], coll)
    hero["arm_L"].location = (-0.28, 0.0, 1.98)
    hero["arm_L"].rotation_euler = (0.0, math.radians(-16), 0.0)
    hero["arm_R"].location = (0.28, 0.0, 1.98)
    hero["arm_R"].rotation_euler = (0.0, math.radians(16), 0.0)

    # Overhead Golden Chariot Wheel / Sudarshana Chakra oriented flat toward camera (-Y)
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, 18.0, 2.85), rotation=(0.0, 0.0, math.radians(90)))
    chakra_pivot = link_obj(bpy.context.active_object, coll)
    chakra_pivot.name = "S03_ChakraPivot"
    chakra_wheel = make_spoked_wheel("S03_ChakraWheel", 0.92, mats["gold_glow"], mats["gold_glow"], coll)
    chakra_wheel.parent = chakra_pivot

    # Counter-rotating golden energy mandala halos behind Krishna facing -Y
    rings = []
    for i, rad in enumerate((1.35, 1.85, 2.45)):
        bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=0.035, location=(0.0, 18.2, 2.75))
        ring = link_obj(bpy.context.active_object, coll)
        ring.name = f"S03_MandalaRing_{i}"
        ring.data.materials.append(mats["chakra_glow"])
        rings.append(ring)

    # Animate wheel spin around local X axis (which faces -Y camera cleanly!)
    chakra_wheel.rotation_euler = (0.0, 0.0, 0.0)
    chakra_pivot.scale = (0.55, 0.55, 0.55)
    chakra_wheel.keyframe_insert("rotation_euler", frame=193)
    chakra_pivot.keyframe_insert("scale", frame=193)

    chakra_wheel.rotation_euler = (math.radians(1080), 0.0, 0.0)
    chakra_pivot.scale = (1.10, 1.10, 1.10)
    chakra_wheel.keyframe_insert("rotation_euler", frame=245)
    chakra_pivot.keyframe_insert("scale", frame=245)

    chakra_wheel.rotation_euler = (math.radians(2160), 0.0, 0.0)
    chakra_pivot.scale = (1.20, 1.20, 1.20)
    chakra_wheel.keyframe_insert("rotation_euler", frame=288)
    chakra_pivot.keyframe_insert("scale", frame=288)

    for idx, rg in enumerate(rings):
        direction = 1 if idx % 2 == 0 else -1
        rg.scale = (0.2, 0.2, 0.2)
        rg.rotation_euler = (math.radians(90), 0.0, 0.0)
        rg.keyframe_insert("scale", frame=193)
        rg.keyframe_insert("rotation_euler", frame=193)
        rg.scale = (1.1 + idx * 0.15, 1.1 + idx * 0.15, 1.1 + idx * 0.15)
        rg.rotation_euler = (math.radians(90), math.radians(direction * 720), math.radians(15 * direction))
        rg.keyframe_insert("scale", frame=288)
        rg.keyframe_insert("rotation_euler", frame=288)


def set_constant_fcurves(obj: bpy.types.Object, start_f: int, end_f: int) -> None:
    """Set animation keyframes in [start_f, end_f] to CONSTANT for authentic on-2s impact holds."""
    if not obj.animation_data or not obj.animation_data.action:
        return
    act = obj.animation_data.action
    fcurves = getattr(act, "fcurves", None)
    if fcurves is None and hasattr(act, "layers"):
        fcurves = [fc for lay in act.layers for st in lay.strips for bg in getattr(st, "channelbags", []) for fc in bg.fcurves]
    for fc in fcurves or []:
        for kp in fc.keyframe_points:
            if start_f <= kp.co.x <= end_f:
                kp.interpolation = "CONSTANT"


def build_s04_archer_astra(coll: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    """Build stepped bow draw ('on 2s') + blazing Agneyastra arrow launch + shockwave (289-384)."""
    archer = build_stylized_hero("Archer_S04", (-2.0, 32.0, 0.0), mats["bronze_skin"], mats["crimson"], mats["gold"], coll)
    archer["root"].rotation_euler = (0.0, 0.0, math.radians(-18))

    # Stylized Great Curved Bow Arc + String (bezier curve) instead of closed torus
    bow_curve = bpy.data.curves.new("S04_BowCurve", "CURVE")
    bow_curve.dimensions = "3D"
    bow_curve.bevel_depth = 0.035
    sp = bow_curve.splines.new("BEZIER")
    sp.bezier_points.add(2)
    pts = [Vector((-0.25, 0.0, -0.95)), Vector((0.35, 0.0, 0.0)), Vector((-0.25, 0.0, 0.95))]
    for bp, co in zip(sp.bezier_points, pts):
        bp.co = co
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    bow = link_obj(bpy.data.objects.new("S04_GreatBow", bow_curve), coll)
    bow.location = (-1.45, 32.55, 1.48)
    bow.rotation_euler = (0.0, 0.0, math.radians(72))
    bow.data.materials.append(mats["gold"])

    # Stepped anticipation ('on 2s') draw poses for ArmR & Torso frames 289..338
    draw_steps = [
        (289, (0.36, 0.0, 1.42), (math.radians(-15), 0.0, 0.0)),
        (299, (0.28, 0.25, 1.48), (math.radians(-55), 0.0, math.radians(-10))),
        (311, (0.22, 0.35, 1.50), (math.radians(-78), 0.0, math.radians(-15))),
        (325, (0.20, 0.40, 1.50), (math.radians(-86), 0.0, math.radians(-18))),
        (338, (0.32, -0.25, 1.46), (math.radians(-30), 0.0, math.radians(18))),  # SNAP RELEASE!
    ]
    for f_i, loc_r, rot_r in draw_steps:
        archer["arm_R"].location = loc_r
        archer["arm_R"].rotation_euler = rot_r
        archer["arm_R"].keyframe_insert("location", frame=f_i)
        archer["arm_R"].keyframe_insert("rotation_euler", frame=f_i)
    set_constant_fcurves(archer["arm_R"], 289, 340)

    # Blazing Agneyastra Arrow + 2D glowing FX Energy Trail Cards
    bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=1.6, location=(-1.2, 32.7, 1.50), rotation=(math.radians(90), 0.0, math.radians(-18)))
    arrow = link_obj(bpy.context.active_object, coll)
    arrow.name = "S04_AgneyastraArrow"
    arrow.data.materials.append(mats["astra_fire"])

    ribbon = add_mesh_box("S04_FX_RibbonCard", (-1.2, 31.6, 1.50), (0.04, 2.4, 0.28), mats["astra_fire"], coll, rot=(0.0, 0.0, math.radians(-18)))
    ribbon.parent = arrow

    arrow.location = (-1.35, 32.5, 1.50)
    arrow.scale = (0.7, 0.7, 0.7)
    arrow.keyframe_insert("location", frame=289)
    arrow.keyframe_insert("scale", frame=289)

    arrow.location = (-1.15, 32.8, 1.50)
    arrow.scale = (1.1, 1.1, 1.1)
    arrow.keyframe_insert("location", frame=336)
    arrow.keyframe_insert("scale", frame=336)

    # Supersonic arrow launch across battlefield to impact at frame 348
    arrow.location = (2.8, 45.0, 1.75)
    arrow.scale = (1.4, 1.4, 1.8)
    arrow.keyframe_insert("location", frame=348)
    arrow.keyframe_insert("scale", frame=348)

    # Expanding Astra Shockwave Dome at frame 348 -> 384
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.14, location=(2.8, 45.0, 1.75), rotation=(math.radians(90), 0.0, 0.0))
    wave = link_obj(bpy.context.active_object, coll)
    wave.name = "S04_AstraShockwave"
    wave.data.materials.append(mats["astra_fire"])
    wave.scale = (0.01, 0.01, 0.01)
    wave.keyframe_insert("scale", frame=346)
    wave.scale = (1.5, 1.5, 1.5)
    wave.keyframe_insert("scale", frame=348)
    wave.scale = (8.5, 8.5, 8.5)
    wave.keyframe_insert("scale", frame=376)


def make_camera(name: str, lens: float, coll: bpy.types.Collection) -> bpy.types.Object:
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_end = 500.0
    cam = link_obj(bpy.data.objects.new(name, cam_data), coll)
    cam.name = name
    return cam


def point_camera_at(cam: bpy.types.Object, target: Vector) -> None:
    direction = target - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def build_cameras(coll: bpy.types.Collection) -> dict[str, bpy.types.Object]:
    sc = bpy.context.scene
    cams: dict[str, bpy.types.Object] = {}

    # CAM 1: Dawn Kurukshetra Establish (Frames 1-96)
    c1 = make_camera("CAM_S01_Establish", 32.0, coll)
    for f_i, loc, tgt in (
        (1, Vector((-5.5, -26.0, 5.2)), Vector((0.5, 25.0, 4.0))),
        (96, Vector((0.0, -13.0, 2.2)), Vector((0.0, 35.0, 5.5))),
    ):
        c1.location = loc
        point_camera_at(c1, tgt)
        c1.keyframe_insert("location", frame=f_i)
        c1.keyframe_insert("rotation_euler", frame=f_i)
    cams["CAM_S01_Establish"] = c1

    # CAM 2: Low-Angle 18mm Wheel-Level Chariot Surge & Rear-Up (Frames 97-192)
    c2 = make_camera("CAM_S02_Chariot", 18.0, coll)
    for f_i, loc, tgt in (
        (97, Vector((-4.2, -10.0, 0.65)), Vector((0.0, -11.5, 1.6))),
        (152, Vector((-4.4, 5.2, 0.65)), Vector((0.0, 3.0, 1.9))),
        (174, Vector((-5.2, 10.2, 0.62)), Vector((0.0, 5.8, 2.5))),
        (192, Vector((-5.4, 10.8, 0.62)), Vector((0.0, 5.8, 2.6))),
    ):
        c2.location = loc
        point_camera_at(c2, tgt)
        c2.keyframe_insert("location", frame=f_i)
        c2.keyframe_insert("rotation_euler", frame=f_i)
    cams["CAM_S02_Chariot"] = c2

    # CAM 3: Steep Low Hero Krishna + Chakra Pullback Reveal (Frames 193-288)
    c3 = make_camera("CAM_S03_Chakra", 28.0, coll)
    for f_i, loc, tgt in (
        (193, Vector((1.6, 13.5, 1.0)), Vector((0.0, 18.0, 2.2))),
        (245, Vector((0.4, 10.8, 1.35)), Vector((0.0, 18.0, 2.45))),
        (288, Vector((-1.8, 7.2, 1.65)), Vector((0.0, 18.0, 2.65))),
    ):
        c3.location = loc
        point_camera_at(c3, tgt)
        c3.keyframe_insert("location", frame=f_i)
        c3.keyframe_insert("rotation_euler", frame=f_i)
    cams["CAM_S03_Chakra"] = c3

    # CAM 4: Stepped Bow Draw -> Snap Zoom -> Astra Strike Pullback (Frames 289-384)
    c4 = make_camera("CAM_S04_Astra", 45.0, coll)
    for f_i, loc, tgt, lens in (
        (289, Vector((0.9, 28.2, 1.55)), Vector((-1.6, 32.3, 1.55)), 45.0),
        (336, Vector((0.3, 29.5, 1.52)), Vector((-1.3, 32.5, 1.52)), 52.0),
        (348, Vector((2.2, 33.0, 2.3)), Vector((2.8, 45.0, 1.75)), 24.0),
        (384, Vector((4.8, 26.0, 3.8)), Vector((2.8, 45.0, 1.75)), 20.0),
    ):
        c4.location = loc
        point_camera_at(c4, tgt)
        c4.data.lens = lens
        c4.keyframe_insert("location", frame=f_i)
        c4.keyframe_insert("rotation_euler", frame=f_i)
        c4.data.keyframe_insert("lens", frame=f_i)
    cams["CAM_S04_Astra"] = c4

    # Bind Timeline Markers so active render camera auto-switches per shot
    sc.timeline_markers.clear()
    for label, f_start, _, cam_name in SHOT_RANGES:
        m = sc.timeline_markers.new(label, frame=f_start)
        m.camera = cams[cam_name]
    sc.camera = cams["CAM_S01_Establish"]
    return cams


def setup_compositor() -> None:
    """Configure Blender 5.2 CompositorNodeTree with bloom + 2-frame B&W impact flash (348-349)."""
    sc = bpy.context.scene
    sc.use_nodes = True
    ng = bpy.data.node_groups.new("Kurukshetra_Comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    sc.compositing_node_group = ng

    rl = ng.nodes.new("CompositorNodeRLayers")
    gl = ng.nodes.new("CompositorNodeGlare")
    try:
        gl.inputs["Type"].default_value = "Bloom"
    except Exception:
        try:
            gl.inputs["Type"].default_value = "Fog Glow"
        except Exception:
            pass
    if "Threshold" in gl.inputs:
        gl.inputs["Threshold"].default_value = 1.15
    if "Strength" in gl.inputs:
        gl.inputs["Strength"].default_value = 0.65

    inv = ng.nodes.new("CompositorNodeInvert")
    inv.inputs["Invert Color"].default_value = True
    # Flash ON ONLY on impact frames 348-349 (REF-0068, REF-0104, REF-0413)
    for f_i, val in ((1, 0.0), (347, 0.0), (348, 1.0), (349, 1.0), (350, 0.0), (TOTAL_FRAMES, 0.0)):
        inv.inputs["Factor"].default_value = val
        inv.inputs["Factor"].keyframe_insert("default_value", frame=f_i)
    # Keep impact factor sharp
    if ng.animation_data and ng.animation_data.action:
        act = ng.animation_data.action
        fcurves = getattr(act, "fcurves", None)
        if fcurves is None and hasattr(act, "layers"):
            fcurves = [fc for lay in act.layers for st in lay.strips for bg in getattr(st, "channelbags", []) for fc in bg.fcurves]
        for fc in fcurves or []:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"

    out = ng.nodes.new("NodeGroupOutput")
    ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
    ng.links.new(gl.outputs["Image"], inv.inputs["Color"])
    ng.links.new(inv.outputs["Color"], out.inputs["Image"])


def export_ue5_pack(out_dir: pathlib.Path) -> None:
    """Export FBX props + cameras + JSON shot manifest for MahabharataWorld59 (UE 5.9)."""
    ue_dir = out_dir / "ue5_export"
    ue_dir.mkdir(parents=True, exist_ok=True)

    # Export Props FBX/GLB cleanly (without baking NLA/all-actions across every mesh)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.data.objects:
        if obj.type in {"MESH", "EMPTY", "CURVE"} and "Volume" not in obj.name and "Ground" not in obj.name:
            obj.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=str(ue_dir / "kurukshetra_demo_props.fbx"),
        use_selection=True,
        bake_anim=True,
        bake_anim_use_all_actions=False,
        bake_anim_use_nla_strips=False,
        bake_anim_step=2.0,
        apply_scale_options="FBX_SCALE_ALL",
    )

    # Export Cameras FBX
    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.data.objects:
        if obj.type == "CAMERA":
            obj.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=str(ue_dir / "kurukshetra_demo_cameras.fbx"),
        use_selection=True,
        bake_anim=True,
        bake_anim_use_all_actions=False,
        bake_anim_use_nla_strips=False,
        apply_scale_options="FBX_SCALE_ALL",
    )

    manifest = {
        "fps": FPS,
        "total_frames": TOTAL_FRAMES,
        "target_ue_project": r"Documents\Unreal Projects\MahabharataWorld59\MahabharataWorld59.uproject",
        "target_ue_map": "/Game/Kurukshetra/L_Kurukshetra",
        "shots": [
            {
                "name": name,
                "start_frame": f0,
                "end_frame": f1,
                "camera": cam,
                "ue5_assets_to_bind": [
                    "/Game/Kurukshetra/Hero/SM_krk_arjuna_chariot",
                    "/Game/Kurukshetra/Hero/SM_krk_horse_team",
                    "/Game/Kurukshetra/Hero/SM_krk_conch",
                    "/Game/Kurukshetra/Hero/SM_krk_great_bow",
                    "/Game/Kurukshetra/Hero/SM_krk_arrow_cluster",
                ],
            }
            for name, f0, f1, cam in SHOT_RANGES
        ],
    }
    (ue_dir / "demo_shots_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def main() -> None:
    args = parse_args()
    repo_root = pathlib.Path(__file__).resolve().parents[3]
    out_dir = pathlib.Path(args.out).resolve() if args.out else (repo_root / "work" / "demo_concept")
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    clear_scene()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.fps = FPS
    sc.frame_start = 1
    sc.frame_end = TOTAL_FRAMES
    sc.render.resolution_x = 1280 if args.mode == "full" else 960
    sc.render.resolution_y = 720 if args.mode == "full" else 540
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = args.samples
    sc.view_settings.view_transform = "AgX" if "AgX" in [e.identifier for e in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    sc.view_settings.exposure = -0.35

    env_coll = get_or_create_collection("01_Environment")
    hero_coll = get_or_create_collection("02_Heroes_Chariot")
    cam_coll = get_or_create_collection("03_Cameras_Lights")

    mats = {
        "earth": make_painterly_material("Mat_EarthOchre", (0.14, 0.08, 0.04, 1), (0.32, 0.19, 0.09, 1), (0.55, 0.36, 0.17, 1), roughness=0.88, bump_strength=0.42),
        "stone": make_painterly_material("Mat_SandstoneRuin", (0.12, 0.10, 0.09, 1), (0.28, 0.23, 0.19, 1), (0.46, 0.37, 0.28, 1), roughness=0.82, bump_strength=0.38),
        "wood": make_painterly_material("Mat_CharredWood", (0.08, 0.04, 0.02, 1), (0.20, 0.10, 0.05, 1), (0.34, 0.19, 0.09, 1), roughness=0.72),
        "gold": make_painterly_material("Mat_GildedBronze", (0.35, 0.22, 0.05, 1), (0.78, 0.54, 0.14, 1), (1.0, 0.82, 0.34, 1), roughness=0.34, metallic=0.88, bump_strength=0.18),
        "ivory": make_painterly_material("Mat_WarhorseIvory", (0.32, 0.30, 0.28, 1), (0.70, 0.65, 0.58, 1), (0.94, 0.88, 0.78, 1), roughness=0.52),
        "sapphire": make_painterly_material("Mat_KrishnaSapphire", (0.04, 0.12, 0.38, 1), (0.09, 0.28, 0.75, 1), (0.22, 0.52, 0.96, 1), roughness=0.44, emission_col=(0.12, 0.45, 0.95, 1), emission_strength=0.35),
        "bronze_skin": make_painterly_material("Mat_HeroBronzeSkin", (0.18, 0.09, 0.05, 1), (0.46, 0.26, 0.16, 1), (0.72, 0.44, 0.26, 1), roughness=0.48),
        "saffron": make_painterly_material("Mat_SaffronSilk", (0.45, 0.15, 0.02, 1), (0.90, 0.42, 0.05, 1), (1.0, 0.70, 0.14, 1), roughness=0.55),
        "crimson": make_painterly_material("Mat_KauravaCrimson", (0.22, 0.02, 0.02, 1), (0.58, 0.06, 0.05, 1), (0.85, 0.14, 0.09, 1), roughness=0.60),
        "dust": make_painterly_material("Mat_DustPlume", (0.35, 0.24, 0.14, 1), (0.66, 0.48, 0.28, 1), (0.88, 0.70, 0.44, 1), roughness=0.95),
        "sun_glow": make_emissive_material("Mat_HorizonSun", (1.0, 0.68, 0.26, 1.0), 8.5),
        "gold_glow": make_emissive_material("Mat_ChakraGold", (1.0, 0.76, 0.22, 1.0), 9.0),
        "chakra_glow": make_emissive_material("Mat_MandalaRing", (1.0, 0.58, 0.12, 1.0), 6.0),
        "astra_fire": make_emissive_material("Mat_AgneyastraFire", (1.0, 0.38, 0.04, 1.0), 14.0),
    }

    setup_world_and_lighting(cam_coll)
    build_environment(env_coll, mats)
    build_s02_chariot(hero_coll, mats)
    build_s03_krishna_chakra(hero_coll, mats)
    build_s04_archer_astra(hero_coll, mats)
    build_cameras(cam_coll)
    setup_compositor()

    blend_path = out_dir / "kurukshetra_style_demo.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    if not args.skip_export:
        export_ue5_pack(out_dir)

    if args.mode == "keyframes":
        hero_frames = [48, 140, 174, 245, 325, 348, 360]
    elif args.mode == "preview":
        hero_frames = list(range(1, TOTAL_FRAMES + 1, 2))  # fast 192 frames @ 12fps/24fps
    else:
        hero_frames = list(range(1, TOTAL_FRAMES + 1))

    for idx_f, f_i in enumerate(hero_frames, 1):
        sc.frame_set(f_i)
        active_cam = None
        for _, f0, f1, cname in SHOT_RANGES:
            if f0 <= f_i <= f1:
                active_cam = bpy.data.objects.get(cname)
                break
        if active_cam is not None:
            sc.camera = active_cam
        sc.render.filepath = str(frames_dir / f"f_{f_i:04d}.png")
        bpy.ops.render.render(write_still=True)
        if idx_f % 48 == 0 or idx_f == len(hero_frames):
            print(f"Rendered {idx_f}/{len(hero_frames)} frames (f_{f_i:04d})", flush=True)

    print(f"DEMO BUILD COMPLETE -> {blend_path} | Rendered {len(hero_frames)} frames in {frames_dir}")


if __name__ == "__main__":
    main()
