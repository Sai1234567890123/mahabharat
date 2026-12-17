"""REF-0003: Wide epic low-angle devotional tableau with backlit monumental deity & foreground torch silhouettes."""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_silhouette_mat(name: str, base_col: tuple[float, float, float, float] = (0.014, 0.010, 0.009, 1.0)) -> bpy.types.Material:
    return scene_kit.make_painterly_mat(
        name,
        dark_col=(base_col[0] * 0.6, base_col[1] * 0.6, base_col[2] * 0.6, 1.0),
        mid_col=base_col,
        bright_col=(base_col[0] * 1.8, base_col[1] * 1.5, base_col[2] * 1.3, 1.0),
        roughness=0.82,
        metallic=0.05,
        bump_strength=0.12,
        noise_scale=6.0,
    )


def _add_radial_halo(
    loc: tuple[float, float, float],
    radius: float,
    coll: bpy.types.Collection,
    frames: int,
) -> list[bpy.types.Object]:
    objs: list[bpy.types.Object] = []

    # Soft radial gradient emissive disc behind the deity
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=radius, fill_type="NGON", location=loc)
    disc = bpy.context.active_object
    disc.name = "Divine_Halo_Disc"
    disc.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
    disc.visible_shadow = False
    scene_kit.link_to(disc, coll)

    mat = bpy.data.materials.new("Mat_Divine_Halo_Grad")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    inv_r = 1.0 / max(0.01, radius)
    mp.inputs["Scale"].default_value = (inv_r, inv_r, inv_r)
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.0
    rmp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rmp.color_ramp.elements[1].position = 0.94
    rmp.color_ramp.elements[1].color = (1.0, 0.62, 0.16, 1.0)
    mid = rmp.color_ramp.elements.new(0.45)
    mid.color = (0.78, 0.30, 0.05, 1.0)
    em.inputs["Strength"].default_value = 3.8
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    disc.data.materials.append(mat)
    objs.append(disc)

    # Animate subtle divine breath on halo strength
    strength_inp = em.inputs["Strength"]
    for f, val in ((1, 3.4), (max(2, frames // 2), 4.4), (frames, 3.5)):
        strength_inp.default_value = val
        strength_inp.keyframe_insert("default_value", frame=f)

    # Ornate concentric golden halo rings
    ring_mat = scene_kit.make_emissive_mat("Mat_Halo_Ring_Gold", (1.0, 0.56, 0.12, 1.0), strength=3.6)
    for idx, (r_outer, minor_r) in enumerate(((radius * 0.84, 0.07), (radius * 1.03, 0.09))):
        bpy.ops.mesh.primitive_torus_add(
            major_segments=72,
            minor_segments=12,
            major_radius=r_outer,
            minor_radius=minor_r,
            location=(loc[0], loc[1] - 0.12 * (idx + 1), loc[2]),
        )
        ring = bpy.context.active_object
        ring.name = f"Divine_Halo_Ring_{idx}"
        ring.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
        ring.visible_shadow = False
        ring.data.materials.append(ring_mat)
        scene_kit.link_to(ring, coll)
        objs.append(ring)

    # Slow rotating mandala spoke wheel behind deity to break light into god-rays
    spoke_mat = scene_kit.make_emissive_mat("Mat_Halo_Spoke", (1.0, 0.62, 0.16, 1.0), strength=3.2)
    wheel = bpy.data.objects.new("Divine_Halo_Spokes", None)
    bpy.context.scene.collection.objects.link(wheel)
    wheel.location = (loc[0], loc[1] - 0.25, loc[2])
    scene_kit.link_to(wheel, coll)
    for i in range(18):
        ang = (2.0 * math.pi * i) / 18.0
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
        sp = bpy.context.active_object
        sp.name = f"Halo_Spoke_{i:02d}"
        sp.scale = (0.045, 0.04, radius * 1.28)
        sp.location = (math.sin(ang) * radius * 0.62, 0.0, math.cos(ang) * radius * 0.62)
        sp.rotation_euler = Euler((0.0, -ang, 0.0), "XYZ")
        sp.visible_shadow = True
        sp.data.materials.append(spoke_mat)
        scene_kit.link_to(sp, coll)
        sp.parent = wheel
    wheel.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    wheel.keyframe_insert("rotation_euler", frame=1)
    wheel.rotation_euler = Euler((0.0, math.radians(10.0), 0.0), "XYZ")
    wheel.keyframe_insert("rotation_euler", frame=frames)
    objs.append(wheel)
    return objs


def _add_praying_devotee_silhouette(
    idx: int,
    loc: tuple[float, float, float],
    scale_h: float,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a stylized kneeling/standing praying silhouette with raised arms."""
    root = bpy.data.objects.new(f"Devotee_Silhouette_{idx:02d}", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    scene_kit.link_to(root, coll)

    bm = bmesh.new()
    # Torso & draped shawl cone
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=12,
        radius1=0.28 * scale_h, radius2=0.14 * scale_h, depth=1.18 * scale_h,
        matrix=Euler((0, 0, 0)).to_matrix().to_4x4(),
    )
    for v in bm.verts:
        v.co.z += 0.59 * scale_h

    # Head ovoid
    bmesh.ops.create_icosphere(
        bm, subdivisions=2, radius=0.095 * scale_h,
        matrix=Matrix.Translation((0, 0, 1.30 * scale_h)) @ Matrix.Diagonal((0.88, 0.88, 1.12, 1.0)),
    )

    # Raised praying/reaching arms
    for side in (-1.0, 1.0):
        mat_arm = (
            Matrix.Translation((side * 0.19 * scale_h, 0.08 * scale_h, 1.34 * scale_h))
            @ Euler((math.radians(-22.0), math.radians(side * 24.0), 0.0)).to_matrix().to_4x4()
        )
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=8,
            radius1=0.045 * scale_h, radius2=0.032 * scale_h, depth=0.55 * scale_h,
            matrix=mat_arm,
        )

    mesh = bpy.data.meshes.new(f"Devotee_Mesh_{idx:02d}")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(f"Devotee_Body_{idx:02d}", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    scene_kit.link_to(obj, coll)
    obj.parent = root
    return root


def _add_mashal_torch(
    idx: int,
    base_loc: tuple[float, float, float],
    height: float,
    staff_mat: bpy.types.Material,
    flame_mat: bpy.types.Material,
    coll: bpy.types.Collection,
    frames: int,
    seed: int,
) -> bpy.types.Object:
    rng = random.Random(seed)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=8, radius=0.032, depth=height,
        location=(base_loc[0], base_loc[1], base_loc[2] + height * 0.5),
    )
    staff = bpy.context.active_object
    staff.name = f"Mashal_Staff_{idx:02d}"
    staff.data.materials.append(staff_mat)
    scene_kit.link_to(staff, coll)

    flame_pos = (base_loc[0], base_loc[1], base_loc[2] + height + 0.08)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.095, location=flame_pos)
    flame = bpy.context.active_object
    flame.name = f"Mashal_Flame_{idx:02d}"
    flame.scale = (0.85, 0.85, 1.45)
    flame.data.materials.append(flame_mat)
    flame.visible_shadow = False
    scene_kit.link_to(flame, coll)

    pt = scene_kit.add_point_light(
        f"Mashal_Light_{idx:02d}",
        loc=(flame_pos[0], flame_pos[1] - 0.08, flame_pos[2] + 0.05),
        energy=135.0,
        color=(1.0, 0.46, 0.10),
        radius=0.14,
        coll=coll,
    )
    # Keyframe subtle organic torch flicker
    base_e = rng.uniform(115.0, 155.0)
    for step in range(0, frames + 1, 6):
        f = max(1, min(frames, step if step > 0 else 1))
        pt.data.energy = base_e * rng.uniform(0.78, 1.24)
        pt.data.keyframe_insert("energy", frame=f)
    return pt


def _build_stepped_pedestal(loc: tuple[float, float, float], stone_mat: bpy.types.Material, coll: bpy.types.Collection) -> None:
    """Create a monumental Vedic tiered stone dais around SM_colossal_plinth."""
    plinth = scene_kit.import_mesh(
        "SM_colossal_plinth",
        "Monumental_Plinth",
        loc=(loc[0], loc[1], loc[2]),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=3.4,
        ground=True,
        mat=stone_mat,
        coll=coll,
    )
    tiers = [
        (9.5, 6.2, 1.1, 0.55),
        (6.8, 4.6, 1.1, 1.65),
        (4.4, 3.2, 1.0, 2.70),
    ]
    for i, (sx, sy, sz, cz) in enumerate(tiers):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(loc[0], loc[1], loc[2] + cz))
        b = bpy.context.active_object
        b.name = f"Altar_Tier_{i}"
        b.scale = (sx, sy, sz)
        b.data.materials.append(stone_mat)
        scene_kit.link_to(b, coll)
    if plinth is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=3.6, depth=3.4, location=(loc[0], loc[1], loc[2] + 1.7))
        c = bpy.context.active_object
        c.name = "Fallback_Plinth"
        c.data.materials.append(stone_mat)
        scene_kit.link_to(c, coll)


def build(spec: dict, frames: int = 48) -> int:
    env_coll = scene_kit.make_collection("Env")
    hero_coll = scene_kit.make_collection("Hero")
    crowd_coll = scene_kit.make_collection("Crowd")
    vfx_coll = scene_kit.make_collection("VFX")
    lights_coll = scene_kit.make_collection("Lights")
    cam_coll = scene_kit.make_collection("Cam")

    # 1. Atmospheric dusty ochre & burnt sienna sky with golden backlight glow
    scene_kit.setup_world_sky(
        horizon_col=(0.14, 0.062, 0.022, 1.0),
        mid_col=(0.065, 0.030, 0.012, 1.0),
        zenith_col=(0.012, 0.008, 0.007, 1.0),
        strength=0.35,
        sun_dir=(0.0, 0.96, 0.28),
        sun_col=(1.0, 0.56, 0.16, 1.0),
        sun_glow_power=16.0,
    )

    # 2. Volumetric incense / battlefield dust boxes for god-rays & pedestal mist falloff
    scene_kit.add_volumetric_box(
        name="Incense_Mist_Main",
        loc=(0.0, 10.0, 10.5),
        scale=(62.0, 48.0, 32.0),
        density=0.015,
        color=(0.94, 0.62, 0.28, 1.0),
        anisotropy=0.72,
        coll=vfx_coll,
    )
    scene_kit.add_volumetric_box(
        name="Ground_Mist_Bank",
        loc=(0.0, 9.0, 2.2),
        scale=(48.0, 26.0, 5.2),
        density=0.028,
        color=(0.82, 0.48, 0.20, 1.0),
        anisotropy=0.65,
        coll=vfx_coll,
    )

    # 3. Materials
    terrain_mat = scene_kit.make_painterly_mat(
        "Mat_Ochre_Earth",
        dark_col=(0.025, 0.014, 0.008, 1.0),
        mid_col=(0.085, 0.045, 0.020, 1.0),
        bright_col=(0.18, 0.10, 0.045, 1.0),
        roughness=0.88,
        bump_strength=0.32,
        noise_scale=6.0,
    )
    stone_mat = scene_kit.make_painterly_mat(
        "Mat_Sacred_Plinth",
        dark_col=(0.032, 0.022, 0.015, 1.0),
        mid_col=(0.11, 0.068, 0.035, 1.0),
        bright_col=(0.24, 0.14, 0.065, 1.0),
        roughness=0.76,
        metallic=0.12,
        bump_strength=0.28,
        noise_scale=9.0,
    )
    deity_bronze_mat = scene_kit.make_painterly_mat(
        "Mat_Deity_Bronze_Glow",
        dark_col=(0.016, 0.010, 0.008, 1.0),
        mid_col=(0.075, 0.042, 0.022, 1.0),
        bright_col=(0.24, 0.14, 0.055, 1.0),
        roughness=0.48,
        metallic=0.35,
        bump_strength=0.14,
        noise_scale=12.0,
    )
    crimson_silk_mat = scene_kit.make_painterly_mat(
        "Mat_Crimson_Uttariya",
        dark_col=(0.14, 0.014, 0.010, 1.0),
        mid_col=(0.45, 0.035, 0.020, 1.0),
        bright_col=(0.78, 0.12, 0.035, 1.0),
        roughness=0.52,
        metallic=0.12,
        emission_col=(0.65, 0.08, 0.02, 1.0),
        emission_strength=0.65,
    )
    crowd_sil_mat = _make_silhouette_mat("Mat_Crowd_Charcoal", (0.008, 0.006, 0.005, 1.0))
    flame_mat = scene_kit.make_emissive_mat("Mat_Torch_Flame", (1.0, 0.36, 0.04, 1.0), strength=12.0)
    ember_mat = scene_kit.make_emissive_mat("Mat_Incense_Ember", (1.0, 0.52, 0.12, 1.0), strength=8.0)

    # 4. Ground & monumental pedestal
    scene_kit.add_terrain("Sacred_Ground", size=140.0, subdivisions=64, hill_amp=1.2, seed=3, mat=terrain_mat, coll=env_coll)
    _build_stepped_pedestal((0.0, 14.5, 0.0), stone_mat, env_coll)

    # Distant ruined gopuram silhouettes flanking the shrine in mist
    for side in (-1.0, 1.0):
        scene_kit.import_mesh(
            "SM_Dwaraka_gopuram_0",
            f"Temple_Pylon_{'L' if side < 0 else 'R'}",
            loc=(side * 14.5, 21.0, 0.0),
            rot_deg=(0.0, 0.0, side * 12.0),
            target_height=14.0,
            ground=True,
            mat=stone_mat,
            coll=env_coll,
        )

    # 5. Monumental towering backlit deity (Krishna scaled to 10.8m on altar)
    deity = scene_kit.import_hero(
        "krishna",
        "Monumental_Krishna",
        loc=(0.0, 14.5, 3.15),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=10.8,
        ground=True,
        mat=deity_bronze_mat,
        coll=hero_coll,
    )
    if deity:
        deity.rotation_euler = Euler((0.0, 0.0, math.radians(-2.0)), "XYZ")
        deity.keyframe_insert("rotation_euler", frame=1)
        deity.rotation_euler = Euler((0.0, 0.0, math.radians(2.0)), "XYZ")
        deity.keyframe_insert("rotation_euler", frame=frames)

    # Flowing crimson sacred uttariya ribbons draping from the deity's shoulders
    for idx, (p0, p1, lift) in enumerate([
        ((-0.85, 14.4, 11.4), (-5.4, 15.2, 6.2), 1.4),
        ((0.85, 14.4, 11.4), (5.4, 15.2, 6.2), 1.4),
        ((-0.75, 14.3, 9.6), (-4.0, 14.9, 4.1), 0.8),
        ((0.75, 14.3, 9.6), (4.0, 14.9, 4.1), 0.8),
    ]):
        rib = scene_kit.add_energy_trail(
            f"Deity_Uttariya_{idx:02d}",
            p0=p0,
            p1=p1,
            arc_lift=lift,
            radius=0.22,
            mat=crimson_silk_mat,
            coll=hero_coll,
        )
        rib.scale = (1.0, 1.0, 1.0)
        rib.keyframe_insert("scale", frame=1)
        rib.scale = (1.05, 1.05, 1.03)
        rib.keyframe_insert("scale", frame=max(2, frames // 2))
        rib.scale = (1.0, 1.0, 1.0)
        rib.keyframe_insert("scale", frame=frames)

    # 6. Huge glowing golden-amber divine halo disc behind deity
    _add_radial_halo((0.0, 17.6, 10.6), radius=6.4, coll=vfx_coll, frames=frames)

    # 7. Foreground horizontal row of dark praying & torch-bearing silhouettes
    rng = random.Random(303)
    crowd_xs = [-5.8, -4.7, -3.7, -2.75, -1.85, -0.95, 0.0, 0.95, 1.85, 2.75, 3.7, 4.7, 5.8]
    for i, x in enumerate(crowd_xs):
        y = -2.2 + rng.uniform(-0.55, 0.45)
        h = rng.uniform(1.62, 1.92)
        if i % 3 == 0:
            fig = scene_kit.import_mesh(
                "SM_krk_kaurava_soldier",
                f"Crowd_Soldier_{i:02d}",
                loc=(x, y, 0.0),
                rot_deg=(0.0, 0.0, rng.uniform(165.0, 195.0)),
                target_height=h,
                ground=True,
                mat=crowd_sil_mat,
                coll=crowd_coll,
            )
        elif i % 3 == 1:
            fig = scene_kit.import_hero(
                "arjuna_bare",
                f"Crowd_Devotee_Hero_{i:02d}",
                loc=(x, y, 0.0),
                rot_deg=(0.0, 0.0, rng.uniform(168.0, 192.0)),
                target_height=h,
                ground=True,
                mat=crowd_sil_mat,
                coll=crowd_coll,
            )
        else:
            fig = _add_praying_devotee_silhouette(i, (x, y, 0.0), h / 1.75, crowd_sil_mat, crowd_coll)

        # Subtle reverent breathing sway
        if fig:
            fig.rotation_euler = Euler((0.0, 0.0, fig.rotation_euler.z), "XYZ")
            fig.keyframe_insert("rotation_euler", frame=1)
            fig.rotation_euler = Euler((math.radians(rng.uniform(-1.5, 1.5)), 0.0, fig.rotation_euler.z), "XYZ")
            fig.keyframe_insert("rotation_euler", frame=max(2, frames // 2))
            fig.rotation_euler = Euler((0.0, 0.0, fig.rotation_euler.z), "XYZ")
            fig.keyframe_insert("rotation_euler", frame=frames)

        # Warm pinpoint orange mashal torch lights on alternating & flanking devotees
        if i % 2 == 0 or abs(x) < 1.2:
            _add_mashal_torch(
                idx=i,
                base_loc=(x + rng.uniform(-0.22, 0.22), y + 0.22, 0.0),
                height=rng.uniform(1.75, 2.25),
                staff_mat=crowd_sil_mat,
                flame_mat=flame_mat,
                coll=lights_coll,
                frames=frames,
                seed=700 + i,
            )

    # 8. Rising golden incense embers in the mist
    scene_kit.add_animated_particles(
        prefix="Incense_Ember",
        count=46,
        origin_box=((-8.5, 8.5), (1.0, 16.0), (0.6, 8.5)),
        vel_range=((-0.25, 0.25), (-0.15, 0.15), (0.85, 1.95)),
        radius=0.045,
        mat=ember_mat,
        frames=frames,
        seed=3003,
        streak_scale=(0.85, 0.85, 1.5),
        coll=vfx_coll,
    )

    # 9. Dramatic God-Ray Backlights & Rim Lighting
    # Powerful rear spot behind deity carving volumetric beams past the silhouette
    spot_data = bpy.data.lights.new("Divine_GodRay_Spot", "SPOT")
    spot_data.energy = 24000.0
    spot_data.color = (1.0, 0.62, 0.18)
    spot_data.spot_size = math.radians(62.0)
    spot_data.spot_blend = 0.65
    spot_data.shadow_soft_size = 1.6
    spot_obj = bpy.data.objects.new("Divine_GodRay_Spot", spot_data)
    bpy.context.scene.collection.objects.link(spot_obj)
    spot_obj.location = (0.0, 24.5, 11.8)
    spot_dir = Vector((0.0, -2.0, 3.2)) - spot_obj.location
    spot_obj.rotation_euler = spot_dir.to_track_quat("-Z", "Y").to_euler()
    scene_kit.link_to(spot_obj, lights_coll)

    # Wide warm halo area light casting soft golden haze forward
    scene_kit.add_area_light(
        "Halo_Backlight_Area",
        loc=(0.0, 19.5, 10.6),
        target=(0.0, 0.0, 4.5),
        energy=3600.0,
        size=8.5,
        color=(1.0, 0.58, 0.18),
        coll=lights_coll,
    )
    # Side golden rim to outline the monumental deity's musculature & crown
    scene_kit.add_area_light(
        "Deity_Golden_Rim",
        loc=(7.5, 12.5, 13.5),
        target=(0.0, 14.5, 9.5),
        energy=550.0,
        size=4.0,
        color=(1.0, 0.65, 0.24),
        coll=lights_coll,
    )
    # Subtle burnt-crimson bounce from altar below
    scene_kit.add_area_light(
        "Altar_Crimson_Uplight",
        loc=(0.0, 10.5, 2.2),
        target=(0.0, 14.5, 8.8),
        energy=220.0,
        size=4.5,
        color=(0.90, 0.20, 0.06),
        coll=lights_coll,
    )

    # 10. Slow upward & lateral reverent camera drift looking past crowd toward towering deity
    scene_kit.add_animated_camera(
        name="Devotional_Cam",
        loc_start=(-1.35, -9.4, 1.40),
        loc_end=(1.35, -8.0, 2.35),
        target_start=(0.0, 14.5, 6.7),
        target_end=(0.0, 14.5, 7.8),
        lens_mm=24.0,
        frames=frames,
        roll_start_deg=0.0,
        roll_end_deg=0.0,
        shake_amp=0.0,
        fstop=4.0,
        coll=cam_coll,
    )

    return max(1, frames // 2)
