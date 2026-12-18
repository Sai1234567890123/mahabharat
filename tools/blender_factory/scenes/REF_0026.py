"""Bespoke scene module for REF-0026: Golden Gada Lightning, Multi-Armed Halo & 4-Beam Sky Convergence.

Matches REF-0026_DgAd2VFtJhD.jpg & manifest spec:
- F1 (frames 1..16): Over-the-shoulder extreme close-up past Hanuman's (`hanuman`) shoulder
  onto the ornate engraved golden Gada (`SM_krk_gada`) crackling with bright golden-amber
  lightning arcs against midnight indigo storm clouds.
- F2 (frames 17..32): Symmetrical eye-level sacred portrait of multi-armed blue Krishna/Vishnu
  (`krishna` + 4 sculpted divine arms holding `SM_krk_conch` & glowing Chakra disc) framed by
  a carved golden Prabhamandala halo ring with cobalt volumetric mist swirling between halo
  and dark sky.
- F3 (frames 33..48, hero_frame=42): Monumental low-horizon lineup of four divine warriors
  (`hanuman`, `krishna`, `arjuna`, `karna`) shooting distinct color-coded vertical light beams
  (gold, crimson, sapphire-blue, emerald/white) into a swirling celestial cloud vortex.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_prabhamandala_halo(
    loc: tuple[float, float, float],
    gold_mat: bpy.types.Material,
    glow_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a sacred concentric golden Prabhamandala halo ring with lotus flame spikes."""
    root = bpy.data.objects.new("Prabhamandala_Halo_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    for r_maj, r_min, mat_use, tag in ((1.05, 0.05, gold_mat, "Outer"), (0.78, 0.028, glow_mat, "InnerGlow")):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r_maj,
            minor_radius=r_min,
            major_segments=56,
            minor_segments=10,
            rotation=(math.radians(90.0), 0.0, 0.0),
        )
        ring = bpy.context.active_object
        ring.name = f"Halo_{tag}"
        scene_kit.link_to(ring, coll)
        ring.data.materials.append(mat_use)
        ring.parent = root

    for i in range(16):
        ang = (i / 16.0) * math.tau
        bpy.ops.mesh.primitive_cone_add(
            vertices=6,
            radius1=0.055,
            radius2=0.008,
            depth=0.28,
            location=(math.cos(ang) * 1.18, 0.0, math.sin(ang) * 1.18),
            rotation=(0.0, math.radians(90.0) - ang, 0.0),
        )
        flame = bpy.context.active_object
        flame.name = f"Halo_Ray_{i:02d}"
        scene_kit.link_to(flame, coll)
        flame.data.materials.append(glow_mat if i % 2 == 0 else gold_mat)
        flame.parent = root

    return root


