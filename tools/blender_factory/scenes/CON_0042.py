"""Bespoke Blender scene module for CON-0042: Real-Time EEVEE Mist Look-Dev Template.

Matches work/contact_sheets/REF-0014_DfhVg4GBH4I.jpg & manifest spec:
- Lightweight real-time volumetric + emissive ring look-dev preset centered on the
  sacred gnarled banyan (`SM_Vrindavan_banyan`), `SM_krk_great_bow` scale prop, and
  look-dev grass scatter on a dark twilight forest plinth.
- Illuminated entirely by animated glowing emissive torus rings (cyan, electric violet,
  and coral-crimson) + synced dynamic colored bounce point lights (zero sun key) so
  every bark ridge, bow silhouette, and grass blade reflects pure wave-front bounce color.
- Smooth 85-degree orbital camera sweep for viewport orbit & playback verification.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Euler, Vector

import scene_kit


def _configure_eevee_volumetrics(scene: bpy.types.Scene) -> None:
    """Safely tune EEVEE volumetric & bloom settings when running under EEVEE."""
    ee = getattr(scene, "eevee", None)
    if ee is None:
        return
    for attr, val in (
        ("use_volumetric_lights", True),
        ("use_volumetric_shadows", True),
        ("volumetric_tile_size", "4"),
        ("volumetric_samples", 64),
        ("volumetric_start", 0.5),
        ("volumetric_end", 120.0),
    ):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass


def _add_lookdev_grass_ring(
    count: int,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Scatter clean lightweight grass tufts around the look-dev clearing."""
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.048, radius2=0.004, depth=0.42)
    proto = bpy.context.active_object
    proto.data.materials.append(mat)
    mesh = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)

    rng = random.Random(4202)
    for i in range(count):
        ang = rng.uniform(0.0, math.tau)
        dist = rng.uniform(1.4, 11.8)
        tx = dist * math.cos(ang)
        ty = dist * math.sin(ang)
        tz = 0.42 * math.exp(-(dist * dist) / 20.0) + 0.14
        obj = bpy.data.objects.new(f"LookDev_Grass_{i:03d}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.location = (tx, ty, tz)
        obj.rotation_euler = Euler((rng.uniform(-0.20, 0.20), rng.uniform(-0.20, 0.20), rng.uniform(0.0, math.tau)), "XYZ")
        s = rng.uniform(0.65, 1.35)
        obj.scale = (s, s, s * rng.uniform(0.8, 1.35))


def _add_emissive_bounce_ring(
    name: str,
    color: tuple[float, float, float, float],
    strength: float,
    light_energy: float,
    minor_radius: float,
    keyframes: list[tuple[float, float, float]],
    frames: int,
    coll_vfx: bpy.types.Collection,
    coll_lit: bpy.types.Collection,
) -> None:
    """Add an emissive torus wave ring with orbiting multi-point bounce illumination."""
    mat = scene_kit.make_emissive_mat(f"Mat_{name}", color, strength=strength)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.0,
        minor_radius=minor_radius,
        major_segments=64,
        minor_segments=10,
        location=(0.0, 0.0, keyframes[0][1]),
    )
    ring = bpy.context.active_object
    ring.name = name
    ring.visible_shadow = False
    ring.data.materials.append(mat)
    scene_kit.link_to(ring, coll_vfx)

    # 3 azimuthal point lights around the ring so full 360-degree camera orbit catches bounce
    pts = []
    for k in range(3):
        ang = k * (math.tau / 3.0)
        r0 = keyframes[0][2]
        pt = scene_kit.add_point_light(
            f"{name}_Bounce_{k}",
            loc=(math.cos(ang) * r0 * 0.7, math.sin(ang) * r0 * 0.7, keyframes[0][1]),
            energy=light_energy / 2.2,
            color=color[:3],
            radius=1.8,
            coll=coll_lit,
        )
        pts.append((ang, pt))

    for t_norm, z_val, r_val in keyframes:
        f = max(1, min(frames, 1 + round(t_norm * (frames - 1))))
        ring.location = (0.0, 0.0, z_val)
        ring.scale = (r_val, r_val, 1.0)
        ring.keyframe_insert("location", frame=f)
        ring.keyframe_insert("scale", frame=f)

        for ang, pt in pts:
            rad = max(0.85, r_val * 0.72)
            pt.location = (math.cos(ang) * rad, math.sin(ang) * rad, max(0.35, z_val))
            pt.keyframe_insert("location", frame=f)


