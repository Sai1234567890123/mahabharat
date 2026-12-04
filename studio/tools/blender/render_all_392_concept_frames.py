"""Render a bespoke real-asset EEVEE keyframe for EVERY unique concept (CON-0001..CON-0392).

FRAMES ONLY — NO VIDEO.
Preloads all real exported UE5.9 Quixel Megascans, Fab, Kurukshetra, Hastinapur,
Dwaraka, Vrindavan, Armory meshes + Krishna v27, Shalya, and Hanuman hero rigs once
into Blender 5.2 memory, then iterates through all 392 unique concepts in
03_concepts.csv + 07_deep_style_matrix.csv + 08_concept_to_real_asset_map.csv.

Outputs:
  work/concept_frames/CON-0001.png .. CON-0392.png (resumable)
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Vector

LIB_DIR = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat-triage\studio\refs\library")
UE_MESH_DIR = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\work\real_assets\ue_meshes")
OUT_FRAMES = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\work\concept_frames")

KRISHNA_BLEND = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\work\agent1_v26\krishna_v27_clean.blend")
SHALYA_BLEND = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat-studio-work\studio\cast\shalya\model\rig\shalya_hero_v1.blend")
HANUMAN_GLB = pathlib.Path(r"C:\Users\dharm\Downloads\Hanuman_Shot10_posed_iter34.glb")


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="Render at most N concepts (0 = all 392)")
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--height", type=int, default=540)
    ap.add_argument("--stages", type=str, default="", help="Comma-separated stages to force re-render")
    return ap.parse_args(argv)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_coll(name: str) -> bpy.types.Collection:
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def link_only(obj: bpy.types.Object, coll: bpy.types.Collection) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def make_painterly_mat(name: str, dark_c, mid_c, bright_c, rough=0.62, metal=0.0, bump=0.25, em_c=None, em_s=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if em_c and em_s > 0:
        bsdf.inputs["Emission Color"].default_value = em_c
        bsdf.inputs["Emission Strength"].default_value = em_s
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 9.0
    vr = nt.nodes.new("ShaderNodeTexVoronoi")
    vr.inputs["Scale"].default_value = 18.0
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.25
    rmp.color_ramp.elements[0].color = dark_c
    rmp.color_ramp.elements.new(0.55).color = mid_c
    rmp.color_ramp.elements[-1].position = 0.82
    rmp.color_ramp.elements[-1].color = bright_c
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], vr.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(vr.outputs["Distance"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_emissive(name: str, col, strength: float):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = col
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def import_ue_fbx(
    fbx_name: str,
    label: str,
    target_size: float,
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    coll: bpy.types.Collection,
    override_mat: bpy.types.Material | None = None,
    by_max_dim: bool = False,
) -> bpy.types.Object | None:
    path = UE_MESH_DIR / f"{fbx_name}.fbx"
    if not path.exists():
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(path), automatic_bone_orientation=True)
    imported = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in imported if o.type == "MESH"]
    if not meshes:
        return None

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
    root = link_only(bpy.context.active_object, coll)
    root.name = label
    for o in imported:
        link_only(o, coll)
        if o.parent is None:
            o.parent = root
        if o.type == "MESH" and override_mat is not None:
            o.data.materials.clear()
            o.data.materials.append(override_mat)

    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(b) for o in meshes for b in o.bound_box]
    min_x, max_x = min(p.x for p in pts), max(p.x for p in pts)
    min_y, max_y = min(p.y for p in pts), max(p.y for p in pts)
    min_z, max_z = min(p.z for p in pts), max(p.z for p in pts)
    mid_x = 0.5 * (min_x + max_x)
    mid_y = 0.5 * (min_y + max_y)
    ref_dim = max(max_x - min_x, max_y - min_y, max_z - min_z) if by_max_dim else (max_z - min_z)
    scale_f = target_size / max(0.01, ref_dim)

    for o in imported:
        if o.parent == root:
            o.location = (o.location.x - mid_x, o.location.y - mid_y, o.location.z - min_z)

    root.scale = (scale_f, scale_f, scale_f)
    root.location = loc
    root.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    bpy.context.view_layer.update()
    return root


def append_blend_hero(blend_path: pathlib.Path, prefix: str, name: str, height: float, loc, rot_deg, coll) -> bpy.types.Object | None:
    if not blend_path.exists():
        return None
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(str(blend_path), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if not prefix or n.startswith(prefix)]
    appended = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in appended if o.type == "MESH" and o.visible_get()]
    if not appended:
        return None
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
    root = link_only(bpy.context.active_object, coll)
    root.name = name
    for o in appended:
        link_only(o, coll)
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    if meshes:
        pts = [o.matrix_world @ Vector(b) for o in meshes for b in o.bound_box]
        min_z = min(p.z for p in pts)
        max_z = max(p.z for p in pts)
        scale_f = height / max(0.1, max_z - min_z)
        root.scale = (scale_f, scale_f, scale_f)
        root.location = (loc[0], loc[1], loc[2] - min_z * scale_f)
    else:
        root.location = loc
    root.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return root


def import_glb_hero(glb_path: pathlib.Path, name: str, height: float, loc, rot_deg, coll) -> bpy.types.Object | None:
    if not glb_path.exists():
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    imported = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in imported if o.type == "MESH"]
    if not meshes:
        return None
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
    root = link_only(bpy.context.active_object, coll)
    root.name = name
    for o in imported:
        link_only(o, coll)
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(b) for o in meshes for b in o.bound_box]
    min_z = min(p.z for p in pts)
    max_z = max(p.z for p in pts)
    scale_f = height / max(0.1, max_z - min_z)
    root.scale = (scale_f, scale_f, scale_f)
    root.location = (loc[0], loc[1], loc[2] - min_z * scale_f)
    root.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return root


def set_stage_visibility(stages: dict[str, bpy.types.Collection], active_stage: str) -> None:
    for sname, coll in stages.items():
        show = sname == active_stage
        coll.hide_render = not show
        coll.hide_viewport = not show


def point_cam(cam: bpy.types.Object, target: Vector) -> None:
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()


def build_shared_world_and_lights(coll_base: bpy.types.Collection):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("ConceptWorld")
    sc.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.02
    rmp.color_ramp.elements[0].color = (0.95, 0.44, 0.15, 1.0)
    rmp.color_ramp.elements.new(0.18).color = (0.58, 0.32, 0.20, 1.0)
    rmp.color_ramp.elements[-1].position = 0.55
    rmp.color_ramp.elements[-1].color = (0.04, 0.08, 0.18, 1.0)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sun = bpy.data.lights.new("Concept_KeySun", "SUN")
    sun.energy = 6.0
    sun.angle = math.radians(2.5)
    sun_o = link_only(bpy.data.objects.new("Concept_KeySun", sun), coll_base)

    fill = bpy.data.lights.new("Concept_FillSun", "SUN")
    fill.energy = 1.6
    fill.angle = math.radians(20.0)
    fill_o = link_only(bpy.data.objects.new("Concept_FillSun", fill), coll_base)

    return rmp, bg, sun, sun_o, fill, fill_o


def apply_lighting_mood(mood: str, rmp, bg, sun, sun_o, fill, fill_o, azim_offset: float) -> None:
    if mood == "NIGHT":
        bg.inputs["Strength"].default_value = 0.75
        rmp.color_ramp.elements[0].color = (0.08, 0.16, 0.34, 1.0)
        rmp.color_ramp.elements[1].color = (0.04, 0.09, 0.22, 1.0)
        rmp.color_ramp.elements[2].color = (0.01, 0.02, 0.06, 1.0)
        sun.color = (0.45, 0.65, 1.0)
        sun.energy = 3.2
        sun_o.rotation_euler = (math.radians(55), 0, math.radians(140 + azim_offset))
        fill.color = (1.0, 0.52, 0.18)  # warm torch bounce
        fill.energy = 2.2
    elif mood == "STORM":
        bg.inputs["Strength"].default_value = 1.0
        rmp.color_ramp.elements[0].color = (0.28, 0.22, 0.32, 1.0)
        rmp.color_ramp.elements[1].color = (0.12, 0.18, 0.30, 1.0)
        rmp.color_ramp.elements[2].color = (0.02, 0.04, 0.10, 1.0)
        sun.color = (0.68, 0.82, 1.0)
        sun.energy = 5.0
        sun_o.rotation_euler = (math.radians(65), 0, math.radians(170 + azim_offset))
        fill.color = (1.0, 0.55, 0.20)
        fill.energy = 2.5
    elif mood == "HERMITAGE":
        bg.inputs["Strength"].default_value = 1.45
        rmp.color_ramp.elements[0].color = (0.85, 0.66, 0.36, 1.0)
        rmp.color_ramp.elements[1].color = (0.46, 0.58, 0.48, 1.0)
        rmp.color_ramp.elements[2].color = (0.12, 0.24, 0.32, 1.0)
        sun.color = (1.0, 0.86, 0.58)
        sun.energy = 5.8
        sun_o.rotation_euler = (math.radians(58), 0, math.radians(125 + azim_offset))
        fill.color = (0.42, 0.72, 0.68)
        fill.energy = 1.9
    else:  # DAWN_SUNSET
        bg.inputs["Strength"].default_value = 1.4
        rmp.color_ramp.elements[0].color = (0.95, 0.44, 0.15, 1.0)
        rmp.color_ramp.elements[1].color = (0.58, 0.32, 0.20, 1.0)
        rmp.color_ramp.elements[2].color = (0.04, 0.08, 0.18, 1.0)
        sun.color = (1.0, 0.70, 0.36)
        sun.energy = 6.5
        sun_o.rotation_euler = (math.radians(74), math.radians(10), math.radians(155 + azim_offset))
        fill.color = (0.34, 0.58, 0.96)
        fill.energy = 1.7


def pick_stage_and_target(concept_row: dict, map_row: dict) -> tuple[str, Vector, float]:
    blob = " ".join([
        concept_row.get("concept_title", ""),
        concept_row.get("story_purpose", ""),
        concept_row.get("required_assets", ""),
        map_row.get("matched_ue5_world", ""),
    ]).lower()

    if any(k in blob for k in ("dwaraka", "dwarka")):
        return "Stage_Dwaraka", Vector((0.0, 0.5, 2.5)), 11.8
    if any(k in blob for k in ("palace", "hastinapur", "sabha", "throne", "court", "draupadi", "indraprastha")):
        return "Stage_Palace", Vector((0.0, 0.0, 2.0)), 10.5
    if any(k in blob for k in ("hermitage", "forest", "temple", "vyasa", "ganesha", "brahma", "shakuntala", "scribe", "ashram", "lotus", "tree", "campfire")):
        return "Stage_Hermitage", Vector((0.0, 0.0, 1.6)), 6.2
    if any(k in blob for k in ("krishna", "chakra", "conch", "vrindavan", "sudarshana")):
        return "Stage_Krishna", Vector((0.0, 0.0, 1.5)), 4.6
    if any(k in blob for k in ("bow", "arrow", "astra", "brahmastra", "lightning", "vajra", "fire", "explosion")):
        return "Stage_Bow_Astra", Vector((0.4, 0.8, 1.4)), 4.8
    if any(k in blob for k in ("mace", "gada", "bhima", "hanuman", "elephant", "shalya", "duel", "warrior")):
        return "Stage_Combat", Vector((0.0, 0.0, 1.8)), 5.8
    return "Stage_Chariot", Vector((0.0, 1.2, 1.5)), 6.0


def main() -> None:
    args = parse_args()
    OUT_FRAMES.mkdir(parents=True, exist_ok=True)
    clear_scene()

    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = args.width
    sc.render.resolution_y = args.height
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = args.samples
    sc.view_settings.view_transform = "AgX" if "AgX" in [e.identifier for e in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    sc.view_settings.exposure = -0.30

    coll_base = make_coll("00_Shared_Base")
    stages = {
        "Stage_Chariot": make_coll("01_Stage_Chariot"),
        "Stage_Krishna": make_coll("02_Stage_Krishna"),
        "Stage_Bow_Astra": make_coll("03_Stage_Bow_Astra"),
        "Stage_Palace": make_coll("04_Stage_Palace"),
        "Stage_Hermitage": make_coll("05_Stage_Hermitage"),
        "Stage_Dwaraka": make_coll("06_Stage_Dwaraka"),
        "Stage_Combat": make_coll("07_Stage_Combat"),
    }

    mats = {
        "earth": make_painterly_mat("Mat_Earth", (0.14, 0.08, 0.04, 1), (0.30, 0.18, 0.09, 1), (0.50, 0.32, 0.16, 1), rough=0.88, bump=0.42),
        "stone": make_painterly_mat("Mat_Stone", (0.15, 0.13, 0.11, 1), (0.32, 0.27, 0.22, 1), (0.50, 0.42, 0.32, 1), rough=0.82, bump=0.35),
        "gold": make_painterly_mat("Mat_Gold", (0.35, 0.22, 0.06, 1), (0.78, 0.54, 0.14, 1), (1.0, 0.80, 0.30, 1), rough=0.36, metal=0.85, bump=0.18),
        "ivory": make_painterly_mat("Mat_Ivory", (0.38, 0.35, 0.32, 1), (0.75, 0.70, 0.62, 1), (0.94, 0.88, 0.78, 1), rough=0.52),
        "crimson": make_painterly_mat("Mat_Crimson", (0.24, 0.03, 0.03, 1), (0.62, 0.08, 0.06, 1), (0.85, 0.16, 0.10, 1), rough=0.60),
        "foliage": make_painterly_mat("Mat_Foliage", (0.04, 0.12, 0.04, 1), (0.12, 0.30, 0.10, 1), (0.24, 0.48, 0.16, 1), rough=0.68),
        "chakra": make_emissive("Mat_Chakra", (1.0, 0.72, 0.18, 1.0), 7.5),
        "astra": make_emissive("Mat_Astra", (1.0, 0.40, 0.05, 1.0), 11.0),
        "embers": make_painterly_mat(
            "Mat_Embers",
            (0.12, 0.05, 0.02, 1),
            (0.35, 0.14, 0.04, 1),
            (0.85, 0.35, 0.08, 1),
            rough=0.75,
            em_c=(1.0, 0.32, 0.05, 1.0),
            em_s=1.6,
        ),
    }

    # Shared ground + mist volume + lights + camera
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=40, size=140.0, location=(0.0, 0.0, 0.0))
    ground = link_only(bpy.context.active_object, coll_base)
    ground.name = "Base_Ground"
    ground.data.materials.append(mats["earth"])

    rmp, bg, sun, sun_o, fill, fill_o = build_shared_world_and_lights(coll_base)
    cam_data = bpy.data.cameras.new("Concept_Cam")
    cam_data.clip_end = 500.0
    cam = link_only(bpy.data.objects.new("Concept_Cam", cam_data), coll_base)
    sc.camera = cam

    # --- POPULATE ALL 7 REAL-ASSET STAGES ONCE ---
    # 1. Chariot Stage
    s_ch = stages["Stage_Chariot"]
    import_ue_fbx("SM_krk_arjuna_chariot", "CH_ArjunaChariot", 3.1, (0.0, 0.0, 0.0), (0, 0, 180), s_ch, mats["gold"])
    import_ue_fbx("SM_krk_horse_team", "CH_HorseTeam", 2.15, (0.0, 2.65, 0.0), (0, 0, 0), s_ch, mats["ivory"])
    import_ue_fbx("SM_krk_ape_banner", "CH_ApeBanner", 2.1, (0.0, -0.45, 1.65), (0, 0, 180), s_ch, mats["crimson"])
    import_ue_fbx("SM_krk_chariot_wreck", "CH_Wreck", 1.8, (3.8, -1.5, 0.0), (0, 0, 35), s_ch, mats["stone"])
    import_ue_fbx("selvF_tier_2", "CH_Pillar", 4.2, (-4.5, 3.0, 0.0), (0, 0, 15), s_ch, mats["stone"])

    # 2. Krishna Stage
    s_kr = stages["Stage_Krishna"]
    append_blend_hero(KRISHNA_BLEND, "KRISHNA_", "KR_Hero", 1.85, (0.0, 0.0, 0.0), (0, 0, 0), s_kr)
    import_ue_fbx("SM_krk_conch", "KR_Conch", 0.28, (0.30, -0.25, 1.40), (15, 0, -25), s_kr, mats["ivory"], by_max_dim=True)
    import_ue_fbx("Urli", "KR_GoldenUrli", 0.9, (-1.6, -0.8, 0.0), (0, 0, 0), s_kr, mats["gold"])
    import_ue_fbx("SM_Dwaraka_gold_shikhara_0", "KR_BackShikhara", 6.5, (3.2, 6.0, 0.0), (0, 0, -20), s_kr, mats["gold"])
    bpy.ops.mesh.primitive_torus_add(major_radius=1.55, minor_radius=0.035, location=(0.0, 0.35, 1.95), rotation=(math.radians(90), 0, 0))
    rg = link_only(bpy.context.active_object, s_kr)
    rg.data.materials.append(mats["chakra"])

    # 3. Bow / Astra Stage
    s_bw = stages["Stage_Bow_Astra"]
    import_ue_fbx("SM_krk_pandava_archer", "BW_Archer", 1.85, (-1.2, -0.6, 0.0), (0, 0, -25), s_bw, mats["gold"])
    import_ue_fbx("SM_krk_arrow_cluster", "BW_Arrows", 1.2, (0.6, 1.4, 1.45), (0, 0, -25), s_bw, mats["astra"])
    import_ue_fbx("SM_krk_kaurava_soldier", "BW_Target", 1.85, (2.2, 3.2, 0.0), (0, 0, 155), s_bw, mats["crimson"])
    import_ue_fbx("SM_krk_bhishma_chariot", "BW_BhishmaChariot", 2.9, (-3.6, 4.5, 0.0), (0, 0, 160), s_bw, mats["stone"])

    # 4. Palace / Hastinapur Stage
    s_pl = stages["Stage_Palace"]
    import_ue_fbx("SM_throne_hall", "PL_ThroneHall", 6.5, (0.0, 3.8, 0.0), (0, 0, 0), s_pl, mats["stone"])
    import_ue_fbx("SM_royal_throne", "PL_Throne", 2.0, (0.0, -0.8, 0.2), (0, 0, 0), s_pl, mats["gold"])
    import_ue_fbx("xfxoeigiy_LOD0_TIER2_000", "PL_GatePillarL", 4.5, (-5.2, 0.5, 0.0), (0, 0, 12), s_pl, mats["stone"])
    import_ue_fbx("mughalart", "PL_Arch", 4.8, (5.2, 0.5, 0.0), (0, 0, -20), s_pl, mats["gold"])
    import_ue_fbx("Urli", "PL_Urli", 0.9, (0.0, -2.2, 0.0), (0, 0, 0), s_pl, mats["gold"])

    # 5. Hermitage / Forest Stage
    s_hm = stages["Stage_Hermitage"]
    import_ue_fbx("tixjegefa_tier_2", "HM_TempleStones", 2.6, (-1.6, 0.5, 0.0), (0, 0, 25), s_hm, mats["stone"])
    import_ue_fbx("amalaka-spire-stone-optimized", "HM_TempleSpire", 3.8, (2.5, 1.5, 0.0), (0, 0, -15), s_hm, mats["stone"])
    import_ue_fbx("wdjkdjs_tier_2", "HM_FicusTree", 4.5, (-3.2, 2.2, 0.0), (0, 0, 0), s_hm, mats["foliage"])
    import_ue_fbx("SM_Vrindavan_banyan", "HM_Banyan", 5.0, (0.0, 4.2, 0.0), (0, 0, 0), s_hm, mats["foliage"])
    import_ue_fbx("plFhY_tier_2", "HM_MossyRock", 1.8, (1.8, -1.2, 0.0), (0, 0, 40), s_hm, mats["stone"])
    import_ue_fbx("uenpfeifa_tier_2", "HM_Campfire", 0.65, (0.0, -1.5, 0.0), (0, 0, 0), s_hm, mats["embers"])

    # 6. Dwaraka City Stage
    s_dw = stages["Stage_Dwaraka"]
    import_ue_fbx("SM_Dwaraka_gold_shikhara_0", "DW_Shikhara", 6.8, (0.0, -0.2, 0.0), (0, 0, 0), s_dw, mats["gold"])
    import_ue_fbx("SM_Dwaraka_palace_0", "DW_Palace", 7.0, (0.0, 5.2, 0.0), (0, 0, 0), s_dw, mats["stone"])
    import_ue_fbx("SM_Dwaraka_gopuram_0", "DW_Gopuram", 6.2, (-5.8, 1.0, 0.0), (0, 0, 20), s_dw, mats["stone"])
    import_ue_fbx("SM_SFA_ArmoryBuilding_001", "DW_Armory", 4.5, (5.8, 0.8, 0.0), (0, 0, -25), s_dw, mats["stone"])

    # 7. Combat / Elephant / Shalya / Hanuman Stage
    s_cm = stages["Stage_Combat"]
    import_ue_fbx("SM_krk_war_elephant", "CM_Elephant", 3.4, (2.2, 1.8, 0.0), (0, 0, -145), s_cm, mats["stone"])
    import_ue_fbx("SM_krk_war_drum_cart", "CM_DrumCart", 2.3, (-3.5, 2.0, 0.0), (0, 0, 30), s_cm, mats["gold"])
    import_ue_fbx("SM_krk_gada", "CM_Gada", 1.4, (0.4, -0.4, 0.8), (15, 25, 0), s_cm, mats["gold"], by_max_dim=True)
    if SHALYA_BLEND.exists():
        append_blend_hero(SHALYA_BLEND, "", "CM_ShalyaHero", 1.85, (-1.0, -0.5, 0.0), (0, 0, -15), s_cm)
    if HANUMAN_GLB.exists():
        import_glb_hero(HANUMAN_GLB, "CM_HanumanHero", 2.0, (0.2, -1.0, 0.0), (0, 0, 15), s_cm)

    with (LIB_DIR / "03_concepts.csv").open(encoding="utf-8-sig", newline="") as f:
        concepts = list(csv.DictReader(f))
    with (LIB_DIR / "08_concept_to_real_asset_map.csv").open(encoding="utf-8-sig", newline="") as f:
        con_map = {r["concept_id"]: r for r in csv.DictReader(f)}

    if args.limit > 0:
        concepts = concepts[: args.limit]

    stage_filter = {s.strip() for s in args.stages.split(",") if s.strip()} if args.stages else None

    rendered = 0
    skipped = 0
    for idx, c in enumerate(concepts, 1):
        cid = c["concept_id"]
        out_png = OUT_FRAMES / f"{cid}.png"
        m = con_map.get(cid, {})
        stage_name, target, base_dist = pick_stage_and_target(c, m)
        if stage_filter is not None:
            if stage_name not in stage_filter:
                skipped += 1
                continue
        elif out_png.exists() and out_png.stat().st_size > 10_000:
            skipped += 1
            continue
        set_stage_visibility(stages, stage_name)

        # Deterministic camera & lighting mood variation per unique concept
        seed_int = int(hashlib.md5(cid.encode("utf-8")).hexdigest()[:8], 16)
        rnd = random.Random(seed_int)

        lblob = (c.get("lighting_plan", "") + " " + c.get("story_purpose", "")).lower()
        if any(k in lblob for k in ("night", "moon", "nocturnal", "torch", "campfire")):
            mood = "NIGHT"
        elif any(k in lblob for k in ("storm", "lightning", "astra", "chakra", "clash", "impact")):
            mood = "STORM"
        elif stage_name == "Stage_Hermitage" or any(k in lblob for k in ("forest", "emerald", "mist", "hermitage", "dawn")):
            mood = "HERMITAGE"
        else:
            mood = "DAWN_SUNSET"
        apply_lighting_mood(mood, rmp, bg, sun, sun_o, fill, fill_o, rnd.uniform(-28.0, 28.0))

        cblob = (c.get("camera_plan", "") + " " + c.get("original_shot_description", "")).lower()
        if any(k in cblob for k in ("close", "mcu", "ecu", "portrait")):
            lens = rnd.uniform(44.0, 56.0)
            dist = base_dist * 0.72
            if stage_name == "Stage_Bow_Astra":
                target = Vector((-1.1, -0.5, 1.35))
            cam_z = target.z + rnd.uniform(-0.15, 0.25)
        elif any(k in cblob for k in ("low", "upward", "worm", "wheel")):
            lens = rnd.uniform(18.0, 24.0)
            dist = base_dist * 0.85
            cam_z = rnd.uniform(0.45, 0.95)
        elif any(k in cblob for k in ("wide", "establish", "aerial", "overhead")):
            lens = rnd.uniform(22.0, 28.0)
            dist = base_dist * 1.25
            cam_z = target.z + rnd.uniform(1.6, 3.2)
        else:
            lens = rnd.uniform(28.0, 38.0)
            dist = base_dist * rnd.uniform(0.85, 1.15)
            cam_z = target.z + rnd.uniform(-0.3, 0.8)

        azim_deg = rnd.uniform(-34.0, 34.0) if stage_name in ("Stage_Palace", "Stage_Dwaraka") else rnd.uniform(-48.0, 48.0)
        if stage_name == "Stage_Palace":
            dist = max(dist, 9.2)
        elif stage_name == "Stage_Dwaraka":
            dist = max(dist, 10.6)
        az_rad = math.radians(azim_deg - 90.0)  # face hero side from -Y hemisphere
        cam.location = Vector((
            target.x + dist * math.cos(az_rad),
            target.y + dist * math.sin(az_rad),
            cam_z,
        ))
        cam_data.lens = lens
        point_cam(cam, target)

        sc.render.filepath = str(out_png)
        bpy.ops.render.render(write_still=True)
        rendered += 1
        if rendered % 40 == 0 or idx == len(concepts):
            print(f"[{idx}/{len(concepts)}] rendered={rendered} skipped={skipped} last={cid} ({stage_name}/{mood})", flush=True)

    print(f"CONCEPT FRAMES DONE: rendered={rendered}, skipped={skipped}, total_target={len(concepts)} in {OUT_FRAMES}")


if __name__ == "__main__":
    main()
