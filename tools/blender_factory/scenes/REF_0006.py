"""Bespoke Blender scene module for REF-0006: Abyssal Rift, Isolated Flame & Red-Wasteland Hover Spear.

Matches REF-0006_Dfw1Loez37-.jpg & manifest spec:
- Beat 1 (F1): Jagged dark obsidian rock spires under an ominous magenta/electric-cyan
  cosmic sky rift with sweeping low-horizon camera.
- Beat 2 (F2): Isolated pitch-black void chamber focusing dead-center on a gold-wrapped
  flickering candle/diya flame with curling smoke wisps (macro match-cut).
- Beat 3 (F3, hero_frame): Red-wasteland full-body hover reveal (`karna`) with slow
  billowing cloak, crystalline magenta-cyan energy spear angled along the rule-of-thirds
  diagonal, drifting embers, jagged dark spires, and crimson volumetric ground mist.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_translucent_glow_mat(
    name: str,
    color: tuple[float, float, float, float],
    strength: float,
    opacity: float,
) -> bpy.types.Material:
    """Create a Blender 5.2 safe additive/translucent emission shader for wisps & energy."""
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


def _build_jagged_spire(
    name: str,
    loc: tuple[float, float, float],
    base_radius: float,
    height: float,
    tilt_deg: tuple[float, float, float],
    seed: int,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Sculpt a sharp craggy volcanic spire silhouette."""
    bpy.ops.mesh.primitive_cone_add(
        vertices=10,
        radius1=base_radius,
        radius2=base_radius * 0.08,
        depth=height,
        location=(0, 0, height * 0.5),
    )
    obj = bpy.context.active_object
    obj.name = name
    scene_kit.link_to(obj, coll)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    rng = random.Random(seed)
    for v in bm.verts:
        h_frac = (v.co.z + height * 0.5) / max(0.1, height)
        jag = (0.28 * (1.0 - 0.55 * h_frac)) * base_radius
        v.co.x += rng.uniform(-jag, jag)
        v.co.y += rng.uniform(-jag, jag)
        v.co.z += rng.uniform(-0.18, 0.18) * h_frac
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()

    obj.location = loc
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in tilt_deg), "XYZ")
    obj.data.materials.append(mat)
    return obj


def _build_dead_tree(
    name: str,
    loc: tuple[float, float, float],
    height: float,
    seed: int,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create twisted bare wasteland tree silhouette framing the crimson desert."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 0.065
    curve.bevel_resolution = 3
    rng = random.Random(seed)

    # Trunk + 4 gnarly branches
    trunk = curve.splines.new("BEZIER")
    trunk.bezier_points.add(3)
    pts = [
        Vector((0.0, 0.0, 0.0)),
        Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.2, 0.2), height * 0.35)),
        Vector((rng.uniform(-0.35, 0.35), rng.uniform(-0.25, 0.25), height * 0.70)),
        Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.3, 0.3), height)),
    ]
    radii = [1.0, 0.68, 0.42, 0.12]
    for pt, pos, rad in zip(trunk.bezier_points, pts, radii):
        pt.co = pos
        pt.radius = rad
        pt.handle_left_type = "AUTO"
        pt.handle_right_type = "AUTO"

    for b in range(4):
        sp = curve.splines.new("BEZIER")
        sp.bezier_points.add(2)
        ang = (b / 4.0) * math.tau + rng.uniform(-0.4, 0.4)
        z_start = height * rng.uniform(0.42, 0.78)
        reach = height * rng.uniform(0.32, 0.55)
        b_pts = [
            Vector((0.0, 0.0, z_start)),
            Vector((math.cos(ang) * reach * 0.55, math.sin(ang) * reach * 0.55, z_start + reach * 0.35)),
            Vector((math.cos(ang) * reach, math.sin(ang) * reach, z_start + reach * 0.85)),
        ]
        for pt, pos, rad in zip(sp.bezier_points, b_pts, (0.36, 0.20, 0.05)):
            pt.co = pos
            pt.radius = rad
            pt.handle_left_type = "AUTO"
            pt.handle_right_type = "AUTO"

    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.location = loc
    curve.materials.append(mat)
    return obj


