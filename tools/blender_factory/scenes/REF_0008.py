"""Bespoke Blender scene module for REF-0008: Golden Loop Aerial Surge & Radial Sunburst.

Matches REF-0008_DdTgmcXhVrp.jpg & manifest spec:
- Beat 1 (F1): Over-the-shoulder aerial climb in cold storm-grey slate haze. Crimson-tunic
  hero (`arjuna_bare`) trailing glowing Bezier golden energy loops (animated trim)
  leading straight up toward a colossal looming purple-cored winged beast filling upper-left 70%.
- Beat 2 (F2): Medium hero close-up in cool storm mist with circular martial hand forms
  and concentric spinning golden forearm energy rings.
- Beat 3 (F3, hero_frame): Wide explosive climax with blinding radial golden volumetric
  god-rays, central sunburst core, shockwave ring, and scattering embers piercing the storm.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_translucent_ray_mat(
    name: str,
    color: tuple[float, float, float, float],
    strength: float,
    opacity: float,
) -> bpy.types.Material:
    """Create a Blender 5.2 safe translucent emission shader for radial god-rays."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    mix.inputs["Fac"].default_value = max(0.0, min(1.0, opacity))
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def _build_winged_beast(
    loc: tuple[float, float, float],
    scale_mat: bpy.types.Material,
    core_mat: bpy.types.Material,
    frames: int,
    coll_hero: bpy.types.Collection,
    coll_vfx: bpy.types.Collection,
) -> bpy.types.Object:
    """Sculpt a colossal looming purple-cored winged serpent/dragon silhouette."""
    root = bpy.data.objects.new("Colossal_Winged_Beast", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll_hero)
    root.location = loc

    # Coiled serpentine torso & looming horned head via tapered Bezier spline
    body_curve = bpy.data.curves.new("Beast_SerpentBody", "CURVE")
    body_curve.dimensions = "3D"
    body_curve.bevel_depth = 1.65
    body_curve.bevel_resolution = 5
    sp = body_curve.splines.new("BEZIER")
    sp.bezier_points.add(4)
    pts = [
        Vector((4.5, 4.0, -7.0)),
        Vector((1.8, 2.0, -2.5)),
        Vector((0.0, 0.0, 1.5)),
        Vector((-1.5, -1.8, 5.2)),
        Vector((0.4, -3.2, 6.4)),
    ]
    rads = [1.25, 1.05, 1.35, 0.85, 0.55]
    for pt, pos, r in zip(sp.bezier_points, pts, rads):
        pt.co = pos
        pt.radius = r
        pt.handle_left_type = "AUTO"
        pt.handle_right_type = "AUTO"
    body_obj = bpy.data.objects.new("Beast_Body", body_curve)
    bpy.context.scene.collection.objects.link(body_obj)
    scene_kit.link_to(body_obj, coll_hero)
    body_curve.materials.append(scale_mat)
    body_obj.parent = root

    # Towering bat/dragon wing silhouettes flanking left & right
    bm_w = bmesh.new()
    for side in (-1.0, 1.0):
        wing_pts = [
            Vector((side * 0.8, 0.4, 2.2)),
            Vector((side * 6.5, 1.8, 8.2)),
            Vector((side * 12.2, 2.5, 5.5)),
            Vector((side * 9.5, 1.5, 1.2)),
            Vector((side * 4.5, 0.8, -0.8)),
        ]
        v_list = [bm_w.verts.new(p) for p in wing_pts]
        bm_w.faces.new(v_list)
        # Wing crest rib
        bmesh.ops.create_cone(
            bm_w, cap_ends=True, cap_tris=False, segments=8,
            radius1=0.32, radius2=0.06, depth=9.5,
            matrix=Matrix.Translation((side * 5.2, 1.4, 5.2))
            @ Matrix.Rotation(side * math.radians(-52.0), 4, "Y"),
        )
    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    m_w = bpy.data.meshes.new("Beast_Wings_Mesh")
    bm_w.to_mesh(m_w)
    bm_w.free()
    wings = bpy.data.objects.new("Beast_Wings", m_w)
    bpy.context.scene.collection.objects.link(wings)
    scene_kit.link_to(wings, coll_hero)
    wings.data.materials.append(scale_mat)
    wings.parent = root

    # Crown horns
    for side in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cone_add(
            vertices=8, radius1=0.35, radius2=0.04, depth=2.6,
            location=(side * 1.1, -3.0, 7.6),
            rotation=(math.radians(-18.0), side * math.radians(28.0), 0.0),
        )
        horn = bpy.context.active_object
        horn.name = f"Beast_Horn_{side:+.0f}"
        scene_kit.link_to(horn, coll_hero)
        horn.data.materials.append(scale_mat)
        horn.parent = root

    # Glowing dark-violet / purple weak-point chest core
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=1.25, location=(0.0, -1.2, 1.8))
    core = bpy.context.active_object
    core.name = "Beast_Purple_Core"
    scene_kit.link_to(core, coll_vfx)
    core.data.materials.append(core_mat)
    core.parent = root

    # Subtle menacing wing/body heave across frames
    scene_kit.key_transform(
        root,
        1,
        frames,
        loc_start=(loc[0], loc[1], loc[2] - 0.5),
        loc_end=(loc[0] + 0.6, loc[1] - 0.8, loc[2] + 0.6),
        rot_start_deg=(-3.0, 0.0, 8.0),
        rot_end_deg=(3.0, 0.0, 14.0),
    )
    return root


