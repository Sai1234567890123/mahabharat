"""CON-0004: EP01 / Sky — Aerial Agneyastra Descent (Battlefield Drop).

Matches manifest CON-0004 & primary reference REF-0002:
- Plunging fiery celestial arrow (BowArrow + procedural glowing Agneyastra
  spear-blade/corona) & armored warrior silhouette tearing diagonally downward
  through dark layered storm cloud planes/volumetrics toward Kurukshetra below.
- Heavy fiery amber backlight trail & animated spark streaks.
- Steep low-to-high freefall tracking camera.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler

import scene_kit


def _make_translucent_fire_mat(
    name: str,
    color: tuple[float, float, float, float],
    strength: float = 8.0,
) -> bpy.types.Material:
    """Soft noisy fire-plasma shader that fades at grazing/thin edges instead of blocking silhouettes."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.38, 0.38, 0.38, 1.0)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def _build_celestial_agneyastra(
    name: str,
    mat_gold: bpy.types.Material,
    mat_fire: bpy.types.Material,
    mat_core: bpy.types.Material,
    mat_shock: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a monumental glowing Agneyastra spear-arrow wrapping BowArrow.fbx."""
    root = bpy.data.objects.new(name, None)
    root.empty_display_type = "PLAIN_AXES"
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    ba = scene_kit.import_mesh(
        "BowArrow",
        f"{name}_BaseArrow",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 90.0, 0.0),
        target_size=4.2,
        ground=False,
        mat=mat_gold,
        coll=coll,
    )
    if ba:
        ba.parent = root

    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=8,
        radius1=0.01,
        radius2=0.26,
        depth=1.55,
    )
    for v in bm.verts:
        v.co.z -= 2.15

    shaft = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=8,
        radius1=0.085,
        radius2=0.045,
        depth=3.8,
    )
    for v in shaft["verts"]:
        v.co.z += 0.25

    mesh = bpy.data.meshes.new(f"{name}_AstraHead_Mesh")
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    head_obj = bpy.data.objects.new(f"{name}_AstraHead", mesh)
    bpy.context.scene.collection.objects.link(head_obj)
    scene_kit.link_to(head_obj, coll)
    head_obj.parent = root
    head_obj.data.materials.append(mat_core)

    # Translucent glowing Mach shock-cone around spearhead
    bpy.ops.mesh.primitive_cone_add(
        vertices=32,
        radius1=0.95,
        radius2=0.05,
        depth=2.4,
        location=(0.0, 0.0, -1.25),
    )
    shock = bpy.context.active_object
    shock.name = f"{name}_ShockCone"
    shock.parent = root
    bpy.ops.object.shade_smooth()
    shock.data.materials.append(mat_shock)
    scene_kit.link_to(shock, coll)

    for idx, (z_off, rad) in enumerate(((0.1, 0.48), (1.1, 0.36), (2.1, 0.24))):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rad,
            minor_radius=0.022,
            location=(0.0, 0.0, z_off),
        )
        ring = bpy.context.active_object
        ring.name = f"{name}_Ring_{idx}"
        ring.parent = root
        ring.data.materials.append(mat_fire if idx > 0 else mat_core)
        scene_kit.link_to(ring, coll)

    return root


def _build_storm_cloud_canyon(coll: bpy.types.Collection, seed: int = 33) -> list[bpy.types.Object]:
    """Layered organic dark storm cloud masses flanking a clear central descent canyon."""
    rng = random.Random(seed)
    cloud_mat = scene_kit.make_painterly_mat(
        "Mat_StormCanyon_Cloud",
        dark_col=(0.006, 0.008, 0.018, 1.0),
        mid_col=(0.020, 0.024, 0.044, 1.0),
        bright_col=(0.18, 0.085, 0.030, 1.0),
        roughness=0.90,
        metallic=0.0,
        bump_strength=0.45,
        noise_scale=2.2,
    )
    clouds: list[bpy.types.Object] = []
    for i in range(12):
        side = -1.0 if i % 2 == 0 else 1.0
        cx = side * rng.uniform(7.5, 14.5)
        cy = rng.uniform(3.5, 19.0)
        cz = 6.0 - i * 2.4
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rng.uniform(3.2, 5.2), location=(cx, cy, cz))
        c = bpy.context.active_object
        c.name = f"CloudWall_{i:02d}"
        c.scale = (rng.uniform(1.3, 1.9), rng.uniform(1.0, 1.5), rng.uniform(0.45, 0.72))
        bpy.ops.object.shade_smooth()
        bm = bmesh.new()
        bm.from_mesh(c.data)
        ox, oy = rng.uniform(0, 40), rng.uniform(0, 40)
        for v in bm.verts:
            disp = 1.0 + 0.30 * math.sin((v.co.x + ox) * 1.1) * math.cos((v.co.y + oy) * 1.0)
            v.co.x *= disp
            v.co.y *= disp
            v.co.z *= 1.0 + 0.35 * math.sin((v.co.x - v.co.y + oy) * 1.2)
        bm.normal_update()
        bm.to_mesh(c.data)
        bm.free()
        c.data.materials.append(cloud_mat)
        scene_kit.link_to(c, coll)
        clouds.append(c)
    return clouds


def build(spec: dict, frames: int = 48) -> int:
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.25

    env_coll = scene_kit.make_collection("ENV_StormSkyAndKurukshetra")
    hero_coll = scene_kit.make_collection("HERO_AgneyastraAndWarrior")
    vfx_coll = scene_kit.make_collection("VFX_ThermalWakeAndSparks")
    cam_coll = scene_kit.make_collection("CAM_And_Lights")

    # Dark storm sky with fiery amber glow near the upper-left descent origin
    scene_kit.setup_world_sky(
        horizon_col=(0.065, 0.022, 0.008, 1.0),
        mid_col=(0.010, 0.012, 0.026, 1.0),
        zenith_col=(0.001, 0.002, 0.008, 1.0),
        strength=0.32,
        sun_dir=(-0.55, 0.45, 0.70),
        sun_col=(1.0, 0.48, 0.12, 1.0),
        sun_glow_power=18.0,
    )

    # Subtle volumetric storm smoke in the cloud canyon (low density to keep chiaroscuro crisp)
    scene_kit.add_volumetric_box(
        name="Storm_Vol_Smoke",
        loc=(0.0, 8.0, -4.0),
        scale=(42.0, 26.0, 48.0),
        density=0.0024,
        color=(1.0, 0.48, 0.14, 1.0),
        anisotropy=0.65,
        coll=env_coll,
    )

    # Kurukshetra battlefield floor far below with warm battle-line embers
    mat_terrain = scene_kit.make_painterly_mat(
        "Mat_Kurukshetra_Night",
        dark_col=(0.010, 0.008, 0.006, 1.0),
        mid_col=(0.028, 0.018, 0.012, 1.0),
        bright_col=(0.075, 0.040, 0.018, 1.0),
        roughness=0.88,
        bump_strength=0.35,
        noise_scale=3.0,
    )
    terrain = scene_kit.add_terrain(
        "Kurukshetra_Below",
        size=240.0,
        subdivisions=64,
        hill_amp=3.2,
        seed=9,
        mat=mat_terrain,
        coll=env_coll,
    )
    terrain.location.z = -34.0

    mat_ember_ground = scene_kit.make_emissive_mat("Mat_Battle_Ember", (1.0, 0.36, 0.04, 1.0), strength=12.0)
    rng_g = random.Random(404)
    for i in range(20):
        gx = rng_g.uniform(-32.0, 32.0)
        gy = rng_g.uniform(-5.0, 45.0)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng_g.uniform(0.25, 0.55), location=(gx, gy, -33.5))
        em = bpy.context.active_object
        em.name = f"BattleLine_Fire_{i:02d}"
        em.data.materials.append(mat_ember_ground)
        scene_kit.link_to(em, env_coll)

    clouds = _build_storm_cloud_canyon(env_coll, seed=33)
    for idx, cld in enumerate(clouds):
        z0 = cld.location.z
        scene_kit.key_transform(
            cld,
            1,
            frames,
            loc_start=(cld.location.x, cld.location.y, z0),
            loc_end=(cld.location.x, cld.location.y, z0 + 7.5 + (idx % 3) * 1.4),
        )

    # Materials
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Celestial_BronzeGold",
        dark_col=(0.14, 0.08, 0.02, 1.0),
        mid_col=(0.55, 0.34, 0.08, 1.0),
        bright_col=(0.95, 0.72, 0.28, 1.0),
        roughness=0.24,
        metallic=0.92,
        noise_scale=10.0,
    )
    mat_fire_amber = scene_kit.make_emissive_mat("Mat_Agneyastra_Amber", (1.0, 0.38, 0.04, 1.0), strength=12.0)
    mat_fire_core = scene_kit.make_emissive_mat("Mat_Agneyastra_Core", (1.0, 0.82, 0.36, 1.0), strength=20.0)
    mat_fire_red = scene_kit.make_emissive_mat("Mat_Agneyastra_Crimson", (1.0, 0.12, 0.02, 1.0), strength=9.0)
    mat_shock_cone = _make_translucent_fire_mat("Mat_ShockCone_Soft", (1.0, 0.45, 0.06, 1.0), strength=7.5)
    mat_spark_cyan = scene_kit.make_emissive_mat("Mat_Agneyastra_CyanSpark", (0.18, 0.82, 1.0, 1.0), strength=16.0)

    # Plunging root moving diagonally across open sky corridor
    descent_root = bpy.data.objects.new("Agneyastra_Descent_Root", None)
    bpy.context.scene.collection.objects.link(descent_root)
    scene_kit.link_to(descent_root, hero_coll)

    astra = _build_celestial_agneyastra("Agneyastra_SpearArrow", mat_gold, mat_fire_amber, mat_fire_core, mat_shock_cone, hero_coll)
    astra.parent = descent_root
    astra.rotation_euler = Euler((math.radians(-14), math.radians(-38), math.radians(10)), "XYZ")

    warrior = scene_kit.import_hero(
        "karna",
        "SkyDive_Warrior",
        loc=(-1.45, 0.55, 1.75),
        rot_deg=(46.0, -32.0, -18.0),
        target_height=2.3,
        ground=False,
        coll=hero_coll,
    )
    if warrior:
        warrior.parent = descent_root

    bow = scene_kit.import_mesh(
        "SM_krk_great_bow",
        "GreatBow_Prop",
        loc=(-1.75, 0.35, 1.95),
        rot_deg=(35.0, -25.0, -40.0),
        target_size=1.8,
        ground=False,
        mat=mat_gold,
        coll=hero_coll,
    )
    if bow:
        bow.parent = descent_root

    cluster = scene_kit.import_mesh(
        "SM_krk_arrow_cluster",
        "Astra_SalvoCluster",
        loc=(-0.95, 1.35, 2.9),
        rot_deg=(-14.0, -38.0, 12.0),
        target_size=2.4,
        ground=False,
        mat=mat_fire_amber,
        coll=vfx_coll,
    )
    if cluster:
        cluster.parent = descent_root

    scene_kit.key_transform(
        descent_root,
        1,
        frames,
        loc_start=(-2.2, 1.2, 5.2),
        loc_end=(1.9, -0.4, -4.2),
        rot_start_deg=(0.0, 0.0, -4.0),
        rot_end_deg=(0.0, 0.0, 4.0),
    )

    # Fiery amber backlight wake trails behind the plunging spear-arrow
    wake_trails = [
        ("Wake_Core", (-3.8, 1.6, 10.2), (0.1, 0.1, -1.6), 0.25, 0.075, mat_fire_core),
        ("Wake_AmberA", (-4.4, 2.0, 11.2), (0.3, 0.3, -1.4), 1.2, 0.13, mat_fire_amber),
        ("Wake_AmberB", (-3.2, 1.4, 9.6), (-0.2, 0.5, -1.5), -1.0, 0.10, mat_fire_amber),
        ("Wake_Crimson", (-5.0, 2.4, 11.8), (0.6, 0.5, -0.8), 1.8, 0.085, mat_fire_red),
    ]
    for wname, p0, p1, lift, rad, mat in wake_trails:
        tr = scene_kit.add_energy_trail(wname, p0, p1, arc_lift=lift, radius=rad, mat=mat, coll=vfx_coll)
        tr.parent = descent_root

    # High-velocity spark streaks shooting backward-up along descent corridor
    scene_kit.add_animated_particles(
        prefix="Astra_AmberSpark",
        count=56,
        origin_box=((-5.0, 4.0), (-2.0, 3.5), (-4.0, 9.0)),
        vel_range=((-7.5, -3.5), (0.5, 2.5), (9.5, 19.0)),
        radius=0.024,
        mat=mat_fire_amber,
        frames=frames,
        seed=501,
        streak_scale=(0.20, 0.20, 5.4),
        coll=vfx_coll,
    )
    scene_kit.add_animated_particles(
        prefix="Astra_CyanSpark",
        count=26,
        origin_box=((-4.0, 3.5), (-2.0, 3.0), (-3.5, 8.0)),
        vel_range=((-6.5, -2.8), (0.2, 2.0), (10.0, 17.5)),
        radius=0.018,
        mat=mat_spark_cyan,
        frames=frames,
        seed=602,
        streak_scale=(0.18, 0.18, 4.2),
        coll=vfx_coll,
    )

    # Fiery amber backlight + sharp storm-blue rim light
    backlight = scene_kit.add_area_light(
        "Backlight_FieryAmber",
        loc=(-4.2, 4.8, 7.5),
        target=(0.0, 0.0, 0.0),
        energy=2800.0,
        size=4.2,
        color=(1.0, 0.44, 0.06),
        coll=cam_coll,
    )
    backlight.parent = descent_root

    astra_pt = scene_kit.add_point_light(
        "Astra_Tip_Flare",
        loc=(0.7, -0.5, -1.7),
        energy=1400.0,
        color=(1.0, 0.56, 0.14),
        radius=0.5,
        coll=cam_coll,
    )
    astra_pt.parent = descent_root

    scene_kit.add_area_light(
        "Rim_StormBlue",
        loc=(6.2, -4.5, 2.5),
        target=(0.0, 0.0, 0.0),
        energy=1200.0,
        size=3.8,
        color=(0.12, 0.64, 1.0),
        coll=cam_coll,
    )

    # Steep low-to-high freefall tracking camera staying tightly locked on descent_root
    scene_kit.add_animated_camera(
        name="Hero_Cam",
        loc_start=(1.4, -9.2, -2.6),
        loc_end=(4.0, -7.8, -8.8),
        target_start=(-1.8, 1.0, 4.4),
        target_end=(1.4, -0.3, -3.4),
        lens_mm=24.0,
        frames=frames,
        roll_start_deg=-15.0,
        roll_end_deg=-6.0,
        shake_amp=0.10,
        fstop=2.8,
        coll=cam_coll,
    )

    return max(1, min(frames, round(frames * 0.56)))
