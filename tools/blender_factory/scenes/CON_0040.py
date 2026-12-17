"""Bespoke Blender scene module for CON-0040: Shami Tree Weapon Awakening (S4E10 Virata Outskirts).

Matches work/contact_sheets/REF-0014_DfhVg4GBH4I.jpg & manifest spec:
- Gnarled ancient spreading Shami tree (`SM_Vrindavan_banyan`) centered on a twilight
  hillock surrounded by distant forest silhouettes and dark grass blades.
- Hidden Pandava weapons bundle (`SM_krk_great_bow`, `SM_krk_arrow_cluster`, `SM_krk_gada`)
  nestled high in the gnarled upper branches (`z ~ 4.4m - 5.2m`) awakening in energy glow.
- Arjuna (`arjuna_bare`) in the foreground approaching slowly toward the ancient trunk
  at twilight, silhouetted against rising golden/saffron light.
- Concentric pale-gold and saffron emissive torus rings pulsing & climbing rhythmically
  around the hidden weapons above and expanding as ground shockwaves across misty grass.
- EEVEE/Cycles volume scatter fog lit SOLELY by the rising emissive rings & synced
  warm gold/saffron bounce point lights; slow low 24mm push-in camera.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Euler

import scene_kit


def _add_grass_blades(
    count: int,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Scatter low dark grass tufts around the mound to catch ground shockwave rings."""
    bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=0.055, radius2=0.005, depth=0.38)
    proto = bpy.context.active_object
    proto.data.materials.append(mat)
    mesh = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)

    rng = random.Random(4010)
    for i in range(count):
        ang = rng.uniform(0.0, math.tau)
        dist = rng.uniform(1.6, 13.0)
        tx = dist * math.cos(ang)
        ty = dist * math.sin(ang)
        tz = max(0.0, 0.62 * math.exp(-(dist * dist) / 20.0)) + 0.14
        obj = bpy.data.objects.new(f"Shami_Grass_{i:03d}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.location = (tx, ty, tz)
        obj.rotation_euler = Euler((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0.0, math.tau)), "XYZ")
        s = rng.uniform(0.75, 1.45)
        obj.scale = (s, s, s * rng.uniform(0.85, 1.35))


def _add_pulsing_torus_wave(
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
    """Create an animated pale-gold/saffron emissive torus ring paired with a synced light."""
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
        f"{name}_Light",
        loc=(0.0, -0.6, z_keys[0][1]),
        energy=light_energy,
        color=color[:3],
        radius=1.6,
        coll=coll_lit,
    )

    for t_norm, z_val, r_val in z_keys:
        f = max(1, min(frames, 1 + round(t_norm * (frames - 1))))
        ring.location = (0.0, 0.0, z_val)
        ring.scale = (r_val, r_val, 1.0)
        ring.keyframe_insert("location", frame=f)
        ring.keyframe_insert("scale", frame=f)

        pt.location = (0.0, -min(2.0, r_val * 0.4), max(0.35, z_val))
        pt.keyframe_insert("location", frame=f)


