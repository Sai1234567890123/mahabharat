"""Build 4-Shot Style-Bible Concept Demo in Blender 5.2 using REAL Local Assets (Zero Cubes).

Loads:
  - Real Rigged Krishna (`krishna_v27_clean.blend`)
  - Real Rigged Hastinapur Horse (`hst_white_horse_rig.blend` / `.glb`)
  - Real Exported UE5.9 Quixel Megascans (`tixjegefa_tier_2`, `xfxoeigiy_LOD0_TIER2_000`, `selvF_tier_2`, `uenpfeifa_tier_2`)
  - Real Exported Fab Ruins & Urli (`amalaka-spire-stone-optimized`, `Urli`, `BowArrow`)
  - Real Exported Kurukshetra Hero (`SM_krk_arjuna_chariot`, `SM_krk_bhishma_chariot`, `SM_krk_horse_team`,
    `SM_krk_conch`, `SM_krk_great_bow`, `SM_krk_ape_banner`, `SM_krk_arrow_cluster`, `SM_krk_pandava_archer`)

Usage:
  & "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b --python-exit-code 1 --python studio/tools/blender/real_asset_style_demo.py -- --mode keyframes
  & "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b --python-exit-code 1 --python studio/tools/blender/real_asset_style_demo.py -- --mode full
"""

from __future__ import annotations

import argparse
import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Vector

FPS = 24
TOTAL_FRAMES = 384
UE_MESH_DIR = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\work\real_assets\ue_meshes")
KRISHNA_BLEND = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\work\agent1_v26\krishna_v27_clean.blend")
HST_HORSE_BLEND = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat-studio-work\studio\assets\hastinapur\hst_white_horse_rig.blend")

SHOT_RANGES = [
    ("S01_Establish", 1, 96, "CAM_S01_Establish"),
    ("S02_Chariot", 97, 192, "CAM_S02_Chariot"),
    ("S03_Chakra", 193, 288, "CAM_S03_Chakra"),
    ("S04_Astra", 289, 384, "CAM_S04_Astra"),
]


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["keyframes", "full"], default="keyframes")
    ap.add_argument("--samples", type=int, default=16)
    return ap.parse_args(argv)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_coll(name: str) -> bpy.types.Collection:
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def link_obj(obj: bpy.types.Object, coll: bpy.types.Collection) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def make_painterly_mat(name: str, dark_c, mid_c, bright_c, rough=0.6, metal=0.0, bump=0.25, em_c=None, em_s=0.0):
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
    """Import real UE5 StaticMesh FBX, ground base at Z=0, normalize height or max_dim, parent under root."""
    path = UE_MESH_DIR / f"{fbx_name}.fbx"
    if not path.exists():
        print(f"WARN missing FBX: {path}")
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(path), automatic_bone_orientation=True)
    imported = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in imported if o.type == "MESH"]
    if not meshes:
        return None

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
    root = link_obj(bpy.context.active_object, coll)
    root.name = label

    for o in imported:
        link_obj(o, coll)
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


def append_krishna(loc: tuple[float, float, float], rot_deg: tuple[float, float, float], coll: bpy.types.Collection) -> bpy.types.Object | None:
    """Append real Krishna v27 rigged model preserving textures/materials."""
    if not KRISHNA_BLEND.exists():
        print(f"WARN missing Krishna blend: {KRISHNA_BLEND}")
        return None
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(str(KRISHNA_BLEND), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("KRISHNA_")]
    appended = [o for o in bpy.data.objects if o not in before]
    rig = next((o for o in appended if o.type == "ARMATURE"), None)
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
    root = link_obj(bpy.context.active_object, coll)
    root.name = "Krishna_V27_Hero"
    for o in appended:
        link_obj(o, coll)
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    meshes = [o for o in appended if o.type == "MESH" and o.visible_get()]
    if meshes:
        pts = [o.matrix_world @ Vector(b) for o in meshes for b in o.bound_box]
        min_z = min(p.z for p in pts)
        max_z = max(p.z for p in pts)
        scale_f = 1.85 / max(0.1, max_z - min_z)
        root.scale = (scale_f, scale_f, scale_f)
        root.location = (loc[0], loc[1], loc[2] - min_z * scale_f)
    else:
        root.location = loc
    root.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    if rig and rig.type == "ARMATURE":
        # Raise arms slightly if pose bones exist
        for bname, ang in (("upper_arm_fk.L", -40), ("upper_arm_fk.R", 40)):
            if bname in rig.pose.bones:
                pb = rig.pose.bones[bname]
                pb.rotation_mode = "XYZ"
                pb.rotation_euler = (math.radians(-110), 0, math.radians(ang))
    return root


