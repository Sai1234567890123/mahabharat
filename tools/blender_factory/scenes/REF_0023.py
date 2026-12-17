"""Bespoke scene module for REF-0023: Rakshasa Maw Vault / Mossy Log Chase / Hollow Trunk Haven.

Matches REF-0023_DdDcUPizHMS.jpg & manifest spec:
- 3D Lookdev Vanaparva tropical jungle survival & sanctuary showcase:
  * F1 (1..16, hero_frame): Straight-down 90-degree vertical birds-eye shot of
    golden-tunic hero vaulting directly over a giant teal-green Rakshasa ogre's
    gaping tusked jaws, pink tongue, and wild magenta mane.
  * F2 (17..33): Dutch-tilted (28-deg) lateral tracking chase across a mossy
    fallen tree log spanning an emerald canopy ravine as a colossal clawed
    Rakshasa hand & spiked golden bracer lunge upward below.
  * F3 (34..48): Calm static wide framed inside a dark curved hollow giant tree
    trunk (frame-within-frame Vanaparva safe-haven shelter) looking out into
    bright sunlit emerald forest foliage.
- Real assets: `arjuna_bare` (hero runner), `SM_Vrindavan_banyan` (jungle canopy).
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_rakshasa_jaws(
    loc: tuple[float, float, float],
    ogre_mat: bpy.types.Material,
    mane_mat: bpy.types.Material,
    tusk_mat: bpy.types.Material,
    tongue_mat: bpy.types.Material,
    eye_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build colossal upward-facing Rakshasa ogre head with concentric gaping tusked jaws."""
    root = bpy.data.objects.new("Rakshasa_Maw_Giant", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    def _part(fn, name, ploc, rot_deg=(0, 0, 0), scale=(1, 1, 1), mat=ogre_mat):
        fn()
        o = bpy.context.active_object
        o.name = name
        o.location = ploc
        o.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
        o.scale = scale
        bpy.ops.object.shade_smooth()
        o.data.materials.append(mat)
        scene_kit.link_to(o, coll)
        o.parent = root
        return o

    # Broad craggy ogre cranium & brow facing straight up (+Z)
    _part(lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=2.4), "Rakshasa_Skull", (0.0, 0.0, 0.0), scale=(1.12, 1.25, 0.72))
    # Gaping dark throat cavity & outer jaw lip ring
    _part(lambda: bpy.ops.mesh.primitive_torus_add(major_radius=1.85, minor_radius=0.52, major_segments=32, minor_segments=12), "Rakshasa_Jaw_Ring", (0.0, 0.15, 0.85), scale=(1.05, 1.22, 0.85))
    # Curling pink-magenta tongue inside maw
    _part(lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.52, depth=2.1), "Rakshasa_Tongue", (0.0, -0.15, 0.72), rot_deg=(68.0, 0.0, 0.0), scale=(1.1, 0.45, 1.0), mat=tongue_mat)

    # Ring of ivory tusks & fangs curving inward around concentric maw
    for i in range(10):
        ang = (math.tau * i) / 10.0
        tx = math.cos(ang) * 1.65
        ty = math.sin(ang) * 1.95 + 0.15
        is_canine = i in (1, 4, 6, 9)
        t_rad = 0.24 if is_canine else 0.14
        t_len = 1.15 if is_canine else 0.58
        _part(
            lambda: bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=t_rad, radius2=0.02, depth=t_len),
            f"Rakshasa_Tusk_{i:02d}",
            (tx, ty, 1.28),
            rot_deg=(math.degrees(math.sin(ang)) * -0.45, math.degrees(math.cos(ang)) * 0.45, 0.0),
            mat=tusk_mat,
        )

    # Fierce glowing eyes above upper brow
    for side in (-1.0, 1.0):
        _part(lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.28), f"Rakshasa_Eye_{side:+.0f}", (side * 1.05, 1.85, 1.05), scale=(1.2, 0.8, 0.6), mat=eye_mat)

    # Wild magenta-purple mane framing the jaws
    rng = random.Random(231)
    for i in range(18):
        ang = (math.tau * i) / 18.0
        mx = math.cos(ang) * rng.uniform(2.3, 2.9)
        my = math.sin(ang) * rng.uniform(2.5, 3.2)
        _part(
            lambda: bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.68, radius2=0.12, depth=2.4),
            f"Rakshasa_Mane_{i:02d}",
            (mx, my, 0.45),
            rot_deg=(rng.uniform(45, 78) * -math.sin(ang), rng.uniform(45, 78) * math.cos(ang), 0.0),
            mat=mane_mat,
        )

    return root