def _build_zone_a_rift(
    center_y: float,
    rock_mat: bpy.types.Material,
    frames: int,
    coll_env: bpy.types.Collection,
    coll_vfx: bpy.types.Collection,
    coll_lit: bpy.types.Collection,
) -> None:
    """Zone A (F1): Jagged dark rock spires framing an ominous magenta/cyan sky rift."""
    # Ground ridge under Zone A
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=36, y_subdivisions=36, size=90.0, location=(0.0, center_y, 0.0))
    ground = bpy.context.active_object
    ground.name = "ZoneA_Abyssal_Floor"
    scene_kit.link_to(ground, coll_env)
    ground.data.materials.append(rock_mat)

    # Diagonal jagged spires framing the upper-left sky rift
    spire_specs = [
        ((-12.0, center_y + 18.0, -0.5), 4.2, 17.5, (8.0, 14.0, 10.0), 11),
        ((-6.5, center_y + 22.0, -0.5), 3.4, 13.0, (5.0, 18.0, -12.0), 12),
        ((10.5, center_y + 20.0, -0.5), 4.6, 15.0, (-6.0, -16.0, 22.0), 13),
        ((5.0, center_y + 26.0, -0.5), 3.2, 10.5, (4.0, -10.0, -8.0), 14),
        ((-1.5, center_y + 28.0, -0.5), 2.8, 7.5, (-8.0, 6.0, 15.0), 15),
        ((-16.5, center_y + 14.0, -0.5), 5.0, 21.0, (10.0, 20.0, 0.0), 16),
    ]
    for idx, (loc, rad, h, tilt, sd) in enumerate(spire_specs):
        _build_jagged_spire(f"ZoneA_Spire_{idx:02d}", loc, rad, h, tilt, sd, rock_mat, coll_env)

    # Cosmic magenta / electric-cyan eye rift floating high above the diagonal gap
    rift_center = (-2.2, center_y + 46.0, 17.5)
    mat_cyan_core = scene_kit.make_emissive_mat("Mat_Rift_CyanCore", (0.15, 0.88, 1.0, 1.0), strength=24.0)
    mat_mag_ring = _make_translucent_glow_mat("Mat_Rift_MagentaRing", (0.98, 0.12, 0.72, 1.0), strength=14.0, opacity=0.72)
    mat_violet_halo = _make_translucent_glow_mat("Mat_Rift_VioletHalo", (0.48, 0.06, 0.88, 1.0), strength=8.0, opacity=0.45)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.8, location=rift_center)
    core = bpy.context.active_object
    core.name = "SkyRift_Cyan_Core"
    core.scale = (2.6, 0.35, 0.95)
    core.rotation_euler = Euler((0.0, math.radians(-14.0), 0.0), "XYZ")
    scene_kit.link_to(core, coll_vfx)
    core.data.materials.append(mat_cyan_core)

    for tag, rad, min_r, sc, mat_r in (
        ("InnerAura", 5.2, 0.55, (1.85, 0.4, 0.72), mat_mag_ring),
        ("OuterCorona", 8.8, 1.15, (2.1, 0.4, 0.78), mat_violet_halo),
    ):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rad,
            minor_radius=min_r,
            major_segments=48,
            minor_segments=12,
            location=rift_center,
            rotation=(math.radians(90.0), math.radians(-14.0), 0.0),
        )
        ring = bpy.context.active_object
        ring.name = f"SkyRift_{tag}"
        ring.scale = sc
        scene_kit.link_to(ring, coll_vfx)
        ring.data.materials.append(mat_r)

    # Pulse rift core intensity across Beat 1
    core.scale = (2.2, 0.35, 0.80)
    core.keyframe_insert("scale", frame=1)
    core.scale = (2.8, 0.35, 1.15)
    core.keyframe_insert("scale", frame=max(2, round(frames * 0.25)))

    scene_kit.add_area_light(
        "Rift_Magenta_Key",
        loc=(-2.0, center_y + 38.0, 16.0),
        target=(0.0, center_y + 18.0, 5.0),
        energy=14000.0,
        size=12.0,
        color=(0.95, 0.16, 0.78),
        coll=coll_lit,
    )
    scene_kit.add_area_light(
        "Rift_Cyan_Rim",
        loc=(-4.0, center_y + 36.0, 18.0),
        target=(-6.0, center_y + 16.0, 7.0),
        energy=9000.0,
        size=8.0,
        color=(0.12, 0.85, 1.0),
        coll=coll_lit,
    )