def _build_hidden_weapons_bundle(
    gold_mat: bpy.types.Material,
    cloth_mat: bpy.types.Material,
    coll: bpy.types.Collection,
    frames: int,
) -> None:
    """Nestle hidden Gandiva bow, arrow quiver, and gada wrapped in the upper tree boughs."""
    root = bpy.data.objects.new("Hidden_Weapons_Bundle", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = (0.15, -0.25, 4.65)

    # Shroud bundle tucked in the tree fork
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=14,
        radius=0.22,
        depth=1.45,
        rotation=(math.radians(74.0), 0.0, math.radians(24.0)),
    )
    shroud = bpy.context.active_object
    shroud.name = "Weapon_Cloth_Shroud"
    shroud.data.materials.append(cloth_mat)
    scene_kit.link_to(shroud, coll)
    shroud.parent = root

    bow = scene_kit.import_mesh(
        "SM_krk_great_bow",
        "Hidden_Gandiva_Bow",
        loc=(0.0, -0.10, 0.15),
        rot_deg=(18.0, 54.0, 12.0),
        target_size=1.40,
        ground=False,
        mat=gold_mat,
        coll=coll,
    )
    if bow:
        bow.parent = root

    arrows = scene_kit.import_mesh(
        "SM_krk_arrow_cluster",
        "Hidden_Arrow_Cluster",
        loc=(-0.18, 0.05, 0.10),
        rot_deg=(35.0, -32.0, 10.0),
        target_size=0.95,
        ground=False,
        mat=gold_mat,
        coll=coll,
    )
    if arrows:
        arrows.parent = root

    gada = scene_kit.import_mesh(
        "SM_krk_gada",
        "Hidden_Bhima_Gada",
        loc=(0.24, 0.08, -0.05),
        rot_deg=(65.0, 18.0, -15.0),
        target_size=1.15,
        ground=False,
        mat=gold_mat,
        coll=coll,
    )
    if gada:
        gada.parent = root

    # Subtle mystical hover vibration as the rings awaken the hidden weapons
    scene_kit.key_transform(
        root,
        1,
        frames,
        loc_start=(0.15, -0.25, 4.62),
        loc_end=(0.15, -0.25, 4.78),
        rot_start_deg=(0.0, 0.0, -2.0),
        rot_end_deg=(0.0, 0.0, 2.0),
    )


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.75

    col_env = scene_kit.make_collection("CON0040_VirataMound")
    col_tree = scene_kit.make_collection("CON0040_ShamiTree")
    col_hero = scene_kit.make_collection("CON0040_Arjuna")
    col_vfx = scene_kit.make_collection("CON0040_EnergyRings")
    col_lit = scene_kit.make_collection("CON0040_RingLights")

    # Near-black twilight sky so volume fog is lit SOLELY by rising emissive rings
    scene_kit.setup_world_sky(
        horizon_col=(0.035, 0.025, 0.045, 1.0),
        mid_col=(0.015, 0.014, 0.035, 1.0),
        zenith_col=(0.004, 0.004, 0.014, 1.0),
        strength=0.08,
    )

    mat_bark = scene_kit.make_painterly_mat(
        "Mat_Shami_GnarledBark",
        (0.012, 0.010, 0.012, 1.0),
        (0.035, 0.028, 0.026, 1.0),
        (0.075, 0.058, 0.048, 1.0),
        roughness=0.52,
        bump_strength=0.45,
        noise_scale=9.0,
    )
    mat_grass = scene_kit.make_painterly_mat(
        "Mat_Virata_TwilightGrass",
        (0.010, 0.014, 0.016, 1.0),
        (0.028, 0.034, 0.038, 1.0),
        (0.058, 0.062, 0.065, 1.0),
        roughness=0.62,
        bump_strength=0.34,
        noise_scale=11.0,
    )
    mat_gold_weapon = scene_kit.make_painterly_mat(
        "Mat_Awakening_WeaponGold",
        (0.24, 0.14, 0.03, 1.0),
        (0.80, 0.56, 0.16, 1.0),
        (1.0, 0.88, 0.45, 1.0),
        roughness=0.25,
        metallic=0.88,
        emission_col=(1.0, 0.72, 0.22, 1.0),
        emission_strength=0.55,
    )
    mat_shroud = scene_kit.make_flat_mat("Mat_Weapon_Shroud", (0.04, 0.035, 0.03, 1.0), roughness=0.9)

    # Twilight mound terrain + grass tufts
    terrain = scene_kit.add_terrain("Virata_Outskirts_Terrain", size=140.0, subdivisions=64, hill_amp=0.8, seed=40, mat=mat_grass, coll=col_env)
    for v in terrain.data.vertices:
        d2 = v.co.x * v.co.x + v.co.y * v.co.y
        v.co.z += 0.65 * math.exp(-d2 / 22.0)
    terrain.data.update()
    _add_grass_blades(150, mat_grass, col_env)

    # Centered gnarled ancient Shami tree (`SM_Vrindavan_banyan`)
    shami = scene_kit.import_mesh(
        "SM_Vrindavan_banyan",
        "Ancient_Shami_Tree",
        loc=(0.0, 0.0, 0.45),
        rot_deg=(0.0, 0.0, 22.0),
        target_height=11.5,
        ground=True,
        mat=mat_bark,
        coll=col_tree,
    )
    if shami:
        for o in shami.children_recursive:
            if o.type == "MESH" and o.data:
                for p in o.data.polygons:
                    p.use_smooth = True

    # Distant forest silhouettes framing the Virata outskirts fog
    for idx, (tx, ty, yaw, h) in enumerate((
        (-14.0, 12.0, 48.0, 13.0),
        (14.5, 13.5, -55.0, 13.5),
        (-17.5, 3.5, 105.0, 11.0),
        (17.0, 2.5, -95.0, 11.5),
    )):
        dt = scene_kit.import_mesh(
            "SM_Vrindavan_banyan",
            f"Virata_Treeline_{idx}",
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

    # Hidden Pandava weapons bundle awakening in upper branches
    _build_hidden_weapons_bundle(mat_gold_weapon, mat_shroud, col_tree, frames)

    # Arjuna approaching the ancient Shami tree from the foreground mist
    arjuna = scene_kit.import_hero(
        "arjuna_bare",
        "Approaching_Arjuna",
        loc=(-0.85, -5.2, 0.25),
        rot_deg=(0.0, 0.0, -14.0),
        target_height=1.82,
        ground=True,
        coll=col_hero,
    )
    if arjuna:
        scene_kit.key_transform(
            arjuna,
            1,
            frames,
            loc_start=(-0.95, -5.4, 0.22),
            loc_end=(-0.75, -3.5, 0.36),
            rot_start_deg=(0.0, 0.0, -14.0),
            rot_end_deg=(-6.0, 0.0, -10.0),
        )

    # Concentric pale-gold & saffron emissive torus waves (lighting fog SOLELY via these rings)
    _add_pulsing_torus_wave(
        "Torus_PaleGold_CanopyUpper",
        color=(1.0, 0.88, 0.44, 1.0),
        strength=15.0,
        light_energy=680.0,
        z_keys=[
            (0.00, 4.10, 1.45),
            (0.45, 5.10, 3.30),
            (0.80, 6.20, 4.90),
            (1.00, 7.10, 6.00),
        ],
        minor_radius=0.045,
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )
    _add_pulsing_torus_wave(
        "Torus_Saffron_WeaponPulse",
        color=(1.0, 0.44, 0.06, 1.0),
        strength=16.0,
        light_energy=760.0,
        z_keys=[
            (0.00, 3.20, 1.15),
            (0.50, 4.75, 2.65),
            (1.00, 6.35, 5.15),
        ],
        minor_radius=0.050,
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )
    _add_pulsing_torus_wave(
        "Torus_WarmAmber_TrunkClimber",
        color=(1.0, 0.68, 0.20, 1.0),
        strength=13.5,
        light_energy=560.0,
        z_keys=[
            (0.00, 0.90, 1.25),
            (0.45, 2.85, 1.85),
            (0.85, 4.60, 3.60),
            (1.00, 5.40, 4.50),
        ],
        minor_radius=0.040,
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )
    _add_pulsing_torus_wave(
        "Torus_Saffron_GroundShockwave",
        color=(1.0, 0.42, 0.08, 1.0),
        strength=13.0,
        light_energy=480.0,
        z_keys=[
            (0.00, 0.68, 1.35),
            (0.50, 0.45, 5.40),
            (1.00, 0.25, 11.80),
        ],
        minor_radius=0.042,
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )
    _add_pulsing_torus_wave(
        "Torus_PaleGold_GroundEcho",
        color=(1.0, 0.84, 0.40, 1.0),
        strength=12.0,
        light_energy=420.0,
        z_keys=[
            (0.00, 0.72, 0.85),
            (0.50, 0.50, 3.60),
            (1.00, 0.30, 8.80),
        ],
        minor_radius=0.035,
        frames=frames,
        coll_vfx=col_vfx,
        coll_lit=col_lit,
    )

    # Dense twilight volume scatter fog illuminated purely by the rising gold & saffron rings
    scene_kit.add_volumetric_box(
        "Shami_Ritual_Fog",
        loc=(0.0, 0.0, 5.5),
        scale=(36.0, 36.0, 14.0),
        density=0.025,
        color=(0.95, 0.78, 0.52, 1.0),
        anisotropy=0.72,
        coll=col_vfx,
    )

    # Golden awakening embers drifting upward from the mound toward the weapon boughs
    mat_ember = scene_kit.make_emissive_mat("Mat_Shami_GoldEmber", (1.0, 0.72, 0.22, 1.0), strength=14.0)
    scene_kit.add_animated_particles(
        "Awakening_Ember",
        count=44,
        origin_box=((-3.2, 3.2), (-3.2, 3.2), (0.3, 4.5)),
        vel_range=((-0.25, 0.25), (-0.25, 0.25), (0.45, 1.35)),
        radius=0.024,
        mat=mat_ember,
        frames=frames,
        seed=40,
        coll=col_vfx,
    )

    # Slow low push-in camera behind Arjuna looking up toward the awakening weapons
    scene_kit.add_animated_camera(
        "Low_PushIn_Cam_CON0040",
        loc_start=(0.35, -11.4, 0.78),
        loc_end=(0.25, -8.5, 1.05),
        target_start=(0.0, 0.0, 3.35),
        target_end=(0.05, 0.0, 3.85),
        lens_mm=24.0,
        frames=frames,
        fstop=2.8,
        coll=col_lit,
    )

    return max(1, round(frames * 0.56))
