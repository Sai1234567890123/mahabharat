"""Bespoke scene module for REF-0031: Crimson Inferno Entity, Scorched Ash Foot Macro & Fire Vortex POV.

Matches REF-0031_DfSa6WFzkjo.jpg & manifest spec:
- F1: Towering horned fire entity engulfed in monochromatic blood-crimson smoke with
  piercing white-gold pinhole eyes looming from a low intimidating angle.
- F2 (hero_frame): Low ground-skimming macro close-up on a bare foot stepping deliberately
  onto scorched dark charcoal gravel amidst glowing amber ember bokeh sparks.
- F3: Subjective OTS/POV silhouettes of dark reaching hands framing the center of a
  high-velocity swirling radial fire vortex tunnel around a glowing figure.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_curved_horn(
    name: str,
    side: int,
    loc: tuple[float, float, float],
    mat: bpy.types.Material,
    parent_obj: bpy.types.Object | None,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build sweeping curved demon/agni horn for F1 entity."""
    bm = bmesh.new()
    segs = 10
    ring_verts = 8
    prev_ring = None
    for i in range(segs + 1):
        t = i / segs
        r = 0.095 * (1.0 - 0.85 * t)
        cx = side * (0.18 + 0.42 * math.sin(t * math.pi * 0.68))
        cy = -0.14 * math.sin(t * math.pi)
        cz = 0.68 * (t ** 1.15)
        ring = []
        for k in range(ring_verts):
            ang = (k / ring_verts) * math.tau
            v = bm.verts.new((cx + math.cos(ang) * r, cy + math.sin(ang) * r, cz))
            ring.append(v)
        if prev_ring is not None:
            for k in range(ring_verts):
                kn = (k + 1) % ring_verts
                bm.faces.new((prev_ring[k], prev_ring[kn], ring[kn], ring[k]))
        prev_ring = ring

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.location = loc
    obj.data.materials.append(mat)
    if parent_obj:
        obj.parent = parent_obj
    return obj


