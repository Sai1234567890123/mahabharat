"""Bespoke Blender scene module for REF-0020: Enchanted Forest Grove & 45-deg Sunbeam.

Matches REF-0020_Dfjuy3QIYHi.jpg & manifest spec:
- Razor-sharp 45-deg diagonal chartreuse-gold volumetric sunbeam slicing from
  top-right to bottom-left through a shadowed ancient forest canopy onto a
  tilted mossy stone monolith slab.
- Ancient gnarled forest trees (`SM_Vrindavan_banyan`) in misty golden-green light.
- Dark foreground multiplane vignette with swaying burgundy-red fern silhouettes
  and violet wildflower clusters framing left and right edges.
- Nimble warrior (`arjuna_bare`) approaching the mossy slab (F1), climbing atop
  the tilted stone reaching toward a glowing winged fairy sprite inside the
  sunbeam (F2, hero_frame=26), and performing a joyful hop amidst swaying ferns (F3).
- Floating glowing dust motes and gentle breathing parallax camera drift.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


# ---------------------------------------------------------------------------
# Procedural Props (Tilted Mossy Monolith, Burgundy Ferns, Wildflowers, Fairy)
# ---------------------------------------------------------------------------

def _build_tilted_mossy_monolith(
    loc: tuple[float, float, float],
    moss_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build the iconic tilted angular stone slab in the clearing center."""
    bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=1.45, radius2=0.28, depth=2.9, location=loc)
    obj = bpy.context.active_object
    obj.name = "Mossy_Tilted_Monolith"
    obj.scale = (1.15, 0.85, 1.05)
    obj.rotation_euler = Euler((math.radians(8.0), math.radians(-16.0), math.radians(18.0)), "XYZ")
    scene_kit.link_to(obj, coll)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    rng = random.Random(2001)
    for v in bm.verts:
        v.co.x += math.sin(v.co.z * 2.4) * 0.09 + rng.uniform(-0.04, 0.04)
        v.co.y += math.cos(v.co.z * 2.1) * 0.08 + rng.uniform(-0.04, 0.04)
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.materials.append(moss_mat)
    return obj


def _build_fern_frond_cluster(
    name: str,
    loc: tuple[float, float, float],
    yaw_deg: float,
    scale_fac: float,
    fern_mat: bpy.types.Material,
    frames: int,
    seed: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a dark burgundy-red foreground fern clump that sways gently."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler((0.0, 0.0, math.radians(yaw_deg)), "XYZ")
    root.scale = (scale_fac, scale_fac, scale_fac)

    rng = random.Random(seed)
    for f_idx in range(6):
        ang = math.radians(-55.0 + f_idx * 22.0 + rng.uniform(-6.0, 6.0))
        lean = math.radians(rng.uniform(22.0, 48.0))
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=4, y_subdivisions=10, size=1.0)
        frond = bpy.context.active_object
        frond.name = f"{name}_Frond_{f_idx}"
        scene_kit.link_to(frond, coll)
        frond.parent = root

        bm = bmesh.new()
        bm.from_mesh(frond.data)
        for v in bm.verts:
            u = v.co.x  # [-0.5, 0.5]
            t = v.co.y + 0.5  # [0, 1] stem->tip
            # Serrated fern pinnae silhouette tapering toward tip
            serration = 0.65 + 0.35 * abs(math.sin(t * math.pi * 8.0))
            width = (0.38 * math.sin(t * math.pi * 0.92 + 0.1)) * serration
            x = u * width
            y = t * 1.45
            z = math.sin(t * math.pi * 0.75) * 0.55 - 0.15 * (t ** 2)
            v.co = Vector((x, y, z))
        bm.normal_update()
        bm.to_mesh(frond.data)
        bm.free()
        frond.data.materials.append(fern_mat)
        frond.rotation_euler = Euler((lean * 0.4, 0.0, ang), "XYZ")

    # Gentle swaying breeze
    scene_kit.key_transform(
        root,
        1,
        frames,
        rot_start_deg=(-2.5, -1.5, yaw_deg - 2.0),
        rot_end_deg=(2.5, 1.5, yaw_deg + 2.0),
    )
    return root


