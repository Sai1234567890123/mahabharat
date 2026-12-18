"""Bespoke scene module for CON-0029: Kurukshetra Ill-Omen Vulture Swarm (S6E01).

Matches REF-0010_Dflb6FNzBAf.jpg & manifest spec:
- Wide upward slow pan (26mm) from battlefield dusk ridge across silhouetted
  chariots (`SM_krk_arjuna_chariot`, `SM_krk_bhishma_chariot`), horse team
  (`SM_krk_horse_team`), ape banner (`SM_krk_ape_banner`), and a bristling
  forest of war spears below.
- Hundreds (220+) of layered broad-winged crow/vulture silhouettes spiraling in
  a vast circular vortex through hazy rose-amber dusk clouds overhead.
- Volumetric atmospheric haze cleanly separating near, mid, and high-altitude
  flocks into rich multi-depth silhouettes.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_battlefield_spear_ridge(
    silhouette_mat: bpy.types.Material,
    ground_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Create silhouetted Kurukshetra battlefield ridge with chariots, banners & bristling war spears."""
    scene_kit.add_terrain("Kurukshetra_Dusk_Field", size=220.0, subdivisions=64, hill_amp=1.4, seed=290, mat=ground_mat, coll=coll)

    # Real UE5 Kurukshetra chariots, horses & ape banner along the low horizon ridge
    army_placements = [
        ("SM_krk_arjuna_chariot", "Ridge_Arjuna_Chariot", (-7.5, 11.5, 0.0), (0, 0, 28), 5.4),
        ("SM_krk_horse_team",     "Ridge_Horse_Team",     (-9.8,  9.2, 0.0), (8, 0, 28), 2.3),
        ("SM_krk_ape_banner",     "Ridge_Ape_Banner",     (-7.4, 12.2, 1.5), (0, 0, 10), 6.2),
        ("SM_krk_bhishma_chariot","Ridge_Bhishma_Chariot",( 8.2, 14.0, 0.0), (0, 0, -24), 5.6),
        ("SM_krk_war_tent",       "Ridge_War_Tent_L",     (-19.0, 24.0, 0.0), (0, 0, 18), 5.2),
        ("SM_krk_war_tent",       "Ridge_War_Tent_R",     ( 18.0, 26.0, 0.0), (0, 0, -22), 5.4),
    ]
    for stem, label, loc, rot_d, th in army_placements:
        scene_kit.import_mesh(
            stem, label, loc=loc, rot_deg=rot_d, target_height=th, ground=True, mat=silhouette_mat, coll=coll
        )

    for idx, (sx, sy, yaw) in enumerate([
        (-4.5, 6.2, 175), (-2.2, 5.8, 182), (0.8, 6.0, -175), (3.4, 6.5, -168), (5.8, 7.0, -160),
    ]):
        scene_kit.import_mesh(
            "SM_krk_kaurava_soldier",
            f"Silhouette_Spearman_{idx:02d}",
            loc=(sx, sy, 0.0),
            rot_deg=(0.0, 0.0, yaw),
            target_height=1.82,
            ground=True,
            mat=silhouette_mat,
            coll=coll,
        )

    # Bristling forest of tall angled war spears & battle standards along the lower silhouette band
    bm = bmesh.new()
    rng = random.Random(2960)
    for i in range(68):
        px = rng.uniform(-18.0, 18.0)
        py = rng.uniform(4.5, 18.5)
        h = rng.uniform(3.4, 5.8)
        tilt_x = rng.uniform(-14.0, 14.0)
        tilt_y = rng.uniform(-16.0, 16.0)
        rot_m = (
            Matrix.Translation((px, py, 0.0))
            @ Matrix.Rotation(math.radians(tilt_x), 4, "X")
            @ Matrix.Rotation(math.radians(tilt_y), 4, "Y")
        )
        mat_s = rot_m @ Matrix.Translation((0.0, 0.0, h * 0.5)) @ Matrix.Diagonal((0.036, 0.036, h, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_s)
        # Spear tip aligned cleanly on shaft axis
        mat_tip = rot_m @ Matrix.Translation((0.0, 0.0, h + 0.18))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.085, radius2=0.005, depth=0.40, matrix=mat_tip)

    mesh = bpy.data.meshes.new("Chariot_Spears_Forest_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    spears = bpy.data.objects.new("Chariot_Spears_Forest", mesh)
    bpy.context.scene.collection.objects.link(spears)
    scene_kit.link_to(spears, coll)
    spears.data.materials.append(silhouette_mat)


def _make_vulture_silhouette_mesh(name: str, wing_dihedral: float) -> bpy.types.Mesh:
    """Create a broad-winged cambered vulture/crow silhouette with notched primary tips."""
    bm = bmesh.new()
    v_beak = bm.verts.new((0.0, 0.42, 0.0))
    v_chest = bm.verts.new((0.0, 0.14, -0.02))
    v_tail_l = bm.verts.new((-0.12, -0.34, 0.0))
    v_tail_r = bm.verts.new((0.12, -0.34, 0.0))
    v_l_elbow = bm.verts.new((-0.34, 0.16, 0.06 + wing_dihedral * 0.4))
    v_l_tip = bm.verts.new((-0.78, -0.08, 0.12 + wing_dihedral))
    v_l_back = bm.verts.new((-0.38, -0.14, 0.03 + wing_dihedral * 0.3))
    v_r_elbow = bm.verts.new((0.34, 0.16, 0.06 + wing_dihedral * 0.4))
    v_r_tip = bm.verts.new((0.78, -0.08, 0.12 + wing_dihedral))
    v_r_back = bm.verts.new((0.38, -0.14, 0.03 + wing_dihedral * 0.3))

    bm.faces.new((v_beak, v_l_elbow, v_chest))
    bm.faces.new((v_chest, v_l_elbow, v_l_tip, v_l_back))
    bm.faces.new((v_beak, v_chest, v_r_elbow))
    bm.faces.new((v_chest, v_r_back, v_r_tip, v_r_elbow))
    bm.faces.new((v_chest, v_tail_l, v_tail_r))

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def _build_vulture_vortex_swarm(
    vulture_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Animate 225 layered vulture/crow silhouettes spiraling through rose-amber dusk clouds."""
    meshes = [
        _make_vulture_silhouette_mesh("Vulture_Up", 0.18),
        _make_vulture_silhouette_mesh("Vulture_Mid", 0.04),
        _make_vulture_silhouette_mesh("Vulture_Down", -0.14),
    ]
    for m in meshes:
        m.materials.append(vulture_mat)

    rng = random.Random(2969)
    vortex_center = Vector((0.0, 24.0, 0.0))

    steps = max(4, frames // 8)
    for i in range(225):
        m_pick = meshes[i % len(meshes)]
        b = bpy.data.objects.new(f"Omen_Vulture_{i:03d}", m_pick)
        bpy.context.scene.collection.objects.link(b)
        scene_kit.link_to(b, coll)

        # Stratified altitude & orbital radius so flock spans near, mid, and deep hazy sky
        rad = rng.uniform(5.5, 34.0)
        z_base = rng.uniform(6.2, 29.0)
        ang0 = rng.uniform(0.0, math.tau)
        ang_speed = rng.uniform(0.28, 0.56) * (16.0 / max(8.0, rad))
        sc = rng.uniform(0.65, 1.55)
        b.scale = (sc, sc, sc)

        for idx in range(steps + 1):
            t = idx / steps
            f = 1 + round(t * (frames - 1))
            ang = ang0 + ang_speed * (t * frames / 24.0)
            px = vortex_center.x + math.cos(ang) * rad * 1.15
            py = vortex_center.y + math.sin(ang) * rad * 0.78
            pz = z_base + 0.65 * math.sin(ang * 2.0 + i)
            b.location = (px, py, pz)
            # Tangent heading + inward banking roll
            tangent_yaw = ang + math.pi * 0.5
            b.rotation_euler = Euler((math.radians(4.0 * math.sin(t * 6.0 + i)), math.radians(-18.0), tangent_yaw), "XYZ")
            b.keyframe_insert("location", frame=f)
            b.keyframe_insert("rotation_euler", frame=f)


def _build_hazy_rose_cloud_layers(
    cloud_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Create layered rose-amber dusk cloud bands separating vortex flock depth."""
    bm = bmesh.new()
    rng = random.Random(2970)
    for i in range(34):
        cx = rng.uniform(-38.0, 38.0)
        cy = rng.uniform(16.0, 56.0)
        cz = rng.uniform(8.5, 28.0)
        mat_c = (
            Matrix.Translation((cx, cy, cz))
            @ Matrix.Diagonal((rng.uniform(7.0, 16.0), rng.uniform(3.5, 7.5), rng.uniform(1.4, 3.2), 1.0))
        )
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=mat_c)
    mesh = bpy.data.meshes.new("Rose_Amber_Cloud_Layers_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    clouds = bpy.data.objects.new("Rose_Amber_Cloud_Layers", mesh)
    bpy.context.scene.collection.objects.link(clouds)
    scene_kit.link_to(clouds, coll)
    clouds.data.materials.append(cloud_mat)


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0029_BattlefieldRidge")
    col_flock = scene_kit.make_collection("CON0029_VultureSwarm")
    col_fx = scene_kit.make_collection("CON0029_RoseHaze")
    col_lit = scene_kit.make_collection("CON0029_LightsCam")

    # Moody ill-omen rose-amber sunset horizon -> dusky plum mid -> deep twilight zenith
    scene_kit.setup_world_sky(
        horizon_col=(0.98, 0.46, 0.24, 1.0),
        mid_col=(0.66, 0.28, 0.30, 1.0),
        zenith_col=(0.14, 0.10, 0.22, 1.0),
        strength=1.40,
        sun_dir=(0.06, 0.96, 0.22),
        sun_col=(1.0, 0.68, 0.38, 1.0),
        sun_glow_power=20.0,
    )

    mat_silhouette = scene_kit.make_flat_mat("Mat_Dusk_Silhouette", (0.018, 0.014, 0.020, 1.0), roughness=0.88)
    mat_ground = scene_kit.make_painterly_mat(
        "Mat_Kurukshetra_DuskEarth",
        (0.025, 0.018, 0.018, 1.0),
        (0.06, 0.04, 0.035, 1.0),
        (0.12, 0.075, 0.05, 1.0),
        roughness=0.92,
    )
    mat_vulture = scene_kit.make_flat_mat("Mat_Vulture_Silhouette", (0.015, 0.010, 0.015, 1.0), roughness=0.82)

    # Translucent glowing rose-amber cloud haze layer shader
    mat_cloud = bpy.data.materials.new("Mat_RoseAmber_Cloud")
    nt = mat_cloud.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        scene_kit._set_bsdf(bsdf, "Base Color", (0.86, 0.42, 0.34, 1.0))
        scene_kit._set_bsdf(bsdf, "Roughness", 0.95)
        scene_kit._set_bsdf(bsdf, "Emission Color", (0.94, 0.46, 0.26, 1.0))
        scene_kit._set_bsdf(bsdf, "Emission Strength", 0.34)
        scene_kit._set_bsdf(bsdf, "Alpha", 0.42)

    _build_battlefield_spear_ridge(mat_silhouette, mat_ground, col_env)
    _build_vulture_vortex_swarm(mat_vulture, frames, col_flock)
    _build_hazy_rose_cloud_layers(mat_cloud, col_fx)

    # Low rose-amber sunset backlight + volumetric dusk haze layering bird depth cleanly
    scene_kit.add_sun("IllOmen_Dusk_Sun", rot_deg=(77.0, 4.0, 176.0), energy=5.8, color=(1.0, 0.56, 0.28), angle_deg=4.5, coll=col_lit)
    scene_kit.add_volumetric_box(
        "Kurukshetra_Rose_Haze",
        loc=(0.0, 22.0, 13.0),
        scale=(72.0, 72.0, 34.0),
        density=0.011,
        color=(0.94, 0.52, 0.36, 1.0),
        anisotropy=0.70,
        coll=col_fx,
    )

    # Wide upward slow pan from silhouetted chariot spears below into vast spiraling vulture vortex
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0029",
        loc_start=(0.0, -9.8, 1.45),
        loc_end=(0.5, -8.8, 1.95),
        target_start=(0.0, 16.0, 6.8),
        target_end=(0.3, 20.0, 14.2),
        lens_mm=26.0,
        frames=frames,
        roll_start_deg=-1.5,
        roll_end_deg=0.5,
        shake_amp=0.0,
        fstop=5.6,
        coll=col_lit,
    )

    return max(1, round(frames * 0.65))
