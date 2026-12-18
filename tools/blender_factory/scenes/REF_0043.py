"""Bespoke Blender scene module for REF-0043: 3-Pass Multi-Layer Breakdown (Line / Flat Cel / Emerald Composite).

Matches work/contact_sheets/REF-0043_Df45MAqzNAj.jpg & manifest spec:
- True 3-tier horizontal stacked pass breakdown inside an orthographic 16:9 frame:
  - TOP STRIP (Z = +3.0): Parchment-grey rough pencil/ink line pass (contour outline shader).
  - MIDDLE STRIP (Z = 0.0): Flat unlit graphic cel color pass (icy-blue hair, cream/orange
    tunic with crimson mark, crimson-stained reaching hand, pastel-pink petal burst).
  - BOTTOM STRIP (Z = -3.0): Moody emerald-green forest composite pass with emerald rim
    lighting, dark cast shadows, and neon lime-yellow bioluminescent shard glow burst.
- Synchronized character + VFX animation across all 3 tiers:
  - Vertical emerald forest trunks backdrop with subtle camera/backdrop drift.
  - Angular pale-blue-haired figure (`arjuna_bare` + sculpted angular hair & tunic)
    turning head & raising crimson-stained hand, diagonal ink-slash crack tearing open,
    articulated crimson foreground hand lunging across frame, and 44 scattering shards/petals.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


def _make_unlit_cel_mat(name: str, color: tuple[float, float, float, float]) -> bpy.types.Material:
    """100% flat unlit graphic cel fill material."""
    return scene_kit.make_emissive_mat(name, color, strength=1.0)


def _make_pencil_line_mat(
    name: str,
    paper_col: tuple[float, float, float, float] = (0.64, 0.64, 0.62, 1.0),
    ink_col: tuple[float, float, float, float] = (0.08, 0.08, 0.09, 1.0),
    threshold: float = 0.42,
) -> bpy.types.Material:
    """Fresnel/LayerWeight contour pencil line material on parchment grey."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35

    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.interpolation = "CONSTANT"
    rmp.color_ramp.elements[0].position = 0.0
    rmp.color_ramp.elements[0].color = paper_col
    rmp.color_ramp.elements[1].position = threshold
    rmp.color_ramp.elements[1].color = ink_col

    nt.links.new(lw.outputs["Facing"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def _build_reaching_hand_mesh(name: str) -> bpy.types.Mesh:
    """Sculpt a dramatic angular stylized forearm & splayed five-fingered reaching hand."""
    bm = bmesh.new()

    # Forearm tapered bar extending along +X from 0 to 1.6
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        taper = 0.14 if v.co.x < 0 else 0.10
        v.co = Vector((0.8 + v.co.x * 0.85, v.co.y * 0.08, v.co.z * taper))

    # Palm wedge
    bm2 = bmesh.new()
    bmesh.ops.create_cube(bm2, size=1.0)
    for v in bm2.verts:
        v.co = Vector((-0.18 + v.co.x * 0.36, v.co.y * 0.08, v.co.z * 0.28))
    me_tmp = bpy.data.meshes.new("_tmp_palm")
    bm2.to_mesh(me_tmp)
    bm2.free()
    bm.from_mesh(me_tmp)
    bpy.data.meshes.remove(me_tmp)

    # Five splayed angular fingers reaching left (-X)
    finger_specs = [
        (-0.34, 0.16, 0.42, 22.0),   # thumb
        (-0.34, 0.11, 0.56, 8.0),    # index
        (-0.35, 0.03, 0.62, 1.0),    # middle
        (-0.34, -0.06, 0.56, -7.0),  # ring
        (-0.32, -0.14, 0.45, -16.0), # pinky
    ]
    for fx, fz, flen, ang_deg in finger_specs:
        ang = math.radians(ang_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        bm_f = bmesh.new()
        bmesh.ops.create_cube(bm_f, size=1.0)
        for v in bm_f.verts:
            lx = (v.co.x - 0.5) * flen
            tip = 0.45 if v.co.x < 0 else 1.0
            lz = v.co.z * 0.042 * tip
            ly = v.co.y * 0.048 * tip
            rx = lx * ca - lz * sa
            rz = lx * sa + lz * ca
            v.co = Vector((fx + rx, ly, fz + rz))
        me_f = bpy.data.meshes.new("_tmp_finger")
        bm_f.to_mesh(me_f)
        bm_f.free()
        bm.from_mesh(me_f)
        bpy.data.meshes.remove(me_f)

    bm.normal_update()
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def _build_shard_mesh(name: str) -> bpy.types.Mesh:
    """Create an angular diamond petal/shard plane for burst particles."""
    bm = bmesh.new()
    v0 = bm.verts.new((-0.14, 0.0, 0.0))
    v1 = bm.verts.new((0.02, 0.0, 0.07))
    v2 = bm.verts.new((0.18, 0.0, 0.0))
    v3 = bm.verts.new((0.0, 0.0, -0.06))
    bm.faces.new((v0, v1, v2, v3))
    bm.normal_update()
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def _build_tier_diorama(
    tier_idx: int,
    tier_z: float,
    frames: int,
    mats: dict[str, bpy.types.Material],
    hand_mesh: bpy.types.Mesh,
    shard_mesh: bpy.types.Mesh,
    coll: bpy.types.Collection,
) -> None:
    """Build one complete synchronized horizontal breakdown strip at Z = tier_z."""
    root = bpy.data.objects.new(f"Tier_{tier_idx}_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = (0.0, 0.0, tier_z)

    is_line = tier_idx == 0
    is_flat = tier_idx == 1

    # Strip backdrop plane (height 2.75m, width 17.5m)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 3.2, 0.0), rotation=(math.radians(90.0), 0.0, 0.0))
    bg = bpy.context.active_object
    bg.name = f"Tier_{tier_idx}_Backdrop"
    bg.scale = (17.5, 2.78, 1.0)
    bg.data.materials.append(mats["bg_line"] if is_line else (mats["bg_flat"] if is_flat else mats["bg_comp"]))
    scene_kit.link_to(bg, coll)
    bg.parent = root

    # Vertical forest tree trunks with subtle horizontal drift
    trunk_root = bpy.data.objects.new(f"Tier_{tier_idx}_Trunks", None)
    bpy.context.scene.collection.objects.link(trunk_root)
    scene_kit.link_to(trunk_root, coll)
    trunk_root.parent = root
    scene_kit.key_transform(trunk_root, 1, frames, loc_start=(0.25, 0.0, 0.0), loc_end=(-0.35, 0.0, 0.0))

    rng_t = random.Random(4300)
    for k in range(14):
        tx = -7.6 + k * 1.18 + rng_t.uniform(-0.22, 0.22)
        ty = rng_t.uniform(1.1, 2.7)
        tw = rng_t.uniform(0.24, 0.52)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(tx, ty, 0.0))
        tr = bpy.context.active_object
        tr.name = f"Tier_{tier_idx}_Trunk_{k:02d}"
        tr.scale = (tw, 0.25, 2.75)
        tr.rotation_euler = Euler((0.0, math.radians(rng_t.uniform(-2.5, 2.5)), 0.0), "XYZ")
        tr.data.materials.append(mats["trunk_line"] if is_line else (mats["trunk_flat"] if is_flat else mats["trunk_comp"]))
        scene_kit.link_to(tr, coll)
        tr.parent = trunk_root

    # Pale-blue-haired character on left-center turning head & lifting crimson hand
    char_root = bpy.data.objects.new(f"Tier_{tier_idx}_Character", None)
    bpy.context.scene.collection.objects.link(char_root)
    scene_kit.link_to(char_root, coll)
    char_root.parent = root
    char_root.location = (-4.4, 0.55, -1.25)
    scene_kit.key_transform(
        char_root,
        1,
        frames,
        loc_start=(-4.55, 0.55, -1.25),
        loc_end=(-4.20, 0.55, -1.18),
        rot_start_deg=(0.0, 0.0, -18.0),
        rot_end_deg=(0.0, 0.0, 14.0),
    )

    body_mat = mats["ink_line"] if is_line else (mats["tunic_flat"] if is_flat else mats["tunic_comp"])
    hero = scene_kit.import_hero(
        "arjuna_bare",
        f"Tier_{tier_idx}_Figure",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 15.0),
        target_height=2.35,
        ground=True,
        mat=body_mat,
        coll=coll,
    )
    if hero:
        hero.parent = char_root

    # Stylized angular pale-blue bob hair silhouette cap + raised crimson hand
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.42, location=(0.0, -0.04, 2.12))
    hair = bpy.context.active_object
    hair.name = f"Tier_{tier_idx}_AngularHair"
    hair.scale = (1.18, 0.92, 0.88)
    hair.data.materials.append(mats["ink_line"] if is_line else (mats["hair_flat"] if is_flat else mats["hair_comp"]))
    scene_kit.link_to(hair, coll)
    hair.parent = char_root

    # Raised crimson-stained left hand beside character face
    raised_hand = bpy.data.objects.new(f"Tier_{tier_idx}_RaisedHand", hand_mesh)
    bpy.context.scene.collection.objects.link(raised_hand)
    scene_kit.link_to(raised_hand, coll)
    raised_hand.parent = char_root
    raised_hand.scale = (0.55, 0.55, 0.55)
    raised_hand.data.materials.append(mats["ink_line"] if is_line else (mats["red_flat"] if is_flat else mats["red_comp"]))
    scene_kit.key_transform(
        raised_hand,
        1,
        frames,
        loc_start=(-0.62, -0.25, 1.55),
        loc_end=(-0.48, -0.25, 1.98),
        rot_start_deg=(0.0, -65.0, 0.0),
        rot_end_deg=(0.0, -82.0, 0.0),
    )

    # Diagonal black ink-slash crack tearing across center-right
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.6, 0.45, 0.05))
    crack = bpy.context.active_object
    crack.name = f"Tier_{tier_idx}_InkCrack"
    crack.rotation_euler = Euler((0.0, math.radians(-38.0), 0.0), "XYZ")
    crack.data.materials.append(mats["ink_line"] if is_line else mats["ink_solid"])
    scene_kit.link_to(crack, coll)
    crack.parent = root
    for f_norm, sc_x, sc_z in ((0.0, 0.2, 0.02), (0.35, 3.6, 0.16), (0.75, 4.8, 0.22), (1.0, 4.2, 0.18)):
        f = max(1, min(frames, 1 + round(f_norm * (frames - 1))))
        crack.scale = (sc_x, 0.05, sc_z)
        crack.keyframe_insert("scale", frame=f)

    # Foreground crimson-stained reaching hand lunging inward from right
    lunge_hand = bpy.data.objects.new(f"Tier_{tier_idx}_LungeHand", hand_mesh)
    bpy.context.scene.collection.objects.link(lunge_hand)
    scene_kit.link_to(lunge_hand, coll)
    lunge_hand.parent = root
    lunge_hand.scale = (2.1, 1.0, 2.1)
    lunge_hand.data.materials.append(mats["ink_line"] if is_line else (mats["red_flat"] if is_flat else mats["red_comp_dark"]))
    for f_norm, hx, hz, rz in (
        (0.00, 7.2, -0.35, -8.0),
        (0.32, 3.4, -0.15, -4.0),
        (0.68, 0.9, 0.05, 2.0),
        (1.00, 1.4, -0.05, -2.0),
    ):
        f = max(1, min(frames, 1 + round(f_norm * (frames - 1))))
        lunge_hand.location = (hx, -0.65, hz)
        lunge_hand.rotation_euler = Euler((0.0, math.radians(rz), 0.0), "XYZ")
        lunge_hand.keyframe_insert("location", frame=f)
        lunge_hand.keyframe_insert("rotation_euler", frame=f)

    # Explosive burst of 44 scattering shards / petals (pencil -> pastel pink -> neon lime glow)
    rng_s = random.Random(4311)
    shard_mat = mats["ink_line"] if is_line else (mats["petal_flat"] if is_flat else mats["shard_glow"])
    for s_idx in range(44):
        sh = bpy.data.objects.new(f"Tier_{tier_idx}_Shard_{s_idx:02d}", shard_mesh)
        bpy.context.scene.collection.objects.link(sh)
        scene_kit.link_to(sh, coll)
        sh.parent = root
        sh.data.materials.append(shard_mat)

        ang = rng_s.uniform(-0.95, 0.95)
        spd = rng_s.uniform(1.8, 6.2)
        p_start = Vector((0.35 + rng_s.uniform(-0.3, 0.3), -0.42, -0.10 + rng_s.uniform(-0.25, 0.25)))
        p_end = Vector((
            p_start.x + math.cos(ang) * spd,
            -0.42,
            max(-1.22, min(1.22, p_start.y * 0.0 + p_start.z + math.sin(ang) * spd * 0.42)),
        ))
        sc = rng_s.uniform(0.55, 1.75)
        sh.rotation_euler = Euler((0.0, rng_s.uniform(-1.2, 1.2), 0.0), "XYZ")
        sh.location = p_start
        sh.scale = (0.08, 0.08, 0.08)
        f_burst0 = max(1, round(frames * 0.26))
        sh.keyframe_insert("location", frame=1)
        sh.keyframe_insert("scale", frame=1)
        sh.keyframe_insert("location", frame=f_burst0)
        sh.keyframe_insert("scale", frame=f_burst0)

        sh.location = p_end
        sh.scale = (sc, sc, sc)
        sh.keyframe_insert("location", frame=frames)
        sh.keyframe_insert("scale", frame=frames)

    # Bottom tier only: emerald rim lights & lime-yellow glow point light for real composited lighting
    if tier_idx == 2:
        scene_kit.add_point_light(
            "Tier2_LimeShard_Glow",
            loc=(2.2, -1.6, tier_z + 0.1),
            energy=680.0,
            color=(0.76, 1.0, 0.24),
            radius=0.8,
            coll=coll,
        )
        scene_kit.add_area_light(
            "Tier2_Emerald_Rim",
            loc=(-4.2, -2.5, tier_z + 1.2),
            target=(-3.8, 0.5, tier_z),
            energy=420.0,
            size=2.4,
            color=(0.24, 0.96, 0.55),
            coll=coll,
        )


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.10

    col_stage = scene_kit.make_collection("REF0043_ThreePassStack")
    col_lit = scene_kit.make_collection("REF0043_OrthoCamLights")

    scene_kit.setup_world_sky(
        horizon_col=(0.015, 0.035, 0.025, 1.0),
        mid_col=(0.010, 0.022, 0.018, 1.0),
        zenith_col=(0.006, 0.012, 0.010, 1.0),
        strength=0.15,
    )

    mats = {
        "bg_line": _make_unlit_cel_mat("Mat_Line_ParchmentBG", (0.62, 0.62, 0.60, 1.0)),
        "trunk_line": _make_pencil_line_mat("Mat_Line_Trunk", (0.56, 0.56, 0.54, 1.0), (0.14, 0.14, 0.15, 1.0), 0.38),
        "ink_line": _make_pencil_line_mat("Mat_Line_Figure", (0.68, 0.68, 0.66, 1.0), (0.06, 0.06, 0.07, 1.0), 0.44),
        "bg_flat": _make_unlit_cel_mat("Mat_Flat_ForestBG", (0.02, 0.08, 0.06, 1.0)),
        "trunk_flat": _make_unlit_cel_mat("Mat_Flat_Trunk", (0.012, 0.038, 0.028, 1.0)),
        "hair_flat": _make_unlit_cel_mat("Mat_Flat_IceHair", (0.76, 0.90, 0.98, 1.0)),
        "tunic_flat": _make_unlit_cel_mat("Mat_Flat_Tunic", (0.94, 0.68, 0.22, 1.0)),
        "red_flat": _make_unlit_cel_mat("Mat_Flat_CrimsonHand", (0.86, 0.08, 0.06, 1.0)),
        "petal_flat": _make_unlit_cel_mat("Mat_Flat_PinkPetals", (0.94, 0.66, 0.76, 1.0)),
        "ink_solid": _make_unlit_cel_mat("Mat_Solid_InkCrack", (0.015, 0.015, 0.018, 1.0)),
        "bg_comp": scene_kit.make_painterly_mat("Mat_Comp_EmeraldBG", (0.01, 0.04, 0.025, 1.0), (0.025, 0.10, 0.06, 1.0), (0.06, 0.22, 0.12, 1.0), roughness=0.72),
        "trunk_comp": scene_kit.make_painterly_mat("Mat_Comp_EmeraldTrunk", (0.008, 0.025, 0.015, 1.0), (0.02, 0.075, 0.045, 1.0), (0.08, 0.24, 0.14, 1.0), roughness=0.55),
        "hair_comp": scene_kit.make_painterly_mat("Mat_Comp_Hair", (0.18, 0.34, 0.32, 1.0), (0.42, 0.68, 0.62, 1.0), (0.72, 0.95, 0.88, 1.0), roughness=0.45),
        "tunic_comp": scene_kit.make_painterly_mat("Mat_Comp_Tunic", (0.16, 0.22, 0.14, 1.0), (0.48, 0.42, 0.18, 1.0), (0.78, 0.65, 0.28, 1.0), roughness=0.48),
        "red_comp": scene_kit.make_painterly_mat("Mat_Comp_RedHand", (0.18, 0.02, 0.02, 1.0), (0.58, 0.06, 0.05, 1.0), (0.88, 0.16, 0.10, 1.0), roughness=0.42),
        "red_comp_dark": scene_kit.make_painterly_mat("Mat_Comp_DarkShadowHand", (0.02, 0.01, 0.01, 1.0), (0.12, 0.02, 0.02, 1.0), (0.38, 0.04, 0.04, 1.0), roughness=0.48),
        "shard_glow": scene_kit.make_emissive_mat("Mat_Comp_NeonLimeShards", (0.78, 1.0, 0.24, 1.0), strength=14.0),
    }

    hand_mesh = _build_reaching_hand_mesh("Stylized_ReachingHand_Mesh")
    shard_mesh = _build_shard_mesh("Stylized_PetalShard_Mesh")

    # Build the 3 stacked horizontal pass tiers (Top: Line, Middle: Flat Color, Bottom: Emerald Composite)
    for tier_idx, tier_z in ((0, 3.0), (1, 0.0), (2, -3.0)):
        _build_tier_diorama(tier_idx, tier_z, frames, mats, hand_mesh, shard_mesh, col_stage)

    # Crisp black matte filmstrip divider bars between tiers
    mat_bar = _make_unlit_cel_mat("Mat_Strip_Divider", (0.005, 0.005, 0.005, 1.0))
    for bar_z in (1.50, -1.50, 4.45, -4.45):
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, -3.0, bar_z), rotation=(math.radians(90.0), 0.0, 0.0))
        bar = bpy.context.active_object
        bar.name = f"Strip_Divider_{bar_z:+.2f}"
        bar.scale = (18.0, 0.22, 1.0)
        bar.data.materials.append(mat_bar)
        scene_kit.link_to(bar, col_stage)

    # Orthographic camera locked square onto the 3-tier breakdown stack
    cam_data = bpy.data.cameras.new("Cam_Ortho_REF0043")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 16.0
    cam_data.clip_end = 100.0
    cam = bpy.data.objects.new("Cam_Ortho_REF0043", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    cam.location = (0.0, -10.0, 0.0)
    cam.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.25, -10.0, 0.0)
    cam.keyframe_insert("location", frame=frames)

    return max(1, round(frames * 0.72))