def build(spec: dict, frames: int = 48) -> int:
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.65
    _configure_eevee_volumetrics(sc)

    col_env = scene_kit.make_collection("CON0042_LookDevStage")
    col_props = scene_kit.make_collection("CON0042_HeroProps")
    col_vfx = scene_kit.make_collection("CON0042_EmissiveRings")
    col_lit = scene_kit.make_collection("CON0042_OrbitCamLights")

    # Near-black twilight sky so volumetric mist & bark are lit almost purely by the rings
    scene_kit.setup_world_sky(
        horizon_col=(0.065, 0.018, 0.058, 1.0),
        mid_col=(0.022, 0.010, 0.048, 1.0),
        zenith_col=(0.004, 0.003, 0.014, 1.0),
        strength=0.10,
    )

    mat_bark = scene_kit.make_painterly_mat(
        "Mat_CON0042_Bark",
        (0.012, 0.010, 0.018, 1.0),
        (0.036, 0.032, 0.048, 1.0),
        (0.095, 0.082, 0.115, 1.0),
        roughness=0.40,
        metallic=0.08,
        bump_strength=0.38,
        noise_scale=8.5,
    )
    mat_grass = scene_kit.make_painterly_mat(
        "Mat_CON0042_Grass",
        (0.014, 0.018, 0.026, 1.0),
        (0.038, 0.044, 0.062, 1.0),
        (0.085, 0.092, 0.120, 1.0),
        roughness=0.46,
        bump_strength=0.28,
        noise_scale=12.0,
    )
    mat_plinth = scene_kit.make_painterly_mat(
        "Mat_CON0042_LookDevPlinth",
        (0.020, 0.020, 0.028, 1.0),
        (0.055, 0.055, 0.072, 1.0),
        (0.11, 0.11, 0.14, 1.0),
        roughness=0.36,
        metallic=0.18,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_CON0042_BowGold",
        (0.20, 0.12, 0.04, 1.0),
        (0.68, 0.48, 0.16, 1.0),
        (1.0, 0.84, 0.42, 1.0),
        roughness=0.26,
        metallic=0.88,
    )

    # Gentle mound terrain + subtle circular look-dev stage border ring
    terrain = scene_kit.add_terrain("LookDev_Mound", size=120.0, subdivisions=56, hill_amp=0.65, seed=42, mat=mat_grass, coll=col_env)
    for v in terrain.data.vertices:
        d2 = v.co.x * v.co.x + v.co.y * v.co.y
        v.co.z += 0.48 * math.exp(-d2 / 20.0)
    terrain.data.update()

    bpy.ops.mesh.primitive_torus_add(
        major_radius=12.5,
        minor_radius=0.16,
        major_segments=72,
        minor_segments=8,
        location=(0.0, 0.0, 0.08),
    )
    border = bpy.context.active_object
    border.name = "LookDev_Turntable_Perimeter"
    border.data.materials.append(mat_plinth)
    scene_kit.link_to(border, col_env)

    _add_lookdev_grass_ring(180, mat_grass, col_env)

    # Central ancient banyan tree + ritual bow & arrow stand as scale/material calibration props
    banyan = scene_kit.import_mesh(
        "SM_Vrindavan_banyan",
        "LookDev_Central_Banyan",
        loc=(0.0, 0.0, 0.35),
        rot_deg=(0.0, 0.0, 12.0),
        target_height=11.0,
        ground=True,
        mat=mat_bark,
        coll=col_props,
    )
    if banyan:
        for o in banyan.children_recursive:
            if o.type == "MESH" and o.data:
                for p in o.data.polygons:
                    p.use_smooth = True

    scene_kit.import_mesh(
        "SM_krk_great_bow",
        "LookDev_Bow_ScaleProp",
        loc=(-1.35, -1.85, 0.30),
        rot_deg=(78.0, 0.0, -32.0),
        target_size=1.85,
        ground=True,
        mat=mat_gold,
        coll=col_props,
    )
    scene_kit.import_mesh(
        "SM_krk_arrow_cluster",
        "LookDev_ArrowCluster_ScaleProp",
        loc=(1.45, -1.70, 0.30),
        rot_deg=(10.0, 6.0, 22.0),
        target_size=1.10,
        ground=True,
        mat=mat_gold,
        coll=col_props,
    )

    # 4 Animated Emissive Torus Rings driving 100% of the volumetric scatter & bark/grass bounce
    _add_emissive_bounce_ring(
        "LookDev_Ring_CyanPulse",
        color=(0.20, 0.92, 1.0, 1.0),
        strength=16.0,
        light_energy=820.0,
        minor_radius=0.044,
        keyframes=[
            (0.00, 1.40, 1.50),
            (0.45, 3.80, 3.40),
            (0.80, 6.20, 5.40),
            (1.00, 7.60, 6.50),
        ],
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )
    _add_emissive_bounce_ring(
        "LookDev_Ring_ElectricViolet",
        color=(0.56, 0.16, 1.0, 1.0),
        strength=14.0,
        light_energy=760.0,
        minor_radius=0.048,
        keyframes=[
            (0.00, 4.60, 3.80),
            (0.50, 2.10, 2.00),
            (1.00, 5.40, 5.10),
        ],
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )
    _add_emissive_bounce_ring(
        "LookDev_Ring_CoralCrimson",
        color=(1.0, 0.15, 0.42, 1.0),
        strength=14.5,
        light_energy=720.0,
        minor_radius=0.040,
        keyframes=[
            (0.00, 0.48, 1.25),
            (0.50, 0.38, 6.40),
            (1.00, 0.30, 11.20),
        ],
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )

    # Lightweight volumetric scatter fog cube calibrated for real-time EEVEE/Cycles preview
    scene_kit.add_volumetric_box(
        "LookDev_EEVEE_ScatterFog",
        loc=(0.0, 0.0, 5.0),
        scale=(34.0, 34.0, 14.0),
        density=0.0052,
        color=(0.48, 0.24, 0.62, 1.0),
        anisotropy=0.62,
        coll=col_vfx,
    )

    # Subtle ambient floating motes catching the ring glow
    mote_mat = scene_kit.make_emissive_mat("Mat_CON0042_Motes", (0.55, 0.90, 1.0, 1.0), strength=9.0)
    scene_kit.add_animated_particles(
        "LookDev_Motes",
        count=36,
        origin_box=((-5.0, 5.0), (-5.0, 5.0), (0.4, 7.0)),
        vel_range=((-0.15, 0.15), (-0.15, 0.15), (0.20, 0.65)),
        radius=0.018,
        mat=mote_mat,
        frames=frames,
        seed=4202,
        coll=col_vfx,
    )

    # Orbital camera sweep (85-degree turntable arc) for viewport orbit & playback verification
    cam_data = bpy.data.cameras.new("Cam_Orbit_CON0042")
    cam_data.lens = 24.0
    cam_data.clip_end = 350.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new("Cam_Orbit_CON0042", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    orbit_r = 13.8
    steps = 16
    for idx in range(steps + 1):
        t = idx / steps
        f = 1 + round(t * (frames - 1))
        az = math.radians(-130.0 + 85.0 * t)
        cz = 1.85 + 1.45 * math.sin(t * math.pi)
        pos = Vector((math.cos(az) * orbit_r, math.sin(az) * orbit_r, cz))
        tgt = Vector((0.0, 0.0, 3.85))
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.dof.focus_distance = (tgt - pos).length
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return max(1, round(frames * 0.50))
