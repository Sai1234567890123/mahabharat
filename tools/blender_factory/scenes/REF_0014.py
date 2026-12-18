"""Bespoke Blender scene module for REF-0014: Sacred Banyan Tree & Volumetric Wave Torus Rings.

Matches work/contact_sheets/REF-0014_DfhVg4GBH4I.jpg & manifest spec:
- Centered gnarled ancient spreading tree (`SM_Vrindavan_banyan`) silhouetted in dark
  charcoal bark atop a gently mounded twilight grass hill.
- Deep twilight purple, indigo, and crimson volumetric scatter fog (`Principled Volume`)
  illuminated by animated glowing emissive torus wave rings (electric violet, cyan-white,
  and coral-pink/crimson) rising up the trunk and expanding horizontally over misty grass.
- Synced dynamic colored point lights riding each luminous wave ring to cast rich
  real-time bounce color across the twisted underside branches and grass mound.
- Low upward 24mm camera dollying smoothly inward under the spreading canopy.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Euler, Vector

import scene_kit


def _add_grass_tufts(
    count: int,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Scatter low dark grass tufts around the tree mound to catch horizontal ring glow."""
    bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=0.055, radius2=0.005, depth=0.38)
    proto = bpy.context.active_object
    proto.data.materials.append(mat)
    mesh = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)

    rng = random.Random(1408)
    for i in range(count):
        ang = rng.uniform(0.0, math.tau)
        dist = rng.uniform(1.6, 12.5)
        tx = dist * math.cos(ang)
        ty = dist * math.sin(ang)
        tz = max(0.0, 0.55 * math.exp(-(dist * dist) / 18.0)) + 0.14
        obj = bpy.data.objects.new(f"Mound_Grass_{i:03d}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.location = (tx, ty, tz)
        obj.rotation_euler = Euler((rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22), rng.uniform(0, math.tau)), "XYZ")
        s = rng.uniform(0.7, 1.5)
        obj.scale = (s, s, s * rng.uniform(0.8, 1.35))


