"""Bespoke scene module for REF-0025: Royal Sabha Fire-Altar Axis, Fierce Deity & Dawn Trishul Army.

Matches REF-0025_DcqF1HuoVVK.jpg & manifest spec:
- F1 (frames 1..20, hero_frame=12): Steep 60-degree high-angle symmetrical view down the
  royal Sabha hall (`AST-0022` layout blueprint): vivid crimson central carpet runner bisecting
  twin symmetrical rows of seated elders/courtiers, deep cobalt-indigo shadowed side colonnades,
  and a blazing square homa fire-altar pit radiating hot saffron-orange light & embers.
- F2 (frames 21..34): Low-angle power shot by the homa fire looking up at fierce blue-skinned
  deity (`krishna` augmented with sculptural dreadlocks & trishul silhouette) lit by blazing
  orange fire on the right and cool cobalt smoke on the left.
- F3 (frames 35..48): Horizon-skimming wide silhouette through the open rear Sabha portal
  showing foreground raised spears, trishuls, and fluttering saffron banners magnifying a
  monumental stepped temple mountain against a backlit golden sunrise.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_sabha_colonnade_and_runner(
    stone_mat: bpy.types.Material,
    cobalt_mat: bpy.types.Material,
    crimson_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    flame_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> tuple[bpy.types.Object, list[bpy.types.Object]]:
    """Build symmetrical Indian royal Sabha hall: floor, crimson runner, twin colonnades, seated elders, square homa pit."""
    bm_stone = bmesh.new()
    bm_cobalt = bmesh.new()

    # Main grand Sabha floor slab
    bmesh.ops.create_cube(bm_stone, size=1.0, matrix=Matrix.Translation((0.0, 4.0, -0.25)) @ Matrix.Diagonal((26.0, 38.0, 0.5, 1.0)))

    # Symmetrical twin colonnade piers + tiered gallery balconies along X = +-6.8 & +-10.5
    for side in (-1.0, 1.0):
        for py in range(-12, 22, 4):
            # Inner sandstone colonnade pillar
            bmesh.ops.create_cube(
                bm_cobalt,
                size=1.0,
                matrix=Matrix.Translation((side * 6.4, float(py), 4.8)) @ Matrix.Diagonal((1.05, 1.05, 9.6, 1.0)),
            )
            # Carved capital cornice
            bmesh.ops.create_cube(
                bm_stone,
                size=1.0,
                matrix=Matrix.Translation((side * 6.4, float(py), 9.4)) @ Matrix.Diagonal((1.55, 1.55, 0.65, 1.0)),
            )
            # Outer side aisle wall & raised gallery deck
            bmesh.ops.create_cube(
                bm_cobalt,
                size=1.0,
                matrix=Matrix.Translation((side * 10.8, float(py), 5.0)) @ Matrix.Diagonal((2.2, 3.8, 10.0, 1.0)),
            )
        # Upper gallery beams spanning along Y
        bmesh.ops.create_cube(
            bm_cobalt,
            size=1.0,
            matrix=Matrix.Translation((side * 6.4, 4.0, 9.9)) @ Matrix.Diagonal((1.35, 36.0, 0.9, 1.0)),
        )
        # Stepped seating platforms for elders lining the crimson runner
        bmesh.ops.create_cube(
            bm_stone,
            size=1.0,
            matrix=Matrix.Translation((side * 4.2, 2.0, 0.25)) @ Matrix.Diagonal((3.2, 26.0, 0.5, 1.0)),
        )

    # Grand rear colonnade beam framing the sunrise exit at Y = +20
    for side in (-1.0, 1.0):
        bmesh.ops.create_cube(
            bm_cobalt,
            size=1.0,
            matrix=Matrix.Translation((side * 5.2, 20.0, 6.2)) @ Matrix.Diagonal((4.8, 1.6, 12.4, 1.0)),
        )
    bmesh.ops.create_cube(
        bm_cobalt,
        size=1.0,
        matrix=Matrix.Translation((0.0, 20.0, 11.4)) @ Matrix.Diagonal((18.0, 1.8, 2.2, 1.0)),
    )

    m_st = bpy.data.meshes.new("Sabha_Stone_Mesh")
    bm_stone.to_mesh(m_st)
    bm_stone.free()
    obj_st = bpy.data.objects.new("Sabha_Floor_Plinths", m_st)
    bpy.context.scene.collection.objects.link(obj_st)
    scene_kit.link_to(obj_st, coll)
    obj_st.data.materials.append(stone_mat)

    m_cb = bpy.data.meshes.new("Sabha_Cobalt_Colonnade_Mesh")
    bm_cobalt.to_mesh(m_cb)
    bm_cobalt.free()
    obj_cb = bpy.data.objects.new("Sabha_Cobalt_Colonnades", m_cb)
    bpy.context.scene.collection.objects.link(obj_cb)
    scene_kit.link_to(obj_cb, coll)
    obj_cb.data.materials.append(cobalt_mat)

    # Vivid crimson central carpet runner bisecting the Sabha hall
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 3.0, 0.02))
    runner = bpy.context.active_object
    runner.name = "Sabha_Crimson_Runner"
    runner.scale = (2.8, 28.0, 0.04)
    scene_kit.link_to(runner, coll)
    runner.data.materials.append(crimson_mat)

    # Twin symmetrical rows of seated courtier / elder silhouettes
    bm_elders = bmesh.new()
    for side in (-1.0, 1.0):
        for row_y in range(-9, 13, 2):
            ex = side * 3.45
            ey = float(row_y)
            # Cross-legged seated torso + shoulders + head silhouette
            bmesh.ops.create_cone(bm_elders, cap_ends=True, cap_tris=False, segments=8, radius1=0.46, radius2=0.28, depth=0.65, matrix=Matrix.Translation((ex, ey, 0.82)))
            bmesh.ops.create_icosphere(bm_elders, subdivisions=1, radius=0.16, matrix=Matrix.Translation((ex, ey, 1.32)))
    m_el = bpy.data.meshes.new("Sabha_Seated_Elders_Mesh")
    bm_elders.to_mesh(m_el)
    bm_elders.free()
    elders = bpy.data.objects.new("Sabha_Seated_Elders", m_el)
    bpy.context.scene.collection.objects.link(elders)
    scene_kit.link_to(elders, coll)
    elders.data.materials.append(cobalt_mat)

    # Central square stepped homa fire-altar pit at (0, 3.2, 0)
    bm_pit = bmesh.new()
    for step_i, (sz, h, zc) in enumerate(((3.4, 0.24, 0.12), (2.7, 0.24, 0.36), (2.0, 0.28, 0.62))):
        bmesh.ops.create_cube(bm_pit, size=1.0, matrix=Matrix.Translation((0.0, 3.2, zc)) @ Matrix.Diagonal((sz, sz, h, 1.0)))
    m_pit = bpy.data.meshes.new("Homa_Altar_Mesh")
    bm_pit.to_mesh(m_pit)
    bm_pit.free()
    homa_pit = bpy.data.objects.new("Sabha_Square_Homa_Altar", m_pit)
    bpy.context.scene.collection.objects.link(homa_pit)
    scene_kit.link_to(homa_pit, coll)
    homa_pit.data.materials.append(gold_mat)

    # Sculpted blazing homa flames inside the square altar
    flames: list[bpy.types.Object] = []
    rng = random.Random(25)
    for fi in range(9):
        fx = rng.uniform(-0.55, 0.55)
        fy = 3.2 + rng.uniform(-0.55, 0.55)
        fh = rng.uniform(0.9, 1.9)
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.28, radius2=0.02, depth=fh, location=(fx, fy, 0.72 + fh * 0.45))
        fl = bpy.context.active_object
        fl.name = f"Homa_Flame_{fi:02d}"
        scene_kit.link_to(fl, coll)
        fl.data.materials.append(flame_mat)
        flames.append(fl)

    return homa_pit, flames


def _build_trishul(
    name: str,
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    height: float,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a classic Indian trishul silhouette (staff + crescent + three prongs)."""
    bm = bmesh.new()
    # Long staff
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=0.032, radius2=0.028, depth=height, matrix=Matrix.Translation((0, 0, height * 0.5)))
    # Center spear prong
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=0.06, radius2=0.005, depth=0.65, matrix=Matrix.Translation((0, 0, height + 0.30)))
    # Twin curved outer prongs
    for side in (-1.0, 1.0):
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=6, radius1=0.038, radius2=0.005, depth=0.48,
            matrix=Matrix.Translation((side * 0.22, 0.0, height + 0.16)) @ Matrix.Rotation(side * math.radians(-16.0), 4, "Y"),
        )
    # Crossbar
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, height - 0.04)) @ Matrix.Diagonal((0.46, 0.04, 0.06, 1.0)))

    m = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(m)
    bm.free()
    obj = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.location = loc
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    obj.data.materials.append(mat)
    return obj