def _build_zone_b_void_candle(
    center: tuple[float, float, float],
    gold_mat: bpy.types.Material,
    frames: int,
    coll_env: bpy.types.Collection,
    coll_vfx: bpy.types.Collection,
    coll_lit: bpy.types.Collection,
) -> None:
    """Zone B (F2): Isolated pitch-black void chamber with gold-wrapped flickering candle & smoke wisp."""
    cx, cy, cz = center

    # Enclosed light-tight pure black void cube (normals inward or solid shell)
    bpy.ops.mesh.primitive_cube_add(size=14.0, location=(cx, cy, cz + 2.0))
    chamber = bpy.context.active_object
    chamber.name = "Void_Chamber_Shell"
    scene_kit.link_to(chamber, coll_env)
    mat_void = scene_kit.make_flat_mat("Mat_PitchVoid", (0.002, 0.002, 0.003, 1.0), roughness=1.0)
    chamber.data.materials.append(mat_void)

    # Gold-wrapped candle / diya pedestal
    mat_wax = scene_kit.make_painterly_mat(
        "Mat_CandleWax",
        (0.32, 0.22, 0.10, 1.0),
        (0.68, 0.52, 0.28, 1.0),
        (0.95, 0.84, 0.58, 1.0),
        roughness=0.38,
    )
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.14, depth=0.52, location=(cx, cy, cz + 0.26))
    candle = bpy.context.active_object
    candle.name = "Void_Gold_Candle"
    scene_kit.link_to(candle, coll_env)
    candle.data.materials.append(mat_wax)

    # Ornate gold foil wrap band around lower candle
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.148, depth=0.34, location=(cx, cy, cz + 0.17))
    wrap = bpy.context.active_object
    wrap.name = "Void_Gold_Wrap"
    scene_kit.link_to(wrap, coll_env)
    wrap.data.materials.append(gold_mat)

    # Gold saucer lip
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.19,
        minor_radius=0.028,
        major_segments=32,
        minor_segments=10,
        location=(cx, cy, cz + 0.02),
    )
    dish = bpy.context.active_object
    dish.name = "Void_Gold_Saucer"
    scene_kit.link_to(dish, coll_env)
    dish.data.materials.append(gold_mat)

    # Wick
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.008, depth=0.06, location=(cx, cy, cz + 0.54))
    wick = bpy.context.active_object
    wick.name = "Void_Wick"
    scene_kit.link_to(wick, coll_env)
    wick.data.materials.append(mat_void)

    # Teardrop molten-gold flame + outer crimson-amber glow shell
    mat_flame_core = scene_kit.make_emissive_mat("Mat_Flame_Core", (1.0, 0.86, 0.36, 1.0), strength=32.0)
    mat_flame_halo = _make_translucent_glow_mat("Mat_Flame_Halo", (1.0, 0.36, 0.06, 1.0), strength=14.0, opacity=0.55)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.045, location=(cx, cy, cz + 0.64))
    flame = bpy.context.active_object
    flame.name = "Void_Flame_Core"
    scene_kit.link_to(flame, coll_vfx)
    flame.data.materials.append(mat_flame_core)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.078, location=(cx, cy, cz + 0.66))
    flame_halo = bpy.context.active_object
    flame_halo.name = "Void_Flame_Halo"
    scene_kit.link_to(flame_halo, coll_vfx)
    flame_halo.data.materials.append(mat_flame_halo)

    # Animate organic flickering flame & curling smoke wisp
    rng = random.Random(602)
    f_start = max(1, round(frames * 0.28))
    f_end = max(f_start + 2, round(frames * 0.58))
    for f in range(f_start, f_end + 1, 2):
        sx = rng.uniform(0.72, 1.08)
        sz = rng.uniform(1.6, 2.6)
        flame.scale = (sx, sx, sz)
        flame.rotation_euler = Euler((rng.uniform(-0.12, 0.12), rng.uniform(-0.16, 0.16), 0.0), "XYZ")
        flame.keyframe_insert("scale", frame=f)
        flame.keyframe_insert("rotation_euler", frame=f)

        flame_halo.scale = (sx * 1.15, sx * 1.15, sz * 1.18)
        flame_halo.keyframe_insert("scale", frame=f)

    # Curling smoke wisp ribbon above flame
    wisp_mat = _make_translucent_glow_mat("Mat_Smoke_Wisp", (0.95, 0.35, 0.68, 1.0), strength=3.2, opacity=0.28)
    wisp = scene_kit.add_energy_trail(
        "Void_Smoke_Wisp",
        p0=(cx, cy, cz + 0.76),
        p1=(cx + 0.18, cy - 0.05, cz + 1.55),
        arc_lift=0.14,
        radius=0.022,
        mat=wisp_mat,
        coll=coll_vfx,
    )
    scene_kit.key_transform(
        wisp,
        f_start,
        f_end,
        rot_start_deg=(0.0, 0.0, -8.0),
        rot_end_deg=(0.0, 0.0, 14.0),
    )

    # Warm flickering point light inside the dark void
    pt = scene_kit.add_point_light(
        "Void_Candle_Light",
        loc=(cx, cy - 0.08, cz + 0.68),
        energy=18.0,
        color=(1.0, 0.62, 0.18),
        radius=0.08,
        coll=coll_lit,
    )
    for f in range(f_start, f_end + 1, 2):
        pt.data.energy = rng.uniform(14.0, 26.0)
        pt.data.keyframe_insert("energy", frame=f)