def _build_bare_foot_rig(
    origin: tuple[float, float, float],
    skin_mat: bpy.types.Material,
    f_start: int,
    f_end: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build sculpted anatomical bare foot + ankle + 5 toes stepping onto hot ash."""
    root = bpy.data.objects.new("F2_Bare_Foot_Rig", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bm = bmesh.new()
    # Sculpted foot sole/arch/instep box-to-organic block
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
    for v in bm.verts:
        u = v.co.x + 0.5  # 0 heel -> 1 forefoot
        w = v.co.y        # -0.5 .. 0.5 width
        h = v.co.z + 0.5  # 0 sole -> 1 top
        length = 0.27
        width = 0.088 + 0.025 * math.sin(u * math.pi)
        arch_lift = 0.022 * math.sin(max(0.0, min(1.0, (u - 0.15) / 0.55)) * math.pi) if h < 0.35 else 0.0
        instep_h = 0.085 * (1.0 - 0.58 * u) + 0.022
        x = (u - 0.5) * length
        y = w * width
        z = h * instep_h + arch_lift
        v.co = Vector((x, y, z))

    mesh_foot = bpy.data.meshes.new("F2_BareFoot_Mesh")
    bm.to_mesh(mesh_foot)
    bm.free()
    foot_obj = bpy.data.objects.new("F2_BareFoot_Body", mesh_foot)
    bpy.context.scene.collection.objects.link(foot_obj)
    scene_kit.link_to(foot_obj, coll)
    foot_obj.data.materials.append(skin_mat)
    foot_obj.parent = root

    # Five articulated toes along forefoot (+X)
    toe_specs = [
        (0.145, -0.032, 0.017, 0.044),
        (0.148, -0.014, 0.013, 0.042),
        (0.144,  0.004, 0.012, 0.038),
        (0.138,  0.021, 0.011, 0.034),
        (0.130,  0.036, 0.010, 0.028),
    ]
    for idx, (tx, ty, tr, tlen) in enumerate(toe_specs):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=tr, location=(tx, ty, tr * 0.95))
        toe = bpy.context.active_object
        toe.name = f"F2_Foot_Toe_{idx}"
        toe.scale = (tlen / (2.0 * tr), 0.92, 0.85)
        toe.data.materials.append(skin_mat)
        scene_kit.link_to(toe, coll)
        toe.parent = root

    # Lower ankle & shin cylinder rising up out of top of macro frame
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.052, depth=0.45, location=(-0.085, 0.0, 0.25))
    shin = bpy.context.active_object
    shin.name = "F2_Lower_Shin"
    shin.rotation_euler = Euler((0.0, math.radians(-10.0), 0.0), "XYZ")
    shin.data.materials.append(skin_mat)
    scene_kit.link_to(shin, coll)
    shin.parent = root

    ox, oy, oz = origin
    f_plant = min(f_end, f_start + max(3, (f_end - f_start) // 2))
    scene_kit.key_transform(root, f_start, f_plant, loc_start=(ox, oy, oz + 0.22), loc_end=(ox, oy, oz + 0.005), rot_start_deg=(0, -14, 15), rot_end_deg=(0, 0, 15))
    scene_kit.key_transform(root, f_plant, f_end, loc_start=(ox, oy, oz + 0.005), loc_end=(ox, oy, oz + 0.002), rot_start_deg=(0, 0, 15), rot_end_deg=(0, 2, 15))
    return root


def _build_reaching_hand(
    name: str,
    side: int,
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build dark silhouetted POV hand & forearm reaching into the F3 fire vortex."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")

    # Forearm + palm
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.052, depth=0.55, location=(0.0, -0.32, 0.0), rotation=(math.radians(90.0), 0.0, 0.0))
    arm = bpy.context.active_object
    arm.name = f"{name}_Forearm"
    arm.data.materials.append(mat)
    scene_kit.link_to(arm, coll)
    arm.parent = root

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    palm = bpy.context.active_object
    palm.name = f"{name}_Palm"
    palm.scale = (0.11, 0.13, 0.036)
    palm.data.materials.append(mat)
    scene_kit.link_to(palm, coll)
    palm.parent = root

    # Five splayed reaching fingers
    for idx, (fx, flen, spread) in enumerate((
        (-side * 0.065, 0.075, -side * 38.0),
        (-side * 0.036, 0.11, -side * 12.0),
        (0.0, 0.125, 0.0),
        (side * 0.032, 0.115, side * 10.0),
        (side * 0.058, 0.09, side * 24.0),
    )):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.012,
            depth=flen,
            location=(fx, 0.065 + flen * 0.45, 0.012),
            rotation=(math.radians(78.0), 0.0, math.radians(spread)),
        )
        fg = bpy.context.active_object
        fg.name = f"{name}_Finger_{idx}"
        fg.data.materials.append(mat)
        scene_kit.link_to(fg, coll)
        fg.parent = root
    return root


def _build_fire_vortex_tunnel(
    center: tuple[float, float, float],
    amber_mat: bpy.types.Material,
    crimson_mat: bpy.types.Material,
    white_mat: bpy.types.Material,
    f_start: int,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build F3 swirling radial flame vortex tunnel of helical glowing flame ribbons."""
    vortex_root = bpy.data.objects.new("F3_Fire_Vortex_Root", None)
    bpy.context.scene.collection.objects.link(vortex_root)
    scene_kit.link_to(vortex_root, coll)
    vortex_root.location = center

    # Blazing white-gold central vortex core
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.15, location=(0.0, 6.5, 0.0))
    core = bpy.context.active_object
    core.name = "F3_Vortex_Core"
    core.data.materials.append(white_mat)
    scene_kit.link_to(core, coll)
    core.parent = vortex_root

    # 16 helical swirling flame ribbons spiraling from foreground camera tunnel into white-gold core
    for idx in range(16):
        cdata = bpy.data.curves.new(f"F3_Vortex_Ribbon_{idx:02d}", "CURVE")
        cdata.dimensions = "3D"
        cdata.bevel_depth = 0.09 if idx % 3 == 0 else 0.16
        cdata.bevel_resolution = 2
        sp = cdata.splines.new("POLY")
        pts = 22
        sp.points.add(pts)
        ang_off = (idx / 16.0) * math.tau
        mat_use = white_mat if idx % 5 == 0 else (amber_mat if idx % 2 == 0 else crimson_mat)
        for p in range(pts + 1):
            u = p / pts
            rad = 3.6 * (1.0 - 0.72 * u) + 0.35 * math.sin(u * math.pi * 3.0 + idx)
            ang = ang_off + u * math.tau * 1.45
            y_pos = -2.0 + u * 8.8
            sp.points[p].co = (math.cos(ang) * rad, y_pos, math.sin(ang) * rad, 1.0)

        obj = bpy.data.objects.new(f"F3_Vortex_Ribbon_{idx:02d}", cdata)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        cdata.materials.append(mat_use)
        obj.parent = vortex_root

    # High-velocity radial spin across F3
    scene_kit.key_transform(vortex_root, f_start, frames, rot_start_deg=(0.0, 0.0, 0.0), rot_end_deg=(0.0, 320.0, 0.0))
    return vortex_root


