"""Bespoke scene module for REF-0027: Clay Playblast Melee Eruption & Heavy Lift.

Matches REF-0027_DdEcUI3Spl7.jpg & manifest spec:
- Pure 3D viewport grey clay + crisp directional cast shadows for high-readability
  combat QC (dark charcoal-ink heavy brawler with stark white eye/crest accents vs
  mid-grey armored soldiers and flat grey courtyard city blocker blocks).
- F1: Wide playblast showing jagged low-poly earth/spike blockers erupting radially
  from impact crater, launching 4 armored warriors cleanly into the air.
- F2: Heavy brawler crouched roaring over a defeated soldier stretched across lower left.
- F3 (hero_frame): Clean orthogonal side-silhouette peak grappling anticipation,
  lifting an opponent high onto shoulder and holding 5 frames at the apex before slam.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _set_constant_cuts(cam: bpy.types.Object, cut_frames: tuple[int, ...]) -> None:
    """Force CONSTANT interpolation on cut boundary keyframes (Blender 4.x & 5.x)."""
    if not cam.animation_data or not cam.animation_data.action:
        return
    act = cam.animation_data.action
    fcurves = list(getattr(act, "fcurves", []))
    for layer in getattr(act, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []):
                fcurves.extend(getattr(bag, "fcurves", []))
    for fc_curve in fcurves:
        for kp in fc_curve.keyframe_points:
            if int(round(kp.co[0])) in cut_frames:
                kp.interpolation = "CONSTANT"


def _build_clay_backdrop_city(
    block_mat: bpy.types.Material,
    ground_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Create flat-shaded low-poly grey courtyard floor and blocky skyline backdrop."""
    bpy.ops.mesh.primitive_plane_add(size=140.0, location=(0.0, 0.0, 0.0))
    ground = bpy.context.active_object
    ground.name = "Clay_Arena_Ground"
    scene_kit.link_to(ground, coll)
    ground.data.materials.append(ground_mat)

    bm = bmesh.new()
    rng = random.Random(2701)
    # Courtyard perimeter parapet wall & stepped city blocker silhouettes
    for i in range(28):
        ang = math.radians(-165.0 + i * (330.0 / 27.0))
        dist = rng.uniform(22.0, 44.0)
        bx = dist * math.cos(ang)
        by = dist * math.sin(ang)
        if by < -8.0:
            by = abs(by) + 14.0
        w = rng.uniform(4.5, 11.0)
        d = rng.uniform(4.5, 9.5)
        h = rng.uniform(6.0, 26.0)
        mat_b = (
            Matrix.Translation((bx, by, h * 0.5))
            @ Matrix.Rotation(rng.uniform(-0.18, 0.18), 4, "Z")
            @ Matrix.Diagonal((w, d, h, 1.0))
        )
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_b)

    # Low stone rail blocker line across midground back
    for sx in range(-24, 28, 6):
        mat_r = Matrix.Translation((float(sx), 13.5, 0.55)) @ Matrix.Diagonal((5.6, 0.45, 1.1, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_r)

    mesh = bpy.data.meshes.new("Clay_City_Blockers_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    city = bpy.data.objects.new("Clay_City_Blockers", mesh)
    bpy.context.scene.collection.objects.link(city)
    scene_kit.link_to(city, coll)
    city.data.materials.append(block_mat)


def _build_earth_spike_eruption(
    spike_mat: bpy.types.Material,
    frames: int,
    f_cut1: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create radial low-poly jagged earth/spike blockers erupting from F1 impact crater."""
    root = bpy.data.objects.new("Earth_Spike_Eruption", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bm = bmesh.new()
    rng = random.Random(2702)
    rings = [
        (8, 1.6, 2.8, 34.0),
        (10, 3.2, 4.6, 48.0),
    ]
    for count, rad, h_base, tilt_deg in rings:
        for i in range(count):
            ang = (i / count) * math.tau + rng.uniform(-0.15, 0.15)
            dist = rad + rng.uniform(-0.35, 0.45)
            sx = math.cos(ang) * dist
            sy = math.sin(ang) * dist
            sh = h_base * rng.uniform(0.75, 1.35)
            sr = rng.uniform(0.32, 0.58)
            mat_s = (
                Matrix.Translation((sx, sy, sh * 0.35))
                @ Matrix.Rotation(ang, 4, "Z")
                @ Matrix.Rotation(math.radians(tilt_deg + rng.uniform(-8.0, 8.0)), 4, "Y")
            )
            bmesh.ops.create_cone(
                bm,
                cap_ends=True,
                cap_tris=True,
                segments=5,
                radius1=sr,
                radius2=0.04,
                depth=sh,
                matrix=mat_s,
            )

    mesh = bpy.data.meshes.new("Earth_Spikes_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    spikes = bpy.data.objects.new("Earth_Spike_Cluster", mesh)
    bpy.context.scene.collection.objects.link(spikes)
    scene_kit.link_to(spikes, coll)
    spikes.data.materials.append(spike_mat)
    spikes.parent = root

    # Erupt explosively in F1, vanish cleanly for F2/F3 close combat beats
    f_peak = max(2, round(f_cut1 * 0.58))
    for f, sc in ((1, 0.15), (f_peak, 1.08), (f_cut1, 1.15), (f_cut1 + 1, 0.001), (frames, 0.001)):
        root.scale = (sc, sc, sc)
        root.keyframe_insert("scale", frame=f)
    return root


def _build_heavy_brawler(
    brawler_mat: bpy.types.Material,
    accent_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build bulky charcoal-clay heavy brawler silhouette using arjuna_bare + armor mass."""
    brawler = scene_kit.import_hero(
        "arjuna_bare",
        "Heavy_Brawler_Hero",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=2.30,
        ground=True,
        mat=brawler_mat,
        coll=coll,
    )
    if brawler is None:
        brawler = bpy.data.objects.new("Heavy_Brawler_Hero", None)
        bpy.context.scene.collection.objects.link(brawler)
        scene_kit.link_to(brawler, coll)
        inv_s = 1.0
    else:
        # Widen X/Y proportions for colossal Bhima/Symbiote brawler silhouette
        brawler.scale = (brawler.scale[0] * 1.24, brawler.scale[1] * 1.22, brawler.scale[2])
        inv_s = 1.0 / max(0.05, brawler.scale[2])

    # Add broad trap-shoulder plates & stark white eye-crescents / chest emblem for clay readability
    bm_mass = bmesh.new()
    for sx in (-0.36, 0.36):
        mat_sh = Matrix.Translation((sx * inv_s, 0.0, 1.80 * inv_s)) @ Matrix.Diagonal((0.46 * inv_s, 0.42 * inv_s, 0.36 * inv_s, 1.0))
        bmesh.ops.create_icosphere(bm_mass, subdivisions=2, radius=0.5, matrix=mat_sh)
    mat_trap = Matrix.Translation((0.0, 0.06 * inv_s, 1.92 * inv_s)) @ Matrix.Diagonal((0.72 * inv_s, 0.44 * inv_s, 0.32 * inv_s, 1.0))
    bmesh.ops.create_icosphere(bm_mass, subdivisions=2, radius=0.5, matrix=mat_trap)

    m_mass = bpy.data.meshes.new("Brawler_ShoulderMass_Mesh")
    bm_mass.to_mesh(m_mass)
    bm_mass.free()
    o_mass = bpy.data.objects.new("Brawler_ShoulderMass", m_mass)
    bpy.context.scene.collection.objects.link(o_mass)
    scene_kit.link_to(o_mass, coll)
    o_mass.data.materials.append(brawler_mat)
    o_mass.parent = brawler

    # Stark white eye/crest accent pieces (signature Venom/clay contrast in REF-0027)
    bm_acc = bmesh.new()
    for sx, yaw in ((-0.09, 14.0), (0.09, -14.0)):
        mat_eye = (
            Matrix.Translation((sx * inv_s, -0.14 * inv_s, 2.02 * inv_s))
            @ Matrix.Rotation(math.radians(yaw), 4, "Z")
            @ Matrix.Diagonal((0.09 * inv_s, 0.04 * inv_s, 0.045 * inv_s, 1.0))
        )
        bmesh.ops.create_cube(bm_acc, size=1.0, matrix=mat_eye)
    m_acc = bpy.data.meshes.new("Brawler_WhiteEyes_Mesh")
    bm_acc.to_mesh(m_acc)
    bm_acc.free()
    o_acc = bpy.data.objects.new("Brawler_WhiteEyes", m_acc)
    bpy.context.scene.collection.objects.link(o_acc)
    scene_kit.link_to(o_acc, coll)
    o_acc.data.materials.append(accent_mat)
    o_acc.parent = brawler
    return brawler


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("REF0027_ClayArena")
    col_cast = scene_kit.make_collection("REF0027_Combatants")
    col_fx = scene_kit.make_collection("REF0027_Spikes")
    col_lit = scene_kit.make_collection("REF0027_LightsCam")

    # Neutral flat viewport grey sky for pure clay QC readability
    scene_kit.setup_world_sky(
        horizon_col=(0.44, 0.45, 0.47, 1.0),
        mid_col=(0.44, 0.45, 0.47, 1.0),
        zenith_col=(0.40, 0.42, 0.45, 1.0),
        strength=0.35,
    )

    mat_ground = scene_kit.make_flat_mat("Mat_Clay_Ground", (0.28, 0.29, 0.31, 1.0), roughness=0.92)
    mat_block = scene_kit.make_flat_mat("Mat_Clay_CityBlock", (0.34, 0.35, 0.37, 1.0), roughness=0.88)
    mat_spike = scene_kit.make_flat_mat("Mat_Clay_Spike", (0.16, 0.17, 0.19, 1.0), roughness=0.82)
    mat_soldier = scene_kit.make_flat_mat("Mat_Clay_Soldier", (0.24, 0.26, 0.28, 1.0), roughness=0.78)
    mat_brawler = scene_kit.make_flat_mat("Mat_Clay_Brawler", (0.045, 0.045, 0.052, 1.0), roughness=0.68)
    mat_accent = scene_kit.make_flat_mat("Mat_Clay_WhiteAccent", (0.94, 0.94, 0.96, 1.0), roughness=0.40)

    f_cut1 = max(2, round(frames * 0.34))
    f_cut2 = max(f_cut1 + 2, round(frames * 0.66))
    # Peak grappling anticipation lift held cleanly near end of F3
    f_lift_hold_start = min(frames - 2, max(f_cut2 + 2, round(frames * 0.80)))
    f_lift_hold_end = min(frames - 1, f_lift_hold_start + max(2, round(frames * 0.10)))
    hero_frame = f_lift_hold_start + 1

    _build_clay_backdrop_city(mat_block, mat_ground, col_env)
    _build_earth_spike_eruption(mat_spike, frames, f_cut1, col_fx)

    brawler = _build_heavy_brawler(mat_brawler, mat_accent, col_cast)

    # Keyframe Brawler across 3 beats:
    # F1: Slam crouch at crater center (0,0,0)
    # F2: Crouched roaring dominance center-right over defeated soldier at lower-left
    # F3: Clean side profile facing +X, bracing upward to lift opponent overhead
    brawler_keys = [
        (1,             (0.0,  0.0,  0.0),  (28.0, 0.0,  10.0)),
        (f_cut1,        (0.0,  0.0, -0.10), (14.0, 0.0,   6.0)),
        (f_cut1 + 1,    (0.85, 0.15, 0.0),  (22.0, -8.0, 26.0)),
        (f_cut2,        (0.75, 0.05, 0.0),  (16.0, -5.0, 22.0)),
        (f_cut2 + 1,    (-0.2, 0.0,  0.0),  (8.0,  0.0, -90.0)),
        (f_lift_hold_start, (-0.1, 0.0, 0.0), (-6.0, 0.0, -90.0)),
        (f_lift_hold_end,   (-0.1, 0.0, 0.0), (-6.0, 0.0, -90.0)),
        (frames,        (0.05, 0.0,  0.0),  (18.0, 0.0, -90.0)),
    ]
    for f, pos, rot_d in brawler_keys:
        fc = max(1, min(frames, f))
        brawler.location = pos
        brawler.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
        brawler.keyframe_insert("location", frame=fc)
        brawler.keyframe_insert("rotation_euler", frame=fc)

    # Four armored warriors launched radially in F1 (spaced cleanly in air)
    f1_launch_specs = [
        ((-1.2, -0.6, 0.2), (-4.8, -1.6, 5.2), (65.0, -40.0, 120.0)),
        (( 1.2, -0.5, 0.2), ( 4.6, -1.2, 5.6), (-55.0, 35.0, -110.0)),
        ((-0.8,  0.9, 0.2), (-2.8,  2.8, 6.4), (80.0, 25.0, 45.0)),
        (( 0.9,  0.8, 0.2), ( 3.1,  2.4, 6.1), (-75.0, -30.0, -60.0)),
    ]
    for idx, (p0, p1, r1) in enumerate(f1_launch_specs):
        s_obj = scene_kit.import_mesh(
            "SM_krk_kaurava_soldier",
            f"Airborne_Warrior_{idx:02d}",
            loc=p0,
            rot_deg=(0.0, 0.0, 0.0),
            target_height=1.82,
            ground=True,
            mat=mat_soldier,
            coll=col_cast,
        )
        if s_obj is not None:
            s_keys = [
                (1, p0, (0.0, 0.0, idx * 45.0)),
                (f_cut1, p1, r1),
                (f_cut1 + 1, (0.0, 40.0, -20.0), (0.0, 0.0, 0.0)),
                (frames, (0.0, 40.0, -20.0), (0.0, 0.0, 0.0)),
            ]
            for f, pos, rd in s_keys:
                s_obj.location = pos
                s_obj.rotation_euler = Euler(tuple(math.radians(a) for a in rd), "XYZ")
                s_obj.keyframe_insert("location", frame=f)
                s_obj.keyframe_insert("rotation_euler", frame=f)

    # F2 defeated soldier stretched across lower-left + F3 lifted opponent high on brawler's shoulders
    grapple_opp = scene_kit.import_mesh(
        "SM_krk_kaurava_soldier",
        "Grappled_Opponent",
        loc=(-1.45, -2.1, 0.28),
        rot_deg=(88.0, 12.0, -54.0),
        target_height=1.82,
        ground=False,
        mat=mat_soldier,
        coll=col_cast,
    )
    if grapple_opp is not None:
        opp_keys = [
            # Parked out of frame in F1
            (1,                 (0.0, 45.0, -15.0), (0.0, 0.0, 0.0)),
            (f_cut1,            (0.0, 45.0, -15.0), (0.0, 0.0, 0.0)),
            # F2: stretched across lower-left foreground beneath roaring brawler
            (f_cut1 + 1,        (-1.25, -2.25, 0.26), (86.0, 8.0, -52.0)),
            (f_cut2,            (-1.32, -2.28, 0.24), (88.0, 12.0, -56.0)),
            # F3: lifted onto shoulder -> held peak anticipation overhead -> beginning slam
            (f_cut2 + 1,        (0.28, 0.0, 1.98),  (0.0, 82.0, 0.0)),
            (f_lift_hold_start, (0.05, 0.0, 2.52),  (0.0, 90.0, 0.0)),
            (f_lift_hold_end,   (0.05, 0.0, 2.52),  (0.0, 90.0, 0.0)),
            (frames,            (0.85, 0.0, 1.85),  (0.0, 128.0, 0.0)),
        ]
        for f, pos, rd in opp_keys:
            fc = max(1, min(frames, f))
            grapple_opp.location = pos
            grapple_opp.rotation_euler = Euler(tuple(math.radians(a) for a in rd), "XYZ")
            grapple_opp.keyframe_insert("location", frame=fc)
            grapple_opp.keyframe_insert("rotation_euler", frame=fc)

    # Crisp directional sun shadow (pitch-black ink shadow shapes) + subtle clay fill
    scene_kit.add_sun("Clay_Crisp_Sun", rot_deg=(48.0, 18.0, -35.0), energy=2.8, color=(1.0, 0.99, 0.98), angle_deg=0.45, coll=col_lit)
    fill = scene_kit.add_area_light(
        "Clay_Soft_Bounce",
        loc=(-6.0, -10.0, 4.0),
        target=(0.0, 0.0, 1.8),
        energy=120.0,
        size=10.0,
        color=(0.82, 0.85, 0.90),
        coll=col_lit,
    )
    fill.visible_glossy = False

    # Snap-tracking 3-beat camera matching REF-0027 playblast
    cam_data = bpy.data.cameras.new("Hero_Cam_REF0027")
    cam_data.clip_start = 0.1
    cam_data.clip_end = 400.0
    cam = bpy.data.objects.new("Hero_Cam_REF0027", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    cam_beats = [
        # F1: Low heroic wide capturing radial earth-spike eruption & 4 airborne soldiers
        (1,           Vector(( 0.0, -11.6, 1.55)), Vector((0.0, 0.0, 2.55)), 24.0, -2.0),
        (f_cut1,      Vector(( 0.3, -10.8, 1.75)), Vector((0.0, 0.0, 3.05)), 24.0,  1.5),
        # F2: Asymmetric low-angle medium over lower-left fallen soldier up at roaring brawler
        (f_cut1 + 1,  Vector((-0.9, -5.6,  0.92)), Vector((0.15, -0.4, 1.35)), 34.0, -4.0),
        (f_cut2,      Vector((-0.7, -5.1,  0.98)), Vector((0.20, -0.3, 1.42)), 35.0, -2.5),
        # F3: Clean orthogonal side-silhouette framing the overhead heavy lift apex
        (f_cut2 + 1,        Vector((0.25, -8.8, 1.85)), Vector((0.25, 0.0, 1.95)), 42.0, 0.0),
        (f_lift_hold_start, Vector((0.25, -8.8, 1.95)), Vector((0.25, 0.0, 2.05)), 44.0, 0.0),
        (f_lift_hold_end,   Vector((0.25, -8.8, 1.95)), Vector((0.25, 0.0, 2.05)), 44.0, 0.0),
        (frames,            Vector((0.35, -8.6, 1.90)), Vector((0.35, 0.0, 1.90)), 44.0, 1.5),
    ]
    for f, pos, tgt, lens_mm, roll_d in cam_beats:
        fc = max(1, min(frames, f))
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_d), 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=fc)
        cam.keyframe_insert("rotation_euler", frame=fc)
        cam_data.lens = lens_mm
        cam_data.keyframe_insert("lens", frame=fc)

    _set_constant_cuts(cam, (f_cut1, f_cut2))
    return hero_frame
