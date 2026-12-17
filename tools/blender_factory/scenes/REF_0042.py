"""Bespoke Blender scene module for REF-0042: Painterly Ganga-Avatarana on Studio Easel.

Matches work/contact_sheets/REF-0042_DgALuVXyAzE.jpg & manifest spec:
- Vertical oil-on-linen canvas mounted on a dark wooden studio A-frame easel against
  a warm cream-ochre studio wall.
- Tactile 3D impasto relief scene mounted on the canvas plane:
  - Dramatic top-down blazing-white impasto waterfall torrent pouring onto Shiva's
    uplifted arm (`arjuna_bare` in warm bronze-umber chiaroscuro oil shader).
  - Sculpted swirling dark-umber matted locks fanning outward across stormy slate-blue
    oceanic/mountain waves.
  - Jagged dark charcoal Himalayan rock ledge in the lower foreground with a tiny
    vermilion-robed sage (Bhagiratha) kneeling for monumental scale contrast.
- 3-act camera & brush animation:
  - START (0..34%): Tight macro detail on the upper waterfall & matted hair locks while an
    artist's paintbrush works finely across the white impasto strands.
  - MID (35..66%): Brush exits cleanly as camera pulls back to reveal the full vertical
    canvas on the wooden studio easel.
  - END (67..100%): Smooth monumental pan/tilt across the finished painting.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


def _make_impasto_mat(
    name: str,
    dark_col: tuple[float, float, float, float],
    mid_col: tuple[float, float, float, float],
    bright_col: tuple[float, float, float, float],
    roughness: float = 0.42,
    bump_strength: float = 0.48,
    stretch_z: float = 3.2,
    emission_strength: float = 0.0,
) -> bpy.types.Material:
    """Shader-based oil-impasto brushstroke + linen weave material."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", roughness)
    scene_kit._set_bsdf(bsdf, "Specular IOR Level", 0.55)
    if emission_strength > 0.0:
        scene_kit._set_bsdf(bsdf, "Emission Color", bright_col)
        scene_kit._set_bsdf(bsdf, "Emission Strength", emission_strength)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, stretch_z)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    # Painterly oil stroke ridges
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 9.0
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    # Linen weave micro-grain
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.inputs["Scale"].default_value = 42.0
    wv.inputs["Distortion"].default_value = 1.8
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])

    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.20
    rmp.color_ramp.elements[0].color = dark_col
    rmp.color_ramp.elements[1].position = 0.82
    rmp.color_ramp.elements[1].color = bright_col
    e_mid = rmp.color_ramp.elements.new(0.52)
    e_mid.color = mid_col
    nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bsdf.inputs["Base Color"])

    mix_h = nt.nodes.new("ShaderNodeMath")
    mix_h.operation = "ADD"
    mul_wv = nt.nodes.new("ShaderNodeMath")
    mul_wv.operation = "MULTIPLY"
    mul_wv.inputs[1].default_value = 0.22
    nt.links.new(wv.outputs["Fac"], mul_wv.inputs[0])
    nt.links.new(ns.outputs["Fac"], mix_h.inputs[0])
    nt.links.new(mul_wv.outputs["Value"], mix_h.inputs[1])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_strength
    bmp.inputs["Distance"].default_value = 0.04
    nt.links.new(mix_h.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_studio_and_easel(
    canvas_w: float,
    canvas_h: float,
    wood_mat: bpy.types.Material,
    wall_mat: bpy.types.Material,
    canvas_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create warm studio wall, floor, wooden A-frame easel, and vertical linen canvas."""
    # Warm cream studio backdrop wall & floor
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 2.8, 2.2), rotation=(math.radians(90.0), 0.0, 0.0))
    wall = bpy.context.active_object
    wall.name = "Studio_Wall"
    wall.scale = (18.0, 12.0, 1.0)
    wall.data.materials.append(wall_mat)
    scene_kit.link_to(wall, coll)

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 0.0, -2.4))
    floor = bpy.context.active_object
    floor.name = "Studio_Floor"
    floor.scale = (18.0, 14.0, 1.0)
    floor.data.materials.append(wall_mat)
    scene_kit.link_to(floor, coll)

    easel_root = bpy.data.objects.new("Studio_Easel_Root", None)
    bpy.context.scene.collection.objects.link(easel_root)
    scene_kit.link_to(easel_root, coll)
    easel_root.rotation_euler = Euler((math.radians(-4.0), 0.0, 0.0), "XYZ")

    # Vertical linen canvas backing board (center at Z=0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.10, 0.0))
    canvas = bpy.context.active_object
    canvas.name = "Oil_Linen_Canvas"
    canvas.scale = (canvas_w, 0.08, canvas_h)
    canvas.data.materials.append(canvas_mat)
    scene_kit.link_to(canvas, coll)
    canvas.parent = easel_root

    # Wooden A-frame easel legs, bottom ledge tray, and top clamp
    half_h = canvas_h * 0.5
    half_w = canvas_w * 0.5
    parts = [
        ("Easel_Leg_L", (-half_w * 0.58, 0.16, -0.35), (0.09, 0.09, canvas_h + 2.1), (0.0, -4.5, 0.0)),
        ("Easel_Leg_R", (half_w * 0.58, 0.16, -0.35), (0.09, 0.09, canvas_h + 2.1), (0.0, 4.5, 0.0)),
        ("Easel_Spine", (0.0, 0.18, 0.05), (0.11, 0.10, canvas_h + 2.4), (0.0, 0.0, 0.0)),
        ("Easel_Ledge", (0.0, 0.04, -half_h - 0.06), (canvas_w + 0.36, 0.22, 0.10), (0.0, 0.0, 0.0)),
        ("Easel_TopClamp", (0.0, 0.05, half_h + 0.06), (0.45, 0.18, 0.11), (0.0, 0.0, 0.0)),
    ]
    for pname, ploc, pscale, prot in parts:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=ploc)
        obj = bpy.context.active_object
        obj.name = pname
        obj.scale = pscale
        obj.rotation_euler = Euler(tuple(math.radians(a) for a in prot), "XYZ")
        obj.data.materials.append(wood_mat)
        scene_kit.link_to(obj, coll)
        obj.parent = easel_root

    return easel_root


def _build_shiva_matted_locks(
    parent: bpy.types.Object,
    lock_mat: bpy.types.Material,
    foam_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Sculpt swirling wet matted locks fanning from Shiva's head/shoulders across storm waves."""
    rng = random.Random(4207)
    for i in range(28):
        curve = bpy.data.curves.new(f"Shiva_Lock_{i:02d}", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = rng.uniform(0.012, 0.026)
        curve.bevel_resolution = 2
        spline = curve.splines.new("BEZIER")
        spline.bezier_points.add(3)

        side = -1.0 if i < 12 else 1.0
        spread = (i / 27.0)
        p0 = Vector((0.02 + rng.uniform(-0.07, 0.07), -0.14, 0.18 + rng.uniform(-0.05, 0.07)))
        p1 = Vector((p0.x + side * rng.uniform(0.28, 0.55), -0.11, p0.z - rng.uniform(0.04, 0.24)))
        p2 = Vector((p0.x + side * rng.uniform(0.62, 1.05), -0.07, p0.z - rng.uniform(0.14, 0.42) + math.sin(spread * 5.0) * 0.14))
        p3 = Vector((p0.x + side * rng.uniform(0.95, 1.38), -0.04, p0.z - rng.uniform(0.18, 0.50) + rng.uniform(-0.12, 0.18)))

        for pt, pos in zip(spline.bezier_points, (p0, p1, p2, p3)):
            pt.co = pos
            pt.handle_left_type = "AUTO"
            pt.handle_right_type = "AUTO"

        obj = bpy.data.objects.new(f"Shiva_Lock_{i:02d}", curve)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.data.materials.append(lock_mat if i % 4 != 0 else foam_mat)
        obj.parent = parent


def _build_impasto_waterfall_and_waves(
    parent: bpy.types.Object,
    canvas_w: float,
    canvas_h: float,
    foam_mat: bpy.types.Material,
    wave_mat: bpy.types.Material,
    rock_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build towering white impasto cascade ribbons, storm waves, and jagged rock precipice."""
    rng = random.Random(4212)

    # Vertical cascading white-foam waterfall ribbons pouring from top-left onto Shiva's arm
    for idx in range(7):
        x_off = -0.66 + idx * 0.09 + rng.uniform(-0.02, 0.02)
        curve = bpy.data.curves.new(f"Cascade_Ribbon_{idx:02d}", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = rng.uniform(0.032, 0.068)
        curve.bevel_resolution = 3
        spline = curve.splines.new("BEZIER")
        spline.bezier_points.add(3)
        pts = [
            Vector((x_off - 0.18, -0.04, canvas_h * 0.48)),
            Vector((x_off - 0.04, -0.06, canvas_h * 0.20)),
            Vector((x_off + 0.10, -0.05, -0.15)),
            Vector((x_off + rng.uniform(-0.26, 0.18), -0.04, -canvas_h * 0.36)),
        ]
        for pt, pos in zip(spline.bezier_points, pts):
            pt.co = pos
            pt.handle_left_type = "AUTO"
            pt.handle_right_type = "AUTO"
        obj = bpy.data.objects.new(f"Cascade_Ribbon_{idx:02d}", curve)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.data.materials.append(foam_mat)
        obj.parent = parent

    # Stormy slate-blue & impasto-white wave crests fanning behind Shiva
    for w_idx in range(10):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rng.uniform(-0.9, 1.0), 0.01, rng.uniform(-1.1, 0.35)))
        wv = bpy.context.active_object
        wv.name = f"Storm_Wave_Ridge_{w_idx:02d}"
        bm = bmesh.new()
        bm.from_mesh(wv.data)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
        for v in bm.verts:
            v.co.x *= rng.uniform(0.85, 1.45)
            v.co.y *= 0.08
            v.co.z = v.co.z * 0.22 + math.sin(v.co.x * 4.5 + w_idx) * 0.14
        bm.normal_update()
        bm.to_mesh(wv.data)
        bm.free()
        wv.rotation_euler = Euler((0.0, math.radians(rng.uniform(-18.0, 22.0)), 0.0), "XYZ")
        wv.data.materials.append(wave_mat if w_idx % 3 != 0 else foam_mat)
        scene_kit.link_to(wv, coll)
        wv.parent = parent

    # Jagged charcoal Himalayan rock precipice along the lower edge of the canvas
    rock_specs = [
        (-0.82, -0.08, -canvas_h * 0.38, 1.45, 0.32, 0.62),
        (0.25, -0.06, -canvas_h * 0.42, 1.85, 0.28, 0.50),
        (1.05, -0.04, -canvas_h * 0.36, 1.15, 0.26, 0.58),
    ]
    for r_idx, (rx, ry, rz, sx, sy, sz) in enumerate(rock_specs):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rx, ry, rz))
        rk = bpy.context.active_object
        rk.name = f"Precipice_Rock_{r_idx:02d}"
        bm = bmesh.new()
        bm.from_mesh(rk.data)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
        for v in bm.verts:
            crag = math.sin(v.co.x * 6.0 + r_idx) * 0.10 + rng.uniform(-0.06, 0.06)
            v.co = Vector((v.co.x * sx + crag, v.co.y * sy, v.co.z * sz + abs(crag) * 0.6))
        bm.normal_update()
        bm.to_mesh(rk.data)
        bm.free()
        rk.data.materials.append(rock_mat)
        scene_kit.link_to(rk, coll)
        rk.parent = parent


def _build_artist_paintbrush(
    coll: bpy.types.Collection,
    wood_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    foam_mat: bpy.types.Material,
) -> bpy.types.Object:
    """Build a detailed fine-tip oil paintbrush for the macro timelapse start."""
    root = bpy.data.objects.new("Artist_Paintbrush", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.012, depth=0.44, location=(0.0, 0.0, 0.26))
    handle = bpy.context.active_object
    handle.name = "Brush_Handle"
    handle.data.materials.append(wood_mat)
    scene_kit.link_to(handle, coll)
    handle.parent = root

    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.013, depth=0.07, location=(0.0, 0.0, 0.02))
    ferrule = bpy.context.active_object
    ferrule.name = "Brush_Ferrule"
    ferrule.data.materials.append(gold_mat)
    scene_kit.link_to(ferrule, coll)
    ferrule.parent = root

    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.012, radius2=0.002, depth=0.065, location=(0.0, 0.0, -0.04))
    bristle = bpy.context.active_object
    bristle.name = "Brush_Bristles"
    bristle.data.materials.append(foam_mat)
    scene_kit.link_to(bristle, coll)
    bristle.parent = root

    return root


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.62

    col_studio = scene_kit.make_collection("REF0042_StudioEasel")
    col_paint = scene_kit.make_collection("REF0042_OilRelief")
    col_fx = scene_kit.make_collection("REF0042_Mist")
    col_lit = scene_kit.make_collection("REF0042_LightsCam")

    scene_kit.setup_world_sky(
        horizon_col=(0.24, 0.21, 0.16, 1.0),
        mid_col=(0.18, 0.16, 0.13, 1.0),
        zenith_col=(0.12, 0.12, 0.11, 1.0),
        strength=0.35,
    )

    mat_studio_wall = scene_kit.make_painterly_mat(
        "Mat_Studio_CreamWall",
        (0.24, 0.20, 0.13, 1.0),
        (0.38, 0.33, 0.22, 1.0),
        (0.50, 0.45, 0.32, 1.0),
        roughness=0.88,
        bump_strength=0.06,
    )
    mat_easel_wood = scene_kit.make_painterly_mat(
        "Mat_Easel_Walnut",
        (0.04, 0.02, 0.01, 1.0),
        (0.11, 0.06, 0.025, 1.0),
        (0.20, 0.11, 0.05, 1.0),
        roughness=0.58,
        bump_strength=0.22,
    )
    mat_canvas_sky = _make_impasto_mat(
        "Mat_Canvas_StormSky",
        (0.035, 0.055, 0.085, 1.0),
        (0.095, 0.13, 0.18, 1.0),
        (0.24, 0.29, 0.34, 1.0),
        roughness=0.56,
        bump_strength=0.38,
        stretch_z=1.8,
    )
    mat_foam_white = _make_impasto_mat(
        "Mat_Impasto_WaterfallWhite",
        (0.45, 0.50, 0.56, 1.0),
        (0.78, 0.82, 0.86, 1.0),
        (0.98, 0.98, 0.96, 1.0),
        roughness=0.34,
        bump_strength=0.62,
        stretch_z=5.5,
        emission_strength=0.04,
    )
    mat_storm_wave = _make_impasto_mat(
        "Mat_Impasto_StormWave",
        (0.04, 0.065, 0.10, 1.0),
        (0.12, 0.17, 0.24, 1.0),
        (0.34, 0.42, 0.48, 1.0),
        roughness=0.42,
        bump_strength=0.50,
        stretch_z=0.6,
    )
    mat_bronze_flesh = _make_impasto_mat(
        "Mat_Impasto_ShivaUmber",
        (0.09, 0.045, 0.028, 1.0),
        (0.28, 0.15, 0.09, 1.0),
        (0.52, 0.32, 0.18, 1.0),
        roughness=0.46,
        bump_strength=0.32,
        stretch_z=2.0,
    )
    mat_hair_locks = _make_impasto_mat(
        "Mat_Impasto_MattedLocks",
        (0.03, 0.020, 0.014, 1.0),
        (0.11, 0.07, 0.042, 1.0),
        (0.26, 0.18, 0.12, 1.0),
        roughness=0.54,
        bump_strength=0.45,
        stretch_z=3.0,
    )
    mat_charcoal_rock = _make_impasto_mat(
        "Mat_Impasto_CharcoalRock",
        (0.015, 0.015, 0.018, 1.0),
        (0.045, 0.042, 0.048, 1.0),
        (0.11, 0.10, 0.11, 1.0),
        roughness=0.78,
        bump_strength=0.55,
    )
    mat_vermilion = _make_impasto_mat(
        "Mat_Impasto_VermilionSage",
        (0.38, 0.03, 0.01, 1.0),
        (0.86, 0.12, 0.03, 1.0),
        (1.0, 0.32, 0.08, 1.0),
        roughness=0.48,
        bump_strength=0.28,
        emission_strength=0.24,
    )
    mat_brass = scene_kit.make_painterly_mat(
        "Mat_Brush_Brass",
        (0.30, 0.20, 0.05, 1.0),
        (0.75, 0.56, 0.18, 1.0),
        (0.98, 0.85, 0.45, 1.0),
        roughness=0.25,
        metallic=0.88,
    )

    canvas_w, canvas_h = 2.8, 3.8
    easel_root = _build_studio_and_easel(canvas_w, canvas_h, mat_easel_wood, mat_studio_wall, mat_canvas_sky, col_studio)

    # Relief sculptures anchored onto the easel canvas
    _build_impasto_waterfall_and_waves(easel_root, canvas_w, canvas_h, mat_foam_white, mat_storm_wave, mat_charcoal_rock, col_paint)

    # Shiva figure (`arjuna_bare`) in bronze-umber oil shader catching the cascade
    shiva = scene_kit.import_hero(
        "arjuna_bare",
        "Painted_Shiva_Relief",
        loc=(0.14, -0.14, -0.96),
        rot_deg=(-6.0, -14.0, 165.0),
        target_height=1.62,
        ground=False,
        mat=mat_bronze_flesh,
        coll=col_paint,
    )
    if shiva:
        shiva.parent = easel_root
        shiva.scale = (shiva.scale.x * 0.95, shiva.scale.y * 0.55, shiva.scale.z * 0.95)

    _build_shiva_matted_locks(easel_root, mat_hair_locks, mat_foam_white, col_paint)

    # Tiny vermilion-robed sage (Bhagiratha) kneeling on dark rocks below-left for monumental scale contrast
    bhagiratha = scene_kit.import_hero(
        "krishna",
        "Tiny_Vermilion_Sage",
        loc=(-0.82, -0.26, -1.04),
        rot_deg=(12.0, 0.0, -135.0),
        target_height=0.26,
        ground=False,
        mat=mat_vermilion,
        coll=col_paint,
    )
    if bhagiratha:
        bhagiratha.parent = easel_root

    # Impasto radiant mist column particles rising around cascade impact
    scene_kit.add_animated_particles(
        "Cascade_Spray_Impasto",
        count=38,
        origin_box=((-0.85, 0.75), (-0.28, -0.06), (-1.15, 1.35)),
        vel_range=((-0.08, 0.08), (-0.02, 0.02), (0.06, 0.24)),
        radius=0.036,
        mat=mat_foam_white,
        frames=frames,
        seed=4242,
        streak_scale=(0.8, 0.4, 2.2),
        coll=col_fx,
    )

    # Artist's paintbrush working on upper swirling cascade & Shiva locks during START (0..35%) then exiting
    brush = _build_artist_paintbrush(col_paint, mat_easel_wood, mat_brass, mat_foam_white)
    mid_f = max(2, round(frames * 0.35))
    for idx in range(9):
        t = idx / 8.0
        f = 1 + round(t * (mid_f - 1))
        brush.location = (
            -0.25 + 0.14 * math.sin(t * math.pi * 4.0),
            -0.22 - 0.03 * math.cos(t * math.pi * 6.0),
            0.95 - 0.28 * t + 0.06 * math.sin(t * math.pi * 5.0),
        )
        brush.rotation_euler = Euler(
            (math.radians(-64.0 + 6.0 * math.sin(t * math.pi * 3.0)), math.radians(22.0), math.radians(-35.0)),
            "XYZ",
        )
        brush.keyframe_insert("location", frame=f)
        brush.keyframe_insert("rotation_euler", frame=f)
    brush.location = (2.4, -1.2, 1.2)
    brush.keyframe_insert("location", frame=min(frames, mid_f + 4))

    # Dramatic top-down heavenly shaft illuminating blazing white foam + warm studio fill
    scene_kit.add_area_light(
        "Heavenly_Cascade_Shaft",
        loc=(-0.45, -1.8, 3.6),
        target=(-0.15, -0.05, 0.10),
        energy=440.0,
        size=1.8,
        color=(0.98, 0.99, 1.0),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Studio_Warm_Fill",
        loc=(2.8, -4.0, 1.4),
        target=(0.0, 0.2, 0.0),
        energy=180.0,
        size=4.5,
        color=(1.0, 0.88, 0.70),
        coll=col_lit,
    )

    # Camera: START macro brushwork on upper cascade -> MID pull-back showing full easel -> END smooth pan
    cam_data = bpy.data.cameras.new("Cam_REF0042")
    cam_data.lens = 40.0
    cam_data.clip_end = 150.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 4.5
    cam = bpy.data.objects.new("Cam_REF0042", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    keyframes = [
        (0.00, Vector((-0.22, -1.75, 0.72)), Vector((-0.18, 0.0, 0.68))),
        (0.32, Vector((-0.12, -2.05, 0.45)), Vector((-0.08, 0.0, 0.42))),
        (0.55, Vector((0.00, -6.55, -0.15)), Vector((0.0, 0.05, -0.10))),
        (0.78, Vector((0.14, -6.35, -0.05)), Vector((0.02, 0.05, -0.10))),
        (1.00, Vector((-0.16, -6.05, -0.25)), Vector((0.0, 0.05, -0.20))),
    ]
    for t_norm, pos, tgt in keyframes:
        f = max(1, min(frames, 1 + round(t_norm * (frames - 1))))
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.dof.focus_distance = (tgt - pos).length
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return max(1, round(frames * 0.78))