def _build_violet_wildflowers(
    flower_mat: bpy.types.Material,
    stem_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Scatter small violet wildflowers across the shadowed mossy foreground."""
    rng = random.Random(2020)
    for i in range(18):
        fx = rng.uniform(-3.6, 3.6)
        fy = rng.uniform(-4.8, -1.6)
        fz = 0.04
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.012, depth=0.22, location=(fx, fy, fz + 0.11))
        stem = bpy.context.active_object
        stem.name = f"Wildflower_Stem_{i:02d}"
        stem.data.materials.append(stem_mat)
        scene_kit.link_to(stem, coll)

        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.048, location=(fx, fy, fz + 0.24))
        bud = bpy.context.active_object
        bud.name = f"Wildflower_Bloom_{i:02d}"
        bud.scale = (1.2, 1.2, 0.65)
        bud.data.materials.append(flower_mat)
        scene_kit.link_to(bud, coll)


def _build_winged_fairy_sprite(
    core_mat: bpy.types.Material,
    wing_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create the luminous white-gold winged sprite hovering inside the diagonal sunbeam."""
    root = bpy.data.objects.new("Enchanted_Fairy_Sprite", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.075, location=(0.0, 0.0, 0.0))
    orb = bpy.context.active_object
    orb.name = "Fairy_Glow_Core"
    orb.data.materials.append(core_mat)
    scene_kit.link_to(orb, coll)
    orb.parent = root

    for side, sx in (("L", -1.0), ("R", 1.0)):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=2, y_subdivisions=3, size=0.18, location=(sx * 0.11, 0.02, 0.04))
        wing = bpy.context.active_object
        wing.name = f"Fairy_Wing_{side}"
        wing.scale = (1.2, 0.6, 1.6)
        wing.data.materials.append(wing_mat)
        scene_kit.link_to(wing, coll)
        wing.parent = root
        for f in range(1, frames + 1, 3):
            flap = math.sin(f * 1.4) * 28.0 * sx
            wing.rotation_euler = Euler((math.radians(15.0), math.radians(flap), math.radians(sx * -22.0)), "XYZ")
            wing.keyframe_insert("rotation_euler", frame=f)

    # Hover path inside the sunbeam just above the tilted monolith
    waypoints = [
        (1, (1.25, 0.45, 3.65)),
        (max(2, frames // 2), (0.62, 0.05, 3.28)),
        (frames, (0.92, -0.15, 3.55)),
    ]
    for f, pos in waypoints:
        root.location = pos
        root.keyframe_insert("location", frame=f)

    return root


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def build(spec: dict, frames: int = 48) -> int:
    """Build REF-0020: Enchanted Forest Clearing & 45-deg Sunbeam."""
    col_env = scene_kit.make_collection("REF0020_Forest")
    col_fg = scene_kit.make_collection("REF0020_Foreground_Ferns")
    col_hero = scene_kit.make_collection("REF0020_Hero_Sprite")
    col_lit = scene_kit.make_collection("REF0020_Sunbeam_Cam")

    # Enchanted misty golden-green canopy ambient (kept darker so diagonal sunbeam pops cleanly)
    scene_kit.setup_world_sky(
        horizon_col=(0.08, 0.14, 0.03, 1.0),
        mid_col=(0.03, 0.06, 0.015, 1.0),
        zenith_col=(0.01, 0.02, 0.008, 1.0),
        strength=0.35,
        sun_dir=(0.68, 0.22, 0.70),
        sun_col=(0.95, 1.0, 0.52, 1.0),
        sun_glow_power=22.0,
    )

    mat_forest_floor = scene_kit.make_painterly_mat(
        "Mat_Forest_Moss_Umber",
        (0.018, 0.028, 0.012, 1.0),
        (0.065, 0.115, 0.032, 1.0),
        (0.22, 0.36, 0.08, 1.0),
        roughness=0.88,
        bump_strength=0.38,
        noise_scale=10.0,
    )
    mat_moss_slab = scene_kit.make_painterly_mat(
        "Mat_Tilted_Moss_Slab",
        (0.032, 0.052, 0.018, 1.0),
        (0.14, 0.26, 0.055, 1.0),
        (0.46, 0.64, 0.16, 1.0),
        roughness=0.76,
        bump_strength=0.45,
        noise_scale=12.0,
    )
    mat_banyan_bark = scene_kit.make_painterly_mat(
        "Mat_Ancient_Grove_Bark",
        (0.022, 0.024, 0.012, 1.0),
        (0.075, 0.095, 0.032, 1.0),
        (0.20, 0.28, 0.08, 1.0),
        roughness=0.85,
        bump_strength=0.42,
        noise_scale=7.5,
    )
    mat_burgundy_fern = scene_kit.make_painterly_mat(
        "Mat_Burgundy_Fern",
        (0.015, 0.004, 0.008, 1.0),
        (0.085, 0.012, 0.024, 1.0),
        (0.18, 0.025, 0.045, 1.0),
        roughness=0.65,
    )
    mat_violet_flower = scene_kit.make_emissive_mat("Mat_Violet_Wildflower", (0.58, 0.24, 0.92, 1.0), strength=2.4)
    mat_fairy_core = scene_kit.make_emissive_mat("Mat_Fairy_WhiteGold", (1.0, 0.96, 0.72, 1.0), strength=22.0)
    mat_fairy_wing = scene_kit.make_emissive_mat("Mat_Fairy_WingGlow", (0.90, 1.0, 0.78, 1.0), strength=8.0)
    mat_dust_mote = scene_kit.make_emissive_mat("Mat_Sunbeam_Mote", (0.92, 1.0, 0.56, 1.0), strength=12.0)

    # 1. Forest clearing floor + tilted central mossy monolith + ancient tree grove backdrop
    scene_kit.add_terrain("Forest_Clearing_Floor", size=120.0, subdivisions=56, hill_amp=1.1, seed=20, mat=mat_forest_floor, coll=col_env)
    _build_tilted_mossy_monolith((0.0, 0.2, 1.15), mat_moss_slab, col_env)

    # Ancient tree grove framing the misty golden-green clearing behind the monolith
    for idx, (tx, ty, th, rotz) in enumerate([
        (-5.8, 6.2, 14.5, 22.0),
        (0.6, 8.8, 16.0, -14.0),
        (6.4, 5.8, 14.0, -38.0),
        (-9.5, 2.5, 13.0, 48.0),
        (9.2, 2.0, 13.5, -55.0),
    ]):
        scene_kit.import_mesh(
            "SM_Vrindavan_banyan",
            f"Ancient_Grove_Tree_{idx}",
            loc=(tx, ty, -0.4),
            rot_deg=(0.0, 0.0, rotz),
            target_height=th,
            mat=mat_banyan_bark,
            coll=col_env,
        )

    # Canopy gobo blocker slabs high top-left & top-right to sculpt razor-sharp 45-deg sunbeam edges
    for gname, gloc, gscale in (
        ("Sunbeam_Gobo_UpperL", (2.6, 1.0, 9.8), (6.5, 10.0, 0.6)),
        ("Sunbeam_Gobo_LowerR", (8.8, 1.0, 5.2), (5.5, 10.0, 0.6)),
    ):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=gloc)
        gb = bpy.context.active_object
        gb.name = gname
        gb.scale = gscale
        gb.rotation_euler = Euler((0.0, math.radians(-45.0), 0.0), "XYZ")
        gb.data.materials.append(mat_banyan_bark)
        scene_kit.link_to(gb, col_env)

    # 2. Shadowed Foreground Burgundy Ferns & Violet Wildflowers framing lower left/right vignette
    fern_specs = [
        ("FG_Fern_Left_Low", (-1.85, -4.4, -0.05), 32.0, 1.15, 401),
        ("FG_Fern_Left_High", (-2.25, -4.1, 0.45), 48.0, 1.35, 402),
        ("FG_Fern_Right_Low", (1.90, -4.3, -0.05), -36.0, 1.15, 403),
        ("FG_Fern_Right_Mid", (2.30, -3.9, 0.35), -54.0, 1.30, 404),
    ]
    for fn, floc, fyaw, fsc, fsd in fern_specs:
        _build_fern_frond_cluster(fn, floc, fyaw, fsc, mat_burgundy_fern, frames, fsd, col_fg)
    _build_violet_wildflowers(mat_violet_flower, mat_forest_floor, col_fg)

    # 3. Hero Warrior (`arjuna_bare`) approaching -> climbing tilted monolith -> joyful hop
    hero = scene_kit.import_hero(
        "arjuna_bare",
        "Forest_Grove_Warrior",
        loc=(-1.6, -1.2, 0.0),
        rot_deg=(0.0, 0.0, -35.0),
        target_height=1.68,
        ground=True,
        coll=col_hero,
    )
    if hero:
        hero_keys = [
            (1, (-1.75, -1.25, 0.0), (0.0, 0.0, -45.0)),
            (max(2, int(round(frames * 0.34))), (-0.65, -0.25, 0.85), (-6.0, 0.0, -28.0)),
            (max(3, int(round(frames * 0.56))), (-0.08, 0.08, 1.88), (-8.0, 4.0, -18.0)),  # HERO F2 reach
            (max(4, int(round(frames * 0.78))), (0.04, 0.14, 2.28), (-4.0, -3.0, -10.0)),  # F3 joyful hop peak
            (frames, (-0.02, 0.10, 1.92), (-2.0, 0.0, -14.0)),
        ]
        for f, hloc, hrot in hero_keys:
            hero.location = hloc
            hero.rotation_euler = Euler(tuple(math.radians(a) for a in hrot), "XYZ")
            hero.keyframe_insert("location", frame=f)
            hero.keyframe_insert("rotation_euler", frame=f)

    fairy = _build_winged_fairy_sprite(mat_fairy_core, mat_fairy_wing, frames, col_hero)
    scene_kit.add_point_light(
        "Fairy_Sprite_Glow",
        loc=(0.65, 0.05, 3.25),
        energy=180.0,
        color=(1.0, 0.96, 0.68),
        radius=0.18,
        coll=col_lit,
    )

    # 4. Crisp 45-deg Diagonal Sunbeam Spot + Volumetric Forest Shaft + Dust Motes
    beam_lt = bpy.data.lights.new("Diagonal_45Deg_Sunbeam", "SPOT")
    beam_lt.energy = 68000.0
    beam_lt.color = (0.90, 1.0, 0.42)
    beam_lt.spot_size = math.radians(26.0)
    beam_lt.spot_blend = 0.08  # razor-sharp beam edge matching contact sheet
    beam_lt.shadow_soft_size = 0.18
    beam_obj = bpy.data.objects.new("Diagonal_45Deg_Sunbeam", beam_lt)
    bpy.context.scene.collection.objects.link(beam_obj)
    scene_kit.link_to(beam_obj, col_lit)
    beam_obj.location = (8.5, 0.4, 9.2)
    beam_obj.rotation_euler = (Vector((-0.4, 0.1, 0.6)) - beam_obj.location).to_track_quat("-Z", "Y").to_euler()

    # Soft misty golden-green grove bounce behind the monolith
    scene_kit.add_area_light(
        "Misty_Canopy_Backfill",
        loc=(2.5, 7.5, 5.5),
        target=(0.0, 0.0, 1.8),
        energy=520.0,
        size=8.0,
        color=(0.56, 0.78, 0.24),
        coll=col_lit,
    )

    scene_kit.add_volumetric_box(
        name="Forest_Sunbeam_Volume",
        loc=(0.8, 1.2, 4.0),
        scale=(22.0, 22.0, 14.0),
        density=0.020,
        color=(0.76, 0.96, 0.42, 1.0),
        anisotropy=0.78,
        coll=col_lit,
    )

    scene_kit.add_animated_particles(
        prefix="Sunbeam_Dust_Mote",
        count=90,
        origin_box=((-3.2, 4.2), (-2.5, 3.5), (0.6, 6.2)),
        vel_range=((-0.18, 0.18), (-0.12, 0.12), (0.12, 0.42)),
        radius=0.008,
        mat=mat_dust_mote,
        frames=frames,
        seed=2002,
        coll=col_hero,
    )

    # 5. Gentle Breathing Multiplane Parallax Drift Camera
    scene_kit.add_animated_camera(
        name="REF0020_Grove_Cam",
        loc_start=(-0.35, -7.8, 1.15),
        loc_end=(0.35, -7.3, 1.32),
        target_start=(0.1, 0.5, 2.35),
        target_end=(0.0, 0.4, 2.55),
        lens_mm=34.0,
        frames=frames,
        fstop=3.5,
        coll=col_lit,
    )

    hero_frame = max(1, min(frames, int(round(frames * 0.56))))
    return hero_frame
