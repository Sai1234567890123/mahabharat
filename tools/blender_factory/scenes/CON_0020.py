"""Bespoke Blender scene module for CON-0020: Corridor Gold-Ornament Catch-Lights (S1E09).

Matches REF-0007_Dc1BUYGPC9V.jpg & manifest spec:
- Near-dark carved Indian palace corridor gallery with polished midnight-indigo
  stone floor, coffered ceiling, corbelled arches, and carved stone colonnade piers.
- Recessed wall lamp niches & `Urli` oil-lamp pedestals casting tight grazing pools
  of warm amber light across extreme low-key indigo shadows.
- Warrior (`karna`) adorned with custom vermilion silk dhoti sash, burnished gold
  keyura armlets, golden torque/waistband, `SM_krk_great_bow`, and `SM_krk_arrow_cluster`
  striding along the gallery from low predatory stalk into poised divine elevation.
- Medium-wide tracking camera gliding ahead of the hero through alternating pools
  of shadow and razor-sharp metallic gold specular catch-lights.
"""

from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


# ---------------------------------------------------------------------------
# Procedural Builders (Gallery Corridor, Deepa Lamp Niche, Gold Keyura & Silk)
# ---------------------------------------------------------------------------

def _build_gallery_bay(
    idx: int,
    y_pos: float,
    stone_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build one carved palace gallery bay (pillars, corbelled arch, walls, ceiling)."""
    half_w = 3.2
    col_h = 5.4

    for side, sx in (("L", -1.0), ("R", 1.0)):
        # Carved square-and-octagonal stone pier
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * half_w, y_pos, 0.45))
        plinth = bpy.context.active_object
        plinth.name = f"Gallery_Plinth_{idx}_{side}"
        plinth.scale = (0.95, 0.95, 0.90)
        plinth.data.materials.append(stone_mat)
        scene_kit.link_to(plinth, coll)

        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.34, depth=col_h - 1.4, location=(sx * half_w, y_pos, 0.9 + (col_h - 1.4) * 0.5))
        shaft = bpy.context.active_object
        shaft.name = f"Gallery_Shaft_{idx}_{side}"
        shaft.data.materials.append(stone_mat)
        scene_kit.link_to(shaft, coll)

        # Gold ornamental collar band catching grazing lamp light
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.38, minor_radius=0.045, major_segments=20, minor_segments=8,
            location=(sx * half_w, y_pos, 1.85),
        )
        band = bpy.context.active_object
        band.name = f"Gallery_GoldBand_{idx}_{side}"
        band.data.materials.append(gold_mat)
        scene_kit.link_to(band, coll)

        # Outer corridor wall panel with recessed shadow relief
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * (half_w + 1.35), y_pos + 1.8, col_h * 0.5))
        wall = bpy.context.active_object
        wall.name = f"Gallery_Wall_{idx}_{side}"
        wall.scale = (0.45, 3.6, col_h)
        wall.data.materials.append(stone_mat)
        scene_kit.link_to(wall, coll)

    # Overhead transverse stone arch beam & coffered ceiling slab
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, y_pos, col_h - 0.35))
    beam = bpy.context.active_object
    beam.name = f"Gallery_Beam_{idx}"
    beam.scale = (half_w * 2.4, 0.72, 0.70)
    beam.data.materials.append(stone_mat)
    scene_kit.link_to(beam, coll)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, y_pos + 1.8, col_h + 0.25))
    ceil_slab = bpy.context.active_object
    ceil_slab.name = f"Gallery_Ceiling_{idx}"
    ceil_slab.scale = (half_w * 3.0, 3.65, 0.50)
    ceil_slab.data.materials.append(stone_mat)
    scene_kit.link_to(ceil_slab, coll)


def _build_ornate_lamp_stand(
    idx: int,
    loc: tuple[float, float, float],
    gold_mat: bpy.types.Material,
    flame_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a tall brass/gold palace deepa lamp stand casting grazing corridor light."""
    root = bpy.data.objects.new(f"Palace_Deepa_{idx}", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.26, radius2=0.06, depth=0.35, location=(0.0, 0.0, 0.17))
    foot = bpy.context.active_object
    foot.name = f"Deepa_Foot_{idx}"
    foot.data.materials.append(gold_mat)
    scene_kit.link_to(foot, coll)
    foot.parent = root

    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.036, depth=1.18, location=(0.0, 0.0, 0.78))
    stem = bpy.context.active_object
    stem.name = f"Deepa_Stem_{idx}"
    stem.data.materials.append(gold_mat)
    scene_kit.link_to(stem, coll)
    stem.parent = root

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.16, minor_radius=0.04, major_segments=20, minor_segments=8,
        location=(0.0, 0.0, 1.38),
    )
    bowl = bpy.context.active_object
    bowl.name = f"Deepa_Bowl_{idx}"
    bowl.data.materials.append(gold_mat)
    scene_kit.link_to(bowl, coll)
    bowl.parent = root

    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.045, radius2=0.004, depth=0.14, location=(0.0, 0.0, 1.48))
    flame = bpy.context.active_object
    flame.name = f"Deepa_Flame_{idx}"
    flame.data.materials.append(flame_mat)
    scene_kit.link_to(flame, coll)
    flame.parent = root

    return root


