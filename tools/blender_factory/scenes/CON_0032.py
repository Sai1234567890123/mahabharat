"""Bespoke scene module for CON-0032: Impact-Frame Starburst Flash (EP01 / Combat).

Matches CON-0032 spec & REF-0011_Demr62Ez2-b.jpg:
- Divine arrows (`BowArrow`, `SM_krk_arrow_cluster`) launched past a foreground
  `SM_krk_great_bow` silhouette collide mid-air in a midnight battle void.
- 2-frame jagged radial starburst shockwave mesh flash (`f_impact..f_impact+1`,
  hero_frame) in stark white-cyan high-contrast spikes & black anime shards,
  paired with a 2-frame world/compositor flash pulse.
- Immediately followed by expanding radial smoke blooms and flying arrow shrapnel.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_starburst_flash_rig(
    center: tuple[float, float, float],
    white_mat: bpy.types.Material,
    cyan_mat: bpy.types.Material,
    black_mat: bpy.types.Material,
    f_impact: int,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build multi-layered radial jagged starburst spikes popping for 2 impact frames."""
    root = bpy.data.objects.new("CON0032_Starburst_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = center

    rng = random.Random(3211)
    layers = [
        ("Core_White", 24, 0.05, 3.8, 0.14, white_mat),
        ("Spikes_Cyan", 30, 0.20, 7.4, 0.24, cyan_mat),
        ("Shards_BlackContrast", 18, 0.45, 6.4, 0.20, black_mat),
    ]
    for tag, count, r_in, r_out, w_base, mat_use in layers:
        bm = bmesh.new()
        for i in range(count):
            ang = (i / count) * math.tau + rng.uniform(-0.08, 0.08)
            length = r_out * rng.uniform(0.65, 1.38)
            w = w_base * rng.uniform(0.6, 1.45)
            dv = Vector((math.cos(ang), rng.uniform(-0.08, 0.08), math.sin(ang)))
            pv = Vector((-math.sin(ang), 0.0, math.cos(ang))) * w
            bm.faces.new((bm.verts.new(dv * r_in - pv), bm.verts.new(dv * r_in + pv), bm.verts.new(dv * length)))
        mesh = bpy.data.meshes.new(f"Starburst_{tag}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"Starburst_{tag}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.data.materials.append(mat_use)
        obj.parent = root

    # Solid impact flash core closing the center gap
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.45, location=(0.0, 0.0, 0.0))
    core_sphere = bpy.context.active_object
    core_sphere.name = "Starburst_Center_Core"
    core_sphere.data.materials.append(white_mat)
    scene_kit.link_to(core_sphere, coll)
    core_sphere.parent = root

    # Concentric jagged impact shockwave rings
    for r_idx, (r_maj, thick) in enumerate(((1.3, 0.06), (2.4, 0.045))):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r_maj,
            minor_radius=thick,
            major_segments=48,
            minor_segments=6,
            rotation=(math.radians(90.0), 0.0, 0.0),
        )
        ring = bpy.context.active_object
        ring.name = f"Starburst_Ring_{r_idx}"
        ring.data.materials.append(white_mat if r_idx == 0 else cyan_mat)
        scene_kit.link_to(ring, coll)
        ring.parent = root

    # Hidden before f_impact, blazing for exactly 2 impact frames (f_impact..f_impact+1), then snaps out
    f_post = min(frames, f_impact + 2)
    for f, sc in (
        (1, 0.001),
        (max(2, f_impact - 1), 0.001),
        (f_impact, 1.28),
        (min(frames, f_impact + 1), 1.48),
        (f_post, 0.001),
        (frames, 0.001),
    ):
        root.scale = (sc, sc, sc)
        root.keyframe_insert("scale", frame=f)

    # Slight z-roll between the 2 impact frames for sakuga vibration
    root.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    root.keyframe_insert("rotation_euler", frame=f_impact)
    root.rotation_euler = Euler((0.0, math.radians(14.0), 0.0), "XYZ")
    root.keyframe_insert("rotation_euler", frame=min(frames, f_impact + 1))
    return root