def _build_crystalline_spear(
    name: str,
    mat_shaft: bpy.types.Material,
    mat_crystal: bpy.types.Material,
    mat_cyan: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build an emissive crystalline magenta-cyan energy spear."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.026, depth=2.95)
    shaft = bpy.context.active_object
    shaft.name = f"{name}_Shaft"
    scene_kit.link_to(shaft, coll)
    shaft.data.materials.append(mat_shaft)
    shaft.parent = root

    # Faceted crystalline spearhead + twin cross-guard crystals
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.11, radius2=0.004, depth=0.68, location=(0.0, 0.0, 1.72))
    head = bpy.context.active_object
    head.name = f"{name}_CrystalHead"
    scene_kit.link_to(head, coll)
    head.data.materials.append(mat_crystal)
    head.parent = root

    for idx, (ang, z_off, s_len) in enumerate(((55.0, 1.32, 0.36), (-55.0, 1.32, 0.36), (180.0, -1.52, 0.34))):
        bpy.ops.mesh.primitive_cone_add(
            vertices=5,
            radius1=0.055,
            radius2=0.004,
            depth=s_len,
            location=(math.sin(math.radians(ang)) * 0.14, 0.0, z_off),
            rotation=(0.0, math.radians(ang), 0.0),
        )
        shard = bpy.context.active_object
        shard.name = f"{name}_Shard_{idx}"
        scene_kit.link_to(shard, coll)
        shard.data.materials.append(mat_cyan if idx < 2 else mat_crystal)
        shard.parent = root

    return root