def _attach_vermilion_silk_and_gold_ornaments(
    hero_root: bpy.types.Object,
    vermilion_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Add vermilion silk dhoti pleats/sash & burnished gold keyura armlets to warrior."""
    # Sculpted vermilion silk dhoti lower wrap & trailing pleat sash
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.22, depth=0.72, location=(0.0, 0.0, 0.56))
    dhoti = bpy.context.active_object
    dhoti.name = "Hero_Vermilion_Dhoti"
    dhoti.scale = (1.12, 0.88, 1.0)
    scene_kit.link_to(dhoti, coll)
    dhoti.parent = hero_root
    dhoti.data.materials.append(vermilion_mat)

    # Flowing vermilion silk sash ribbon trailing behind waist
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=5, y_subdivisions=10, size=1.0)
    sash = bpy.context.active_object
    sash.name = "Hero_Vermilion_Silk_Sash"
    scene_kit.link_to(sash, coll)
    sash.parent = hero_root
    bm = bmesh.new()
    bm.from_mesh(sash.data)
    for v in bm.verts:
        u = v.co.x
        t = 0.5 - v.co.y
        v.co = Vector((
            u * (0.14 + 0.16 * t) + 0.16,
            -0.06 - 0.52 * (t ** 1.1),
            0.96 - 0.68 * t + math.sin(t * 7.0) * 0.04,
        ))
    bm.normal_update()
    bm.to_mesh(sash.data)
    bm.free()
    sash.data.materials.append(vermilion_mat)
    for p in sash.data.polygons:
        p.use_smooth = True

    # Burnished Gold Keyura Armlets (left & right upper arms), Waistband & Torque
    ornament_specs = [
        ("Keyura_Armlet_L", (-0.27, 0.0, 1.34), (0.085, 0.028), (12.0, 22.0, 0.0)),
        ("Keyura_Armlet_R", (0.27, 0.0, 1.34),  (0.085, 0.028), (12.0, -22.0, 0.0)),
        ("Kankana_Wrist_L", (-0.34, 0.10, 1.05), (0.062, 0.022), (0.0, 15.0, 0.0)),
        ("Kankana_Wrist_R", (0.34, 0.12, 1.05),  (0.062, 0.022), (0.0, -15.0, 0.0)),
        ("Gold_Kamarband_Belt", (0.0, 0.0, 0.94), (0.235, 0.036), (4.0, 0.0, 0.0)),
        ("Gold_Neck_Torque", (0.0, 0.02, 1.52),  (0.145, 0.028), (18.0, 0.0, 0.0)),
    ]
    for oname, oloc, (maj_r, min_r), orot in ornament_specs:
        bpy.ops.mesh.primitive_torus_add(
            major_radius=maj_r, minor_radius=min_r,
            major_segments=24, minor_segments=10,
            location=oloc,
            rotation=tuple(math.radians(a) for a in orot),
        )
        orn = bpy.context.active_object
        orn.name = oname
        orn.data.materials.append(gold_mat)
        scene_kit.link_to(orn, coll)
        orn.parent = hero_root


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def build(spec: dict, frames: int = 48) -> int:
    """Build CON-0020: Corridor Gold-Ornament Catch-Lights."""
    col_arch = scene_kit.make_collection("CON0020_Palace_Gallery")
    col_hero = scene_kit.make_collection("CON0020_Warrior")
    col_vfx = scene_kit.make_collection("CON0020_Lamps_Atmosphere")
    col_lit = scene_kit.make_collection("CON0020_Lights_Cam")

    # Extreme low-key midnight indigo world ambient
    scene_kit.setup_world_sky(
        horizon_col=(0.015, 0.022, 0.068, 1.0),
        mid_col=(0.008, 0.012, 0.042, 1.0),
        zenith_col=(0.002, 0.004, 0.018, 1.0),
        strength=0.16,
    )

    mat_indigo_stone = scene_kit.make_painterly_mat(
        "Mat_Corridor_Indigo_Stone",
        (0.005, 0.008, 0.028, 1.0),
        (0.014, 0.024, 0.068, 1.0),
        (0.032, 0.048, 0.115, 1.0),
        roughness=0.62,
        bump_strength=0.35,
        noise_scale=9.0,
    )
    mat_polished_floor = scene_kit.make_painterly_mat(
        "Mat_Corridor_Reflective_Floor",
        (0.004, 0.006, 0.022, 1.0),
        (0.012, 0.018, 0.052, 1.0),
        (0.028, 0.038, 0.088, 1.0),
        roughness=0.16,
        metallic=0.12,
        bump_strength=0.10,
        noise_scale=7.0,
    )
    mat_burnished_gold = scene_kit.make_painterly_mat(
        "Mat_Burnished_Keyura_Gold",
        (0.32, 0.16, 0.02, 1.0),
        (0.86, 0.58, 0.12, 1.0),
        (1.0, 0.90, 0.45, 1.0),
        roughness=0.18,
        metallic=0.96,
        bump_strength=0.12,
    )
    mat_vermilion_silk = scene_kit.make_painterly_mat(
        "Mat_Vermilion_Silk",
        (0.28, 0.015, 0.010, 1.0),
        (0.76, 0.085, 0.025, 1.0),
        (0.98, 0.24, 0.05, 1.0),
        roughness=0.34,
        bump_strength=0.14,
        noise_scale=16.0,
    )
    mat_lamp_flame = scene_kit.make_emissive_mat("Mat_Corridor_Lamp_Flame", (1.0, 0.54, 0.12, 1.0), strength=20.0)
    mat_gold_mote = scene_kit.make_emissive_mat("Mat_Corridor_Gold_Mote", (1.0, 0.70, 0.26, 1.0), strength=9.0)

    # 1. Long dark palace gallery corridor floor + colonnade bays
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=48, size=1.0, location=(0.0, 3.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Gallery_Polished_Floor"
    floor.scale = (14.0, 40.0, 1.0)
    floor.data.materials.append(mat_polished_floor)
    scene_kit.link_to(floor, col_arch)

    for idx, y_bay in enumerate((-9.0, -5.4, -1.8, 1.8, 5.4, 9.0, 12.6)):
        _build_gallery_bay(idx, y_bay, mat_indigo_stone, mat_burnished_gold, col_arch)

    # Background palace sanctuary portal visible at the far end of the corridor
    scene_kit.import_mesh(
        "SM_Dwaraka_palace_0",
        "Corridor_Far_Portal",
        loc=(0.0, 18.5, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=8.5,
        mat=mat_indigo_stone,
        coll=col_arch,
    )

    # 2. Grazing Warm Lamp Stands & Urli Alcoves along the left wall
    lamp_y_coords = (-4.2, -0.4, 3.4, 7.2)
    for idx, ly in enumerate(lamp_y_coords):
        _build_ornate_lamp_stand(idx, (-2.65, ly, 0.0), mat_burnished_gold, mat_lamp_flame, col_vfx)
        scene_kit.import_mesh(
            "Urli",
            f"Gallery_Urli_{idx}",
            loc=(2.75, ly + 1.6, 0.0),
            rot_deg=(0, 0, 0),
            target_height=0.52,
            mat=mat_burnished_gold,
            coll=col_vfx,
        )

        # Grazing warm amber spot slicing from left lamp across warrior's chest/armlets
        spot_lt = bpy.data.lights.new(f"Grazing_Lamp_Spot_{idx}", "SPOT")
        spot_lt.energy = 1850.0 if idx in (1, 2) else 1100.0
        spot_lt.color = (1.0, 0.56, 0.16)
        spot_lt.spot_size = math.radians(42.0)
        spot_lt.spot_blend = 0.55
        spot_lt.shadow_soft_size = 0.18
        sp_obj = bpy.data.objects.new(f"Grazing_Lamp_Spot_{idx}", spot_lt)
        bpy.context.scene.collection.objects.link(sp_obj)
        scene_kit.link_to(sp_obj, col_lit)
        sp_obj.location = (-2.55, ly, 1.68)
        sp_obj.rotation_euler = (Vector((0.2, ly + 0.85, 1.15)) - sp_obj.location).to_track_quat("-Z", "Y").to_euler()

        # Subtle local flame fill
        scene_kit.add_point_light(
            f"Deepa_Point_{idx}",
            loc=(-2.55, ly, 1.52),
            energy=140.0,
            color=(1.0, 0.52, 0.14),
            radius=0.14,
            coll=col_lit,
        )

    # Extreme low-key indigo rim from opposite side to keep shadow edges crisp
    scene_kit.add_area_light(
        "Corridor_Indigo_EdgeFill",
        loc=(3.4, 2.0, 3.8),
        target=(0.0, 1.2, 1.3),
        energy=220.0,
        size=8.0,
        color=(0.12, 0.22, 0.78),
        coll=col_lit,
    )

    # 3. Warrior Hero (`karna`) + Vermilion Silk + Gold Keyura + Bow & Quiver
    hero_root = bpy.data.objects.new("Corridor_Warrior_Root", None)
    bpy.context.scene.collection.objects.link(hero_root)
    scene_kit.link_to(hero_root, col_hero)

    warrior = scene_kit.import_hero(
        "karna",
        "Corridor_Warrior",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 180.0),
        target_height=1.90,
        ground=True,
        coll=col_hero,
    )
    if warrior:
        warrior.parent = hero_root

    _attach_vermilion_silk_and_gold_ornaments(hero_root, mat_vermilion_silk, mat_burnished_gold, col_hero)

    bow = scene_kit.import_mesh(
        "SM_krk_great_bow",
        "Warrior_Great_Bow",
        loc=(0.38, 0.12, 1.08),
        rot_deg=(82.0, -14.0, 18.0),
        target_size=1.42,
        ground=False,
        mat=mat_burnished_gold,
        coll=col_hero,
    )
    if bow:
        bow.parent = hero_root

    quiver = scene_kit.import_mesh(
        "SM_krk_arrow_cluster",
        "Warrior_Arrow_Quiver",
        loc=(-0.18, -0.18, 1.32),
        rot_deg=(-18.0, 22.0, 0.0),
        target_size=0.75,
        ground=False,
        mat=mat_burnished_gold,
        coll=col_hero,
    )
    if quiver:
        quiver.parent = hero_root

    # Low predatory stalk along the corridor -> elevated poised halt inside lamp catch-light pool
    stride_keys = [
        (1, (0.12, -3.2, -0.05), (6.0, 0.0, -8.0)),
        (max(2, int(round(frames * 0.35))), (-0.05, -0.8, -0.02), (4.0, 0.0, -4.0)),
        (max(3, int(round(frames * 0.65))), (0.04, 1.45, 0.04), (1.0, 0.0, 2.0)),  # HERO catch-light pool
        (frames, (0.0, 2.85, 0.20), (-2.0, 0.0, 0.0)),  # elevated weightless poise
    ]
    for f, hloc, hrot in stride_keys:
        hero_root.location = hloc
        hero_root.rotation_euler = Euler(tuple(math.radians(a) for a in hrot), "XYZ")
        hero_root.keyframe_insert("location", frame=f)
        hero_root.keyframe_insert("rotation_euler", frame=f)

    # 4. Subtle Atmospheric Dust Volume & Floating Golden Incense Motes
    scene_kit.add_volumetric_box(
        name="Corridor_Shadow_Volume",
        loc=(0.0, 2.5, 2.6),
        scale=(10.0, 28.0, 6.0),
        density=0.010,
        color=(0.35, 0.30, 0.55, 1.0),
        anisotropy=0.62,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        prefix="Corridor_Gold_Mote",
        count=70,
        origin_box=((-2.4, 2.4), (-3.5, 6.5), (0.4, 3.2)),
        vel_range=((-0.10, 0.10), (-0.08, 0.08), (0.12, 0.38)),
        radius=0.008,
        mat=mat_gold_mote,
        frames=frames,
        seed=2007,
        coll=col_vfx,
    )

    # 5. Medium-Wide Tracking Camera gliding ahead/diagonal through colonnade
    scene_kit.add_animated_camera(
        name="CON0020_Tracking_Cam",
        loc_start=(1.85, -6.4, 1.02),
        loc_end=(1.75, -0.35, 1.28),
        target_start=(0.0, -2.6, 1.15),
        target_end=(0.0, 2.75, 1.38),
        lens_mm=32.0,
        frames=frames,
        fstop=2.5,
        coll=col_lit,
    )

    hero_frame = max(1, min(frames, int(round(frames * 0.65))))
    return hero_frame