def setup_world_and_lighting(coll: bpy.types.Collection) -> None:
    sc = bpy.context.scene
    w = bpy.data.worlds.new("KurukshetraWorld")
    sc.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.4
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.02
    rmp.color_ramp.elements[0].color = (0.95, 0.44, 0.15, 1.0)
    rmp.color_ramp.elements.new(0.18).color = (0.62, 0.34, 0.22, 1.0)
    rmp.color_ramp.elements[-1].position = 0.55
    rmp.color_ramp.elements[-1].color = (0.04, 0.08, 0.18, 1.0)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sun = bpy.data.lights.new("Sun_SunsetKey", "SUN")
    sun.energy = 6.5
    sun.angle = math.radians(2.2)
    sun.color = (1.0, 0.70, 0.38)
    s_obj = link_obj(bpy.data.objects.new("Sun_SunsetKey", sun), coll)
    s_obj.rotation_euler = (math.radians(74), math.radians(10), math.radians(155))

    fill = bpy.data.lights.new("Sun_CoolFill", "SUN")
    fill.energy = 1.7
    fill.angle = math.radians(20.0)
    fill.color = (0.34, 0.58, 0.96)
    f_obj = link_obj(bpy.data.objects.new("Sun_CoolFill", fill), coll)
    f_obj.rotation_euler = (math.radians(50), 0.0, math.radians(-30))

    # Subtle Volumetric Mist
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 12.0, 2.2))
    fog = link_obj(bpy.context.active_object, coll)
    fog.name = "Kurukshetra_MistVolume"
    fog.scale = (90.0, 120.0, 5.2)
    vm = bpy.data.materials.new("Mat_MistVol")
    vnt = vm.node_tree
    vnt.nodes.clear()
    vo = vnt.nodes.new("ShaderNodeOutputMaterial")
    pv = vnt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (0.95, 0.74, 0.50, 1.0)
    pv.inputs["Density"].default_value = 0.009
    pv.inputs["Anisotropy"].default_value = 0.55
    vnt.links.new(pv.outputs["Volume"], vo.inputs["Volume"])
    fog.data.materials.append(vm)


def build_ground_and_sky_sun(coll: bpy.types.Collection, earth_mat, sun_mat) -> None:
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=64, size=150.0, location=(0.0, 12.0, 0.0))
    g = link_obj(bpy.context.active_object, coll)
    g.name = "Kurukshetra_Terrain"
    bm = bmesh.new()
    bm.from_mesh(g.data)
    rnd = random.Random(7)
    for v in bm.verts:
        if abs(v.co.x) > 8.0:
            v.co.z += 0.35 * math.sin(v.co.x * 0.14) * math.cos(v.co.y * 0.11) + rnd.uniform(-0.04, 0.05)
    bm.to_mesh(g.data)
    bm.free()
    g.data.materials.append(earth_mat)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=6.0, location=(22.0, 95.0, 16.0))
    sd = link_obj(bpy.context.active_object, coll)
    sd.name = "Horizon_SunDisc"
    sd.data.materials.append(sun_mat)


def point_cam(cam: bpy.types.Object, target: Vector) -> None:
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()