def _build_dawn_army_and_mountain(
    sil_mat: bpy.types.Material,
    banner_mat: bpy.types.Material,
    mountain_mat: bpy.types.Material,
    frames: int,
    coll_env: bpy.types.Collection,
    coll_vfx: bpy.types.Collection,
) -> None:
    """Build F3 stepped temple mountain at sunrise + lifted spear/trishul/banner crowd silhouette."""
    # Stepped temple mountain in far golden horizon beyond Sabha rear arch
    bm_m = bmesh.new()
    tiers = [(54.0, 42.0, 11.0, 5.5), (38.0, 30.0, 10.0, 16.0), (24.0, 20.0, 10.0, 26.0), (12.0, 10.0, 12.0, 36.0)]
    for w, d, h, zc in tiers:
        bmesh.ops.create_cube(bm_m, size=1.0, matrix=Matrix.Translation((0.0, 88.0, zc)) @ Matrix.Diagonal((w, d, h, 1.0)))
    mesh_m = bpy.data.meshes.new("Stepped_Temple_Mountain_Mesh")
    bm_m.to_mesh(mesh_m)
    bm_m.free()
    mtn = bpy.data.objects.new("Stepped_Temple_Mountain", mesh_m)
    bpy.context.scene.collection.objects.link(mtn)
    scene_kit.link_to(mtn, coll_env)
    mtn.data.materials.append(mountain_mat)

    scene_kit.import_mesh(
        "SM_Dwaraka_gold_shikhara_0",
        "Temple_Mountain_Apex_Shikhara",
        loc=(0.0, 86.0, 42.0),
        rot_deg=(0, 0, 0),
        target_height=18.0,
        mat=mountain_mat,
        coll=coll_env,
    )

    # Crowd silhouette cards & lifted trishuls/spears/saffron banners at Y = 34..46
    rng = random.Random(2503)
    bm_crowd = bmesh.new()
    for i in range(65):
        wx = rng.uniform(-16.0, 16.0)
        wy = rng.uniform(30.0, 44.0)
        wh = rng.uniform(1.7, 2.2)
        bmesh.ops.create_cone(bm_crowd, cap_ends=True, cap_tris=False, segments=6, radius1=0.28, radius2=0.14, depth=wh, matrix=Matrix.Translation((wx, wy, wh * 0.5)))
        # Raised spear/weapon silhouette
        bmesh.ops.create_cone(bm_crowd, cap_ends=True, cap_tris=False, segments=5, radius1=0.025, radius2=0.004, depth=rng.uniform(2.2, 3.6), matrix=Matrix.Translation((wx + 0.25, wy, wh + 0.9)) @ Matrix.Rotation(rng.uniform(-0.14, 0.14), 4, "Y"))
    m_cr = bpy.data.meshes.new("Dawn_Crowd_Silhouette_Mesh")
    bm_crowd.to_mesh(m_cr)
    bm_crowd.free()
    crowd = bpy.data.objects.new("Dawn_Army_Silhouette", m_cr)
    bpy.context.scene.collection.objects.link(crowd)
    scene_kit.link_to(crowd, coll_env)
    crowd.data.materials.append(sil_mat)

    # Prominent foreground trishuls & fluttering saffron banner cards
    for bx, by, bh in ((-4.8, 28.0, 5.2), (-1.8, 29.5, 5.8), (2.2, 28.5, 5.5), (5.4, 30.0, 5.0)):
        _build_trishul(f"Army_Trishul_{bx:+.1f}", (bx, by, 0.0), (rng.uniform(-6, 6), rng.uniform(-8, 8), 0.0), bh, sil_mat, coll_vfx)

        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(bx + 0.65, by, bh * 0.78))
        flag = bpy.context.active_object
        flag.name = f"Saffron_Banner_{bx:+.1f}"
        flag.scale = (1.5, 0.85, 1.0)
        flag.rotation_euler = Euler((math.radians(88.0), math.radians(-8.0), math.radians(15.0)), "XYZ")
        scene_kit.link_to(flag, coll_vfx)
        flag.data.materials.append(banner_mat)
        scene_kit.key_transform(flag, 1, frames, rot_start_deg=(88.0, -8.0, 8.0), rot_end_deg=(88.0, 6.0, 22.0))


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("REF0025_SabhaHall")
    col_hero = scene_kit.make_collection("REF0025_Deity")
    col_vfx = scene_kit.make_collection("REF0025_HomaAndBanners")
    col_lit = scene_kit.make_collection("REF0025_Lights")

    # Sunset / sunrise horizon glowing amber-gold behind the mountain, cobalt-indigo zenith
    scene_kit.setup_world_sky(
        horizon_col=(1.0, 0.62, 0.22, 1.0),
        mid_col=(0.24, 0.28, 0.48, 1.0),
        zenith_col=(0.03, 0.05, 0.14, 1.0),
        strength=1.25,
        sun_dir=(0.0, 0.96, 0.14),
        sun_col=(1.0, 0.78, 0.35, 1.0),
        sun_glow_power=28.0,
    )

    mat_stone = scene_kit.make_painterly_mat("Mat_Sabha_Sandstone", (0.04, 0.03, 0.025, 1.0), (0.14, 0.10, 0.07, 1.0), (0.32, 0.22, 0.14, 1.0), roughness=0.72)
    mat_cobalt = scene_kit.make_painterly_mat("Mat_Sabha_CobaltShadow", (0.015, 0.025, 0.075, 1.0), (0.035, 0.065, 0.18, 1.0), (0.08, 0.14, 0.32, 1.0), roughness=0.78)
    mat_crimson = scene_kit.make_painterly_mat("Mat_Crimson_Runner", (0.18, 0.015, 0.02, 1.0), (0.48, 0.035, 0.04, 1.0), (0.76, 0.08, 0.06, 1.0), roughness=0.84)
    mat_gold = scene_kit.make_painterly_mat("Mat_Sabha_GoldAltar", (0.18, 0.10, 0.02, 1.0), (0.55, 0.34, 0.08, 1.0), (0.92, 0.68, 0.22, 1.0), roughness=0.35, metallic=0.80)
    mat_flame = scene_kit.make_emissive_mat("Mat_Homa_SaffronFlame", (1.0, 0.44, 0.06, 1.0), strength=18.0)
    mat_banner = scene_kit.make_emissive_mat("Mat_Saffron_BannerGlow", (0.95, 0.38, 0.04, 1.0), strength=2.2)
    mat_sil = scene_kit.make_flat_mat("Mat_Army_Silhouette", (0.015, 0.015, 0.022, 1.0), roughness=0.95)
    mat_mtn = scene_kit.make_painterly_mat("Mat_Temple_Mountain", (0.04, 0.04, 0.07, 1.0), (0.14, 0.12, 0.18, 1.0), (0.38, 0.28, 0.18, 1.0), roughness=0.85)
    mat_dread = scene_kit.make_flat_mat("Mat_Deity_Hair", (0.02, 0.02, 0.03, 1.0), roughness=0.85)

    # F1 Royal Sabha Hall + Crimson Runner + Square Homa Fire Pit
    _, flames = _build_sabha_colonnade_and_runner(mat_stone, mat_cobalt, mat_crimson, mat_gold, mat_flame, col_env)

    # Real UE throne hall / throne accents anchoring the upper dais
    scene_kit.import_mesh("SM_royal_throne", "Sabha_Royal_Throne", loc=(0.0, 12.5, 0.4), rot_deg=(0, 0, 180), target_height=3.6, mat=mat_gold, coll=col_env)

    # Animate homa flames dancing
    rng_f = random.Random(2525)
    for fi, fl in enumerate(flames):
        for f in range(1, frames + 1, 3):
            fl.scale = (rng_f.uniform(0.85, 1.2), rng_f.uniform(0.85, 1.2), rng_f.uniform(0.75, 1.35))
            fl.keyframe_insert("scale", frame=f)

    # F2 Fierce Deity silhouette by the homa altar (`krishna` + flying dreadlocks + trishul)
    deity_root = bpy.data.objects.new("Fierce_Deity_Pivot", None)
    bpy.context.scene.collection.objects.link(deity_root)
    scene_kit.link_to(deity_root, col_hero)
    deity_root.location = (0.0, 5.2, 0.0)

    deity = scene_kit.import_hero("krishna", "Fierce_Blue_Deity", loc=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, 180.0), target_height=1.95, ground=True, coll=col_hero)
    if deity:
        deity.parent = deity_root

    # Wild flying dreadlock curves whipping in fire draft
    for d_i in range(8):
        ang = (d_i / 8.0) * math.pi - math.pi * 0.5
        strand = scene_kit.add_energy_trail(
            f"Deity_Flying_Lock_{d_i}",
            p0=(math.sin(ang) * 0.12, 0.08, 1.75),
            p1=(math.sin(ang) * 0.72, 0.35, 1.45 + 0.25 * math.cos(d_i)),
            arc_lift=0.22,
            radius=0.025,
            mat=mat_dread,
            coll=col_hero,
        )
        strand.parent = deity_root

    trishul_hero = _build_trishul("Deity_Hero_Trishul", (0.58, -0.15, 0.1), (6.0, -14.0, 0.0), 2.55, mat_gold, col_hero)
    trishul_hero.parent = deity_root

    # F3 Stepped Temple Mountain + Dawn Army Silhouette beyond rear colonnade
    _build_dawn_army_and_mountain(mat_sil, mat_banner, mat_mtn, frames, col_env, col_vfx)

    # Volumetrics: warm homa smoke + cool cobalt aisle mist
    scene_kit.add_volumetric_box("Sabha_Atmospheric_Haze", loc=(0.0, 10.0, 5.0), scale=(32.0, 52.0, 16.0), density=0.011, color=(0.45, 0.48, 0.62, 1.0), anisotropy=0.65, coll=col_vfx)

    # Lighting: blazing homa saffron-orange core + warm wall torches vs cool cobalt side aisles + dawn sun
    homa_pt = scene_kit.add_point_light("Homa_Fire_Core_Light", loc=(0.0, 3.2, 1.55), energy=3200.0, color=(1.0, 0.42, 0.08), radius=0.6, coll=col_lit)
    for f in range(1, frames + 1):
        homa_pt.data.energy = 2600.0 + 950.0 * math.sin(f * 0.85)
        homa_pt.data.keyframe_insert("energy", frame=f)

    # Wall torches along inner axis
    for side in (-1.0, 1.0):
        for ty in (-4.0, 2.0, 8.0):
            scene_kit.add_point_light(f"Sabha_Torch_{side:+.0f}_{ty:+.0f}", loc=(side * 5.6, ty, 3.2), energy=480.0, color=(1.0, 0.48, 0.10), radius=0.35, coll=col_lit)
        # Cool cobalt side aisle fill contrasting warm inner fire
        scene_kit.add_area_light(f"Cobalt_Aisle_Wash_{side:+.0f}", loc=(side * 8.6, 2.0, 7.5), target=(side * 5.2, 2.0, 1.5), energy=950.0, size=6.0, color=(0.16, 0.36, 1.0), coll=col_lit)

    # F2 dramatic dual-tone key: blazing fire right, cool cobalt left
    scene_kit.add_area_light("Deity_Fire_Right", loc=(2.4, 3.6, 1.8), target=(0.0, 5.2, 1.5), energy=1400.0, size=2.2, color=(1.0, 0.40, 0.06), coll=col_lit)
    scene_kit.add_area_light("Deity_Cobalt_Left", loc=(-2.6, 3.8, 2.2), target=(0.0, 5.2, 1.5), energy=900.0, size=2.8, color=(0.18, 0.48, 1.0), coll=col_lit)
    scene_kit.add_sun("Dawn_Mountain_Backlight", rot_deg=(78.0, 0.0, 180.0), energy=6.5, color=(1.0, 0.72, 0.28), angle_deg=3.0, coll=col_lit)

    # Multi-beat Camera: F1 60-deg overhead symmetrical crane -> F2 low deity angle -> F3 horizon-skimming army silhouette
    f_cut1 = max(10, round(frames * 0.44))
    f_cut2 = max(f_cut1 + 6, round(frames * 0.72))
    hero_frame = min(f_cut1, max(2, round(frames * 0.28)))

    cam_data = bpy.data.cameras.new("REF0025_Cam")
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 4.0
    cam = bpy.data.objects.new("REF0025_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    for f in range(1, frames + 1):
        if f <= f_cut1:
            # Steep ~60° symmetrical overhead axis push down the crimson runner toward homa fire pit
            t = (f - 1) / max(1, f_cut1 - 1)
            pos = Vector((0.0, -7.8 + 2.4 * t, 12.2 - 1.4 * t))
            tgt = Vector((0.0, 2.8 + 0.8 * t, 0.6))
            lens = 24.0
        elif f <= f_cut2:
            # Low fierce deity medium power angle
            t = (f - f_cut1 - 1) / max(1, f_cut2 - f_cut1 - 1)
            pos = Vector((-0.65 + 0.35 * t, 2.15 + 0.45 * t, 0.95 + 0.12 * t))
            tgt = Vector((0.05, 5.2, 1.48))
            lens = 34.0
        else:
            # Horizon-skimming wide silhouette behind raised trishuls & saffron banners toward mountain
            t = (f - f_cut2 - 1) / max(1, frames - f_cut2 - 1)
            pos = Vector((0.0, 21.5 + 2.2 * t, 1.45 + 0.25 * t))
            tgt = Vector((0.0, 86.0, 22.0))
            lens = 26.0

        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        cam_data.dof.focus_distance = max(1.5, (tgt - pos).length * 0.90)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.keyframe_insert("lens", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return hero_frame