def _build_smoke_bloom(
    center: tuple[float, float, float],
    smoke_mat: bpy.types.Material,
    f_bloom_start: int,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Build expanding radial smoke plumes blooming outward immediately after the 2-frame flash."""
    rng = random.Random(3288)
    cx, cy, cz = center
    for i in range(28):
        ang = (i / 28.0) * math.tau + rng.uniform(-0.15, 0.15)
        rad_out = rng.uniform(2.4, 5.8)
        r_puff = rng.uniform(0.45, 0.95)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r_puff, location=center)
        puff = bpy.context.active_object
        puff.name = f"Impact_Smoke_Puff_{i:02d}"
        puff.data.materials.append(smoke_mat)
        scene_kit.link_to(puff, coll)

        p_end = (cx + math.cos(ang) * rad_out, cy + rng.uniform(-0.9, 1.1), cz + math.sin(ang) * rad_out * 0.85)
        puff.location = center
        puff.scale = (0.001, 0.001, 0.001)
        puff.keyframe_insert("location", frame=1)
        puff.keyframe_insert("scale", frame=1)
        puff.keyframe_insert("location", frame=max(2, f_bloom_start - 1))
        puff.keyframe_insert("scale", frame=max(2, f_bloom_start - 1))

        puff.location = (cx + math.cos(ang) * 0.8, cy, cz + math.sin(ang) * 0.7)
        puff.scale = (0.65, 0.65, 0.65)
        puff.keyframe_insert("location", frame=f_bloom_start)
        puff.keyframe_insert("scale", frame=f_bloom_start)

        puff.location = p_end
        s_end = rng.uniform(1.1, 1.85)
        puff.scale = (s_end, s_end, s_end)
        puff.keyframe_insert("location", frame=frames)
        puff.keyframe_insert("scale", frame=frames)


def _setup_world_flash(f_impact: int, frames: int) -> None:
    """Animate world sky strength to pulse stark cyan-white on the 2-frame impact flash."""
    w = scene_kit.setup_world_sky(
        horizon_col=(0.04, 0.09, 0.24, 1.0),
        mid_col=(0.014, 0.025, 0.085, 1.0),
        zenith_col=(0.005, 0.008, 0.035, 1.0),
        strength=0.65,
    )
    bg = w.node_tree.nodes.get("Background")
    if bg:
        for f, st in (
            (1, 0.65),
            (max(2, f_impact - 1), 0.75),
            (f_impact, 4.2),
            (min(frames, f_impact + 1), 3.4),
            (min(frames, f_impact + 2), 0.85),
            (frames, 0.65),
        ):
            bg.inputs["Strength"].default_value = st
            bg.inputs["Strength"].keyframe_insert("default_value", frame=f)


def _try_enable_glare_compositor() -> None:
    """Enable subtle FOG_GLOW bloom if supported by the active Blender compositor API."""
    sc = bpy.context.scene
    try:
        if hasattr(sc, "use_nodes"):
            sc.use_nodes = True
        nt = getattr(sc, "node_tree", None) or getattr(sc, "compositing_node_group", None)
        if nt is None:
            return
        nodes = nt.nodes
        rl = next((n for n in nodes if n.type == "R_LAYERS"), None)
        comp = next((n for n in nodes if n.type == "COMPOSITE"), None)
        if rl and comp:
            glare = nodes.new("CompositorNodeGlare")
            glare.glare_type = "FOG_GLOW"
            glare.quality = "MEDIUM"
            glare.threshold = 1.4
            glare.size = 7
            nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
            nt.links.new(glare.outputs["Image"], comp.inputs["Image"])
    except Exception:
        pass


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0032_Midnight_Field")
    col_arms = scene_kit.make_collection("CON0032_Divine_Arrows")
    col_fx = scene_kit.make_collection("CON0032_Starburst_Smoke")
    col_lit = scene_kit.make_collection("CON0032_Lights_Cam")

    f_impact = max(5, round(frames * 0.42))
    f_bloom = min(frames, f_impact + 2)
    hero_frame = f_impact

    _setup_world_flash(f_impact, frames)
    _try_enable_glare_compositor()

    mat_field = scene_kit.make_painterly_mat(
        "Mat_Night_Battlefield",
        (0.008, 0.012, 0.025, 1.0),
        (0.022, 0.032, 0.065, 1.0),
        (0.055, 0.085, 0.16, 1.0),
        roughness=0.75,
        bump_strength=0.35,
    )
    mat_white_flash = scene_kit.make_emissive_mat("Mat_Starburst_White", (0.88, 0.98, 1.0, 1.0), strength=14.0)
    mat_cyan_spike = scene_kit.make_emissive_mat("Mat_Starburst_Cyan", (0.02, 0.72, 1.0, 1.0), strength=8.5)
    mat_black_shard = scene_kit.make_emissive_mat("Mat_Impact_BlackShard", (0.0, 0.0, 0.0, 1.0), strength=0.0)
    mat_smoke_bloom = scene_kit.make_painterly_mat(
        "Mat_Impact_SmokeBloom",
        (0.035, 0.045, 0.085, 1.0),
        (0.14, 0.20, 0.32, 1.0),
        (0.45, 0.68, 0.88, 1.0),
        roughness=0.92,
        bump_strength=0.40,
        noise_scale=6.0,
    )

    scene_kit.add_terrain("Night_Battlefield_Ground", size=140.0, subdivisions=40, hill_amp=0.8, seed=32, mat=mat_field, coll=col_env)

    # Silhouetted archers & foreground great bow anchor framing the mid-air arrow collision
    scene_kit.import_hero("arjuna", "Sil_Archer_Left", loc=(-8.5, 4.0, 0.0), rot_deg=(0, 0, -90), target_height=1.9, mat=mat_black_shard, coll=col_arms)
    scene_kit.import_hero("karna_fulldraw", "Sil_Archer_Right", loc=(8.5, 4.0, 0.0), rot_deg=(0, 0, 90), target_height=1.95, mat=mat_black_shard, coll=col_arms)
    scene_kit.import_mesh("SM_krk_great_bow", "FG_GreatBow_Silhouette", loc=(-3.4, -3.2, 0.4), rot_deg=(12.0, -18.0, 28.0), target_height=3.4, ground=False, mat=mat_black_shard, coll=col_arms)

    # Opposing divine arrows (`BowArrow`) streaking inward to collide at (0, 0, 2.7)
    arr_l = scene_kit.import_mesh("BowArrow", "Divine_Arrow_Left", loc=(-7.5, 0.0, 2.7), rot_deg=(0, 90, 0), target_size=1.8, ground=False, mat=mat_white_flash, coll=col_arms)
    if arr_l:
        scene_kit.key_transform(arr_l, 1, f_impact, loc_start=(-7.2, 0.0, 2.7), loc_end=(-0.35, 0.0, 2.7))
        scene_kit.key_transform(arr_l, f_impact, frames, loc_start=(-0.35, 0.0, 2.7), loc_end=(-1.2, 0.0, 2.9), rot_start_deg=(0, 90, 0), rot_end_deg=(0, 72, 18))

    arr_r = scene_kit.import_mesh("BowArrow", "Divine_Arrow_Right", loc=(7.5, 0.0, 2.7), rot_deg=(0, -90, 0), target_size=1.8, ground=False, mat=mat_cyan_spike, coll=col_arms)
    if arr_r:
        scene_kit.key_transform(arr_r, 1, f_impact, loc_start=(7.2, 0.0, 2.7), loc_end=(0.35, 0.0, 2.7))
        scene_kit.key_transform(arr_r, f_impact, frames, loc_start=(0.35, 0.0, 2.7), loc_end=(1.3, 0.0, 2.5), rot_start_deg=(0, -90, 0), rot_end_deg=(0, -108, -16))

    # Arrow shrapnel cluster bursting outward after collision
    shrapnel = scene_kit.import_mesh("SM_krk_arrow_cluster", "Impact_Arrow_Cluster", loc=(0.0, 0.0, 2.7), rot_deg=(0, 0, 0), target_size=2.2, ground=False, mat=mat_cyan_spike, coll=col_arms)
    if shrapnel:
        for f, sc in ((1, 0.001), (f_impact, 0.4), (f_bloom, 1.15), (frames, 1.85)):
            shrapnel.scale = (sc, sc, sc)
            shrapnel.keyframe_insert("scale", frame=f)

    # 2-frame jagged radial starburst shockwave mesh flash + post-impact smoke bloom
    _build_starburst_flash_rig((0.0, 0.0, 2.7), mat_white_flash, mat_cyan_spike, mat_black_shard, f_impact, frames, col_fx)
    _build_smoke_bloom((0.0, 0.0, 2.7), mat_smoke_bloom, f_bloom, frames, col_fx)

    # Electrified cyan sparks flying radially after collision
    scene_kit.add_animated_particles(
        "Impact_Cyan_Sparks",
        count=56,
        origin_box=((-0.6, 0.6), (-0.4, 0.4), (2.2, 3.2)),
        vel_range=((-5.5, 5.5), (-1.5, 1.5), (-4.0, 5.0)),
        radius=0.04,
        mat=mat_white_flash,
        frames=frames,
        seed=329,
        streak_scale=(0.25, 0.25, 3.6),
        coll=col_fx,
    )

    # Stark white-cyan burst point light pulsing on the 2-frame collision flash
    flash_lt_obj = scene_kit.add_point_light("Impact_Burst_Light", loc=(0.0, -1.8, 2.7), energy=400.0, color=(0.55, 0.94, 1.0), radius=0.5, coll=col_lit)
    flash_lt = flash_lt_obj.data
    for f, en in (
        (1, 350.0),
        (max(2, f_impact - 1), 600.0),
        (f_impact, 8500.0),
        (min(frames, f_impact + 1), 7200.0),
        (f_bloom, 1600.0),
        (frames, 450.0),
    ):
        flash_lt.energy = en
        flash_lt.keyframe_insert("energy", frame=f)

    scene_kit.add_area_light("Rim_Cyan_Fill", loc=(0.0, 6.0, 4.5), target=(0.0, 0.0, 2.4), energy=1200.0, size=6.0, color=(0.14, 0.72, 1.0), coll=col_lit)

    # Snap smash-cut impact camera with shock roll & punch-in on f_impact
    cam_data = bpy.data.cameras.new("Hero_Cam_CON0032")
    cam_data.clip_end = 400.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.8
    cam = bpy.data.objects.new("Hero_Cam_CON0032", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    def _set_cam(frame: int, loc: tuple[float, float, float], tgt: tuple[float, float, float], lens: float, roll_deg: float) -> None:
        cam.location = loc
        rot = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_deg), 3, "Z")).to_euler()
        cam_data.lens = lens
        cam_data.dof.focus_distance = (Vector(tgt) - Vector(loc)).length
        cam.keyframe_insert("location", frame=frame)
        cam.keyframe_insert("rotation_euler", frame=frame)
        cam_data.keyframe_insert("lens", frame=frame)
        cam_data.dof.keyframe_insert("focus_distance", frame=frame)

    _set_cam(1, (-0.4, -10.2, 2.2), (0.0, 0.0, 2.7), 32.0, -2.0)
    _set_cam(max(2, f_impact - 1), (-0.1, -8.8, 2.4), (0.0, 0.0, 2.7), 30.0, -1.0)
    _set_cam(f_impact, (0.15, -9.8, 2.5), (0.0, 0.0, 2.7), 26.0, 6.5)
    _set_cam(min(frames, f_impact + 1), (-0.18, -9.9, 2.6), (0.0, 0.0, 2.7), 26.0, -5.0)
    _set_cam(f_bloom, (0.0, -9.2, 2.5), (0.0, 0.0, 2.7), 28.0, 1.5)
    _set_cam(frames, (0.0, -11.0, 2.6), (0.0, 0.0, 2.7), 28.0, 0.0)

    return hero_frame