def _build_crackling_lightning_arcs(
    origin: tuple[float, float, float],
    bolt_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Build jagged crackling golden lightning tendrils wrapping the engraved gold Gada head."""
    rng = random.Random(2601)
    for b_idx in range(6):
        curve = bpy.data.curves.new(f"Gada_Lightning_{b_idx}", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.014
        curve.bevel_resolution = 2
        sp = curve.splines.new("POLY")
        sp.points.add(5)
        for p_i, pt in enumerate(sp.points):
            ang = b_idx * 1.05 + p_i * 0.45
            rad = 0.14 + 0.12 * math.sin(p_i * 0.9)
            pt.co = (
                origin[0] + math.cos(ang) * rad + rng.uniform(-0.06, 0.06),
                origin[1] + (p_i - 2.5) * 0.11,
                origin[2] + math.sin(ang) * rad + rng.uniform(-0.06, 0.06),
                1.0,
            )
        obj = bpy.data.objects.new(f"Gada_Lightning_Arc_{b_idx}", curve)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        curve.materials.append(bolt_mat)
        scene_kit.key_transform(obj, 1, frames, rot_start_deg=(0, 0, 0), rot_end_deg=(rng.uniform(-45, 45), rng.uniform(-90, 90), rng.uniform(-60, 60)))


def _build_celestial_vortex(
    center: tuple[float, float, float],
    cloud_mat: bpy.types.Material,
    core_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Build swirling cloud vortex & blazing convergence core high in the storm sky for F3."""
    root = bpy.data.objects.new("Celestial_Vortex_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = center

    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=1.8, location=(0.0, 0.0, 0.0))
    core = bpy.context.active_object
    core.name = "Vortex_Convergence_Core"
    scene_kit.link_to(core, coll)
    core.data.materials.append(core_mat)
    core.parent = root

    rng = random.Random(2603)
    for ring_i in range(3):
        n_clouds = 10 + ring_i * 4
        rad = 3.2 + ring_i * 3.4
        for ci in range(n_clouds):
            ang = (ci / n_clouds) * math.tau + ring_i * 0.4
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2,
                radius=rng.uniform(1.4, 2.4),
                location=(math.cos(ang) * rad, math.sin(ang) * rad * 0.75, ring_i * 0.9),
            )
            cl = bpy.context.active_object
            cl.name = f"Vortex_Cloud_{ring_i}_{ci:02d}"
            cl.scale = (1.5, 1.0, 0.45)
            cl.rotation_euler = Euler((0.0, 0.0, ang + 0.5), "XYZ")
            scene_kit.link_to(cl, coll)
            cl.data.materials.append(cloud_mat)
            cl.parent = root

    scene_kit.key_transform(root, 1, frames, rot_start_deg=(12.0, 0.0, 0.0), rot_end_deg=(12.0, 0.0, 42.0))


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("REF0026_StormArena")
    col_f1 = scene_kit.make_collection("REF0026_F1_GadaOTS")
    col_f2 = scene_kit.make_collection("REF0026_F2_VishnuHalo")
    col_f3 = scene_kit.make_collection("REF0026_F3_FourBeams")
    col_lit = scene_kit.make_collection("REF0026_Lights")

    scene_kit.setup_world_sky(
        horizon_col=(0.055, 0.075, 0.145, 1.0),
        mid_col=(0.025, 0.038, 0.095, 1.0),
        zenith_col=(0.008, 0.012, 0.036, 1.0),
        strength=0.85,
        sun_dir=(0.0, 0.65, 0.72),
        sun_col=(0.45, 0.62, 1.0, 1.0),
        sun_glow_power=16.0,
    )

    mat_earth = scene_kit.make_painterly_mat("Mat_Scorched_Ground", (0.02, 0.02, 0.03, 1.0), (0.06, 0.065, 0.085, 1.0), (0.14, 0.15, 0.18, 1.0), roughness=0.90)
    mat_gold = scene_kit.make_painterly_mat("Mat_Engraved_GadaGold", (0.28, 0.15, 0.02, 1.0), (0.82, 0.56, 0.14, 1.0), (1.0, 0.88, 0.42, 1.0), roughness=0.22, metallic=0.92, bump_strength=0.30, noise_scale=18.0)
    mat_gold_glow = scene_kit.make_emissive_mat("Mat_Amber_Lightning", (1.0, 0.76, 0.22, 1.0), strength=22.0)
    mat_halo_glow = scene_kit.make_emissive_mat("Mat_Prabhamandala_Glow", (1.0, 0.84, 0.36, 1.0), strength=14.0)
    mat_vortex_cloud = scene_kit.make_painterly_mat("Mat_Indigo_VortexCloud", (0.02, 0.028, 0.065, 1.0), (0.06, 0.09, 0.18, 1.0), (0.22, 0.28, 0.45, 1.0), roughness=0.94, bump_strength=0.35)
    mat_vortex_core = scene_kit.make_emissive_mat("Mat_Vortex_CoreWhiteGold", (1.0, 0.90, 0.68, 1.0), strength=26.0)
    mat_divine_skin = scene_kit.make_painterly_mat("Mat_Vishnu_Blue", (0.04, 0.12, 0.34, 1.0), (0.12, 0.28, 0.64, 1.0), (0.28, 0.48, 0.85, 1.0), roughness=0.45)

    # Color-coded vertical convergence beams for F3
    beam_mats = [
        scene_kit.make_emissive_mat("Mat_Beam_Gold", (1.0, 0.68, 0.10, 1.0), strength=9.5),
        scene_kit.make_emissive_mat("Mat_Beam_Crimson", (1.0, 0.08, 0.12, 1.0), strength=9.5),
        scene_kit.make_emissive_mat("Mat_Beam_Sapphire", (0.10, 0.48, 1.0, 1.0), strength=9.5),
        scene_kit.make_emissive_mat("Mat_Beam_EmeraldWhite", (0.28, 1.0, 0.72, 1.0), strength=9.5),
    ]

    scene_kit.add_terrain("Kurukshetra_StormPlane", size=220.0, subdivisions=56, hill_amp=1.4, seed=26, mat=mat_earth, coll=col_env)

    # ------------------------------------------------------------------
    # F1 Stage (x = -45): Extreme OTS close-up of engraved golden Gada crackling with lightning
    # ------------------------------------------------------------------
    f1_x = -45.0
    hanuman_ots = scene_kit.import_hero("hanuman", "Hanuman_OTS_Shoulder", loc=(f1_x, 0.0, 0.0), rot_deg=(0, 0, 12.0), target_height=1.95, ground=True, coll=col_f1)
    gada_loc = (f1_x + 0.36, 0.18, 1.68)
    gada = scene_kit.import_mesh("SM_krk_gada", "Hero_Engraved_Gold_Gada", loc=gada_loc, rot_deg=(58.0, 18.0, -24.0), target_height=1.18, ground=False, mat=mat_gold, coll=col_f1)
    _build_crackling_lightning_arcs(gada_loc, mat_gold_glow, frames, col_f1)
    scene_kit.add_point_light("F1_Gada_Lightning_Rim", loc=(f1_x + 0.55, 0.45, 1.85), energy=950.0, color=(1.0, 0.76, 0.24), radius=0.35, coll=col_lit)
    scene_kit.add_area_light("F1_Storm_Fill", loc=(f1_x - 2.0, -2.0, 2.8), target=gada_loc, energy=220.0, size=3.0, color=(0.24, 0.40, 0.88), coll=col_lit)

    # ------------------------------------------------------------------
    # F2 Stage (x = +45): Symmetrical multi-armed blue Krishna/Vishnu + Prabhamandala halo + cobalt mist
    # ------------------------------------------------------------------
    f2_x = 45.0
    vishnu = scene_kit.import_hero("krishna", "Vishnu_Sacred_Symmetry", loc=(f2_x, 0.0, 0.0), rot_deg=(0, 0, 180.0), target_height=1.92, ground=True, coll=col_f2)
    # Four raised divine extra forearms flanking left & right symmetrically
    for side in (-1.0, 1.0):
        for tier, (ax, az, pitch) in enumerate(((0.52, 1.38, -28.0), (0.64, 1.08, -58.0))):
            bpy.ops.mesh.primitive_cone_add(
                vertices=10, radius1=0.068, radius2=0.045, depth=0.62,
                location=(f2_x + side * ax, 0.04, az),
                rotation=(math.radians(15.0), side * math.radians(pitch), 0.0),
            )
            arm = bpy.context.active_object
            arm.name = f"Vishnu_DivineArm_{side:+.0f}_{tier}"
            scene_kit.link_to(arm, col_f2)
            arm.data.materials.append(mat_divine_skin)

    # Conch & glowing Chakra disc held in upper divine hands
    scene_kit.import_mesh("SM_krk_conch", "Vishnu_Panchajanya_Conch", loc=(f2_x - 0.78, -0.08, 1.62), rot_deg=(12, 20, -15), target_height=0.34, ground=False, mat=mat_gold, coll=col_f2)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.18, minor_radius=0.025, major_segments=32, minor_segments=8, location=(f2_x + 0.78, -0.08, 1.62), rotation=(math.radians(90.0), 0.0, 0.0))
    chakra = bpy.context.active_object
    chakra.name = "Vishnu_Sudarshana_Chakra"
    scene_kit.link_to(chakra, col_f2)
    chakra.data.materials.append(mat_halo_glow)
    scene_kit.key_transform(chakra, 1, frames, rot_start_deg=(90.0, 0.0, 0.0), rot_end_deg=(90.0, 360.0, 0.0))

    halo = _build_prabhamandala_halo((f2_x, 0.42, 1.48), mat_gold, mat_halo_glow, col_f2)
    scene_kit.key_transform(halo, 1, frames, rot_start_deg=(0.0, 0.0, 0.0), rot_end_deg=(0.0, 35.0, 0.0))
    # Subtle cobalt volumetric mist explicitly placed between back-halo ring and dark sky
    scene_kit.add_volumetric_box("F2_Cobalt_Halo_Mist", loc=(f2_x, 2.2, 1.8), scale=(8.5, 4.2, 5.5), density=0.036, color=(0.14, 0.34, 0.92, 1.0), anisotropy=0.68, coll=col_f2)
    scene_kit.add_point_light("F2_Halo_BackGlow", loc=(f2_x, 0.75, 1.52), energy=1400.0, color=(1.0, 0.78, 0.32), radius=0.4, coll=col_lit)
    scene_kit.add_area_light("F2_Cobalt_Rim", loc=(f2_x, -2.8, 2.4), target=(f2_x, 0.0, 1.4), energy=480.0, size=3.5, color=(0.35, 0.62, 1.0), coll=col_lit)

    # ------------------------------------------------------------------
    # F3 Main Stage (x = 0): Four warriors firing 4 color-coded vertical beams into swirling sky vortex
    # ------------------------------------------------------------------
    vortex_center = (0.0, 14.0, 17.5)
    _build_celestial_vortex(vortex_center, mat_vortex_cloud, mat_vortex_core, frames, col_f3)

    warrior_specs = [
        ("hanuman",  -4.8, beam_mats[0], (1.0, 0.72, 0.16)),
        ("krishna",  -1.6, beam_mats[1], (1.0, 0.14, 0.18)),
        ("arjuna",    1.6, beam_mats[2], (0.18, 0.56, 1.0)),
        ("karna",     4.8, beam_mats[3], (0.45, 1.0, 0.82)),
    ]
    for w_key, wx, b_mat, b_col in warrior_specs:
        scene_kit.import_hero(w_key, f"F3_Warrior_{w_key}", loc=(wx, 8.0, 0.0), rot_deg=(0, 0, 180.0), target_height=1.95, ground=True, coll=col_f3)
        beam = scene_kit.add_energy_trail(
            f"F3_Vertical_Beam_{w_key}",
            p0=(wx, 8.0, 1.65),
            p1=(wx * 0.22, 14.0, 17.5),
            arc_lift=0.0,
            radius=0.11,
            mat=b_mat,
            coll=col_f3,
        )
        scene_kit.add_point_light(f"F3_Beam_Glow_{w_key}", loc=(wx, 7.6, 2.6), energy=750.0, color=b_col, radius=0.5, coll=col_lit)

    scene_kit.add_volumetric_box("F3_Storm_Atmosphere", loc=(0.0, 10.0, 9.0), scale=(32.0, 26.0, 22.0), density=0.012, color=(0.24, 0.32, 0.58, 1.0), anisotropy=0.70, coll=col_f3)
    scene_kit.add_sun("F3_Storm_Moon_Key", rot_deg=(48.0, 12.0, 22.0), energy=2.2, color=(0.48, 0.62, 0.95), angle_deg=6.0, coll=col_lit)

    # Multi-beat camera across F1 OTS Gada -> F2 symmetrical Krishna Halo -> F3 4-beam convergence
    f_cut1 = max(8, round(frames * 0.33))
    f_cut2 = max(f_cut1 + 6, round(frames * 0.66))
    hero_frame = max(f_cut2 + 1, min(frames, round(frames * 0.86)))

    cam_data = bpy.data.cameras.new("REF0026_Cam")
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.8
    cam = bpy.data.objects.new("REF0026_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    for f in range(1, frames + 1):
        if f <= f_cut1:
            # F1: Over-the-shoulder extreme close-up on ornate golden Gada
            t = (f - 1) / max(1, f_cut1 - 1)
            pos = Vector((f1_x - 0.55 + 0.12 * t, -1.15 + 0.15 * t, 1.56 + 0.04 * t))
            tgt = Vector((f1_x + 0.34, 0.20, 1.66))
            lens = 58.0
        elif f <= f_cut2:
            # F2: Eye-level sacred symmetry on multi-armed blue Krishna + golden Prabhamandala halo
            t = (f - f_cut1 - 1) / max(1, f_cut2 - f_cut1 - 1)
            pos = Vector((f2_x, -3.45 + 0.35 * t, 1.38))
            tgt = Vector((f2_x, 0.0, 1.42))
            lens = 45.0
        else:
            # F3: Low horizon-skimming wide lineup of 4 warriors shooting vertical beams into vortex
            t = (f - f_cut2 - 1) / max(1, frames - f_cut2 - 1)
            pos = Vector((0.0, -6.5 - 1.4 * t, 1.45 + 0.25 * t))
            tgt = Vector((0.0, 10.5, 6.2 + 0.8 * t))
            lens = 22.0

        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        cam_data.dof.focus_distance = max(0.7, (tgt - pos).length * 0.94)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.keyframe_insert("lens", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return hero_frame