def build_cameras(coll: bpy.types.Collection) -> None:
    sc = bpy.context.scene
    specs = [
        ("CAM_S01_Establish", 32.0, ((1, (-5.2, -24.0, 3.4), (0.0, -8.0, 2.0)), (96, (0.0, -14.5, 2.1), (0.0, -6.0, 2.4)))),
        ("CAM_S02_Chariot", 20.0, ((97, (-4.2, -9.0, 0.85), (0.0, -10.0, 1.5)), (152, (-4.4, 3.8, 0.85), (0.0, 2.5, 1.6)), (192, (-4.8, 8.2, 0.72), (0.0, 5.2, 2.2)))),
        ("CAM_S03_Chakra", 34.0, ((193, (1.2, 13.5, 1.25), (0.0, 18.0, 1.75)), (245, (0.3, 12.0, 1.45), (0.0, 18.0, 1.95)), (288, (-1.2, 9.5, 1.55), (0.0, 18.0, 2.1)))),
        ("CAM_S04_Astra", 42.0, ((289, (1.4, 28.2, 1.55), (-1.4, 32.2, 1.50)), (336, (0.8, 29.5, 1.50), (-1.2, 32.3, 1.50)), (348, (1.2, 33.5, 2.1), (2.5, 44.5, 1.65)), (384, (2.4, 31.0, 2.6), (2.5, 44.5, 1.65)))),
    ]
    cams = {}
    sc.timeline_markers.clear()
    for name, lens, keys in specs:
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_end = 500.0
        c = link_obj(bpy.data.objects.new(name, cd), coll)
        for f_i, loc, tgt in keys:
            c.location = Vector(loc)
            point_cam(c, Vector(tgt))
            c.keyframe_insert("location", frame=f_i)
            c.keyframe_insert("rotation_euler", frame=f_i)
        cams[name] = c
    for label, f0, _, cname in SHOT_RANGES:
        sc.timeline_markers.new(label, frame=f0).camera = cams[cname]
    sc.camera = cams["CAM_S01_Establish"]


def setup_compositor() -> None:
    sc = bpy.context.scene
    ng = bpy.data.node_groups.new("Kurukshetra_RealComp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    sc.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")
    gl = ng.nodes.new("CompositorNodeGlare")
    try:
        gl.inputs["Type"].default_value = "Bloom"
    except Exception:
        pass
    if "Threshold" in gl.inputs:
        gl.inputs["Threshold"].default_value = 1.2
    if "Strength" in gl.inputs:
        gl.inputs["Strength"].default_value = 0.55

    inv = ng.nodes.new("CompositorNodeInvert")
    inv.inputs["Invert Color"].default_value = True
    for f_i, val in ((1, 0.0), (347, 0.0), (348, 1.0), (349, 1.0), (350, 0.0), (TOTAL_FRAMES, 0.0)):
        inv.inputs["Factor"].default_value = val
        inv.inputs["Factor"].keyframe_insert("default_value", frame=f_i)
    if ng.animation_data and ng.animation_data.action:
        act = ng.animation_data.action
        fcurves = getattr(act, "fcurves", None) or [fc for lay in getattr(act, "layers", []) for st in lay.strips for bg in getattr(st, "channelbags", []) for fc in bg.fcurves]
        for fc in fcurves or []:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"

    out = ng.nodes.new("NodeGroupOutput")
    ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
    ng.links.new(gl.outputs["Image"], inv.inputs["Color"])
    ng.links.new(inv.outputs["Color"], out.inputs["Image"])


