"""Bespoke scene module for CON-0009: Drona Emerging Through Chariot Dust (S6E11).

Matches REF-0003_DfGsllVuDTf.jpg & manifest spec:
- Towering backlit commander silhouette (Drona) emerging high above swirling golden-ochre
  chariot dust & god-rays atop a battle chariot & horse team.
- Foreground ridge of shadowed Kaurava/Pandava foot soldiers with spears and raised hands
  watching in reverent awe, emphasizing the monumental mortal-vs-divine scale gap.
- Low slightly tilted 24mm hero wide creeping upward through layered dust cards.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_dust_card_mat(name: str = "Mat_Ochre_Dust_Card", seed_off: float = 0.0) -> bpy.types.Material:
    """Layered golden-ochre translucent dust plume material for 2.5D parallax depth cards."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Base Color", (0.78, 0.52, 0.20, 1.0))
    scene_kit._set_bsdf(bsdf, "Roughness", 0.96)
    scene_kit._set_bsdf(bsdf, "Emission Color", (0.85, 0.56, 0.18, 1.0))
    scene_kit._set_bsdf(bsdf, "Emission Strength", 0.22)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (seed_off, seed_off * 0.7, 0.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2
    ns.inputs["Detail"].default_value = 5.0
    ns.inputs["Roughness"].default_value = 0.65

    # Soft radial oval fade using UV coords
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    sub_c = nt.nodes.new("ShaderNodeVectorMath")
    sub_c.operation = "SUBTRACT"
    sub_c.inputs[1].default_value = (0.5, 0.5, 0.0)
    vlen = nt.nodes.new("ShaderNodeVectorMath")
    vlen.operation = "LENGTH"

    nt.links.new(tc.outputs["UV"], sub_c.inputs[0])
    nt.links.new(sub_c.outputs["Vector"], vlen.inputs[0])

    edge_falloff = nt.nodes.new("ShaderNodeMapRange")
    edge_falloff.inputs["From Min"].default_value = 0.12
    edge_falloff.inputs["From Max"].default_value = 0.48
    edge_falloff.inputs["To Min"].default_value = 0.52
    edge_falloff.inputs["To Max"].default_value = 0.0
    nt.links.new(vlen.outputs["Value"], edge_falloff.inputs["Value"])

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    mul_alpha = nt.nodes.new("ShaderNodeMath")
    mul_alpha.operation = "MULTIPLY"
    nt.links.new(ns.outputs["Fac"], mul_alpha.inputs[0])
    nt.links.new(edge_falloff.outputs["Result"], mul_alpha.inputs[1])

    scene_kit._set_bsdf(bsdf, "Alpha", 0.35)
    if "Alpha" in bsdf.inputs:
        nt.links.new(mul_alpha.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_reverent_soldier_ridge(
    soldier_mat: bpy.types.Material,
    spear_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Place shadowed foreground warrior crowd & raised-hand silhouettes watching Drona."""
    rng = random.Random(3009)

    # Real FBX soldiers across the lower foreground ridge (in silhouette)
    soldier_spots = [
        (-5.8, -9.2, 0.15, 168.0, "SM_krk_kaurava_soldier"),
        (-4.2, -9.8, 0.12, 174.0, "SM_krk_pandava_archer"),
        (-2.5, -10.2, 0.08, 178.0, "SM_krk_kaurava_soldier"),
        (-0.8, -10.5, 0.05, 182.0, "SM_krk_kaurava_soldier"),
        ( 1.1, -10.4, 0.06, -175.0, "SM_krk_pandava_archer"),
        ( 2.9, -9.9, 0.10, -170.0, "SM_krk_kaurava_soldier"),
        ( 4.6, -9.4, 0.14, -165.0, "SM_krk_kaurava_soldier"),
        ( 6.2, -8.8, 0.18, -160.0, "SM_krk_pandava_archer"),
    ]
    for idx, (sx, sy, sz, yaw, stem) in enumerate(soldier_spots):
        s_obj = scene_kit.import_mesh(
            stem,
            f"Shadow_Soldier_{idx:02d}",
            loc=(sx, sy, sz),
            rot_deg=(0.0, 0.0, yaw),
            target_height=rng.uniform(1.72, 1.90),
            ground=True,
            mat=soldier_mat,
            coll=coll,
        )
        if s_obj is not None:
            # Subtle reverent breathing stillness
            scene_kit.key_transform(
                s_obj,
                1,
                frames,
                rot_start_deg=(0.0, 0.0, yaw),
                rot_end_deg=(-1.5, 0.0, yaw + rng.uniform(-1.5, 1.5)),
            )

    # Secondary silhouetted crowd ranks + tall war spears & raised reverence arms
    bm = bmesh.new()
    for i in range(18):
        px = -7.6 + i * 0.9 + rng.uniform(-0.2, 0.2)
        py = -7.8 + rng.uniform(-1.2, 1.0)
        pz = 0.0
        h = rng.uniform(1.65, 1.88)
        # Silhouette torso + head
        mat_b = Matrix.Translation((px, py, pz + h * 0.45)) @ Matrix.Diagonal((0.46, 0.28, h * 0.85, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_b)
        mat_h = Matrix.Translation((px, py, pz + h * 0.94)) @ Matrix.Diagonal((0.24, 0.24, 0.26, 1.0))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.5, matrix=mat_h)

        # Raised arm in awe on every third soldier
        if i % 3 == 0:
            mat_arm = (
                Matrix.Translation((px + 0.24, py, pz + h * 0.98))
                @ Matrix.Rotation(math.radians(-18.0), 4, "Y")
                @ Matrix.Diagonal((0.11, 0.11, 0.72, 1.0))
            )
            bmesh.ops.create_cube(bm, size=1.0, matrix=mat_arm)

        # Tall spear/banner silhouette every other soldier
        if i % 2 == 0:
            tilt = rng.uniform(-8.0, 8.0)
            mat_sp = (
                Matrix.Translation((px - 0.26, py + 0.1, pz + 1.95))
                @ Matrix.Rotation(math.radians(tilt), 4, "Y")
                @ Matrix.Diagonal((0.04, 0.04, 3.8, 1.0))
            )
            bmesh.ops.create_cube(bm, size=1.0, matrix=mat_sp)

    mesh = bpy.data.meshes.new("Crowd_Silhouette_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    crowd = bpy.data.objects.new("Foreground_Crowd_Silhouettes", mesh)
    bpy.context.scene.collection.objects.link(crowd)
    scene_kit.link_to(crowd, coll)
    crowd.data.materials.append(spear_mat)


def _build_commander_halo_cloak(mat: bpy.types.Material, coll: bpy.types.Collection) -> bpy.types.Object:
    """Create monumental billowing warrior cape/uttariya behind Drona catching golden rim light."""
    bm = bmesh.new()
    rows, cols = 12, 8
    grid = []
    for r in range(rows):
        u = r / (rows - 1)
        row_v = []
        width = 1.4 + 2.8 * (u ** 0.75)
        y_off = 0.25 + u * 3.1
        z_off = -u * 3.4 + 0.45 * math.sin(u * math.pi)
        for c in range(cols):
            v = (c / (cols - 1)) - 0.5
            x_off = v * width
            billow = 0.35 * math.sin(u * 4.5 + v * 3.5)
            row_v.append(bm.verts.new((x_off, y_off + billow, z_off)))
        grid.append(row_v)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    mesh = bpy.data.meshes.new("Drona_Billowing_Cloak_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Drona_Billowing_Cloak", mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.data.materials.append(mat)
    return obj


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0009_Battlefield")
    col_hero = scene_kit.make_collection("CON0009_Drona_Chariot")
    col_crowd = scene_kit.make_collection("CON0009_Soldier_Crowd")
    col_vfx = scene_kit.make_collection("CON0009_Dust_GodRays")
    col_lit = scene_kit.make_collection("CON0009_Lights_Cam")

    # Golden-ochre backlit Kurukshetra sky matching REF-0003
    scene_kit.setup_world_sky(
        horizon_col=(1.0, 0.74, 0.30, 1.0),
        mid_col=(0.62, 0.38, 0.14, 1.0),
        zenith_col=(0.14, 0.09, 0.04, 1.0),
        strength=1.55,
        sun_dir=(0.06, 0.98, 0.18),
        sun_col=(1.0, 0.86, 0.48, 1.0),
        sun_glow_power=22.0,
    )

    mat_earth = scene_kit.make_painterly_mat(
        "Mat_Kurukshetra_Ochre",
        (0.06, 0.035, 0.015, 1.0),
        (0.24, 0.14, 0.055, 1.0),
        (0.52, 0.34, 0.14, 1.0),
        roughness=0.92,
        bump_strength=0.40,
    )
    mat_bronze_silhouette = scene_kit.make_painterly_mat(
        "Mat_Commander_Bronze",
        (0.025, 0.015, 0.008, 1.0),
        (0.09, 0.055, 0.025, 1.0),
        (0.26, 0.17, 0.07, 1.0),
        roughness=0.48,
        metallic=0.35,
        bump_strength=0.20,
    )
    mat_shadow_soldier = scene_kit.make_painterly_mat(
        "Mat_Shadow_Soldier",
        (0.01, 0.007, 0.005, 1.0),
        (0.03, 0.02, 0.012, 1.0),
        (0.07, 0.045, 0.025, 1.0),
        roughness=0.82,
    )
    mat_gold_rim = scene_kit.make_painterly_mat(
        "Mat_Drona_Cloak",
        (0.06, 0.02, 0.008, 1.0),
        (0.22, 0.09, 0.03, 1.0),
        (0.58, 0.34, 0.10, 1.0),
        roughness=0.58,
    )
    mat_dust_mote = scene_kit.make_emissive_mat("Mat_Ochre_Mote", (1.0, 0.72, 0.28, 1.0), strength=1.8)

    # Terrain + subtle foreground ridge rise for crowd
    scene_kit.add_terrain("Kurukshetra_Battleground", size=220.0, subdivisions=72, hill_amp=1.8, seed=39, mat=mat_earth, coll=col_env)

    # Monumental Chariot & Horse Vanguard emerging through dust ridge at y = +2.5
    chariot_root = bpy.data.objects.new("Drona_Chariot_Monument", None)
    bpy.context.scene.collection.objects.link(chariot_root)
    scene_kit.link_to(chariot_root, col_hero)

    chariot = scene_kit.import_mesh(
        "SM_krk_bhishma_chariot",
        "Drona_War_Chariot",
        loc=(0.0, 2.8, 0.1),
        rot_deg=(0.0, 0.0, 8.0),
        target_height=6.8,
        mat=mat_bronze_silhouette,
        coll=col_hero,
    )
    if chariot:
        chariot.parent = chariot_root

    horses = scene_kit.import_mesh(
        "SM_krk_horse_team",
        "Drona_Chariot_Horses",
        loc=(0.2, -1.8, 0.15),
        rot_deg=(14.0, 0.0, 6.0),
        target_height=2.8,
        mat=mat_bronze_silhouette,
        coll=col_hero,
    )
    if horses:
        horses.parent = chariot_root

    banner = scene_kit.import_mesh(
        "SM_krk_ape_banner",
        "Kaurava_Commander_Banner",
        loc=(-1.3, 3.8, 2.2),
        rot_deg=(4.0, -5.0, 12.0),
        target_height=7.5,
        mat=mat_bronze_silhouette,
        coll=col_hero,
    )
    if banner:
        banner.parent = chariot_root

    # Towering Commander Silhouette (Drona) scaled monolithically above the chariot & crowd
    drona = scene_kit.import_hero(
        "karna_fulldraw",
        "Hero_Drona_Commander",
        loc=(0.0, 2.2, 2.55),
        rot_deg=(-4.0, 0.0, 6.0),
        target_height=4.8,
        ground=True,
        mat=mat_bronze_silhouette,
        coll=col_hero,
    )
    if drona:
        drona.parent = chariot_root

    cloak = _build_commander_halo_cloak(mat_gold_rim, col_hero)
    cloak.parent = chariot_root
    cloak.location = (0.0, 2.75, 6.35)
    scene_kit.key_transform(
        cloak,
        1,
        frames,
        rot_start_deg=(4.0, -3.0, 0.0),
        rot_end_deg=(14.0, 4.0, 3.0),
    )

    # Slow monumental emergence forward & slightly upward through the dust wall
    scene_kit.key_transform(
        chariot_root,
        1,
        frames,
        loc_start=(0.0, 1.4, -0.25),
        loc_end=(0.0, 0.0, 0.0),
    )

    # Foreground shadowed crowd watching in awe
    _build_reverent_soldier_ridge(mat_shadow_soldier, mat_shadow_soldier, frames=frames, coll=col_crowd)

    # Layered swirling 2.5D dust cards drifting laterally across mid-ground
    for idx, (dx, dy, dz, sx, sy, drift) in enumerate([
        (-3.2, -3.6, 2.6, 13.0, 6.5, 1.8),
        ( 2.8, -1.2, 3.4, 15.0, 7.2, -2.1),
        ( 0.0,  5.8, 4.8, 20.0, 9.5, 1.4),
        (-4.5,  0.8, 1.8, 12.0, 5.5, 2.4),
    ]):
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(dx, dy, dz), rotation=(math.radians(86.0), 0.0, 0.0))
        card = bpy.context.active_object
        card.name = f"Ochre_Dust_Card_{idx:02d}"
        card.scale = (sx, sy, 1.0)
        scene_kit.link_to(card, col_vfx)
        card.data.materials.append(_make_dust_card_mat(f"Mat_DustCard_{idx}", seed_off=idx * 13.7))
        scene_kit.key_transform(
            card,
            1,
            frames,
            loc_start=(dx - drift * 0.5, dy, dz),
            loc_end=(dx + drift * 0.5, dy, dz + 0.35),
        )

    # Volumetric golden dust cloud + strong rear sun god-ray spotlights
    scene_kit.add_volumetric_box(
        "Chariot_Dust_Volume",
        loc=(0.0, 2.0, 5.5),
        scale=(42.0, 42.0, 18.0),
        density=0.016,
        color=(0.98, 0.72, 0.30, 1.0),
        anisotropy=0.76,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Ochre_Dust_Mote",
        count=64,
        origin_box=((-8.0, 8.0), (-8.0, 8.0), (0.4, 8.0)),
        vel_range=((0.6, 2.4), (-0.5, 0.5), (0.3, 1.4)),
        radius=0.05,
        mat=mat_dust_mote,
        frames=frames,
        seed=9003,
        streak_scale=(1.6, 1.0, 0.8),
        coll=col_vfx,
    )

    # Strong rear sun + halo spot shafts carving Drona's silhouette
    scene_kit.add_sun("Rear_GodRay_Sun", rot_deg=(78.0, 4.0, 176.0), energy=8.5, color=(1.0, 0.80, 0.38), angle_deg=3.5, coll=col_lit)
    for idx, (s_loc, s_tgt, eng, deg) in enumerate([
        ((-2.5, 14.0, 11.5), (0.0, 1.5, 4.2), 48000.0, 28.0),
        (( 3.2, 13.5, 10.5), (0.0, 0.0, 3.0), 38000.0, 32.0),
    ]):
        lt = bpy.data.lights.new(f"GodRay_Shaft_{idx}", "SPOT")
        lt.energy = eng
        lt.color = (1.0, 0.78, 0.34)
        lt.spot_size = math.radians(deg)
        lt.spot_blend = 0.55
        lt.shadow_soft_size = 1.2
        obj = bpy.data.objects.new(f"GodRay_Shaft_{idx}", lt)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, col_lit)
        obj.location = s_loc
        obj.rotation_euler = (Vector(s_tgt) - Vector(s_loc)).to_track_quat("-Z", "Y").to_euler()

    scene_kit.add_area_light(
        "Halo_Back_Rim",
        loc=(0.0, 7.2, 5.2),
        target=(0.0, 2.0, 4.8),
        energy=6500.0,
        size=7.0,
        color=(1.0, 0.82, 0.40),
        coll=col_lit,
    )

    # Low slightly tilted 24mm hero wide slowly creeping upward from behind the shadowed soldiers
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0009",
        loc_start=(0.45, -13.4, 1.05),
        loc_end=(0.20, -11.6, 1.45),
        target_start=(0.0, 2.0, 3.65),
        target_end=(0.0, 2.0, 4.35),
        lens_mm=24.0,
        frames=frames,
        roll_start_deg=4.2,
        roll_end_deg=2.2,
        shake_amp=0.012,
        fstop=4.0,
        coll=col_lit,
    )

    return max(1, round(frames * 0.62))