def _build_mossy_fallen_log(
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    length: float,
    radius: float,
    bark_mat: bpy.types.Material,
    moss_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a modular mossy fallen jungle tree log bridge."""
    root = bpy.data.objects.new("Mossy_Fallen_Log", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=radius, depth=length, rotation=(0.0, math.radians(90.0), 0.0))
    trunk = bpy.context.active_object
    trunk.name = "FallenLog_Bark"
    bm = bmesh.new()
    bm.from_mesh(trunk.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    for v in bm.verts:
        ridge = 1.0 + 0.08 * math.sin(math.atan2(v.co.z, v.co.y) * 9.0 + v.co.x * 0.5)
        v.co.y *= ridge
        v.co.z *= ridge
    bm.normal_update()
    bm.to_mesh(trunk.data)
    bm.free()
    bpy.ops.object.shade_smooth()
    trunk.data.materials.append(bark_mat)
    scene_kit.link_to(trunk, coll)
    trunk.parent = root

    # Lush emerald moss cushions along top ridge of fallen log
    rng = random.Random(232)
    for i in range(12):
        mx = rng.uniform(-length * 0.44, length * 0.44)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=radius * rng.uniform(0.45, 0.72), location=(mx, rng.uniform(-0.22, 0.22), radius * 0.84))
        moss = bpy.context.active_object
        moss.name = f"FallenLog_Moss_{i:02d}"
        moss.scale = (rng.uniform(1.4, 2.5), rng.uniform(0.8, 1.3), 0.35)
        bpy.ops.object.shade_smooth()
        moss.data.materials.append(moss_mat)
        scene_kit.link_to(moss, coll)
        moss.parent = root

    return root


def _build_colossal_lunging_hand(
    loc: tuple[float, float, float],
    ogre_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    tusk_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build colossal clawed Rakshasa hand & spiked golden bracelet lunging up below log."""
    root = bpy.data.objects.new("Rakshasa_Lunging_Hand", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    def _part(fn, name, ploc, rot_deg=(0, 0, 0), scale=(1, 1, 1), mat=ogre_mat):
        fn()
        o = bpy.context.active_object
        o.name = name
        o.location = ploc
        o.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
        o.scale = scale
        bpy.ops.object.shade_smooth()
        o.data.materials.append(mat)
        scene_kit.link_to(o, coll)
        o.parent = root
        return o

    _part(lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.72, depth=2.6), "Hand_Forearm", (0.0, 0.0, -1.6))
    _part(lambda: bpy.ops.mesh.primitive_torus_add(major_radius=0.82, minor_radius=0.16, major_segments=24, minor_segments=8), "Hand_GoldBracer", (0.0, 0.0, -0.75), mat=gold_mat)
    _part(lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.88), "Hand_Palm", (0.0, 0.0, 0.15), scale=(1.15, 0.72, 1.15))

    for f_idx, (fx, fz, ang) in enumerate([(-0.85, 0.75, 28), (-0.32, 1.05, 10), (0.28, 1.08, -6), (0.82, 0.85, -24)]):
        _part(lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.18, depth=1.15), f"Hand_Finger_{f_idx}", (fx, 0.0, fz), rot_deg=(18.0, ang, 0.0))
        _part(lambda: bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.14, radius2=0.01, depth=0.45), f"Hand_Claw_{f_idx}", (fx * 1.18, -0.18, fz + 0.68), rot_deg=(28.0, ang, 0.0), mat=tusk_mat)

    return root


