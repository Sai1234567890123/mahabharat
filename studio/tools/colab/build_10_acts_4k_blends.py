"""Build 10 self-contained, packed Blender 5.3 .blend scenes for the approved
10-Act Mahabharat 15-min Master Trailer — ready for Google Colab NVIDIA L4
4K Cycles (3840x2160 @ 96 spp) batch rendering.

Visual grammar locked from docs/MAHABHARAT_15MIN_CONCEPT_ART_STORYBOARD.md:
  - Gold key:            #FFC27A
  - Cool slate shadow:   #3E5A86
  - Act 8 fiery sunset:  #E8792E
  - Screen direction:    Arjuna + Krishna ALWAYS LEFT ->, Karna ALWAYS RIGHT <-
  - Mustache-free:       uses arjuna_ue5_styleB & karna_ue5_styleB

Run:
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background --python studio/tools/colab/build_10_acts_4k_blends.py
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

REPO = Path(__file__).resolve().parents[3]
OUT_DIR = REPO / "studio" / "episodes" / "trailer_15min" / "blends_10acts_4k"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def hex_to_rgb(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    vals = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    # sRGB -> linear
    return tuple(((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in vals)


GOLD_KEY = hex_to_rgb("#FFC27A")
SLATE_BLUE = hex_to_rgb("#3E5A86")
SUNSET_ORANGE = hex_to_rgb("#E8792E")
DEEP_RED = hex_to_rgb("#7A1A12")
NIGHT_BLUE = hex_to_rgb("#0E2347")
CREAM_MARBLE = hex_to_rgb("#EFE6D2")
POLISHED_GOLD = hex_to_rgb("#D9A532")
SAPPHIRE = hex_to_rgb("#1B4D8A")
WAR_DUST = hex_to_rgb("#B48A5A")
EMERALD_FOREST = hex_to_rgb("#1F3B27")


def reset_scene(name: str, lens_mm: float = 35.0, samples: int = 96) -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = name
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x = 3840
    sc.render.resolution_y = 2160
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - High Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = 0.0

    # Default world
    world = bpy.data.worlds.new(f"{name}_World")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (*NIGHT_BLUE, 1.0)
        bg.inputs[1].default_value = 0.25

    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = lens_mm
    cam_data.clip_start = 0.05
    cam_data.clip_end = 500.0
    cam = bpy.data.objects.new("Camera", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc


def set_world_gradient(bottom: tuple[float, float, float], top: tuple[float, float, float], strength: float = 0.65) -> None:
    nt = bpy.context.scene.world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[1].default_value = strength
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*bottom, 1.0)
    ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = (*top, 1.0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def point_camera(cam: bpy.types.Object, loc: tuple[float, float, float], target: tuple[float, float, float], fstop: float | None = None) -> None:
    cam.location = Vector(loc)
    direction = Vector(target) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if fstop is not None:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = direction.length
        cam.data.dof.aperture_fstop = fstop


def add_light(name: str, ltype: str, loc: tuple[float, float, float], target: tuple[float, float, float], color: tuple[float, float, float], energy: float, size: float = 1.5, angle_deg: float = 2.0) -> bpy.types.Object:
    ld = bpy.data.lights.new(name, type=ltype)
    ld.color = color
    ld.energy = energy
    if ltype == "AREA":
        ld.size = size
    elif ltype == "SUN":
        ld.angle = math.radians(angle_deg)
    elif ltype == "POINT":
        ld.shadow_soft_size = size
    obj = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(loc)
    direction = Vector(target) - obj.location
    if direction.length > 1e-4:
        obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return obj


def make_mat(name: str, color: tuple[float, float, float], metallic: float = 0.0, roughness: float = 0.65, emission: tuple[float, float, float] | None = None, emission_strength: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_ground(size: float, color: tuple[float, float, float], roughness: float = 0.85, metallic: float = 0.0) -> bpy.types.Object:
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = "Ground"
    obj.data.materials.append(make_mat("GroundMat", color, metallic=metallic, roughness=roughness))
    return obj


def add_sun_disc(loc: tuple[float, float, float], radius: float, color: tuple[float, float, float], strength: float = 12.0) -> bpy.types.Object:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = "SunDisc"
    obj.data.materials.append(make_mat("SunDiscMat", color, roughness=1.0, emission=color, emission_strength=strength))
    return obj


def add_pillar(name: str, loc: tuple[float, float, float], height: float = 6.5, radius: float = 0.42, mat: bpy.types.Material | None = None) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=radius, depth=height, location=(loc[0], loc[1], height / 2.0))
    obj = bpy.context.active_object
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    # Base & capital
    for dz, r_mul, h_cap in [(0.2, 1.45, 0.4), (height - 0.2, 1.5, 0.4)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius * r_mul, depth=h_cap, location=(loc[0], loc[1], dz))
        cap = bpy.context.active_object
        cap.parent = obj
        cap.matrix_parent_inverse = obj.matrix_world.inverted()
        if mat:
            cap.data.materials.append(mat)
    return obj


def add_diya(name: str, loc: tuple[float, float, float], flame_strength: float = 35.0) -> None:
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.06, radius2=0.14, depth=0.08, location=(loc[0], loc[1], loc[2] + 0.04))
    bowl = bpy.context.active_object
    bowl.name = f"{name}_Bowl"
    bowl.data.materials.append(make_mat(f"{name}_Brass", POLISHED_GOLD, metallic=0.9, roughness=0.28))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=(loc[0], loc[1], loc[2] + 0.11))
    flame = bpy.context.active_object
    flame.name = f"{name}_Flame"
    flame.scale = (0.7, 0.7, 1.6)
    flame.data.materials.append(make_mat(f"{name}_FlameMat", GOLD_KEY, emission=GOLD_KEY, emission_strength=flame_strength))
    add_light(f"{name}_Light", "POINT", (loc[0], loc[1], loc[2] + 0.18), loc, GOLD_KEY, energy=18.0, size=0.12)


def import_asset(rel_path: str, name: str, target_height: float, loc: tuple[float, float, float], rot_z_deg: float = 0.0, rot_x_deg: float = 0.0) -> bpy.types.Object | None:
    p = REPO / rel_path
    if not p.exists():
        print(f"  [WARN] Missing asset: {p}")
        return None
    before = set(bpy.data.objects)
    ext = p.suffix.lower()
    try:
        if ext in (".glb", ".gltf"):
            bpy.ops.import_scene.gltf(filepath=str(p))
        elif ext == ".fbx":
            bpy.ops.import_scene.fbx(filepath=str(p))
        elif ext == ".blend":
            with bpy.data.libraries.load(str(p), link=False) as (data_from, data_to):
                data_to.objects = list(data_from.objects)
            for obj in data_to.objects:
                if obj is not None and obj.type == "MESH":
                    bpy.context.scene.collection.objects.link(obj)
        else:
            return None
    except Exception as exc:
        print(f"  [WARN] Import failed for {p}: {exc}")
        return None

    new_objs = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new_objs if o.type == "MESH"]
    if not meshes:
        return None

    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    for o in new_objs:
        if o.parent is None:
            o.parent = root

    bpy.context.view_layer.update()
    # Compute world bbox of meshes
    pts = [o.matrix_world @ Vector(corner) for o in meshes for corner in o.bound_box]
    min_z = min(pt.z for pt in pts)
    max_z = max(pt.z for pt in pts)
    h = max(max_z - min_z, 1e-4)
    scale = target_height / h
    cx = (min(pt.x for pt in pts) + max(pt.x for pt in pts)) * 0.5
    cy = (min(pt.y for pt in pts) + max(pt.y for pt in pts)) * 0.5

    root.scale = (scale, scale, scale)
    root.rotation_euler = Euler((math.radians(rot_x_deg), 0.0, math.radians(rot_z_deg)), "XYZ")
    bpy.context.view_layer.update()
    pts2 = [o.matrix_world @ Vector(corner) for o in meshes for corner in o.bound_box]
    mz = min(pt.z for pt in pts2)
    root.location = Vector((loc[0] - cx * scale, loc[1] - cy * scale, loc[2] - mz))
    bpy.context.view_layer.update()
    print(f"  [OK] {name} <- {p.name} (h={target_height:.2f}m)")
    return root


def pack_and_save(filename: str) -> Path:
    try:
        bpy.ops.file.pack_all()
    except Exception as exc:
        print(f"  [WARN] pack_all: {exc}")
    out_path = OUT_DIR / filename
    bpy.ops.wm.save_as_mainfile(filepath=str(out_path))
    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"SAVED {out_path.name} ({size_mb:.2f} MB)")
    return out_path


# -----------------------------------------------------------------------------
# 10 Approved Acts (per docs/MAHABHARAT_15MIN_CONCEPT_ART_STORYBOARD.md)
# -----------------------------------------------------------------------------

def build_act00() -> None:
    print("\n=== Act 0: Cold Open — Chariots at Dawn (24mm) ===")
    sc = reset_scene("Act00_ColdOpen", lens_mm=24.0)
    set_world_gradient(WAR_DUST, SLATE_BLUE, strength=0.75)
    add_ground(140.0, WAR_DUST, roughness=0.92)
    add_sun_disc((0.0, 75.0, 11.0), 9.0, GOLD_KEY, strength=14.0)
    # Screen direction: Arjuna/Krishna LEFT ->, Karna RIGHT <-
    import_asset("world/kurukshetra/game_props/KRK_ArjunaRatha/SM_KRK_ArjunaRatha.fbx", "ArjunaRatha", 3.6, (-5.2, 4.0, 0.0), rot_z_deg=90.0)
    import_asset("world/kurukshetra/game_props/KRK_KarnaRatha/SM_KRK_KarnaRatha.fbx", "KarnaRatha", 3.6, (5.2, 4.0, 0.0), rot_z_deg=-90.0)
    import_asset("studio/cast/arjuna/model/tripo_out/style_b/arjuna_ue5_styleB.fbx", "Arjuna", 1.85, (-4.7, 3.9, 1.05), rot_z_deg=90.0)
    import_asset("studio/cast/karna/model/tripo_out/style_b/karna_ue5_styleB.fbx", "Karna", 1.88, (4.7, 3.9, 1.05), rot_z_deg=-90.0)
    add_light("KeySun", "SUN", (0.0, 20.0, 6.0), (0.0, 0.0, 1.0), GOLD_KEY, energy=5.5, angle_deg=3.0)
    add_light("CoolFill", "AREA", (-10.0, -8.0, 7.0), (0.0, 4.0, 1.5), SLATE_BLUE, energy=320.0, size=10.0)
    point_camera(sc.camera, (0.0, -11.5, 1.85), (0.0, 4.0, 1.85), fstop=5.6)
    pack_and_save("act00_cold_open_chariots_4k.blend")


def build_act01() -> None:
    print("\n=== Act 1: Hastinapur & Oath of Bhishma (35mm) ===")
    sc = reset_scene("Act01_HastinapurOath", lens_mm=35.0)
    set_world_gradient(SLATE_BLUE, NIGHT_BLUE, strength=0.45)
    add_ground(80.0, CREAM_MARBLE, roughness=0.42)
    pillar_mat = make_mat("MarblePillar", CREAM_MARBLE, roughness=0.35)
    for i in range(6):
        y = -2.0 + i * 4.0
        add_pillar(f"Pillar_L_{i}", (-3.4, y, 0.0), 7.0, 0.45, pillar_mat)
        add_pillar(f"Pillar_R_{i}", (3.4, y, 0.0), 7.0, 0.45, pillar_mat)
        add_diya(f"Diya_L_{i}", (-2.2, y, 0.0))
        add_diya(f"Diya_R_{i}", (2.2, y, 0.0))
    import_asset("studio/cast/bhishma/model/tripo_out/bhishma_ue5_rigged_raw.fbx", "Bhishma", 1.92, (0.0, 7.5, 0.0), rot_z_deg=0.0)
    add_light("BackRim", "AREA", (0.0, 19.0, 5.2), (0.0, 7.5, 1.6), GOLD_KEY, energy=1400.0, size=5.0)
    add_light("SlateFill", "AREA", (0.0, -6.0, 4.5), (0.0, 7.5, 1.4), SLATE_BLUE, energy=180.0, size=6.0)
    point_camera(sc.camera, (0.0, -4.5, 1.6), (0.0, 8.0, 1.55), fstop=4.0)
    pack_and_save("act01_hastinapur_oath_bhishma_4k.blend")


def build_act02() -> None:
    print("\n=== Act 2: Maya Sabha Hall of Illusions (24mm) ===")
    sc = reset_scene("Act02_MayaSabha", lens_mm=24.0)
    set_world_gradient(SAPPHIRE, NIGHT_BLUE, strength=0.55)
    # Mirror-sapphire reflective floor
    add_ground(80.0, SAPPHIRE, roughness=0.04, metallic=0.25)
    gold_mat = make_mat("MayaGoldPillar", POLISHED_GOLD, metallic=0.88, roughness=0.22)
    for i in range(5):
        y = 0.0 + i * 4.5
        add_pillar(f"LotusPillar_L_{i}", (-4.2, y, 0.0), 8.5, 0.5, gold_mat)
        add_pillar(f"LotusPillar_R_{i}", (4.2, y, 0.0), 8.5, 0.5, gold_mat)
    add_sun_disc((0.0, 26.0, 5.0), 3.0, GOLD_KEY, strength=18.0)
    add_light("AmberBounce", "AREA", (0.0, 20.0, 6.5), (0.0, 6.0, 1.0), GOLD_KEY, energy=950.0, size=8.0)
    add_light("CoolOverhead", "AREA", (0.0, 8.0, 10.0), (0.0, 8.0, 0.0), SLATE_BLUE, energy=420.0, size=9.0)
    point_camera(sc.camera, (0.0, -6.5, 1.9), (0.0, 12.0, 2.2), fstop=11.0)
    pack_and_save("act02_maya_sabha_indraprastha_4k.blend")


def build_act03() -> None:
    print("\n=== Act 3: Game of Dice — Chiaroscuro (85mm) ===")
    sc = reset_scene("Act03_DiceHall", lens_mm=85.0)
    set_world_gradient(DEEP_RED, NIGHT_BLUE, strength=0.18)
    add_ground(30.0, DEEP_RED, roughness=0.65)
    # Low inlaid table slab
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.35))
    tbl = bpy.context.active_object
    tbl.scale = (2.2, 1.2, 0.08)
    tbl.data.materials.append(make_mat("DiceTable", CREAM_MARBLE, roughness=0.32))
    import_asset("world/kurukshetra/game_props/trellis_out/shakuni_dice.fbx", "ShakuniDice", 0.22, (0.0, -0.05, 0.39), rot_z_deg=28.0)
    import_asset("studio/cast/shakuni/model/tripo_out/shakuni_ue5_rigged_raw.fbx", "Shakuni", 1.78, (-1.15, 1.25, 0.0), rot_z_deg=-25.0)
    import_asset("studio/cast/duryodhana/model/tripo_out/duryodhana_ue5_rigged_raw.fbx", "Duryodhana", 1.90, (1.15, 1.25, 0.0), rot_z_deg=25.0)
    add_diya("DiceDiya_L", (-0.8, -0.25, 0.39), flame_strength=45.0)
    add_diya("DiceDiya_R", (0.8, -0.25, 0.39), flame_strength=45.0)
    add_light("KeyChiaroscuro", "AREA", (-2.2, -1.5, 2.4), (0.0, 0.0, 0.5), GOLD_KEY, energy=140.0, size=0.9)
    add_light("DreadRim", "AREA", (2.5, 2.2, 2.0), (0.0, 0.0, 0.7), SLATE_BLUE, energy=60.0, size=1.4)
    point_camera(sc.camera, (0.0, -3.2, 1.05), (0.0, 0.25, 0.62), fstop=2.8)
    pack_and_save("act03_dice_hall_chiaroscuro_4k.blend")


def build_act04() -> None:
    print("\n=== Act 4: Exile Forest & Hermitage (50mm) ===")
    sc = reset_scene("Act04_ExileForest", lens_mm=50.0)
    set_world_gradient(SLATE_BLUE, NIGHT_BLUE, strength=0.45)
    add_ground(80.0, EMERALD_FOREST, roughness=0.95)
    # Framing banyan trunks
    bark = make_mat("Bark", (0.14, 0.09, 0.05), roughness=0.95)
    for name, loc, r in [("Trunk_L", (-3.8, 3.0, 0.0), 0.75), ("Trunk_R", (4.1, 4.5, 0.0), 0.65), ("Trunk_Back", (-1.5, 9.5, 0.0), 0.9)]:
        add_pillar(name, loc, 8.0, r, bark)
    add_diya("HavanFire", (0.6, 1.2, 0.0), flame_strength=65.0)
    import_asset("studio/cast/arjuna/model/trellis_out/arjuna_web_front_1536.fbx", "ArjunaExile", 1.85, (-0.6, 2.6, 0.0), rot_z_deg=22.0)
    # Remove any flat untextured box/slab mesh if Gandiva FBX carries one; use clean framing
    g_root = import_asset("world/kurukshetra/game_props/KRK_Gandiva/SM_KRK_Gandiva.fbx", "Gandiva", 1.65, (0.45, 2.45, 0.25), rot_z_deg=15.0)
    if g_root:
        for ch in list(g_root.children_recursive):
            if ch.type == "MESH" and (not ch.data.materials or len(ch.data.polygons) <= 12):
                bpy.data.objects.remove(ch, do_unlink=True)
    add_light("MistSun", "SUN", (-6.0, 10.0, 5.0), (0.0, 2.0, 1.0), GOLD_KEY, energy=3.8, angle_deg=4.5)
    add_light("ForestFill", "AREA", (4.0, -4.0, 5.0), (0.0, 2.6, 1.2), SLATE_BLUE, energy=260.0, size=6.0)
    point_camera(sc.camera, (0.0, -5.8, 1.55), (-0.1, 2.5, 1.2), fstop=4.0)
    pack_and_save("act04_exile_forest_hermitage_4k.blend")


def build_act05() -> None:
    print("\n=== Act 5: Vishvarupa Cosmic Revelation (24mm) ===")
    sc = reset_scene("Act05_Vishvarupa", lens_mm=24.0)
    set_world_gradient(SAPPHIRE, NIGHT_BLUE, strength=0.35)
    add_ground(100.0, NIGHT_BLUE, roughness=0.25, metallic=0.2)
    # Colossal Krishna + stacked spinning sacred geometry halo rings (Demo 151)
    import_asset("studio/cast/krishna/model/trellis_out/krishna_web_front_1536.fbx", "KrishnaCosmic", 5.8, (0.0, 8.5, 0.0), rot_z_deg=0.0)
    import_asset("studio/cast/krishna/model/tripo_out/standalone_crown/krishna_standalone_crown.fbx", "PeacockCrown", 1.05, (0.0, 8.45, 5.25), rot_z_deg=0.0)
    halo_mat = make_mat("SacredHalo", GOLD_KEY, emission=GOLD_KEY, emission_strength=16.0)
    for i, rad in enumerate((2.6, 3.8, 5.2)):
        bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=0.045 + i * 0.015, location=(0.0, 9.6 + i * 0.35, 3.8), rotation=(math.radians(90.0), 0.0, 0.0))
        ring = bpy.context.active_object
        ring.name = f"HaloRing_{i}"
        ring.data.materials.append(halo_mat)
    # Kneeling Arjuna foreground
    import_asset("studio/cast/arjuna/model/tripo_out/style_b/arjuna_ue5_styleB.fbx", "ArjunaKneeling", 1.25, (-1.6, 2.2, 0.0), rot_z_deg=155.0)
    add_light("DivineCore", "AREA", (0.0, 11.0, 4.8), (0.0, 4.0, 1.5), GOLD_KEY, energy=2600.0, size=6.0)
    add_light("CosmicRim", "AREA", (-7.0, 2.0, 6.0), (0.0, 8.5, 3.2), SAPPHIRE, energy=900.0, size=7.0)
    point_camera(sc.camera, (0.0, -4.2, 1.05), (0.0, 8.5, 3.2), fstop=4.0)
    pack_and_save("act05_vishvarupa_cosmic_form_4k.blend")


def build_act06() -> None:
    print("\n=== Act 6: Bhagavad Gita Chariot Dialogue (85mm) ===")
    sc = reset_scene("Act06_BhagavadGita", lens_mm=85.0)
    set_world_gradient(GOLD_KEY, SLATE_BLUE, strength=0.65)
    add_ground(80.0, WAR_DUST, roughness=0.9)
    # Intimate golden-hour chariot LEFT -> (full-body Krishna + crown + Arjuna)
    import_asset("world/kurukshetra/game_props/KRK_ArjunaRatha/SM_KRK_ArjunaRatha.fbx", "ArjunaRatha", 3.4, (-0.3, 2.3, 0.0), rot_z_deg=70.0)
    import_asset("studio/cast/krishna/model/trellis_out/krishna_web_front_1536.fbx", "KrishnaTalk", 1.85, (0.55, 1.8, 0.90), rot_z_deg=-130.0)
    import_asset("studio/cast/krishna/model/tripo_out/standalone_crown/krishna_standalone_crown.fbx", "KrishnaCrown", 0.34, (0.55, 1.78, 2.56), rot_z_deg=-130.0)
    import_asset("studio/cast/arjuna/model/tripo_out/style_b/arjuna_ue5_styleB.fbx", "ArjunaListen", 1.85, (-0.65, 2.1, 0.90), rot_z_deg=110.0)
    add_light("GoldenKey", "AREA", (-4.5, 0.5, 3.8), (0.0, 1.9, 2.0), GOLD_KEY, energy=620.0, size=3.0)
    add_light("BlueFill", "AREA", (4.2, -1.5, 3.2), (0.0, 1.9, 1.9), SLATE_BLUE, energy=220.0, size=4.0)
    point_camera(sc.camera, (0.0, -4.9, 2.05), (-0.05, 1.95, 1.95), fstop=3.5)
    pack_and_save("act06_bhagavad_gita_chariot_4k.blend")


def build_act07() -> None:
    print("\n=== Act 7: War Unleashed & Night Battle (24mm) ===")
    sc = reset_scene("Act07_NightBattle", lens_mm=24.0)
    set_world_gradient(DEEP_RED, NIGHT_BLUE, strength=0.35)
    add_ground(120.0, WAR_DUST, roughness=0.95)
    import_asset("studio/cast/ghatotkacha/model/trellis_out/ghatotkacha_c1_front.fbx", "Ghatotkacha", 2.9, (2.6, 5.5, 0.0), rot_z_deg=-140.0)
    import_asset("studio/cast/bhima/model/tripo_out/bhima_ue5_rigged_raw.fbx", "Bhima", 2.05, (-2.1, 3.8, 0.0), rot_z_deg=60.0)
    import_asset("world/kurukshetra/game_props/KRK_BhimaGada/SM_KRK_BhimaGada.fbx", "BhimaGada", 1.35, (-1.45, 3.5, 0.6), rot_z_deg=35.0)
    # Glowing fire arrow streaks
    fire_mat = make_mat("FireArrow", SUNSET_ORANGE, emission=SUNSET_ORANGE, emission_strength=28.0)
    for i in range(9):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=2.6, location=(-4.0 + i * 1.1, 3.0 + (i % 3) * 1.8, 3.2 + (i % 2) * 0.9), rotation=(0.0, math.radians(68.0), math.radians(-18.0)))
        arr = bpy.context.active_object
        arr.name = f"FireArrow_{i}"
        arr.data.materials.append(fire_mat)
    add_diya("BattleTorch_L", (-3.8, 2.0, 0.0), flame_strength=80.0)
    add_diya("BattleTorch_R", (3.8, 2.2, 0.0), flame_strength=80.0)
    add_light("StormRim", "SUN", (2.0, 12.0, 7.0), (0.0, 4.0, 1.0), SUNSET_ORANGE, energy=3.6, angle_deg=6.0)
    add_light("IndigoFill", "AREA", (-8.0, -6.0, 6.0), (0.0, 4.0, 1.5), NIGHT_BLUE, energy=520.0, size=10.0)
    point_camera(sc.camera, (0.0, -7.8, 1.65), (0.2, 4.5, 1.75), fstop=4.0)
    pack_and_save("act07_war_unleashed_night_battle_4k.blend")


def build_act08() -> None:
    print("\n=== Act 8: Arjuna vs Karna Sunset Climax (50mm wide duel) ===")
    sc = reset_scene("Act08_ArjunaVsKarna", lens_mm=50.0)
    set_world_gradient(SUNSET_ORANGE, DEEP_RED, strength=0.65)
    add_ground(140.0, WAR_DUST, roughness=0.92)
    add_sun_disc((0.0, 58.0, 3.8), 6.2, SUNSET_ORANGE, strength=5.5)
    # Screen direction LOCK: Arjuna LEFT ->, Karna RIGHT <- (mustache-free Style B)
    import_asset("studio/cast/arjuna/model/tripo_out/style_b/arjuna_ue5_styleB.fbx", "ArjunaClimax", 1.86, (-1.85, 4.0, 0.0), rot_z_deg=90.0)
    import_asset("studio/cast/karna/model/tripo_out/style_b/karna_ue5_styleB.fbx", "KarnaClimax", 1.88, (1.85, 4.0, 0.0), rot_z_deg=-90.0)
    import_asset("studio/cast/karna/model/trellis_out/karna_bow_1536.fbx", "VijayaClimax", 1.50, (1.25, 3.9, 0.35), rot_z_deg=-85.0)
    add_light("SunsetBack", "SUN", (0.0, 22.0, 3.0), (0.0, 4.0, 1.0), SUNSET_ORANGE, energy=4.5, angle_deg=3.5)
    add_light("BlueAstraRimL", "AREA", (-5.5, 1.0, 2.8), (-1.85, 4.0, 1.2), (0.35, 0.65, 1.0), energy=420.0, size=2.8)
    add_light("GoldAstraRimR", "AREA", (5.5, 1.0, 2.8), (1.85, 4.0, 1.2), GOLD_KEY, energy=420.0, size=2.8)
    point_camera(sc.camera, (0.0, -5.8, 1.35), (0.0, 4.0, 1.15), fstop=4.5)
    pack_and_save("act08_arjuna_vs_karna_sunset_4k.blend")


def build_act09() -> None:
    print("\n=== Act 9: Aftermath & Panchajanya Title (50mm) ===")
    sc = reset_scene("Act09_PanchajanyaTitle", lens_mm=50.0)
    set_world_gradient(GOLD_KEY, NIGHT_BLUE, strength=0.32)
    add_ground(80.0, WAR_DUST, roughness=0.92)
    import_asset("world/kurukshetra/game_props/trellis_out/panchajanya_conch.fbx", "PanchajanyaConch", 0.42, (-0.28, 0.0, 0.0), rot_z_deg=24.0)
    add_diya("AftermathDiya", (0.34, 0.12, 0.0), flame_strength=40.0)
    add_light("DuskKey", "AREA", (-2.2, 2.2, 1.4), (0.0, 0.0, 0.2), GOLD_KEY, energy=120.0, size=1.8)
    add_light("DuskFill", "AREA", (2.4, -1.6, 1.8), (0.0, 0.0, 0.2), SLATE_BLUE, energy=48.0, size=2.4)
    point_camera(sc.camera, (0.0, -1.95, 0.48), (0.0, 0.05, 0.18), fstop=2.8)
    pack_and_save("act09_aftermath_panchajanya_title_4k.blend")


BUILDERS = [
    build_act00,
    build_act01,
    build_act02,
    build_act03,
    build_act04,
    build_act05,
    build_act06,
    build_act07,
    build_act08,
    build_act09,
]

if __name__ == "__main__":
    only = set(sys.argv[sys.argv.index("--") + 1 :]) if "--" in sys.argv else set()
    print(f"Building self-contained 4K Blender 5.3 scenes -> {OUT_DIR}")
    for fn in BUILDERS:
        if only and fn.__name__ not in only:
            continue
        fn()
    print("\nALL REQUESTED ACT .blend SCENES BUILT.")
