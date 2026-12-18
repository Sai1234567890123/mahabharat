"""Bespoke Blender scene module for CON-0013: 360-deg Citadel Gopuram Orbit Reveal (S2E10).

Matches work/contact_sheets/REF-0005_De1pbGyBURN.jpg & manifest spec:
- Hastinapur / Dwaraka high circular sandstone rampart terrace with carved stone
  balustrade parapet, sacred `Urli` bronze fire braziers, and flanking carved
  sandstone Gopuram & Palace spires (`SM_Dwaraka_gopuram_0`, `SM_Dwaraka_palace_0`,
  `SM_Dwaraka_gold_shikhara_0`, `SM_gold_dome_cluster`, `amalaka-spire-stone-optimized`,
  `SM_Vrindavan_banyan`).
- Colossal carved Surya-chakra stone lattice wheel window glowing with warm amber
  & sapphire backlight behind the hero's triumphant climax.
- Hero (`krishna`) with flowing saffron-gold angavastram cloak & sacred conch
  (`SM_krk_conch`): sprints along the carved sandstone balustrade, halts cleanly
  before the Surya-chakra window lifting the conch overhead, then steps to the
  parapet overlooking an army of soldiers with torches below.
- Continuous 24mm 360-deg crane orbit spline circling the hero past the Surya-chakra
  window and gopuram spires down to the torch-lit army below.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _catmull_rom(pts: list[Vector], t: float) -> Vector:
    n = len(pts) - 1
    u = max(0.0, min(1.0, t)) * n
    i = min(n - 1, int(u))
    f = u - i
    p0 = pts[max(0, i - 1)]
    p1 = pts[i]
    p2 = pts[min(n, i + 1)]
    p3 = pts[min(n, i + 2)]
    f2 = f * f
    f3 = f2 * f
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * f
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * f2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * f3
    )


def _build_sandstone_balustrade(
    radius: float,
    angle_start_deg: float,
    angle_end_deg: float,
    segments: int,
    stone_mat: bpy.types.Material,
    trim_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build curved carved Indian sandstone rampart balustrade around the terrace."""
    bm_wall = bmesh.new()
    bm_trim = bmesh.new()
    a0 = math.radians(angle_start_deg)
    a1 = math.radians(angle_end_deg)
    step = (a1 - a0) / segments

    for i in range(segments):
        t0 = a0 + i * step
        tm = t0 + 0.5 * step
        seg_len = radius * abs(step) * 1.04
        for z_c, h_s, w_s in ((0.16, 0.32, 0.42), (1.05, 0.20, 0.50)):
            m_seg = (
                Matrix.Translation((radius * math.cos(tm), radius * math.sin(tm), z_c))
                @ Matrix.Rotation(tm + math.pi * 0.5, 4, "Z")
                @ Matrix.Diagonal((seg_len, w_s, h_s, 1.0))
            )
            bmesh.ops.create_cube(bm_wall, size=1.0, matrix=m_seg)
        for sub in (0.25, 0.75):
            ts = t0 + sub * step
            m_bal = (
                Matrix.Translation((radius * math.cos(ts), radius * math.sin(ts), 0.64))
                @ Matrix.Rotation(ts + math.pi * 0.5, 4, "Z")
                @ Matrix.Diagonal((0.18, 0.24, 0.64, 1.0))
            )
            bmesh.ops.create_cube(bm_trim, size=1.0, matrix=m_bal)
        if i % 3 == 0:
            m_pier = (
                Matrix.Translation((radius * math.cos(t0), radius * math.sin(t0), 0.68))
                @ Matrix.Rotation(t0 + math.pi * 0.5, 4, "Z")
                @ Matrix.Diagonal((0.46, 0.48, 1.36, 1.0))
            )
            bmesh.ops.create_cube(bm_trim, size=1.0, matrix=m_pier)

    for mesh_name, obj_name, bm_use, mat_use in (
        ("Rampart_Balustrade_Mesh", "Rampart_Balustrade", bm_wall, stone_mat),
        ("Rampart_Trim_Mesh", "Rampart_Balustrade_Trim", bm_trim, trim_mat),
    ):
        bm_use.normal_update()
        mesh = bpy.data.meshes.new(mesh_name)
        bm_use.to_mesh(mesh)
        bm_use.free()
        obj = bpy.data.objects.new(obj_name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.data.materials.append(mat_use)
        scene_kit.link_to(obj, coll)


def _build_surya_chakra_window(
    center: tuple[float, float, float],
    radius: float,
    stone_mat: bpy.types.Material,
    glow_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Create a giant carved sandstone Surya-chakra stone lattice window."""
    cx, cy, cz = center
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64,
        radius=radius,
        depth=0.14,
        location=(cx, cy + 0.25, cz),
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    backdrop = bpy.context.active_object
    backdrop.name = "Surya_Chakra_Glow_Disc"
    backdrop.visible_shadow = False
    backdrop.data.materials.append(glow_mat)
    scene_kit.link_to(backdrop, coll)

    bm = bmesh.new()
    for ring_r, thick in ((radius, 0.46), (radius * 0.72, 0.24), (radius * 0.40, 0.20), (radius * 0.16, 0.22)):
        segs = 48
        for s in range(segs):
            am = ((s + 0.5) / segs) * math.tau
            seg_len = ring_r * (math.tau / segs) * 1.15
            pos = Vector((cx + ring_r * math.cos(am), cy, cz + ring_r * math.sin(am)))
            mat_r = (
                Matrix.Translation(pos)
                @ Matrix.Rotation(-(am + math.pi * 0.5), 4, "Y")
                @ Matrix.Diagonal((seg_len, 0.46, thick, 1.0))
            )
            bmesh.ops.create_cube(bm, size=1.0, matrix=mat_r)

    spokes = 16
    for i in range(spokes):
        ang = (i / spokes) * math.tau
        pos = Vector((cx + radius * 0.5 * math.cos(ang), cy, cz + radius * 0.5 * math.sin(ang)))
        mat_s = (
            Matrix.Translation(pos)
            @ Matrix.Rotation(-ang, 4, "Y")
            @ Matrix.Diagonal((radius * 0.98, 0.34, 0.14, 1.0))
        )
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_s)

    bm.normal_update()
    mesh = bpy.data.meshes.new("Surya_Chakra_Lattice_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    lattice = bpy.data.objects.new("Surya_Chakra_Lattice", mesh)
    bpy.context.scene.collection.objects.link(lattice)
    lattice.data.materials.append(stone_mat)
    scene_kit.link_to(lattice, coll)


def _build_torch_army_courtyard(
    plaza_z: float,
    frames: int,
    soldier_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Populate the courtyard far below with soldier silhouettes & flickering torches."""
    flame_mat = scene_kit.make_emissive_mat("Mat_ArmyTorch_Flame", (1.0, 0.34, 0.05, 1.0), strength=20.0)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.12, radius2=0.015, depth=0.44)
    proto = bpy.context.active_object
    proto.data.materials.append(flame_mat)
    flame_mesh = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)

    rng = random.Random(2010)
    for i in range(320):
        ang = rng.uniform(-math.pi * 0.95, -math.pi * 0.05)
        dist = rng.uniform(13.0, 44.0)
        tx = dist * math.cos(ang) * 1.15
        ty = dist * math.sin(ang) - 2.0
        tz = plaza_z + 1.15 + rng.uniform(-0.1, 0.2)
        f_obj = bpy.data.objects.new(f"ArmyTorch_{i:03d}", flame_mesh)
        bpy.context.scene.collection.objects.link(f_obj)
        scene_kit.link_to(f_obj, coll)
        f_obj.location = (tx, ty, tz)
        s0 = rng.uniform(0.7, 1.4)
        for fk in (1, max(2, frames // 2), frames):
            f_obj.scale = (s0, s0, s0 * rng.uniform(0.85, 1.45))
            f_obj.keyframe_insert("scale", frame=fk)

    # Ring of soldier silhouettes around torch plaza
    for j in range(18):
        ang = math.radians(-165.0 + j * 8.8)
        dist = 17.5 + (j % 3) * 4.2
        scene_kit.import_mesh(
            "SM_krk_kaurava_soldier",
            f"Courtyard_Soldier_{j:02d}",
            loc=(dist * math.cos(ang), dist * math.sin(ang) - 1.5, plaza_z),
            rot_deg=(0.0, 0.0, math.degrees(ang) + 90.0),
            target_height=1.82,
            ground=True,
            mat=soldier_mat,
            coll=coll,
        )

    for idx, loc in enumerate(((-9.0, -18.0, plaza_z + 2.5), (0.0, -22.0, plaza_z + 2.8), (9.0, -18.5, plaza_z + 2.5))):
        scene_kit.add_point_light(
            f"TorchArmy_UpGlow_{idx}",
            loc=loc,
            energy=2600.0,
            color=(1.0, 0.30, 0.06),
            radius=3.5,
            coll=coll,
        )


def _build_saffron_cloak(mat: bpy.types.Material, coll: bpy.types.Collection) -> bpy.types.Object:
    """Create a flowing saffron-gold angavastram cloak for Krishna."""
    bm = bmesh.new()
    rows, cols = 10, 6
    grid = []
    for r in range(rows):
        u = r / (rows - 1)
        row = []
        w = 0.24 + 0.38 * u
        y_b = 0.12 + u * 1.42
        z_d = -u * 0.88 - 0.14 * math.sin(u * math.pi)
        for c in range(cols):
            v = (c / (cols - 1)) - 0.5
            row.append(bm.verts.new((v * w, y_b + 0.08 * math.sin(u * 4.5 + v * 3.0), z_d)))
        grid.append(row)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bm.normal_update()
    mesh = bpy.data.meshes.new("Krishna_Angavastram_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Krishna_Angavastram", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    scene_kit.link_to(obj, coll)
    return obj


def build(spec: dict, frames: int = 48) -> int:
    col_arch = scene_kit.make_collection("CON0013_Citadel")
    col_hero = scene_kit.make_collection("CON0013_Hero")
    col_vfx = scene_kit.make_collection("CON0013_Torches")
    col_lit = scene_kit.make_collection("CON0013_CamLights")

    # Cool nocturnal indigo sky vs warm torch horizon
    scene_kit.setup_world_sky(
        horizon_col=(0.24, 0.055, 0.032, 1.0),
        mid_col=(0.045, 0.048, 0.14, 1.0),
        zenith_col=(0.010, 0.018, 0.068, 1.0),
        strength=0.62,
        sun_dir=(0.0, 0.85, 0.48),
        sun_col=(0.58, 0.68, 1.0, 1.0),
        sun_glow_power=16.0,
    )

    mat_sandstone = scene_kit.make_painterly_mat(
        "Mat_Citadel_Sandstone",
        (0.055, 0.025, 0.022, 1.0),
        (0.20, 0.095, 0.062, 1.0),
        (0.46, 0.24, 0.13, 1.0),
        roughness=0.68,
        bump_strength=0.30,
        noise_scale=7.5,
    )
    mat_gold_spire = scene_kit.make_painterly_mat(
        "Mat_Citadel_GoldTrim",
        (0.18, 0.10, 0.03, 1.0),
        (0.62, 0.42, 0.14, 1.0),
        (0.95, 0.78, 0.34, 1.0),
        roughness=0.32,
        metallic=0.82,
        bump_strength=0.18,
    )
    mat_floor = scene_kit.make_painterly_mat(
        "Mat_Citadel_Floor",
        (0.035, 0.028, 0.065, 1.0),
        (0.14, 0.065, 0.055, 1.0),
        (0.42, 0.20, 0.09, 1.0),
        roughness=0.48,
        metallic=0.12,
        bump_strength=0.24,
        noise_scale=12.0,
    )
    mat_surya_glow = scene_kit.make_emissive_mat("Mat_SuryaChakra_Glow", (1.0, 0.56, 0.18, 1.0), strength=2.0)
    mat_cloak = scene_kit.make_painterly_mat(
        "Mat_Saffron_Cloak",
        (0.32, 0.08, 0.015, 1.0),
        (0.86, 0.34, 0.04, 1.0),
        (1.0, 0.72, 0.16, 1.0),
        roughness=0.45,
    )
    mat_dark_soldier = scene_kit.make_flat_mat("Mat_Courtyard_Soldier", (0.02, 0.015, 0.025, 1.0), roughness=0.75)

    # Elevated circular sandstone rampart terrace + substructure drum
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=10.6, depth=1.5, location=(0.0, 0.0, -0.75))
    terrace = bpy.context.active_object
    terrace.name = "Citadel_Rampart_Terrace"
    terrace.data.materials.append(mat_floor)
    scene_kit.link_to(terrace, col_arch)

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=9.8, depth=13.0, location=(0.0, 0.0, -7.2))
    drum = bpy.context.active_object
    drum.name = "Citadel_Bastion_Drum"
    drum.data.materials.append(mat_sandstone)
    scene_kit.link_to(drum, col_arch)

    _build_sandstone_balustrade(10.25, -175.0, -5.0, 24, mat_sandstone, mat_gold_spire, col_arch)

    # Dwaraka / Hastinapur Citadel Gopuram & Palace spires framing the terrace
    scene_kit.import_mesh("SM_Dwaraka_gopuram_0", "Citadel_Gopuram_Main", loc=(0.0, 14.5, -0.5), rot_deg=(0, 0, 0), target_height=24.0, ground=True, mat=mat_sandstone, coll=col_arch)
    scene_kit.import_mesh("SM_Dwaraka_palace_0", "Citadel_Wing_L", loc=(-12.0, 8.0, -1.0), rot_deg=(0, 0, 32), target_height=18.0, ground=True, mat=mat_sandstone, coll=col_arch)
    scene_kit.import_mesh("SM_Dwaraka_palace_0", "Citadel_Wing_R", loc=(12.0, 8.0, -1.0), rot_deg=(0, 0, -32), target_height=18.0, ground=True, mat=mat_sandstone, coll=col_arch)
    scene_kit.import_mesh("SM_Dwaraka_gold_shikhara_0", "Gold_Shikhara_L", loc=(-8.5, 10.5, 8.0), rot_deg=(0, 0, 15), target_height=8.5, ground=False, mat=mat_gold_spire, coll=col_arch)
    scene_kit.import_mesh("SM_gold_dome_cluster", "Gold_Dome_R", loc=(8.5, 10.5, 7.5), rot_deg=(0, 0, -15), target_height=7.5, ground=False, mat=mat_gold_spire, coll=col_arch)
    scene_kit.import_mesh("amalaka-spire-stone-optimized", "Amalaka_Spire_C", loc=(0.0, 11.2, 10.8), rot_deg=(0, 0, 0), target_height=4.5, ground=False, mat=mat_gold_spire, coll=col_arch)
    scene_kit.import_mesh("SM_Vrindavan_banyan", "Cliff_Banyan_Sil", loc=(-15.5, -6.0, -8.5), rot_deg=(0, 0, 45), target_height=14.0, ground=False, mat=mat_dark_soldier, coll=col_arch)

    # Sacred Urli bronze fire braziers along terrace flank
    flame_m = scene_kit.make_emissive_mat("Mat_Urli_Fire", (1.0, 0.42, 0.08, 1.0), strength=10.0)
    for sx in (-4.8, 4.8):
        scene_kit.import_mesh("Urli", f"Terrace_Urli_{sx:+.0f}", loc=(sx, 4.2, 0.0), rot_deg=(0, 0, 0), target_height=0.85, ground=True, mat=mat_gold_spire, coll=col_arch)
        scene_kit.add_point_light(f"Urli_FlameLight_{sx:+.0f}", loc=(sx, 4.2, 1.15), energy=420.0, color=(1.0, 0.48, 0.12), radius=0.4, coll=col_lit)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.18, location=(sx, 4.2, 0.92))
        fl = bpy.context.active_object
        fl.name = f"Urli_Fire_{sx:+.0f}"
        fl.scale = (1.0, 1.0, 1.55)
        for p in fl.data.polygons:
            p.use_smooth = True
        fl.data.materials.append(flame_m)
        scene_kit.link_to(fl, col_vfx)

    # Giant Surya-chakra stone lattice window centered behind the hero climax
    _build_surya_chakra_window((0.0, 9.8, 5.2), radius=4.3, stone_mat=mat_sandstone, glow_mat=mat_surya_glow, coll=col_arch)

    # Lower torch army courtyard (z = -13.0m)
    plaza_z = -13.0
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=58.0, depth=0.4, location=(0.0, -12.0, plaza_z - 0.2))
    plaza = bpy.context.active_object
    plaza.name = "Courtyard_Plaza"
    plaza.data.materials.append(mat_sandstone)
    scene_kit.link_to(plaza, col_arch)
    _build_torch_army_courtyard(plaza_z, frames=frames, soldier_mat=mat_dark_soldier, coll=col_vfx)

    # Hero Krishna sprinting along balustrade -> halting with overhead Conch lift before Surya-chakra -> parapet gaze
    hero = scene_kit.import_hero("krishna", "Hero_Krishna_Citadel", loc=(-4.6, -2.5, 0.0), rot_deg=(0, 0, 120), target_height=1.85, ground=True, coll=col_hero)
    conch = scene_kit.import_mesh("SM_krk_conch", "Sacred_Conch", loc=(0, 0, 0), rot_deg=(0, 0, 0), target_size=0.46, ground=False, mat=mat_gold_spire, coll=col_hero)
    cloak = _build_saffron_cloak(mat_cloak, col_hero)

    hero_frame = max(4, round(frames * 0.48))
    if hero:
        waypoints = [
            (1,                    Vector((-4.6, -2.6, 0.02)), (10.0, 4.0, 122.0)),
            (round(frames * 0.22), Vector((-2.0, -0.4, 0.04)), (6.0, -2.0, 148.0)),
            (hero_frame,           Vector((0.0,   1.6, 0.04)), (-4.0, 0.0,   2.0)),
            (round(frames * 0.72), Vector((1.6,  -3.2, 0.04)), (10.0, 3.0, 150.0)),
            (frames,               Vector((2.0,  -8.1, -0.25)), (22.0, -3.0, 170.0)),
        ]
        for f, pos, rot_d in waypoints:
            fc = max(1, min(frames, f))
            hero.location = pos
            hero.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
            hero.keyframe_insert("location", frame=fc)
            hero.keyframe_insert("rotation_euler", frame=fc)

        inv_s = 1.0 / max(0.05, hero.scale[0])
        if conch:
            conch.parent = hero
            conch.scale = (conch.scale[0] * inv_s, conch.scale[1] * inv_s, conch.scale[2] * inv_s)
            for f, loc, rot_d in (
                (1,                    (0.28 * inv_s, -0.18 * inv_s, 1.18 * inv_s), (15.0, 0.0, 20.0)),
                (hero_frame,           (0.06 * inv_s, -0.12 * inv_s, 2.02 * inv_s), (-30.0, 25.0, 10.0)),
                (frames,               (0.24 * inv_s, -0.22 * inv_s, 1.25 * inv_s), (25.0, -10.0, 15.0)),
            ):
                fc = max(1, min(frames, f))
                conch.location = loc
                conch.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
                conch.keyframe_insert("location", frame=fc)
                conch.keyframe_insert("rotation_euler", frame=fc)

        cloak.parent = hero
        cloak.scale = (inv_s, inv_s, inv_s)
        cloak.location = (0.0, 0.10 * inv_s, 1.44 * inv_s)
        for idx in range(6):
            fk = 1 + round((idx / 5) * (frames - 1))
            cloak.rotation_euler = Euler((math.radians(12.0 + 14.0 * math.sin(idx * 1.4)), 0.0, math.radians(8.0 * math.cos(idx * 1.1))), "XYZ")
            cloak.keyframe_insert("rotation_euler", frame=fk)

    # Lighting: cool indigo sky key + warm under-torch up-light + Surya-chakra amber backlight
    scene_kit.add_sun("Indigo_Moon_Sun", rot_deg=(54.0, 14.0, 158.0), energy=2.4, color=(0.30, 0.42, 0.96), angle_deg=7.0, coll=col_lit)
    scene_kit.add_area_light("Surya_Window_Backlight", loc=(0.0, 8.8, 5.2), target=(0.0, 0.0, 1.4), energy=4500.0, size=6.0, color=(1.0, 0.66, 0.28), coll=col_lit)
    for idx, x_p in enumerate((-6.0, 0.0, 6.0)):
        scene_kit.add_area_light(f"Torch_Parapet_Uplight_{idx}", loc=(x_p, -12.5, -3.6), target=(x_p * 0.4, -3.0, 1.8), energy=3600.0, size=4.5, color=(1.0, 0.30, 0.06), coll=col_lit)

    scene_kit.add_volumetric_box("Citadel_Mist_Vol", loc=(0.0, -4.0, 1.0), scale=(48.0, 54.0, 32.0), density=0.0055, color=(0.76, 0.46, 0.38, 1.0), anisotropy=0.64, coll=col_vfx)
    ember_mat = scene_kit.make_emissive_mat("Mat_Citadel_Ember", (1.0, 0.50, 0.14, 1.0), strength=15.0)
    scene_kit.add_animated_particles("Citadel_Ember", count=75, origin_box=((-12.0, 12.0), (-20.0, 6.0), (-8.0, 8.0)), vel_range=((-0.25, 0.25), (-0.25, 0.25), (0.8, 2.1)), radius=0.04, mat=ember_mat, frames=frames, seed=210, streak_scale=(0.8, 0.8, 1.8), coll=col_vfx)

    # Continuous 24mm 360-style sweeping orbital crane spline
    cam_data = bpy.data.cameras.new("Hero_Cam_CON0013")
    cam_data.lens = 24.0
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new("Hero_Cam_CON0013", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    cam_pts = [
        Vector((-7.4, -5.0, 1.50)),
        Vector((-3.6, -6.2, 1.22)),
        Vector((0.2,  -5.2, 1.18)),
        Vector((4.8,  -4.6, 2.85)),
        Vector((7.8,  -9.6, 6.40)),
        Vector((4.8, -13.6, 10.20)),
    ]
    tgt_pts = [
        Vector((-3.8, -1.8, 1.15)),
        Vector((-1.0,  0.4, 1.30)),
        Vector((0.0,   2.8, 2.35)),
        Vector((1.2,  -1.4, 1.35)),
        Vector((1.8,  -7.2, 0.25)),
        Vector((1.2, -14.2, -6.50)),
    ]
    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        pos = _catmull_rom(cam_pts, t)
        tgt = _catmull_rom(tgt_pts, t)
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        roll = math.radians(-3.5 + 8.0 * math.sin(t * math.pi))
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(roll, 3, "Z")).to_euler()
        cam_data.dof.focus_distance = max(1.5, (tgt - pos).length * 0.92)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return hero_frame
