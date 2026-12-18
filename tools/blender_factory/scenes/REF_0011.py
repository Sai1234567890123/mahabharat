"""Bespoke Blender scene module for REF-0011: Electric Cyan Lightning vs Solar Orb Duel & Impact Burst.

Matches REF-0011_Demr62Ez2-b.jpg & manifest spec:
- F1: Tight smirk/anticipation close-up framed symmetrically by glowing electric-cyan
  lightning gauntlets and crackling jagged lightning curve arcs at night.
- F2 (hero_frame): Wide lateral elemental clash across midnight indigo void — tall
  armored villain raises a blazing golden-orange solar orb while smaller agile hero
  dashes low firing a piercing horizontal electric-cyan lightning beam.
- F3: Sharp screen-filling jagged starburst explosion shockwave on clash impact.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_animated_beam_mat(name: str = "Mat_Cyan_Lightning_Beam") -> bpy.types.Material:
    """High-contrast electric-cyan & stark white core energy beam shader with animated noise streaks."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 26.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 14.0
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.28
    rmp.color_ramp.elements[0].color = (0.02, 0.58, 1.0, 1.0)
    rmp.color_ramp.elements[1].position = 0.68
    rmp.color_ramp.elements[1].color = (0.85, 0.98, 1.0, 1.0)
    nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])

    nt.links.new(rmp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def _build_jagged_lightning_arc(
    name: str,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    jag_amp: float,
    thickness: float,
    mat: bpy.types.Material,
    seed: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a razor-sharp branching jagged lightning curve mesh."""
    rng = random.Random(seed)
    cdata = bpy.data.curves.new(name, "CURVE")
    cdata.dimensions = "3D"
    cdata.bevel_depth = thickness
    cdata.bevel_resolution = 1

    v0, v1 = Vector(p0), Vector(p1)
    segs = 10
    sp = cdata.splines.new("POLY")
    sp.points.add(segs)
    for i in range(segs + 1):
        u = i / segs
        pos = v0.lerp(v1, u)
        if 0 < i < segs:
            pos += Vector((rng.uniform(-jag_amp, jag_amp), rng.uniform(-jag_amp * 0.4, jag_amp * 0.4), rng.uniform(-jag_amp, jag_amp)))
        sp.points[i].co = (pos.x, pos.y, pos.z, 1.0)

    obj = bpy.data.objects.new(name, cdata)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    cdata.materials.append(mat)
    return obj


def _build_starburst_explosion(
    center: tuple[float, float, float],
    cyan_mat: bpy.types.Material,
    white_mat: bpy.types.Material,
    solar_mat: bpy.types.Material,
    frames: int,
    f_burst: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build multi-layered radial jagged anime starburst spikes popping on F3 impact."""
    root = bpy.data.objects.new("Impact_Starburst_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = center

    rng = random.Random(1111)
    for layer_idx, (count, r_base, r_tip, mat_use) in enumerate([
        (20, 0.35, 3.2, white_mat),
        (24, 0.50, 5.4, cyan_mat),
        (18, 0.65, 6.2, solar_mat),
    ]):
        bm = bmesh.new()
        for i in range(count):
            ang = (i / count) * math.tau + layer_idx * 0.14
            length = r_tip * rng.uniform(0.65, 1.35)
            w = rng.uniform(0.18, 0.42)
            perp = Vector((-math.sin(ang), 0.0, math.cos(ang))) * w
            dir_v = Vector((math.cos(ang), rng.uniform(-0.12, 0.12), math.sin(ang)))
            v_b1 = bm.verts.new(dir_v * r_base - perp)
            v_b2 = bm.verts.new(dir_v * r_base + perp)
            v_tip = bm.verts.new(dir_v * length)
            bm.faces.new((v_b1, v_b2, v_tip))
        mesh = bpy.data.meshes.new(f"Starburst_Layer_{layer_idx}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"Starburst_Layer_{layer_idx}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.data.materials.append(mat_use)
        obj.parent = root

    # Tiny until f_burst, then explosive screen-filling scale pop in F3
    for f, sc in ((1, 0.001), (max(2, f_burst - 1), 0.001), (f_burst, 1.35), (frames, 2.25)):
        root.scale = (sc, sc, sc)
        root.keyframe_insert("scale", frame=f)
    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("REF0011_Midnight_Arena")
    col_duel = scene_kit.make_collection("REF0011_Duelists")
    col_vfx = scene_kit.make_collection("REF0011_Lightning_Solar_VFX")
    col_lit = scene_kit.make_collection("REF0011_Lights_Cam")

    f_f2 = max(3, round(frames * 0.30))
    f_f3 = max(f_f2 + 3, round(frames * 0.78))
    hero_frame = max(f_f2 + 1, min(f_f3 - 1, round(frames * 0.56)))

    # Midnight indigo void sky
    scene_kit.setup_world_sky(
        horizon_col=(0.03, 0.04, 0.14, 1.0),
        mid_col=(0.012, 0.015, 0.075, 1.0),
        zenith_col=(0.004, 0.006, 0.032, 1.0),
        strength=0.65,
        sun_dir=(0.0, 0.5, 0.85),
        sun_col=(0.25, 0.45, 0.95, 1.0),
        sun_glow_power=20.0,
    )

    arena_mat = scene_kit.make_painterly_mat(
        "Mat_Arena_Indigo_Stone",
        (0.008, 0.010, 0.025, 1.0),
        (0.024, 0.030, 0.068, 1.0),
        (0.065, 0.085, 0.16, 1.0),
        roughness=0.52,
        bump_strength=0.30,
    )
    cyan_beam_mat = _make_animated_beam_mat()
    cyan_glow_mat = scene_kit.make_emissive_mat("Mat_Electric_Cyan", (0.08, 0.86, 1.0, 1.0), strength=20.0)
    white_core_mat = scene_kit.make_emissive_mat("Mat_White_Core", (0.95, 0.99, 1.0, 1.0), strength=34.0)
    solar_core_mat = scene_kit.make_emissive_mat("Mat_Solar_Core", (1.0, 0.92, 0.45, 1.0), strength=28.0)
    solar_corona_mat = scene_kit.make_emissive_mat("Mat_Solar_Corona", (1.0, 0.36, 0.05, 1.0), strength=16.0)
    villain_dark_mat = scene_kit.make_painterly_mat(
        "Mat_Villain_Colossus",
        (0.01, 0.008, 0.018, 1.0),
        (0.04, 0.03, 0.06, 1.0),
        (0.14, 0.08, 0.04, 1.0),
        roughness=0.45,
        metallic=0.35,
    )

    scene_kit.add_terrain("Midnight_Duel_Arena", size=140.0, subdivisions=48, hill_amp=0.6, seed=11, mat=arena_mat, coll=col_env)

    # F1 Anticipation Gauntlet Frame (placed at hero_f1 loc=(-6.5, 0.0, 0.0) for tight ECU)
    hero = scene_kit.import_hero(
        "arjuna_bare",
        "Agile_Lightning_Hero",
        loc=(-6.5, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=1.72,
        ground=True,
        coll=col_duel,
    )
    if hero is not None:
        # F1: facing camera (-Y, rot_z=0) -> F2: dashes rapidly right (+X, rot_z=-90)
        hero_keys = [
            (1,          (-6.5, 0.0, 0.0),  (0.0, 0.0, 0.0)),
            (f_f2 - 1,   (-6.5, 0.0, 0.0),  (0.0, 0.0, 0.0)),
            (f_f2,       (-6.8, 0.0, 0.0),  (14.0, 0.0, -90.0)),
            (hero_frame, (-4.2, 0.0, 0.15), (18.0, 0.0, -90.0)),
            (frames,     (-2.4, 0.0, 0.20), (22.0, 0.0, -90.0)),
        ]
        for f, pos, rot_d in hero_keys:
            fc = max(1, min(frames, f))
            hero.location = pos
            hero.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
            hero.keyframe_insert("location", frame=fc)
            hero.keyframe_insert("rotation_euler", frame=fc)

    # Symmetrical glowing cyan lightning gauntlets framing hero face in F1
    gauntlets_root = bpy.data.objects.new("Lightning_Gauntlets_F1", None)
    bpy.context.scene.collection.objects.link(gauntlets_root)
    scene_kit.link_to(gauntlets_root, col_vfx)
    gauntlets_root.location = (-6.5, -0.45, 1.32)
    for side in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.11, depth=0.44, location=(side * 0.24, -0.15, 0.0), rotation=(math.radians(15.0), 0.0, 0.0))
        g = bpy.context.active_object
        g.name = f"Cyan_Gauntlet_{side:+.0f}"
        scene_kit.link_to(g, col_vfx)
        g.data.materials.append(cyan_glow_mat)
        g.parent = gauntlets_root
        _build_jagged_lightning_arc(
            f"Gauntlet_Arc_{side:+.0f}",
            (side * 0.24, -0.15, -0.15),
            (side * 0.32, -0.25, 0.35),
            jag_amp=0.10,
            thickness=0.022,
            mat=white_core_mat,
            seed=100 + int(side),
            coll=col_vfx,
        ).parent = gauntlets_root

    # Hide gauntlets when F2 wide duel starts
    for f, sc in ((1, 1.0), (f_f2 - 1, 1.0), (f_f2, 0.001)):
        gauntlets_root.scale = (sc, sc, sc)
        gauntlets_root.keyframe_insert("scale", frame=max(1, f))

    # Tall looming villain raising blazing golden solar orb on right side (x=+7.4)
    villain = scene_kit.import_hero(
        "shalya",
        "Tall_Solar_Villain",
        loc=(7.4, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 90.0),
        target_height=2.85,
        ground=True,
        mat=villain_dark_mat,
        coll=col_duel,
    )
    if villain is not None:
        scene_kit.key_transform(villain, 1, frames, loc_start=(7.4, 0.0, 0.0), loc_end=(7.0, 0.0, 0.0))

    # Blazing golden Sun-Orb held aloft above villain
    solar_root = bpy.data.objects.new("Solar_Fireball_Orb", None)
    bpy.context.scene.collection.objects.link(solar_root)
    scene_kit.link_to(solar_root, col_vfx)
    solar_root.location = (6.5, 0.0, 3.65)
    for r, mat_u, tag in ((0.78, solar_core_mat, "Core"), (1.12, solar_corona_mat, "Corona")):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=r, location=(0.0, 0.0, 0.0))
        sph = bpy.context.active_object
        sph.name = f"Solar_Orb_{tag}"
        scene_kit.link_to(sph, col_vfx)
        sph.data.materials.append(mat_u)
        sph.parent = solar_root
    for f, sc in ((1, 0.8), (f_f2, 1.0), (hero_frame, 1.28), (f_f3, 1.6)):
        fc = max(1, min(frames, f))
        solar_root.scale = (sc, sc, sc)
        solar_root.keyframe_insert("scale", frame=fc)

    # Horizontal electric-cyan lightning beam fired from agile hero toward clash point
    beam_root = bpy.data.objects.new("Horizontal_Cyan_Beam_Root", None)
    bpy.context.scene.collection.objects.link(beam_root)
    scene_kit.link_to(beam_root, col_vfx)
    beam_root.location = (-4.0, 0.0, 1.15)

    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.22, depth=10.5, location=(5.25, 0.0, 0.0), rotation=(0.0, math.radians(90.0), 0.0))
    beam_cyl = bpy.context.active_object
    beam_cyl.name = "Cyan_Beam_Core"
    scene_kit.link_to(beam_cyl, col_vfx)
    beam_cyl.data.materials.append(cyan_beam_mat)
    beam_cyl.parent = beam_root

    for j in range(5):
        arc = _build_jagged_lightning_arc(
            f"Beam_Branch_{j}",
            (0.0, 0.0, 0.0),
            (10.5, 0.0, 0.0),
            jag_amp=0.45,
            thickness=0.045,
            mat=cyan_glow_mat if j % 2 == 0 else white_core_mat,
            seed=400 + j,
            coll=col_vfx,
        )
        arc.parent = beam_root

    for f, sx in ((1, 0.001), (f_f2 - 1, 0.001), (f_f2, 0.35), (hero_frame, 1.05), (f_f3, 1.25)):
        fc = max(1, min(frames, f))
        beam_root.scale = (sx, 1.0 if sx > 0.01 else 0.001, 1.0 if sx > 0.01 else 0.001)
        beam_root.keyframe_insert("scale", frame=fc)

    # F3 Starburst Explosion shockwave at clash point (x=2.6)
    _build_starburst_explosion((2.6, 0.0, 1.65), cyan_glow_mat, white_core_mat, solar_corona_mat, frames=frames, f_burst=f_f3, coll=col_vfx)

    # High-contrast elemental lighting: cyan lightning vs hot solar yellow-orange across dark void
    scene_kit.add_point_light("Cyan_Hero_Glow", loc=(-5.8, -1.2, 1.4), energy=2800.0, color=(0.12, 0.82, 1.0), radius=0.6, coll=col_lit)
    scene_kit.add_point_light("Solar_Orb_Key", loc=(6.2, -1.5, 3.6), energy=9500.0, color=(1.0, 0.56, 0.12), radius=1.2, coll=col_lit)
    scene_kit.add_area_light("Clash_Rim_Fill", loc=(0.0, 6.0, 4.5), target=(0.5, 0.0, 1.5), energy=1800.0, size=8.0, color=(0.45, 0.35, 0.95), coll=col_lit)

    # Beat-synced camera: F1 ECU smirk -> F2 wide side-on duel -> F3 impact burst punch-in
    cam_data = bpy.data.cameras.new("Hero_Cam_REF0011")
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.8
    cam = bpy.data.objects.new("Hero_Cam_REF0011", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    cam_beats = [
        # F1: Slight low chin ECU framing glowing cyan gauntlets around hero face
        (1,         Vector((-6.5, -1.45, 1.18)), Vector((-6.5, 0.0, 1.44)), 52.0,  0.0),
        (f_f2 - 1,  Vector((-6.5, -1.35, 1.22)), Vector((-6.5, 0.0, 1.44)), 54.0,  0.0),
        # F2: Wide lateral 2D duel staging (tall solar orb right vs agile cyan beam left)
        (f_f2,      Vector((0.2, -15.2, 1.65)),  Vector((0.4, 0.0, 1.95)),  26.0, -2.5),
        (f_f3 - 1,  Vector((0.5, -13.8, 1.75)),  Vector((0.6, 0.0, 1.90)),  26.0,  2.0),
        # F3: Impact starburst smash
        (f_f3,      Vector((2.4, -8.5, 1.65)),   Vector((2.6, 0.0, 1.65)),  22.0, -6.0),
        (frames,    Vector((2.4, -7.2, 1.65)),   Vector((2.6, 0.0, 1.65)),  20.0,  4.0),
    ]
    for f, pos, tgt, lens_mm, roll_d in cam_beats:
        fc = max(1, min(frames, f))
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_d), 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=fc)
        cam.keyframe_insert("rotation_euler", frame=fc)
        cam_data.lens = lens_mm
        cam_data.dof.focus_distance = max(0.5, (tgt - pos).length)
        cam_data.keyframe_insert("lens", frame=fc)
        cam_data.dof.keyframe_insert("focus_distance", frame=fc)

    if cam.animation_data and cam.animation_data.action:
        act = cam.animation_data.action
        fcurves = list(getattr(act, "fcurves", []))
        for layer in getattr(act, "layers", []):
            for strip in getattr(layer, "strips", []):
                for bag in getattr(strip, "channelbags", []):
                    fcurves.extend(getattr(bag, "fcurves", []))
        for fc_curve in fcurves:
            for kp in fc_curve.keyframe_points:
                if int(round(kp.co[0])) in (f_f2 - 1, f_f3 - 1):
                    kp.interpolation = "CONSTANT"

    return hero_frame