def _build_hollow_trunk_shelter(
    loc: tuple[float, float, float],
    bark_mat: bpy.types.Material,
    moss_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build modular dark hollow giant tree-trunk shelter framing the bright canopy outside."""
    root = bpy.data.objects.new("Vanaparva_Hollow_Trunk_Haven", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    # Hollow bark tube open at front/back along Y axis for interior frame-within-frame
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=36,
        radius=2.55,
        depth=6.8,
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    shell = bpy.context.active_object
    shell.name = "HollowTrunk_BarkShell"
    bm = bmesh.new()
    bm.from_mesh(shell.data)
    # Remove cylinder end caps so camera looks cleanly through the hollow bark tunnel
    caps = [f for f in bm.faces if abs(f.normal.y) > 0.7]
    bmesh.ops.delete(bm, geom=caps, context="FACES")
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    for v in bm.verts:
        ang = math.atan2(v.co.z, v.co.x)
        rib = 1.0 + 0.09 * math.sin(ang * 11.0 + v.co.y * 0.6)
        v.co.x *= rib
        v.co.z *= rib
    bm.normal_update()
    bm.to_mesh(shell.data)
    bm.free()

    solid = shell.modifiers.new("BarkThickness", "SOLIDIFY")
    solid.thickness = 0.35
    bpy.ops.object.shade_smooth()
    shell.data.materials.append(bark_mat)
    scene_kit.link_to(shell, coll)
    shell.parent = root

    # Mossy ground pad inside trunk shelter
    bpy.ops.mesh.primitive_plane_add(size=6.0, location=(0.0, 0.0, -1.75))
    pad = bpy.context.active_object
    pad.name = "HollowTrunk_MossFloor"
    pad.data.materials.append(moss_mat)
    scene_kit.link_to(pad, coll)
    pad.parent = root

    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("REF0023_JungleCanopy")
    col_f1 = scene_kit.make_collection("REF0023_F1_RakshasaMaw")
    col_f2 = scene_kit.make_collection("REF0023_F2_MossyLog")
    col_f3 = scene_kit.make_collection("REF0023_F3_HollowHaven")
    col_lit = scene_kit.make_collection("REF0023_Lights")

    # Sunlit tropical emerald canopy sky
    scene_kit.setup_world_sky(
        horizon_col=(0.48, 0.72, 0.42, 1.0),
        mid_col=(0.24, 0.48, 0.32, 1.0),
        zenith_col=(0.14, 0.34, 0.48, 1.0),
        strength=1.25,
        sun_dir=(0.45, 0.52, 0.72),
        sun_col=(1.0, 0.92, 0.68, 1.0),
        sun_glow_power=24.0,
    )

    mat_forest_floor = scene_kit.make_painterly_mat("Mat_Jungle_Earth", (0.02, 0.04, 0.015, 1.0), (0.06, 0.14, 0.04, 1.0), (0.14, 0.28, 0.08, 1.0), roughness=0.90)
    mat_bark = scene_kit.make_painterly_mat("Mat_Sunlit_Bark", (0.06, 0.035, 0.018, 1.0), (0.24, 0.14, 0.06, 1.0), (0.52, 0.34, 0.14, 1.0), roughness=0.78, bump_strength=0.38, noise_scale=10.0)
    mat_moss = scene_kit.make_painterly_mat("Mat_Jungle_Moss", (0.03, 0.12, 0.02, 1.0), (0.12, 0.38, 0.07, 1.0), (0.34, 0.64, 0.14, 1.0), roughness=0.86, bump_strength=0.32)
    mat_ogre = scene_kit.make_painterly_mat("Mat_Rakshasa_TealSkin", (0.02, 0.12, 0.10, 1.0), (0.08, 0.42, 0.34, 1.0), (0.24, 0.68, 0.54, 1.0), roughness=0.48, bump_strength=0.22)
    mat_mane = scene_kit.make_painterly_mat("Mat_Rakshasa_MagentaMane", (0.16, 0.02, 0.14, 1.0), (0.58, 0.08, 0.46, 1.0), (0.88, 0.24, 0.68, 1.0), roughness=0.58)
    mat_tusk = scene_kit.make_painterly_mat("Mat_Tusk_Ivory", (0.38, 0.34, 0.24, 1.0), (0.84, 0.80, 0.68, 1.0), (0.98, 0.96, 0.88, 1.0), roughness=0.34)
    mat_tongue = scene_kit.make_painterly_mat("Mat_Ogre_Tongue", (0.28, 0.04, 0.10, 1.0), (0.76, 0.16, 0.30, 1.0), (0.95, 0.42, 0.52, 1.0), roughness=0.32)
    mat_eye = scene_kit.make_emissive_mat("Mat_Ogre_AmberEye", (1.0, 0.72, 0.14, 1.0), strength=4.5)
    mat_gold_tunic = scene_kit.make_painterly_mat("Mat_Hero_GoldKebaya", (0.32, 0.20, 0.04, 1.0), (0.82, 0.58, 0.12, 1.0), (1.0, 0.86, 0.34, 1.0), roughness=0.42)
    mat_gold_bracer = scene_kit.make_painterly_mat("Mat_Bracer_Gold", (0.28, 0.16, 0.03, 1.0), (0.78, 0.54, 0.14, 1.0), (1.0, 0.88, 0.38, 1.0), roughness=0.28, metallic=0.88)
    mat_sunmote = scene_kit.make_emissive_mat("Mat_Canopy_Pollen", (0.88, 1.0, 0.56, 1.0), strength=3.8)

    # Jungle ground & lush banyan canopy framing all 3 Vanaparva zones
    scene_kit.add_terrain("Vanaparva_Floor", size=180.0, subdivisions=64, hill_amp=1.8, seed=23, mat=mat_forest_floor, coll=col_env)
    for idx, (bx, by, bh) in enumerate([
        (-7.5, 6.0, 15.0), (8.0, 5.5, 16.5), (14.5, 17.0, 18.0),
        (23.0, 4.0, 16.0), (26.5, 18.5, 17.5), (41.0, 26.0, 19.0), (47.0, 20.0, 16.0),
    ]):
        scene_kit.import_mesh("SM_Vrindavan_banyan", f"Canopy_Banyan_{idx:02d}", loc=(bx, by, -0.4), rot_deg=(0, 0, idx * 42.0), target_height=bh, mat=mat_moss, coll=col_env)

    # ---- F1: Straight-down 90-degree overhead vault over giant Rakshasa jaws ----
    f1_loc = (0.0, 0.0, 0.2)
    maw = _build_rakshasa_jaws(f1_loc, mat_ogre, mat_mane, mat_tusk, mat_tongue, mat_eye, col_f1)
    scene_kit.key_transform(maw, 1, max(2, round(frames * 0.34)), loc_start=(0.0, 0.0, -0.35), loc_end=(0.0, 0.0, 0.45))

    hero_f1 = scene_kit.import_hero("arjuna_bare", "Hero_F1_AirborneVault", loc=(0.0, 0.1, 3.8), rot_deg=(72.0, -18.0, 145.0), target_height=1.78, mat=mat_gold_tunic, coll=col_f1)
    if hero_f1:
        f1_e = max(2, round(frames * 0.34))
        scene_kit.key_transform(hero_f1, 1, f1_e, loc_start=(-0.85, -0.6, 4.2), loc_end=(0.85, 0.6, 3.5), rot_start_deg=(65.0, -24.0, 130.0), rot_end_deg=(82.0, 12.0, 165.0))

    # ---- F2: Dutch-tilted tracking chase across mossy fallen log + lunging hand ----
    f2_loc = (20.0, 10.0, 2.8)
    _build_mossy_fallen_log(f2_loc, rot_deg=(0.0, -8.0, 16.0), length=14.0, radius=0.72, bark_mat=mat_bark, moss_mat=mat_moss, coll=col_f2)
    hand = _build_colossal_lunging_hand((20.8, 9.2, 0.4), mat_ogre, mat_gold_bracer, mat_tusk, col_f2)
    f2_s = max(2, round(frames * 0.35))
    f2_e = max(f2_s + 1, round(frames * 0.70))
    scene_kit.key_transform(hand, f2_s, f2_e, loc_start=(20.8, 9.2, -0.8), loc_end=(21.4, 9.5, 2.35), rot_start_deg=(12.0, -8.0, 0.0), rot_end_deg=(-6.0, 6.0, 14.0))

    hero_f2 = scene_kit.import_hero("arjuna_bare", "Hero_F2_LogRunner", loc=(18.2, 9.5, 3.8), rot_deg=(12.0, 0.0, -75.0), target_height=1.78, mat=mat_gold_tunic, coll=col_f2)
    if hero_f2:
        scene_kit.key_transform(hero_f2, f2_s, f2_e, loc_start=(17.2, 9.2, 3.85), loc_end=(22.6, 10.7, 3.45), rot_start_deg=(14.0, -6.0, -72.0), rot_end_deg=(10.0, 8.0, -78.0))

    # ---- F3: Resting wide framed inside sunlit hollow giant tree trunk ----
    f3_loc = (42.0, 18.0, 1.9)
    _build_hollow_trunk_shelter(f3_loc, bark_mat=mat_bark, moss_mat=mat_moss, coll=col_f3)
    hero_f3 = scene_kit.import_hero("arjuna_bare", "Hero_F3_HavenRest", loc=(42.4, 18.8, 0.25), rot_deg=(0.0, 0.0, -35.0), target_height=1.78, mat=mat_gold_tunic, coll=col_f3)
    if hero_f3:
        f3_s = min(frames, f2_e + 1)
        scene_kit.key_transform(hero_f3, f3_s, frames, loc_start=(42.4, 18.8, 0.25), loc_end=(42.42, 18.8, 0.28), rot_start_deg=(0.0, 0.0, -32.0), rot_end_deg=(0.0, 0.0, -38.0))

    # Tropical canopy sunbeams + green jungle atmospheric fog + sunlit pollen motes
    scene_kit.add_sun("Tropical_Canopy_Sun", rot_deg=(36.0, -24.0, 32.0), energy=6.2, color=(1.0, 0.92, 0.68), angle_deg=3.5, coll=col_lit)
    scene_kit.add_area_light("F1_Overhead_Bounce", loc=(0.0, -1.5, 8.5), target=(0.0, 0.0, 1.0), energy=1200.0, size=5.0, color=(0.86, 1.0, 0.72), coll=col_lit)
    scene_kit.add_area_light("F2_Canopy_Rim", loc=(22.0, 16.0, 9.0), target=(20.0, 10.0, 3.2), energy=2600.0, size=6.0, color=(1.0, 0.88, 0.56), coll=col_lit)
    scene_kit.add_area_light("F3_Haven_Sunburst", loc=(42.0, 26.0, 4.5), target=(42.0, 18.0, 1.2), energy=3200.0, size=5.0, color=(0.94, 1.0, 0.64), coll=col_lit)

    scene_kit.add_volumetric_box("Vanaparva_Emerald_Fog", loc=(20.0, 10.0, 5.0), scale=(76.0, 48.0, 18.0), density=0.011, color=(0.44, 0.72, 0.36, 1.0), anisotropy=0.68, coll=col_env)
    scene_kit.add_animated_particles("Jungle_Sun_Motes", count=64, origin_box=((-4.0, 46.0), (-4.0, 24.0), (0.5, 7.5)), vel_range=((-0.2, 0.2), (-0.15, 0.15), (0.12, 0.42)), radius=0.025, mat=mat_sunmote, frames=frames, seed=233, coll=col_env)

    # 3-Beat Camera:
    # F1 (1..16): Straight-down 90-degree vertical top-down overhead dive
    # F2 (17..33): Dutch-tilted (28 deg) lateral log chase
    # F3 (34..48): Interior frame-within-frame inside hollow giant tree trunk
    cam_data = bpy.data.cameras.new("Hero_Cam_REF0023")
    cam_data.lens = 26.0
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new("Hero_Cam_REF0023", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    f1_end = max(2, round(frames * 0.34))
    f2_start = min(frames, f1_end + 1)
    f2_end = max(f2_start + 1, round(frames * 0.70))
    f3_start = min(frames, f2_end + 1)

    beats = [
        # F1: 90-degree vertical overhead looking straight down (-Z) onto gaping Rakshasa jaws
        (1,        Vector((0.0, -0.02, 8.8)), Vector((0.0, 0.0, 0.8)), 26.0, 0.0),
        (f1_end,   Vector((0.0,  0.02, 7.4)), Vector((0.0, 0.0, 1.2)), 26.0, 6.0),
        # F2: Dutch-tilted (28 deg) lateral tracking chase across mossy fallen log
        (f2_start, Vector((16.5, 4.2, 3.6)), Vector((18.5, 9.6, 3.3)), 28.0, 28.0),
        (f2_end,   Vector((21.8, 5.2, 3.4)), Vector((21.6, 10.2, 3.1)), 28.0, 24.0),
        # F3: Calm wide inside hollow tree trunk looking outward into sunlit green canopy
        (f3_start, Vector((42.0, 14.8, 1.75)), Vector((42.0, 24.0, 1.85)), 24.0, 0.0),
        (frames,   Vector((42.0, 15.1, 1.75)), Vector((42.0, 24.5, 1.90)), 24.0, 0.0),
    ]
    for fc, pos, tgt, lens, roll_deg in beats:
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_deg), 3, "Z")).to_euler()
        cam_data.lens = lens
        cam_data.dof.focus_distance = max(1.0, (tgt - pos).length * 0.85)
        cam.keyframe_insert("location", frame=fc)
        cam.keyframe_insert("rotation_euler", frame=fc)
        cam_data.keyframe_insert("lens", frame=fc)
        cam_data.dof.keyframe_insert("focus_distance", frame=fc)

    # Hero frame in F1 straight-down 90-degree vault over gaping Rakshasa jaws
    return max(1, round(frames * 0.22))