def _build_zone_c_wasteland_hover(
    rock_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    frames: int,
    coll_env: bpy.types.Collection,
    coll_hero: bpy.types.Collection,
    coll_vfx: bpy.types.Collection,
    coll_lit: bpy.types.Collection,
) -> int:
    """Zone C (F3): Red-wasteland full-body hover reveal with crystalline spear & drifting embers."""
    mat_red_earth = scene_kit.make_painterly_mat(
        "Mat_Crimson_Wasteland",
        (0.08, 0.01, 0.015, 1.0),
        (0.28, 0.028, 0.035, 1.0),
        (0.55, 0.075, 0.08, 1.0),
        roughness=0.90,
        bump_strength=0.42,
        noise_scale=7.5,
    )
    # Gradient crimson-horizon to abyssal-black sky dome shader so dark spires & neon spear pop
    mat_red_sky_wall = bpy.data.materials.new("Mat_Crimson_Horizon_Glow")
    nt_sky = mat_red_sky_wall.node_tree
    nt_sky.nodes.clear()
    out_s = nt_sky.nodes.new("ShaderNodeOutputMaterial")
    em_s = nt_sky.nodes.new("ShaderNodeEmission")
    em_s.inputs["Strength"].default_value = 1.25
    tc_s = nt_sky.nodes.new("ShaderNodeTexCoord")
    sep_s = nt_sky.nodes.new("ShaderNodeSeparateXYZ")
    rmp_s = nt_sky.nodes.new("ShaderNodeValToRGB")
    rmp_s.color_ramp.elements[0].position = 0.05
    rmp_s.color_ramp.elements[0].color = (0.72, 0.045, 0.12, 1.0)
    mid_s = rmp_s.color_ramp.elements.new(0.45)
    mid_s.color = (0.28, 0.015, 0.065, 1.0)
    rmp_s.color_ramp.elements[2].position = 0.88
    rmp_s.color_ramp.elements[2].color = (0.025, 0.005, 0.022, 1.0)
    nt_sky.links.new(tc_s.outputs["Generated"], sep_s.inputs["Vector"])
    nt_sky.links.new(sep_s.outputs["Z"], rmp_s.inputs["Fac"])
    nt_sky.links.new(rmp_s.outputs["Color"], em_s.inputs["Color"])
    nt_sky.links.new(em_s.outputs["Emission"], out_s.inputs["Surface"])

    mat_cloak = scene_kit.make_painterly_mat(
        "Mat_Hover_Cloak",
        (0.14, 0.01, 0.04, 1.0),
        (0.55, 0.03, 0.14, 1.0),
        (0.95, 0.18, 0.42, 1.0),
        roughness=0.44,
        emission_col=(0.85, 0.08, 0.25, 1.0),
        emission_strength=0.35,
    )
    mat_spear_mag = scene_kit.make_emissive_mat("Mat_Spear_Magenta", (0.98, 0.06, 0.68, 1.0), strength=7.5)
    mat_spear_cyan = scene_kit.make_emissive_mat("Mat_Spear_Cyan", (0.08, 0.85, 1.0, 1.0), strength=8.5)
    mat_spear_shaft = scene_kit.make_painterly_mat(
        "Mat_Spear_DarkGold",
        (0.06, 0.02, 0.05, 1.0),
        (0.28, 0.10, 0.22, 1.0),
        (0.85, 0.55, 0.18, 1.0),
        roughness=0.25,
        metallic=0.85,
        emission_col=(0.85, 0.10, 0.60, 1.0),
        emission_strength=1.2,
    )
    mat_ember = scene_kit.make_emissive_mat("Mat_Crimson_Ember", (1.0, 0.22, 0.10, 1.0), strength=7.5)

    scene_kit.add_terrain("ZoneC_Red_Wasteland", size=110.0, subdivisions=64, hill_amp=1.9, seed=606, mat=mat_red_earth, coll=coll_env)

    # Glowing crimson-magenta wasteland sky backdrop dome arc behind hero (+Y)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=38.0, depth=26.0, location=(0.0, 0.0, 11.0))
    backdrop = bpy.context.active_object
    backdrop.name = "ZoneC_Crimson_SkyDome"
    scene_kit.link_to(backdrop, coll_env)
    bm = bmesh.new()
    bm.from_mesh(backdrop.data)
    # Remove front/bottom faces so camera looking +Y sees an open glowing crimson horizon arc
    for f in list(bm.faces):
        if f.calc_center_median().y < -4.0 or abs(f.calc_center_median().z) > 12.8:
            bm.faces.remove(f)
    bm.to_mesh(backdrop.data)
    bm.free()
    backdrop.data.materials.append(mat_red_sky_wall)

    # Jagged dark wasteland spires & bare twisted trees framing the red wasteland
    for idx, (loc, rad, h, tilt) in enumerate([
        ((-7.5, 9.5, -0.4), 1.8, 7.2, (4.0, 8.0, 15.0)),
        ((7.8, 11.0, -0.4), 2.1, 8.4, (-5.0, -9.0, -22.0)),
        ((-12.5, 15.5, -0.4), 2.8, 11.0, (6.0, 11.0, 0.0)),
        ((12.0, 16.5, -0.4), 2.6, 10.2, (-4.0, -10.0, 18.0)),
    ]):
        _build_jagged_spire(f"ZoneC_Rock_{idx:02d}", loc, rad, h, tilt, 30 + idx, rock_mat, coll_env)

    for idx, (tx, ty, th) in enumerate([(-4.6, 5.2, 4.4), (5.2, 6.0, 4.8), (-9.2, 12.0, 5.8)]):
        _build_dead_tree(f"ZoneC_DeadTree_{idx:02d}", (tx, ty, 0.0), th, 70 + idx, rock_mat, coll_env)

    # Hovering Hero (`karna` fallback `arjuna`)
    hero = scene_kit.import_hero(
        "karna",
        "Hero_Wasteland_Hover",
        loc=(0.0, 0.0, 1.42),
        rot_deg=(0.0, 0.0, 12.0),
        target_height=1.90,
        ground=False,
        coll=coll_hero,
    )
    if hero is None:
        hero = scene_kit.import_hero("arjuna", "Hero_Wasteland_Hover", loc=(0.0, 0.0, 1.42), target_height=1.90, ground=False, coll=coll_hero)

    if hero is not None:
        inv_s = 1.0 / max(0.05, hero.scale[0])
        # Flowing cloak attached behind hero shoulders
        bm_c = bmesh.new()
        rows, cols = 8, 5
        grid = []
        for r in range(rows):
            u = r / (rows - 1)
            row = []
            for c in range(cols):
                v = (c / (cols - 1)) - 0.5
                row.append(bm_c.verts.new((v * (0.35 + 0.55 * u), 0.14 + u * 1.35, -u * 1.15 + 0.1 * math.sin(u * 4.0))))
            grid.append(row)
        for r in range(rows - 1):
            for c in range(cols - 1):
                bm_c.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
        m_c = bpy.data.meshes.new("Hover_Cloak_Mesh")
        bm_c.to_mesh(m_c)
        bm_c.free()
        cloak = bpy.data.objects.new("Hero_Hover_Cloak", m_c)
        bpy.context.scene.collection.objects.link(cloak)
        scene_kit.link_to(cloak, coll_hero)
        cloak.data.materials.append(mat_cloak)
        cloak.parent = hero
        cloak.scale = (inv_s, inv_s, inv_s)
        cloak.location = (0.0, 0.08 * inv_s, 1.48 * inv_s)

        # Diagonal crystalline energy spear held along right-side rule-of-thirds
        spear = _build_crystalline_spear("Crystalline_Energy_Spear", mat_spear_shaft, mat_spear_mag, mat_spear_cyan, coll_hero)
        spear.parent = hero
        spear.scale = (inv_s, inv_s, inv_s)
        spear.location = (0.58 * inv_s, -0.18 * inv_s, 0.86 * inv_s)
        spear.rotation_euler = Euler((math.radians(-16.0), math.radians(-38.0), math.radians(14.0)), "XYZ")

        # Hover float + subtle turntable rotation
        f_beat3 = max(1, round(frames * 0.56))
        scene_kit.key_transform(
            hero,
            f_beat3,
            frames,
            loc_start=(0.0, 0.0, 1.28),
            loc_end=(0.0, 0.0, 1.58),
            rot_start_deg=(0.0, 0.0, 22.0),
            rot_end_deg=(0.0, 0.0, -8.0),
        )

    # Volumetric red fog floor + drifting crimson/magenta embers
    scene_kit.add_volumetric_box(
        "Wasteland_Red_FogFloor",
        loc=(0.0, 4.0, 1.4),
        scale=(36.0, 34.0, 4.2),
        density=0.020,
        color=(0.85, 0.10, 0.20, 1.0),
        anisotropy=0.62,
        coll=coll_vfx,
    )
    scene_kit.add_animated_particles(
        "Wasteland_Ember",
        count=64,
        origin_box=((-5.5, 5.5), (-3.0, 7.5), (0.2, 4.2)),
        vel_range=((-0.35, 0.35), (-0.25, 0.25), (0.6, 1.8)),
        radius=0.020,
        mat=mat_ember,
        frames=frames,
        seed=606,
        streak_scale=(0.8, 0.8, 1.9),
        coll=coll_vfx,
    )

    # Hero rim & weapon lights
    scene_kit.add_area_light(
        "Wasteland_Magenta_BackRim",
        loc=(-1.5, 5.5, 3.8),
        target=(0.0, 0.0, 1.6),
        energy=2200.0,
        size=4.5,
        color=(1.0, 0.16, 0.62),
        coll=coll_lit,
    )
    scene_kit.add_area_light(
        "Wasteland_Cyan_SpearFill",
        loc=(2.8, -2.5, 2.2),
        target=(0.2, 0.0, 1.7),
        energy=850.0,
        size=3.0,
        color=(0.18, 0.88, 1.0),
        coll=coll_lit,
    )

    return max(1, min(frames, round(frames * 0.80)))


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("REF0006_Env")
    col_hero = scene_kit.make_collection("REF0006_Hero")
    col_vfx = scene_kit.make_collection("REF0006_VFX")
    col_lit = scene_kit.make_collection("REF0006_Lights")

    # Abyssal nocturnal magenta/indigo sky for Beat 1 rift
    scene_kit.setup_world_sky(
        horizon_col=(0.16, 0.02, 0.12, 1.0),
        mid_col=(0.04, 0.015, 0.08, 1.0),
        zenith_col=(0.006, 0.008, 0.022, 1.0),
        strength=0.65,
        sun_dir=(-0.15, 0.92, 0.36),
        sun_col=(0.95, 0.22, 0.78, 1.0),
        sun_glow_power=16.0,
    )

    mat_rock = scene_kit.make_painterly_mat(
        "Mat_Obsidian_Spire",
        (0.015, 0.012, 0.022, 1.0),
        (0.04, 0.032, 0.055, 1.0),
        (0.10, 0.075, 0.12, 1.0),
        roughness=0.78,
        bump_strength=0.45,
        noise_scale=7.0,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Molten_Gold",
        (0.28, 0.16, 0.03, 1.0),
        (0.82, 0.56, 0.14, 1.0),
        (1.0, 0.88, 0.42, 1.0),
        roughness=0.22,
        metallic=0.92,
    )

    _build_zone_a_rift(center_y=95.0, rock_mat=mat_rock, frames=frames, coll_env=col_env, coll_vfx=col_vfx, coll_lit=col_lit)
    _build_zone_b_void_candle(center=(140.0, 0.0, 0.0), gold_mat=mat_gold, frames=frames, coll_env=col_env, coll_vfx=col_vfx, coll_lit=col_lit)
    hero_frame = _build_zone_c_wasteland_hover(mat_rock, mat_gold, frames, col_env, col_hero, col_vfx, col_lit)

    # Multi-beat reveal camera with exact frame-by-frame cut & motion
    cam_data = bpy.data.cameras.new("Ref0006_Reveal_Cam")
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new("Ref0006_Reveal_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    f_cut1 = max(2, round(frames * 0.28))
    f_cut2 = max(f_cut1 + 2, round(frames * 0.56))

    for f in range(1, frames + 1):
        if f <= f_cut1:
            t = (f - 1) / max(1, f_cut1 - 1)
            pos = Vector((3.5 - 5.0 * t, 95.0 - 2.0, 1.2 + 0.6 * t))
            tgt = Vector((-2.2, 95.0 + 36.0, 12.5 + 2.5 * t))
            lens = 24.0
        elif f <= f_cut2:
            t = (f - f_cut1 - 1) / max(1, f_cut2 - f_cut1 - 1)
            pos = Vector((140.0, -1.65 + 0.45 * t, 0.62))
            tgt = Vector((140.0, 0.0, 0.60 + 0.05 * t))
            lens = 50.0
        else:
            t = (f - f_cut2 - 1) / max(1, frames - f_cut2 - 1)
            pos = Vector((0.45 + 0.85 * t, -5.0 - 2.0 * t, 1.25 + 0.25 * t))
            tgt = Vector((0.0, 0.0, 1.75))
            lens = 30.0

        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        cam_data.dof.focus_distance = max(0.8, (tgt - pos).length)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.keyframe_insert("lens", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return hero_frame