def _build_animated_golden_ribbon(
    name: str,
    ctrl_pts: list[tuple[float, float, float]],
    radius: float,
    mat: bpy.types.Material,
    f_start: int,
    f_end: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a Bezier golden energy loop with animated bevel_factor_end trim."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 4
    curve.use_fill_caps = True
    sp = curve.splines.new("BEZIER")
    sp.bezier_points.add(len(ctrl_pts) - 1)
    for pt, pos in zip(sp.bezier_points, ctrl_pts):
        pt.co = Vector(pos)
        pt.handle_left_type = "AUTO"
        pt.handle_right_type = "AUTO"

    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    curve.materials.append(mat)

    curve.bevel_factor_start = 0.0
    curve.bevel_factor_end = 0.15
    curve.keyframe_insert("bevel_factor_end", frame=f_start)
    curve.bevel_factor_end = 1.0
    curve.keyframe_insert("bevel_factor_end", frame=f_end)
    return obj


def _build_radial_sunburst(
    center: tuple[float, float, float],
    frames: int,
    f_burst_start: int,
    core_mat: bpy.types.Material,
    ray_mat: bpy.types.Material,
    coll_vfx: bpy.types.Collection,
    coll_lit: bpy.types.Collection,
) -> None:
    """Build blinding radial golden volumetric god-ray burst + shockwave ring for Beat 3."""
    root = bpy.data.objects.new("Radial_Sunburst_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll_vfx)
    root.location = center

    # Incandescent core sphere
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.15)
    core = bpy.context.active_object
    core.name = "Sunburst_Core"
    scene_kit.link_to(core, coll_vfx)
    core.data.materials.append(core_mat)
    core.parent = root

    # 18 radial volumetric god-ray cones bursting outward
    rng = random.Random(808)
    for i in range(18):
        ang = (i / 18.0) * math.tau + rng.uniform(-0.08, 0.08)
        pitch_j = rng.uniform(-12.0, 12.0)
        ray_len = rng.uniform(12.0, 22.0)
        r_tip = rng.uniform(0.55, 1.45)
        bpy.ops.mesh.primitive_cone_add(
            vertices=12,
            radius1=0.14,
            radius2=r_tip,
            depth=ray_len,
            location=(math.cos(ang) * ray_len * 0.5, rng.uniform(-0.5, 0.5), math.sin(ang) * ray_len * 0.5),
            rotation=(math.radians(pitch_j), math.radians(90.0) - ang, 0.0),
        )
        ray = bpy.context.active_object
        ray.name = f"Sunburst_GodRay_{i:02d}"
        scene_kit.link_to(ray, coll_vfx)
        ray.data.materials.append(ray_mat)
        ray.parent = root

    # Expanding shockwave ring
    bpy.ops.mesh.primitive_torus_add(
        major_radius=2.2,
        minor_radius=0.14,
        major_segments=48,
        minor_segments=10,
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    shock = bpy.context.active_object
    shock.name = "Sunburst_Shockwave"
    scene_kit.link_to(shock, coll_vfx)
    shock.data.materials.append(ray_mat)
    shock.parent = root

    # Keep hidden/tiny before Beat 3 explosion, then explode outward!
    root.scale = (0.01, 0.01, 0.01)
    root.keyframe_insert("scale", frame=1)
    root.keyframe_insert("scale", frame=max(1, f_burst_start - 1))
    root.scale = (0.45, 0.45, 0.45)
    root.keyframe_insert("scale", frame=f_burst_start)
    root.scale = (1.35, 1.35, 1.35)
    root.keyframe_insert("scale", frame=frames)

    shock.scale = (0.5, 0.5, 0.5)
    shock.keyframe_insert("scale", frame=f_burst_start)
    shock.scale = (4.2, 4.2, 4.2)
    shock.keyframe_insert("scale", frame=frames)

    # Blazing point light piercing the storm mist during Beat 3
    pt = scene_kit.add_point_light("Sunburst_Climax_Light", loc=center, energy=100.0, color=(1.0, 0.78, 0.28), radius=1.2, coll=coll_lit)
    pt.data.energy = 100.0
    pt.data.keyframe_insert("energy", frame=1)
    pt.data.keyframe_insert("energy", frame=max(1, f_burst_start - 1))
    pt.data.energy = 55000.0
    pt.data.keyframe_insert("energy", frame=f_burst_start)
    pt.data.energy = 75000.0
    pt.data.keyframe_insert("energy", frame=frames)


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("REF0008_Env")
    col_hero = scene_kit.make_collection("REF0008_Hero")
    col_vfx = scene_kit.make_collection("REF0008_VFX")
    col_lit = scene_kit.make_collection("REF0008_Lights")

    # Cold storm-grey slate atmosphere
    scene_kit.setup_world_sky(
        horizon_col=(0.14, 0.17, 0.20, 1.0),
        mid_col=(0.075, 0.095, 0.125, 1.0),
        zenith_col=(0.025, 0.032, 0.052, 1.0),
        strength=0.85,
        sun_dir=(0.1, 0.85, 0.45),
        sun_col=(0.65, 0.72, 0.82, 1.0),
        sun_glow_power=10.0,
    )

    mat_storm_sea = scene_kit.make_painterly_mat(
        "Mat_Storm_SlateSea",
        (0.015, 0.022, 0.030, 1.0),
        (0.055, 0.075, 0.092, 1.0),
        (0.14, 0.17, 0.20, 1.0),
        roughness=0.38,
        bump_strength=0.45,
        noise_scale=5.0,
    )
    mat_beast_scale = scene_kit.make_painterly_mat(
        "Mat_Beast_DarkViolet",
        (0.020, 0.014, 0.038, 1.0),
        (0.065, 0.045, 0.11, 1.0),
        (0.16, 0.10, 0.24, 1.0),
        roughness=0.58,
        bump_strength=0.35,
    )
    mat_purple_core = scene_kit.make_emissive_mat("Mat_Beast_PurpleCore", (0.62, 0.12, 1.0, 1.0), strength=22.0)
    mat_crimson_tunic = scene_kit.make_painterly_mat(
        "Mat_Hero_CrimsonTunic",
        (0.16, 0.012, 0.015, 1.0),
        (0.55, 0.038, 0.045, 1.0),
        (0.88, 0.14, 0.12, 1.0),
        roughness=0.48,
    )
    mat_gold_ribbon = scene_kit.make_emissive_mat("Mat_Gold_LoopRibbon", (1.0, 0.72, 0.18, 1.0), strength=22.0)
    mat_sunburst_core = scene_kit.make_emissive_mat("Mat_Sunburst_Core", (1.0, 0.90, 0.55, 1.0), strength=36.0)
    mat_godray = _make_translucent_ray_mat("Mat_GodRay_Shaft", (1.0, 0.74, 0.24, 1.0), strength=14.0, opacity=0.38)

    # Turbulent storm-grey ridge/ocean floor below
    scene_kit.add_terrain("Storm_Slate_Floor", size=240.0, subdivisions=72, hill_amp=3.2, seed=88, mat=mat_storm_sea, coll=col_env)

    # Colossal looming purple-cored winged beast filling upper-left of Beat 1 & center of Beat 3
    beast_pos = (-3.2, 22.0, 9.5)
    _build_winged_beast(beast_pos, mat_beast_scale, mat_purple_core, frames, col_hero, col_vfx)

    # Beat 1 & 3 Crimson-tunic climbing hero (bottom-right leaping up toward beast core)
    hero_climb = scene_kit.import_hero(
        "arjuna_bare",
        "Hero_Aerial_Climb",
        loc=(3.4, 3.2, 2.2),
        rot_deg=(-28.0, -14.0, 22.0),
        target_height=1.88,
        ground=False,
        mat=mat_crimson_tunic,
        coll=col_hero,
    )
    f_cut1 = max(2, round(frames * 0.36))
    f_cut2 = max(f_cut1 + 2, round(frames * 0.62))
    if hero_climb:
        scene_kit.key_transform(
            hero_climb,
            1,
            f_cut1,
            loc_start=(3.6, 2.5, 1.8),
            loc_end=(1.8, 8.5, 5.2),
            rot_start_deg=(-22.0, -12.0, 24.0),
            rot_end_deg=(-36.0, -18.0, 18.0),
        )

    # Animated Bezier golden energy loops leading eye from bottom-right hero straight up to beast core
    _build_animated_golden_ribbon(
        "Golden_Surge_Loop_A",
        [(3.8, 2.2, 1.8), (5.2, 5.8, 4.6), (0.8, 10.5, 7.8), (-3.0, 15.5, 9.5), (-3.2, 20.8, 11.2)],
        radius=0.11,
        mat=mat_gold_ribbon,
        f_start=1,
        f_end=f_cut1,
        coll=col_vfx,
    )
    _build_animated_golden_ribbon(
        "Golden_Surge_Loop_B",
        [(3.2, 2.8, 2.2), (1.2, 7.2, 3.8), (2.4, 12.8, 7.4), (-1.5, 17.6, 10.6), (-3.2, 20.8, 11.2)],
        radius=0.075,
        mat=mat_gold_ribbon,
        f_start=1,
        f_end=f_cut1,
        coll=col_vfx,
    )

    # Beat 2 (x = 120): Medium Hero Close-Up with circular martial hand forms & forearm rings
    m_cx, m_cy, m_cz = 120.0, 0.0, 0.0
    hero_martial = scene_kit.import_hero(
        "arjuna_bare",
        "Hero_Martial_CloseUp",
        loc=(m_cx, m_cy, m_cz),
        rot_deg=(0.0, 0.0, 174.0),
        target_height=1.90,
        ground=True,
        mat=mat_crimson_tunic,
        coll=col_hero,
    )
    if hero_martial:
        inv_s = 1.0 / max(0.05, hero_martial.scale[0])
        # Circular golden martial energy rings orbiting left & right forearms
        for side_tag, rx, rz in (("L", -0.42, 1.28), ("R", 0.44, 1.38)):
            for r_i in range(3):
                bpy.ops.mesh.primitive_torus_add(
                    major_radius=(0.14 + r_i * 0.04) * inv_s,
                    minor_radius=0.015 * inv_s,
                    major_segments=32,
                    minor_segments=8,
                    location=(rx * inv_s, (-0.18 - r_i * 0.08) * inv_s, rz * inv_s),
                    rotation=(math.radians(78.0), 0.0, math.radians(15.0 * r_i)),
                )
                ring = bpy.context.active_object
                ring.name = f"Martial_ForearmRing_{side_tag}_{r_i}"
                scene_kit.link_to(ring, col_vfx)
                ring.data.materials.append(mat_gold_ribbon)
                ring.parent = hero_martial
                scene_kit.key_transform(ring, f_cut1, f_cut2, rot_start_deg=(78.0, 0.0, 0.0), rot_end_deg=(78.0, 180.0, 20.0))

        scene_kit.key_transform(hero_martial, f_cut1, f_cut2, rot_start_deg=(0.0, 0.0, 166.0), rot_end_deg=(0.0, 0.0, 184.0))

    scene_kit.add_area_light(
        "Martial_Storm_Rim",
        loc=(m_cx - 2.5, m_cy + 3.5, m_cz + 3.2),
        target=(m_cx, m_cy, m_cz + 1.35),
        energy=1200.0,
        size=4.0,
        color=(0.55, 0.72, 0.92),
        coll=col_lit,
    )
    scene_kit.add_point_light("Martial_Gold_Fill", loc=(m_cx, m_cy - 0.6, m_cz + 1.35), energy=260.0, color=(1.0, 0.74, 0.25), radius=0.4, coll=col_lit)

    # Beat 3: Blinding radial golden volumetric god-rays exploding from center beast impact
    _build_radial_sunburst(
        center=(beast_pos[0], beast_pos[1] - 1.5, beast_pos[2] + 1.8),
        frames=frames,
        f_burst_start=f_cut2 + 1,
        core_mat=mat_sunburst_core,
        ray_mat=mat_godray,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )

    # Cold storm-grey volumetric scatter box spanning main arena for crisp light shafts
    scene_kit.add_volumetric_box(
        "Storm_Scatter_Volume",
        loc=(0.0, 12.0, 8.0),
        scale=(54.0, 56.0, 26.0),
        density=0.015,
        color=(0.45, 0.52, 0.60, 1.0),
        anisotropy=0.72,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Climax_Golden_Sparks",
        count=80,
        origin_box=((-7.0, 2.0), (14.0, 24.0), (5.0, 16.0)),
        vel_range=((-3.5, 3.5), (-3.0, 1.5), (-2.5, 3.5)),
        radius=0.055,
        mat=mat_gold_ribbon,
        frames=frames,
        seed=808,
        streak_scale=(0.4, 0.4, 2.6),
        coll=col_vfx,
    )

    # Storm lighting
    scene_kit.add_sun("Storm_Overcast_Key", rot_deg=(48.0, -18.0, 24.0), energy=2.4, color=(0.56, 0.68, 0.82), angle_deg=8.0, coll=col_lit)
    scene_kit.add_point_light("Beast_Core_Glow", loc=(beast_pos[0], beast_pos[1] - 2.0, beast_pos[2] + 1.8), energy=4800.0, color=(0.68, 0.22, 1.0), radius=1.5, coll=col_lit)

    # Multi-beat dynamic camera: OTS aerial follow -> steady martial pedestal -> wide radial shockwave
    cam_data = bpy.data.cameras.new("Ref0008_Cam")
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.5
    cam = bpy.data.objects.new("Ref0008_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    hero_frame = max(f_cut2 + 1, min(frames, round(frames * 0.80)))

    for f in range(1, frames + 1):
        if f <= f_cut1:
            t = (f - 1) / max(1, f_cut1 - 1)
            pos = Vector((5.2 - 1.2 * t, -0.5 + 4.5 * t, 0.95 + 2.4 * t))
            tgt = Vector((-1.8, 17.5, 8.8 + 1.4 * t))
            lens = 24.0
        elif f <= f_cut2:
            t = (f - f_cut1 - 1) / max(1, f_cut2 - f_cut1 - 1)
            pos = Vector((m_cx + 0.35 * t, m_cy - 2.65 + 0.25 * t, m_cz + 1.32))
            tgt = Vector((m_cx, m_cy, m_cz + 1.38))
            lens = 42.0
        else:
            t = (f - f_cut2 - 1) / max(1, frames - f_cut2 - 1)
            pos = Vector((2.8 + 2.4 * t, -5.5 - 4.2 * t, 2.2 - 0.5 * t))
            tgt = Vector((beast_pos[0] * 0.7, beast_pos[1] - 2.0, beast_pos[2] + 1.8))
            lens = 22.0

        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        cam_data.dof.focus_distance = max(1.0, (tgt - pos).length * 0.9)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.keyframe_insert("lens", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return hero_frame