def main() -> None:
    args = parse_args()
    out_dir = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\work\real_demo_concept")
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    clear_scene()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.fps = FPS
    sc.frame_start = 1
    sc.frame_end = TOTAL_FRAMES
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = args.samples
    sc.view_settings.view_transform = "AgX" if "AgX" in [e.identifier for e in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    sc.view_settings.exposure = -0.35

    env_coll = get_coll("01_Real_Quixel_Fab_Env")
    hero_coll = get_coll("02_Real_Kurukshetra_Heroes")
    cam_coll = get_coll("03_Cameras_Lights")

    mats = {
        "earth": make_painterly_mat("Mat_Earth", (0.14, 0.08, 0.04, 1), (0.30, 0.18, 0.09, 1), (0.50, 0.32, 0.16, 1), rough=0.88, bump=0.45),
        "stone": make_painterly_mat("Mat_MegascansStone", (0.14, 0.12, 0.10, 1), (0.30, 0.25, 0.20, 1), (0.48, 0.39, 0.30, 1), rough=0.82, bump=0.35),
        "gold": make_painterly_mat("Mat_HeroGold", (0.35, 0.22, 0.06, 1), (0.78, 0.54, 0.14, 1), (1.0, 0.80, 0.30, 1), rough=0.36, metal=0.85, bump=0.18),
        "ivory": make_painterly_mat("Mat_Warhorse", (0.38, 0.35, 0.32, 1), (0.75, 0.70, 0.62, 1), (0.94, 0.88, 0.78, 1), rough=0.52),
        "crimson": make_painterly_mat("Mat_BannerCrimson", (0.24, 0.03, 0.03, 1), (0.62, 0.08, 0.06, 1), (0.85, 0.16, 0.10, 1), rough=0.60),
        "sun_glow": make_emissive("Mat_Sun", (1.0, 0.68, 0.26, 1.0), 8.0),
        "chakra_glow": make_emissive("Mat_Chakra", (1.0, 0.72, 0.18, 1.0), 7.5),
        "astra_glow": make_emissive("Mat_AstraFire", (1.0, 0.42, 0.05, 1.0), 12.0),
    }

    setup_world_and_lighting(cam_coll)
    build_ground_and_sky_sun(env_coll, mats["earth"], mats["sun_glow"])

    # SHOT S01: Real Quixel Megascans + Fab Ruins & Golden Urli
    import_ue_fbx("xfxoeigiy_LOD0_TIER2_000", "Real_MS_GatePillar_L", 4.4, (-3.6, -12.0, 0.0), (0, 0, 12), env_coll, mats["stone"])
    import_ue_fbx("selvF_tier_2", "Real_MS_StonePillar_R", 4.2, (3.6, -12.0, 0.0), (0, 0, -18), env_coll, mats["stone"])
    import_ue_fbx("tixjegefa_tier_2", "Real_MS_TempleStones", 2.2, (-1.8, -8.5, 0.0), (0, 0, 28), env_coll, mats["stone"])
    import_ue_fbx("amalaka-spire-stone-optimized", "Real_Fab_TempleAmalaka", 3.6, (4.8, -6.5, 0.0), (0, 0, -10), env_coll, mats["stone"])
    import_ue_fbx("Urli", "Real_Fab_GoldenUrli", 0.95, (0.0, -10.5, 0.0), (0, 0, 0), env_coll, mats["gold"])
    import_ue_fbx("uenpfeifa_tier_2", "Real_MS_Campfire", 0.65, (1.4, -10.2, 0.0), (0, 0, 0), env_coll)

    # SHOT S02: Real Kurukshetra Hero Arjuna Chariot + Horse Team seated seamlessly on yoke
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.0, -12.0, 0.0))
    chariot_root = link_obj(bpy.context.active_object, hero_coll)
    chariot_root.name = "Real_Chariot_SurgeRoot"
    ch = import_ue_fbx("SM_krk_arjuna_chariot", "Real_KRK_ArjunaChariot", 3.1, (0.0, 0.0, 0.0), (0, 0, 180), hero_coll, mats["gold"])
    ht = import_ue_fbx("SM_krk_horse_team", "Real_KRK_HorseTeam", 2.15, (0.0, 2.55, 0.0), (0, 0, 0), hero_coll, mats["ivory"])
    bn = import_ue_fbx("SM_krk_ape_banner", "Real_KRK_ApeBanner", 2.2, (0.0, -1.1, 0.0), (0, 0, 180), hero_coll, mats["crimson"])
    for part in (ch, ht, bn):
        if part:
            part.parent = chariot_root

    # Hide S02 Chariot in S01, animate forward surge + rear-up in S02 (frames 97-192)
    for o in [chariot_root] + list(chariot_root.children_recursive):
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=1)
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=96)
    chariot_root.location = (0.0, -12.0, 0.0)
    chariot_root.rotation_euler = (0, 0, 0)
    chariot_root.keyframe_insert("location", frame=97)
    chariot_root.keyframe_insert("rotation_euler", frame=97)
    chariot_root.location = (0.0, 2.5, 0.0)
    chariot_root.rotation_euler = (math.radians(-2), 0, 0)
    chariot_root.keyframe_insert("location", frame=152)
    chariot_root.keyframe_insert("rotation_euler", frame=152)
    chariot_root.location = (0.0, 5.2, 0.35)
    chariot_root.rotation_euler = (math.radians(16), 0, 0)
    chariot_root.keyframe_insert("location", frame=180)
    chariot_root.keyframe_insert("rotation_euler", frame=180)

    # SHOT S03: Real Krishna V27 Rigged Hero + Conch + Spinning Golden Chakra Mandala (193-288)
    append_krishna((0.0, 18.0, 0.0), (0, 0, 0), hero_coll)
    import_ue_fbx("SM_krk_conch", "Real_KRK_Conch", 0.28, (0.28, 17.75, 1.42), (15, 0, -25), hero_coll, mats["ivory"], by_max_dim=True)
    rings = []
    for i, rad in enumerate((1.25, 1.75, 2.30)):
        bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=0.03, location=(0.0, 18.3, 2.1), rotation=(math.radians(90), 0, 0))
        rg = link_obj(bpy.context.active_object, hero_coll)
        rg.name = f"Chakra_Mandala_{i}"
        rg.data.materials.append(mats["chakra_glow"])
        rg.scale = (0.25, 0.25, 0.25)
        rg.keyframe_insert("scale", frame=193)
        rg.scale = (1.1 + i * 0.12, 1.1 + i * 0.12, 1.1 + i * 0.12)
        rg.rotation_euler = (math.radians(90), math.radians(360 * (1 if i % 2 == 0 else -1)), 0)
        rg.keyframe_insert("scale", frame=288)
        rg.keyframe_insert("rotation_euler", frame=288)
        rings.append(rg)

    # SHOT S04: Real Pandava Archer (already sculpted holding Great Bow!) + Arrow Cluster + Shockwave (289-384)
    import_ue_fbx("SM_krk_pandava_archer", "Real_KRK_PandavaArcher", 1.85, (-1.8, 32.0, 0.0), (0, 0, -18), hero_coll, mats["gold"])
    arrows = import_ue_fbx("SM_krk_arrow_cluster", "Real_KRK_AstraArrows", 0.9, (-1.0, 32.6, 1.48), (0, 0, -18), hero_coll, mats["astra_glow"])
    if arrows:
        arrows.location = (-1.0, 32.6, 1.48)
        arrows.keyframe_insert("location", frame=289)
        arrows.location = (-0.9, 32.7, 1.48)
        arrows.keyframe_insert("location", frame=336)
        arrows.location = (2.5, 44.5, 1.65)
        arrows.keyframe_insert("location", frame=348)
        if arrows.animation_data and arrows.animation_data.action:
            act = arrows.animation_data.action
            fcs = getattr(act, "fcurves", None) or [fc for lay in getattr(act, "layers", []) for st in lay.strips for bg in getattr(st, "channelbags", []) for fc in bg.fcurves]
            for fc in fcs or []:
                for kp in fc.keyframe_points:
                    if 289 <= kp.co.x <= 336:
                        kp.interpolation = "CONSTANT"

    import_ue_fbx("SM_krk_kaurava_soldier", "Real_KRK_KauravaTarget", 1.85, (2.5, 45.0, 0.0), (0, 0, 180), hero_coll, mats["crimson"])
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.10, location=(2.5, 44.5, 1.65), rotation=(math.radians(90), 0, 0))
    wave = link_obj(bpy.context.active_object, hero_coll)
    wave.name = "S04_AstraShockwave"
    wave.data.materials.append(mats["astra_glow"])
    wave.scale = (0.01, 0.01, 0.01)
    wave.keyframe_insert("scale", frame=346)
    wave.scale = (1.4, 1.4, 1.4)
    wave.keyframe_insert("scale", frame=348)
    wave.scale = (7.5, 7.5, 7.5)
    wave.keyframe_insert("scale", frame=376)

    build_cameras(cam_coll)
    setup_compositor()

    blend_path = out_dir / "kurukshetra_real_assets_demo.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    render_frames = [48, 140, 174, 245, 325, 348, 360] if args.mode == "keyframes" else list(range(1, TOTAL_FRAMES + 1))
    for idx_f, f_i in enumerate(render_frames, 1):
        sc.frame_set(f_i)
        for _, f0, f1, cname in SHOT_RANGES:
            if f0 <= f_i <= f1:
                sc.camera = bpy.data.objects[cname]
                break
        sc.render.filepath = str(frames_dir / f"f_{f_i:04d}.png")
        bpy.ops.render.render(write_still=True)
        if idx_f % 48 == 0 or idx_f == len(render_frames):
            print(f"Rendered {idx_f}/{len(render_frames)} frames (f_{f_i:04d})", flush=True)

    print(f"REAL-ASSET DEMO COMPLETE -> {blend_path}")


if __name__ == "__main__":
    main()