def build(spec: dict, frames: int = 48) -> int:
    col_f1 = scene_kit.make_collection("REF0031_F1_HornedEntity")
    col_f2 = scene_kit.make_collection("REF0031_F2_AshFootMacro")
    col_f3 = scene_kit.make_collection("REF0031_F3_FireVortexPOV")
    col_lit = scene_kit.make_collection("REF0031_Lights_Cam")

    f_f2 = max(4, round(frames * 0.32))
    f_f3 = max(f_f2 + 5, round(frames * 0.65))
    hero_frame = round((f_f2 + f_f3) * 0.5)

    # Monochromatic blood-crimson sky backdrop
    scene_kit.setup_world_sky(
        horizon_col=(0.45, 0.02, 0.015, 1.0),
        mid_col=(0.18, 0.008, 0.008, 1.0),
        zenith_col=(0.04, 0.004, 0.006, 1.0),
        strength=0.65,
    )

    mat_charcoal = scene_kit.make_painterly_mat(
        "Mat_Scorched_Charcoal",
        (0.008, 0.004, 0.004, 1.0),
        (0.032, 0.012, 0.010, 1.0),
        (0.14, 0.035, 0.015, 1.0),
        roughness=0.88,
        bump_strength=0.45,
        noise_scale=18.0,
    )
    mat_ash_glow = scene_kit.make_painterly_mat(
        "Mat_Ash_Glowing_Bed",
        (0.015, 0.005, 0.004, 1.0),
        (0.18, 0.025, 0.008, 1.0),
        (0.95, 0.32, 0.04, 1.0),
        roughness=0.92,
        bump_strength=0.42,
        noise_scale=12.0,
        emission_col=(1.0, 0.24, 0.03, 1.0),
        emission_strength=1.2,
    )
    mat_foot_skin = scene_kit.make_painterly_mat(
        "Mat_Crimson_Lit_Skin",
        (0.08, 0.015, 0.010, 1.0),
        (0.32, 0.08, 0.045, 1.0),
        (0.75, 0.32, 0.12, 1.0),
        roughness=0.48,
    )
    mat_crimson_smoke = scene_kit.make_emissive_mat("Mat_Crimson_Flame", (0.95, 0.07, 0.02, 1.0), strength=6.5)
    mat_amber_ember = scene_kit.make_emissive_mat("Mat_Amber_Ember", (1.0, 0.48, 0.06, 1.0), strength=16.0)
    mat_white_gold = scene_kit.make_emissive_mat("Mat_WhiteGold_Core", (1.0, 0.92, 0.55, 1.0), strength=30.0)
    mat_black_sil = scene_kit.make_flat_mat("Mat_POV_Hand_Silhouette", (0.006, 0.003, 0.003, 1.0), roughness=0.9)

    # ------------------------------------------------------------------
    # F1 ZONE (0, 0, 0): Towering Horned Fire Entity + White-Gold Eyes
    # ------------------------------------------------------------------
    scene_kit.add_terrain("F1_Charred_Ground", size=60.0, subdivisions=32, hill_amp=0.8, seed=31, mat=mat_charcoal, coll=col_f1)
    entity = scene_kit.import_hero(
        "hanuman",
        "F1_Horned_Fire_Entity",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(6.0, 0.0, 12.0),
        target_height=2.65,
        ground=True,
        mat=mat_charcoal,
        coll=col_f1,
    )
    if entity:
        _build_curved_horn("F1_Horn_L", -1, (-0.12, -0.04, 2.38), mat_charcoal, entity, col_f1)
        _build_curved_horn("F1_Horn_R", 1, (0.12, -0.04, 2.38), mat_charcoal, entity, col_f1)
        for ex, tag in ((-0.08, "L"), (0.08, "R")):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.045, location=(ex, -0.26, 2.30))
            eye = bpy.context.active_object
            eye.name = f"F1_Pinhole_Eye_{tag}"
            eye.data.materials.append(mat_white_gold)
            scene_kit.link_to(eye, col_f1)
            eye.parent = entity

    # Flame wisps & crimson fog around towering entity
    for i in range(6):
        ang = (i / 6.0) * math.tau
        scene_kit.add_energy_trail(
            f"F1_Flame_Wisp_{i}",
            p0=(math.cos(ang) * 0.9, math.sin(ang) * 0.8, 0.4),
            p1=(math.cos(ang + 0.4) * 1.4, math.sin(ang + 0.4) * 1.1, 3.2),
            arc_lift=0.6,
            radius=0.14,
            mat=mat_crimson_smoke if i % 2 else mat_amber_ember,
            coll=col_f1,
        )
    scene_kit.add_volumetric_box("F1_Crimson_Fog", loc=(0.0, 0.0, 3.5), scale=(22.0, 22.0, 10.0), density=0.036, color=(0.82, 0.04, 0.02, 1.0), anisotropy=0.45, coll=col_f1)
    scene_kit.add_area_light("F1_Crimson_BackGlow", loc=(0.0, 4.2, 2.5), target=(0.0, 0.0, 1.8), energy=2400.0, size=5.0, color=(1.0, 0.14, 0.04), coll=col_lit)

    # ------------------------------------------------------------------
    # F2 ZONE (36, 0, 0): Low Ground Macro Bare Foot on Scorched Gravel
    # ------------------------------------------------------------------
    f2_ox = 36.0
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=44, y_subdivisions=44, size=10.0, location=(f2_ox, 0.0, 0.0))
    gravel_bed = bpy.context.active_object
    gravel_bed.name = "F2_Scorched_Gravel_Bed"
    scene_kit.link_to(gravel_bed, col_f2)
    bm_g = bmesh.new()
    bm_g.from_mesh(gravel_bed.data)
    rng_g = random.Random(312)
    for v in bm_g.verts:
        v.co.z = rng_g.uniform(-0.015, 0.022)
    bm_g.normal_update()
    bm_g.to_mesh(gravel_bed.data)
    bm_g.free()
    gravel_bed.data.materials.append(mat_ash_glow)

    # Scattered dark charred gravel pebbles around foot landing zone
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.028)
    peb_proto = bpy.context.active_object
    peb_mesh = peb_proto.data
    peb_mesh.materials.append(mat_charcoal)
    bpy.data.objects.remove(peb_proto, do_unlink=True)
    for i in range(90):
        pb = bpy.data.objects.new(f"F2_Gravel_Pebble_{i:02d}", peb_mesh)
        bpy.context.scene.collection.objects.link(pb)
        scene_kit.link_to(pb, col_f2)
        pb.location = (f2_ox + rng_g.uniform(-1.8, 1.8), rng_g.uniform(-1.4, 1.8), rng_g.uniform(0.0, 0.018))
        pb.scale = (rng_g.uniform(0.6, 1.8), rng_g.uniform(0.6, 1.6), rng_g.uniform(0.35, 0.9))

    _build_bare_foot_rig((f2_ox, 0.0, 0.0), mat_foot_skin, f_f2, f_f3 - 1, col_f2)

    # Glowing amber spark bokeh orbs drifting past foreground & background
    scene_kit.add_animated_particles(
        prefix="F2_Bokeh_Ember",
        count=75,
        origin_box=((f2_ox - 1.6, f2_ox + 1.6), (-1.1, 2.4), (0.02, 0.55)),
        vel_range=((-0.25, 0.25), (-0.15, 0.15), (0.18, 0.65)),
        radius=0.018,
        mat=mat_amber_ember,
        frames=frames,
        seed=314,
        coll=col_f2,
    )
    scene_kit.add_area_light("F2_Low_Ember_Key", loc=(f2_ox + 0.8, 1.2, 0.35), target=(f2_ox, 0.0, 0.08), energy=420.0, size=1.8, color=(1.0, 0.28, 0.05), coll=col_lit)
    scene_kit.add_point_light("F2_Ash_UnderGlow", loc=(f2_ox, 0.1, 0.06), energy=160.0, color=(1.0, 0.38, 0.08), radius=0.45, coll=col_lit)

    # ------------------------------------------------------------------
    # F3 ZONE (-36, 0, 0): Subjective POV Hands + Swirling Fire Vortex
    # ------------------------------------------------------------------
    f3_ox = -36.0
    _build_fire_vortex_tunnel((f3_ox, 2.0, 1.5), mat_amber_ember, mat_crimson_smoke, mat_white_gold, f_f3, frames, col_f3)

    # Screaming figure inside white-gold vortex center
    vortex_fig = scene_kit.import_hero(
        "arjuna_bare",
        "F3_Vortex_Center_Figure",
        loc=(f3_ox, 6.2, 0.35),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=1.9,
        ground=False,
        mat=mat_black_sil,
        coll=col_f3,
    )
    if vortex_fig:
        for ex, tag in ((-0.05, "L"), (0.05, "R")):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.03, location=(ex, -0.18, 1.68))
            ve = bpy.context.active_object
            ve.name = f"F3_Vortex_Eye_{tag}"
            ve.data.materials.append(mat_white_gold)
            scene_kit.link_to(ve, col_f3)
            ve.parent = vortex_fig

    # Foreground dark POV silhouetted hands reaching toward vortex center
    hand_l = _build_reaching_hand("F3_POV_Hand_L", -1, (f3_ox - 0.52, -1.75, 1.22), (8.0, -18.0, -22.0), mat_black_sil, col_f3)
    hand_r = _build_reaching_hand("F3_POV_Hand_R", 1, (f3_ox + 0.52, -1.75, 1.22), (8.0, 18.0, 22.0), mat_black_sil, col_f3)
    scene_kit.key_transform(hand_l, f_f3, frames, loc_start=(f3_ox - 0.58, -1.85, 1.18), loc_end=(f3_ox - 0.42, -1.45, 1.28))
    scene_kit.key_transform(hand_r, f_f3, frames, loc_start=(f3_ox + 0.58, -1.85, 1.18), loc_end=(f3_ox + 0.42, -1.45, 1.28))

    scene_kit.add_point_light("F3_Vortex_Core_Light", loc=(f3_ox, 5.0, 1.5), energy=3200.0, color=(1.0, 0.45, 0.12), radius=1.2, coll=col_lit)

    # ------------------------------------------------------------------
    # Snap Smash-Cut Camera (Low Loom -> Ground Macro -> Subjective Vortex)
    # ------------------------------------------------------------------
    cam_data = bpy.data.cameras.new("Hero_Cam_REF0031")
    cam_data.clip_end = 400.0
    cam_data.dof.use_dof = True
    cam = bpy.data.objects.new("Hero_Cam_REF0031", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    def _set_cam(frame: int, loc: tuple[float, float, float], tgt: tuple[float, float, float], lens: float, fstop: float, roll_deg: float) -> None:
        cam.location = loc
        rot = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_deg), 3, "Z")).to_euler()
        cam_data.lens = lens
        cam_data.dof.aperture_fstop = fstop
        cam_data.dof.focus_distance = (Vector(tgt) - Vector(loc)).length
        cam.keyframe_insert("location", frame=frame)
        cam.keyframe_insert("rotation_euler", frame=frame)
        cam_data.keyframe_insert("lens", frame=frame)
        cam_data.dof.keyframe_insert("aperture_fstop", frame=frame)
        cam_data.dof.keyframe_insert("focus_distance", frame=frame)

    # F1: Low intimidating upward loom
    _set_cam(1, (0.0, -4.8, 0.72), (0.0, 0.0, 2.05), 26.0, 3.2, -3.0)
    _set_cam(f_f2 - 1, (0.0, -3.9, 0.85), (0.0, 0.0, 2.18), 28.0, 3.2, 2.0)

    # F2: Low ground-skimming macro foot on scorched gravel + bokeh embers
    _set_cam(f_f2, (f2_ox - 0.10, -0.92, 0.14), (f2_ox + 0.02, 0.0, 0.10), 55.0, 1.4, 0.0)
    _set_cam(f_f3 - 1, (f2_ox + 0.05, -0.78, 0.12), (f2_ox + 0.02, 0.0, 0.08), 58.0, 1.2, 0.0)

    # F3: Subjective POV tunnel pull past reaching silhouetted hands
    _set_cam(f_f3, (f3_ox, -2.55, 1.32), (f3_ox, 5.5, 1.45), 22.0, 2.8, -6.0)
    _set_cam(frames, (f3_ox, -1.95, 1.35), (f3_ox, 6.2, 1.48), 20.0, 2.8, 8.0)

    return hero_frame