def _add_animated_wave_ring(
    name: str,
    color: tuple[float, float, float, float],
    strength: float,
    light_energy: float,
    z_keys: list[tuple[float, float, float]],
    minor_radius: float,
    frames: int,
    coll_vfx: bpy.types.Collection,
    coll_lit: bpy.types.Collection,
) -> None:
    """Create an animated emissive torus wave ring paired with a synced bounce point light."""
    mat = scene_kit.make_emissive_mat(f"Mat_{name}", color, strength=strength)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.0,
        minor_radius=minor_radius,
        major_segments=72,
        minor_segments=12,
        location=(0.0, 0.0, z_keys[0][1]),
    )
    ring = bpy.context.active_object
    ring.name = name
    ring.visible_shadow = False
    ring.data.materials.append(mat)
    scene_kit.link_to(ring, coll_vfx)

    pt = scene_kit.add_point_light(
        f"{name}_BounceLight",
        loc=(0.0, -0.8, z_keys[0][1]),
        energy=light_energy,
        color=color[:3],
        radius=1.8,
        coll=coll_lit,
    )

    for t_norm, z_val, r_val in z_keys:
        f = max(1, min(frames, 1 + round(t_norm * (frames - 1))))
        ring.location = (0.0, 0.0, z_val)
        ring.scale = (r_val, r_val, 1.0)
        ring.keyframe_insert("location", frame=f)
        ring.keyframe_insert("scale", frame=f)

        pt.location = (0.0, -min(2.2, r_val * 0.45), max(0.35, z_val))
        pt.keyframe_insert("location", frame=f)


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.88
    col_env = scene_kit.make_collection("REF0014_Mound")
    col_tree = scene_kit.make_collection("REF0014_SacredTree")
    col_vfx = scene_kit.make_collection("REF0014_TorusWaves")
    col_lit = scene_kit.make_collection("REF0014_CamLights")

    # Deep twilight purple & crimson horizon sky
    scene_kit.setup_world_sky(
        horizon_col=(0.14, 0.020, 0.075, 1.0),
        mid_col=(0.035, 0.012, 0.080, 1.0),
        zenith_col=(0.005, 0.004, 0.020, 1.0),
        strength=0.16,
    )

    mat_bark = scene_kit.make_painterly_mat(
        "Mat_GnarledBark_Dark",
        (0.008, 0.007, 0.012, 1.0),
        (0.025, 0.022, 0.032, 1.0),
        (0.068, 0.055, 0.078, 1.0),
        roughness=0.46,
        metallic=0.08,
        bump_strength=0.42,
        noise_scale=9.0,
    )
    mat_grass = scene_kit.make_painterly_mat(
        "Mat_TwilightGrass",
        (0.012, 0.015, 0.022, 1.0),
        (0.032, 0.036, 0.052, 1.0),
        (0.065, 0.068, 0.095, 1.0),
        roughness=0.58,
        bump_strength=0.32,
        noise_scale=12.0,
    )

    # Misty terrain mound under the central tree
    terrain = scene_kit.add_terrain("Ritual_Mound_Terrain", size=140.0, subdivisions=64, hill_amp=0.85, seed=14, mat=mat_grass, coll=col_env)
    # Raise a gentle central mound right under (0,0)
    for v in terrain.data.vertices:
        d2 = v.co.x * v.co.x + v.co.y * v.co.y
        v.co.z += 0.65 * math.exp(-d2 / 22.0)
    terrain.data.update()
    _add_grass_tufts(140, mat_grass, col_env)

    # Centered gnarled spreading tree (`SM_Vrindavan_banyan`) on the mound
    banyan = scene_kit.import_mesh(
        "SM_Vrindavan_banyan",
        "Sacred_Gnarled_Banyan",
        loc=(0.0, 0.0, 0.45),
        rot_deg=(0.0, 0.0, 18.0),
        target_height=11.5,
        ground=True,
        mat=mat_bark,
        coll=col_tree,
    )
    if banyan:
        for o in banyan.children_recursive:
            if o.type == "MESH" and o.data:
                for p in o.data.polygons:
                    p.use_smooth = True
    # Distant dark forest treeline silhouettes framing the fog
    for idx, (tx, ty, yaw, h) in enumerate((
        (-14.0, 12.0, 45.0, 13.0),
        (15.0, 14.0, -52.0, 14.0),
        (-18.0, 4.0, 110.0, 11.5),
        (17.5, 3.0, -100.0, 12.0),
    )):
        dt = scene_kit.import_mesh(
            "SM_Vrindavan_banyan",
            f"Distant_Tree_{idx}",
            loc=(tx, ty, -0.2),
            rot_deg=(0.0, 0.0, yaw),
            target_height=h,
            ground=True,
            mat=mat_bark,
            coll=col_tree,
        )
        if dt:
            for o in dt.children_recursive:
                if o.type == "MESH" and o.data:
                    for p in o.data.polygons:
                        p.use_smooth = True

    # Animated glowing emissive torus wave rings (violet trunk climber, cyan canopy pulse, coral-pink ring, horizontal grass shockwaves)
    _add_animated_wave_ring(
        "Torus_Violet_TrunkClimber",
        color=(0.56, 0.14, 1.0, 1.0),
        strength=13.0,
        light_energy=580.0,
        z_keys=[
            (0.00, 0.85, 1.35),
            (0.35, 3.10, 2.25),
            (0.65, 5.60, 4.40),
            (1.00, 7.80, 6.20),
        ],
        minor_radius=0.048,
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )
    _add_animated_wave_ring(
        "Torus_Cyan_CanopyPulse",
        color=(0.24, 0.92, 1.0, 1.0),
        strength=15.0,
        light_energy=640.0,
        z_keys=[
            (0.00, 2.20, 1.55),
            (0.45, 4.40, 3.20),
            (0.75, 6.10, 5.10),
            (1.00, 8.20, 6.80),
        ],
        minor_radius=0.042,
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )
    _add_animated_wave_ring(
        "Torus_CoralPink_Halo",
        color=(1.0, 0.16, 0.44, 1.0),
        strength=14.0,
        light_energy=600.0,
        z_keys=[
            (0.00, 5.20, 4.20),
            (0.48, 3.85, 2.80),
            (0.80, 5.40, 4.80),
            (1.00, 6.90, 6.00),
        ],
        minor_radius=0.044,
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )
    # Horizontal shockwaves expanding over misty grass at mound base
    _add_animated_wave_ring(
        "Torus_Ground_CrimsonShockwave",
        color=(1.0, 0.14, 0.30, 1.0),
        strength=13.0,
        light_energy=450.0,
        z_keys=[
            (0.00, 0.65, 1.20),
            (0.50, 0.45, 5.50),
            (1.00, 0.25, 12.50),
        ],
        minor_radius=0.040,
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )
    _add_animated_wave_ring(
        "Torus_Ground_VioletShockwave",
        color=(0.40, 0.28, 1.0, 1.0),
        strength=12.0,
        light_energy=400.0,
        z_keys=[
            (0.00, 0.42, 4.20),
            (0.48, 0.28, 9.20),
            (1.00, 0.58, 1.60),
        ],
        minor_radius=0.036,
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )

    # Volumetric scatter fog cube for twilight purple/crimson/cyan halo scatter
    scene_kit.add_volumetric_box(
        "Twilight_Forest_ScatterFog",
        loc=(0.0, 1.0, 5.5),
        scale=(36.0, 36.0, 16.0),
        density=0.0042,
        color=(0.44, 0.20, 0.58, 1.0),
        anisotropy=0.68,
        coll=col_vfx,
    )

    # Floating mystical pollen/spore motes illuminated around the trunk
    mote_mat = scene_kit.make_emissive_mat("Mat_Forest_Motes", (0.62, 0.88, 1.0, 1.0), strength=10.0)
    scene_kit.add_animated_particles(
        "Sacred_Motes",
        count=42,
        origin_box=((-6.5, 6.5), (-5.5, 4.5), (0.3, 7.5)),
        vel_range=((-0.2, 0.2), (-0.2, 0.2), (0.25, 0.85)),
        radius=0.018,
        mat=mote_mat,
        frames=frames,
        seed=1414,
        coll=col_vfx,
    )

    # Subtle cool twilight moon rim so tree canopy silhouette reads clearly at all times
    scene_kit.add_sun("Twilight_Rim_Moon", rot_deg=(65.0, 0.0, 175.0), energy=0.65, color=(0.48, 0.36, 0.92), angle_deg=10.0, coll=col_lit)

    # Low upward 24mm camera dollying smoothly inward under the spreading canopy with rhythmic beat pulse
    cam_data = bpy.data.cameras.new("Hero_Cam_REF0014")
    cam_data.lens = 24.0
    cam_data.clip_end = 400.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.8
    cam = bpy.data.objects.new("Hero_Cam_REF0014", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    for idx in range(17):
        t = idx / 16.0
        f = 1 + round(t * (frames - 1))
        pulse = 0.08 * math.sin(t * math.tau * 3.0)
        pos = Vector((0.0, -14.2 + 5.6 * t, 1.05 + 0.42 * t + pulse))
        tgt = Vector((0.0, 0.0, 4.45 + 0.35 * t))
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.dof.focus_distance = (tgt - pos).length
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return max(1, round(frames * 0.50))
