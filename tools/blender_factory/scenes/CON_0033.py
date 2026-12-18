"""Bespoke Blender scene module for CON-0033: Forearm Energy-Gauntlet Framing (EP01 A11).

Matches work/contact_sheets/REF-0011_Demr62Ez2-b.jpg & manifest spec:
- Tight locked 85mm lower-face close-up of the archer (`arjuna_bare`) framed
  symmetrically between raised wrists shimmering with glowing cyan-white
  bow-brace / Vajra gauntlet sparks before drawing (`SM_krk_great_bow` + `SM_krk_arrow_cluster`).
- Beat animation across `frames`:
  1) Anticipation smirk & shimmering cyan-white wrist brace glow illuminating jawline;
  2) Coiled laser-beam dash energy tightening & streaking past cheeks/bracers;
  3) Crisp 2-frame jagged starburst shockwave impact flash at peak release.
- High-contrast midnight indigo void with intense cyan emissive wrist lights
  sculpting the lower face, chin, cheekbones, and bow limb highlights.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_vajra_plasma_mat(name: str = "Mat_Vajra_Wrist_Plasma") -> bpy.types.Material:
    """High-contrast electric cyan & white-hot core shader for Vajra gauntlet energy."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 6.5

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 18.0
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.25
    rmp.color_ramp.elements[0].color = (0.02, 0.62, 1.0, 1.0)
    rmp.color_ramp.elements[1].position = 0.72
    rmp.color_ramp.elements[1].color = (0.90, 0.99, 1.0, 1.0)
    nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def _build_jagged_arc(
    name: str,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    jag_amp: float,
    thickness: float,
    mat: bpy.types.Material,
    seed: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a sharp branching anime lightning arc curve."""
    rng = random.Random(seed)
    cdata = bpy.data.curves.new(name, "CURVE")
    cdata.dimensions = "3D"
    cdata.bevel_depth = thickness
    cdata.bevel_resolution = 1

    v0, v1 = Vector(p0), Vector(p1)
    segs = 10
    sp = cdata.splines.new("POLY")
    sp.points.add(segs)
    for i in range(segs + 1):
        u = i / segs
        pos = v0.lerp(v1, u)
        if 0 < i < segs:
            pos += Vector((
                rng.uniform(-jag_amp, jag_amp),
                rng.uniform(-jag_amp * 0.4, jag_amp * 0.4),
                rng.uniform(-jag_amp, jag_amp),
            ))
        sp.points[i].co = (pos.x, pos.y, pos.z, 1.0)

    obj = bpy.data.objects.new(name, cdata)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    cdata.materials.append(mat)
    return obj


def _build_bow_brace_gauntlet(
    name: str,
    side: float,
    armor_mat: bpy.types.Material,
    cyan_mat: bpy.types.Material,
    white_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build an articulated forearm bow-brace gauntlet with glowing Vajra rune bands."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    # Dark metallic leather bracer sleeve
    bpy.ops.mesh.primitive_cone_add(
        vertices=14,
        radius1=0.056,
        radius2=0.044,
        depth=0.32,
        location=(0.0, 0.0, 0.0),
    )
    sleeve = bpy.context.active_object
    sleeve.name = f"{name}_Bracer"
    sleeve.data.materials.append(armor_mat)
    scene_kit.link_to(sleeve, coll)
    sleeve.parent = root

    # Three luminous cyan Vajra energy cuff rings around wrist/forearm
    for idx, (z_off, r_ring) in enumerate(((-0.08, 0.058), (0.01, 0.053), (0.10, 0.049))):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r_ring,
            minor_radius=0.0085,
            major_segments=28,
            minor_segments=8,
            location=(0.0, 0.0, z_off),
        )
        ring = bpy.context.active_object
        ring.name = f"{name}_VajraRing_{idx}"
        ring.visible_shadow = False
        ring.data.materials.append(cyan_mat if idx != 1 else white_mat)
        scene_kit.link_to(ring, coll)
        ring.parent = root

    # Clenched fist / knuckle guard silhouette at top of wrist
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.048, location=(0.0, 0.0, 0.175))
    fist = bpy.context.active_object
    fist.name = f"{name}_Fist"
    fist.scale = (0.95, 1.15, 1.10)
    fist.data.materials.append(armor_mat)
    scene_kit.link_to(fist, coll)
    fist.parent = root

    # Crackling Vajra spark arcs spiraling up the forearm
    for j in range(3):
        ang0 = j * 2.1 + (0.4 if side > 0 else -0.4)
        arc = _build_jagged_arc(
            f"{name}_SparkArc_{j}",
            (math.cos(ang0) * 0.065, math.sin(ang0) * 0.065, -0.14),
            (math.cos(ang0 + 1.2) * 0.075, math.sin(ang0 + 1.2) * 0.075, 0.22),
            jag_amp=0.032,
            thickness=0.0055,
            mat=white_mat if j == 1 else cyan_mat,
            seed=3300 + int(side * 10) + j,
            coll=coll,
        )
        arc.parent = root

    return root


def _build_starburst_shockwave(
    center: tuple[float, float, float],
    cyan_mat: bpy.types.Material,
    white_mat: bpy.types.Material,
    frames: int,
    f_burst: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a crisp 2-frame jagged anime starburst shockwave flashing on dash impact."""
    root = bpy.data.objects.new("Vajra_Starburst_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = center

    rng = random.Random(3311)
    for layer_idx, (count, r_in, r_out, mat_u) in enumerate((
        (22, 0.12, 1.15, white_mat),
        (26, 0.18, 1.85, cyan_mat),
    )):
        bm = bmesh.new()
        for i in range(count):
            ang = (i / count) * math.tau + layer_idx * 0.12
            tip_len = r_out * rng.uniform(0.7, 1.35)
            half_w = rng.uniform(0.035, 0.095)
            perp = Vector((-math.sin(ang), 0.0, math.cos(ang))) * half_w
            dv = Vector((math.cos(ang), rng.uniform(-0.08, 0.08), math.sin(ang)))
            v0 = bm.verts.new(dv * r_in - perp)
            v1 = bm.verts.new(dv * r_in + perp)
            vt = bm.verts.new(dv * tip_len)
            bm.faces.new((v0, v1, vt))
        mesh = bpy.data.meshes.new(f"Vajra_Burst_Layer_{layer_idx}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"Vajra_Burst_Layer_{layer_idx}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.visible_shadow = False
        obj.data.materials.append(mat_u)
        scene_kit.link_to(obj, coll)
        obj.parent = root

    # Strictly hidden until 2-frame starburst spike at f_burst..f_burst+1, then snaps away
    f_end_flash = min(frames, f_burst + 2)
    keys = [
        (1, 0.001),
        (max(2, f_burst - 1), 0.001),
        (f_burst, 1.05),
        (min(frames, f_burst + 1), 1.45),
        (f_end_flash, 0.001),
        (frames, 0.001),
    ]
    for f, sc in keys:
        root.scale = (sc, sc, sc)
        root.keyframe_insert("scale", frame=f)

    return root


def _set_constant_keys(obj: bpy.types.Object, target_frames: set[int]) -> None:
    """Helper compatible with Blender 4.x & 5.2 layered actions for snappy anime impact frames."""
    if not obj.animation_data or not obj.animation_data.action:
        return
    act = obj.animation_data.action
    fcurves = list(getattr(act, "fcurves", []))
    for layer in getattr(act, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []):
                fcurves.extend(getattr(bag, "fcurves", []))
    for fc in fcurves:
        for kp in fc.keyframe_points:
            if int(round(kp.co[0])) in target_frames:
                kp.interpolation = "CONSTANT"


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.65
    col_env = scene_kit.make_collection("CON0033_MidnightBackdrop")
    col_hero = scene_kit.make_collection("CON0033_ArcherRig")
    col_vfx = scene_kit.make_collection("CON0033_VajraGauntlets")
    col_lit = scene_kit.make_collection("CON0033_CamLights")

    f_coil = max(6, round(frames * 0.42))
    f_dash = max(f_coil + 4, round(frames * 0.68))
    f_burst = max(f_dash + 2, round(frames * 0.78))
    hero_frame = max(4, round(frames * 0.48))

    # Deep nocturnal midnight indigo sky matching REF-0011 close-up void
    scene_kit.setup_world_sky(
        horizon_col=(0.015, 0.032, 0.095, 1.0),
        mid_col=(0.006, 0.012, 0.045, 1.0),
        zenith_col=(0.002, 0.004, 0.016, 1.0),
        strength=0.45,
        sun_dir=(0.0, 0.75, 0.55),
        sun_col=(0.22, 0.68, 1.0, 1.0),
        sun_glow_power=16.0,
    )

    mat_ground = scene_kit.make_painterly_mat(
        "Mat_Kurukshetra_NightSlate",
        (0.005, 0.008, 0.022, 1.0),
        (0.018, 0.026, 0.058, 1.0),
        (0.045, 0.068, 0.135, 1.0),
        roughness=0.58,
        bump_strength=0.30,
    )
    mat_bracer = scene_kit.make_painterly_mat(
        "Mat_BowBrace_BronzeSteel",
        (0.025, 0.028, 0.042, 1.0),
        (0.10, 0.12, 0.16, 1.0),
        (0.28, 0.34, 0.42, 1.0),
        roughness=0.28,
        metallic=0.82,
        bump_strength=0.14,
    )
    mat_gold_bow = scene_kit.make_painterly_mat(
        "Mat_GreatBow_Gilded",
        (0.18, 0.10, 0.02, 1.0),
        (0.68, 0.46, 0.12, 1.0),
        (1.0, 0.84, 0.42, 1.0),
        roughness=0.24,
        metallic=0.88,
        emission_col=(0.12, 0.75, 1.0, 1.0),
        emission_strength=0.25,
    )
    mat_vajra_plasma = _make_vajra_plasma_mat()
    mat_cyan_glow = scene_kit.make_emissive_mat("Mat_Cyan_Wrist_Glow", (0.04, 0.78, 1.0, 1.0), strength=5.5)
    mat_white_core = scene_kit.make_emissive_mat("Mat_Vajra_WhiteCore", (0.85, 0.98, 1.0, 1.0), strength=8.5)

    scene_kit.add_terrain("Night_Battlefield", size=90.0, subdivisions=32, hill_amp=0.5, seed=33, mat=mat_ground, coll=col_env)

    # Archer hero rig (`arjuna_bare`) framed tight on lower face/jawline + chest
    hero = scene_kit.import_hero(
        "arjuna_bare",
        "Hero_Archer_Close",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=1.78,
        ground=True,
        coll=col_hero,
    )
    if hero is not None:
        # Subtle anticipation chin-drop & smirk poise -> forward coiled dash lunge
        hero_keys = [
            (1,       (0.0, 0.0, 0.0),     (-2.0, 0.0, 0.0)),
            (f_coil,  (0.0, -0.02, -0.02), (4.0, 0.0, 0.0)),
            (f_dash,  (0.0, -0.22, -0.05), (12.0, 0.0, -4.0)),
            (frames,  (0.0, -0.26, -0.04), (10.0, 0.0, -3.0)),
        ]
        for f, pos, rot_d in hero_keys:
            fc = max(1, min(frames, f))
            hero.location = pos
            hero.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
            hero.keyframe_insert("location", frame=fc)
            hero.keyframe_insert("rotation_euler", frame=fc)

    # Unscaled rig root for the raised wrists, great bow & Vajra energy arcs framing the lower face
    wrist_frame_root = bpy.data.objects.new("Forearm_Framing_Rig", None)
    bpy.context.scene.collection.objects.link(wrist_frame_root)
    scene_kit.link_to(wrist_frame_root, col_vfx)

    # Symmetrical raised forearm bow-brace gauntlets framing cheeks/jawline
    for side_lbl, side in (("L", -1.0), ("R", 1.0)):
        gauntlet = _build_bow_brace_gauntlet(
            f"Vajra_Gauntlet_{side_lbl}",
            side=side,
            armor_mat=mat_bracer,
            cyan_mat=mat_vajra_plasma,
            white_mat=mat_white_core,
            coll=col_vfx,
        )
        gauntlet.parent = wrist_frame_root
        # Frame neatly left & right of chin/cheeks without blocking lower face
        pos_init = (side * 0.25, -0.34, 1.38)
        pos_coil = (side * 0.22, -0.38, 1.43)
        pos_dash = (side * 0.30, -0.50, 1.46)
        rot_init = (math.radians(16.0), math.radians(-14.0 * side), math.radians(12.0 * side))
        rot_coil = (math.radians(22.0), math.radians(-20.0 * side), math.radians(18.0 * side))
        rot_dash = (math.radians(34.0), math.radians(-30.0 * side), math.radians(8.0 * side))

        for f, pos, rot in (
            (1, pos_init, rot_init),
            (f_coil, pos_coil, rot_coil),
            (f_dash, pos_dash, rot_dash),
            (frames, pos_dash, rot_dash),
        ):
            gauntlet.location = pos
            gauntlet.rotation_euler = Euler(rot, "XYZ")
            gauntlet.keyframe_insert("location", frame=max(1, min(frames, f)))
            gauntlet.keyframe_insert("rotation_euler", frame=max(1, min(frames, f)))

    # Great bow & arrow cluster poised diagonally between wrists ready to draw
    bow = scene_kit.import_mesh(
        "SM_krk_great_bow",
        "GreatBow_Foreground",
        loc=(-0.16, -0.40, 1.32),
        rot_deg=(12.0, -28.0, 18.0),
        target_height=1.35,
        ground=False,
        mat=mat_gold_bow,
        coll=col_hero,
    )
    if bow is not None:
        scene_kit.key_transform(
            bow,
            1,
            f_dash,
            loc_start=(-0.16, -0.40, 1.30),
            loc_end=(-0.22, -0.50, 1.36),
            rot_start_deg=(12.0, -28.0, 18.0),
            rot_end_deg=(18.0, -20.0, 8.0),
        )

    scene_kit.import_mesh(
        "SM_krk_arrow_cluster",
        "Quiver_Arrows_Side",
        loc=(0.24, 0.14, 1.32),
        rot_deg=(-18.0, 22.0, -10.0),
        target_height=0.75,
        ground=False,
        mat=mat_gold_bow,
        coll=col_hero,
    )

    # Subtle Vajra lightning arcs bridging low near wrists so lower face smirk stays clean
    for idx, (z_off, amp) in enumerate(((1.26, 0.032), (1.31, 0.042))):
        arc = _build_jagged_arc(
            f"Vajra_CrossArc_{idx}",
            (-0.22, -0.36, z_off),
            (0.22, -0.36, z_off + 0.015),
            jag_amp=amp,
            thickness=0.004,
            mat=mat_white_core if idx == 1 else mat_cyan_glow,
            seed=3350 + idx,
            coll=col_vfx,
        )
        arc.parent = wrist_frame_root

    # Coiled laser-beam dash streaks zipping symmetrically past jawline during lunge
    dash_root = bpy.data.objects.new("Coiled_Dash_Beams", None)
    bpy.context.scene.collection.objects.link(dash_root)
    scene_kit.link_to(dash_root, col_vfx)
    for idx, (bx, bz) in enumerate(((-0.28, 1.34), (0.28, 1.34), (-0.34, 1.54), (0.34, 1.54))):
        beam = scene_kit.add_energy_trail(
            f"Dash_Laser_Streak_{idx}",
            (bx, 1.2, bz),
            (bx * 0.75, -1.6, bz + 0.05),
            arc_lift=0.06,
            radius=0.014,
            mat=mat_vajra_plasma if idx % 2 == 0 else mat_white_core,
            coll=col_vfx,
        )
        beam.parent = dash_root

    for f, sy in ((1, 0.001), (f_coil, 0.001), (f_dash, 1.25), (frames, 0.08)):
        fc = max(1, min(frames, f))
        dash_root.scale = (1.0 if sy > 0.01 else 0.001, sy, 1.0 if sy > 0.01 else 0.001)
        dash_root.keyframe_insert("scale", frame=fc)

    # 2-frame jagged starburst shockwave flashing right behind the raised wrists
    burst = _build_starburst_shockwave(
        center=(0.0, 0.25, 1.46),
        cyan_mat=mat_cyan_glow,
        white_mat=mat_white_core,
        frames=frames,
        f_burst=f_burst,
        coll=col_vfx,
    )
    _set_constant_keys(burst, {max(2, f_burst - 1), f_burst, min(frames, f_burst + 1)})

    # Wrist spark particles flying upward around the jawline
    scene_kit.add_animated_particles(
        "Wrist_Vajra_Spark",
        count=48,
        origin_box=((-0.26, 0.26), (-0.48, -0.18), (1.22, 1.62)),
        vel_range=((-0.25, 0.25), (-0.45, 0.15), (0.35, 1.25)),
        radius=0.0065,
        mat=mat_white_core,
        frames=frames,
        seed=33,
        streak_scale=(0.6, 0.6, 3.2),
        coll=col_vfx,
    )

    # Cyan emissive wrist glow illuminating jawline + sharp midnight rim separation
    wrist_light_l = scene_kit.add_point_light(
        "Cyan_Wrist_Key_L",
        loc=(-0.25, -0.40, 1.40),
        energy=18.0,
        color=(0.08, 0.85, 1.0),
        radius=0.08,
        coll=col_lit,
    )
    wrist_light_r = scene_kit.add_point_light(
        "Cyan_Wrist_Key_R",
        loc=(0.25, -0.40, 1.40),
        energy=18.0,
        color=(0.08, 0.85, 1.0),
        radius=0.08,
        coll=col_lit,
    )
    # Surge light intensity at coil/burst
    for lt_obj in (wrist_light_l, wrist_light_r):
        lt = lt_obj.data
        for f, en in ((1, 14.0), (f_coil, 24.0), (f_burst, 45.0), (frames, 18.0)):
            lt.energy = en
            lt.keyframe_insert("energy", frame=max(1, min(frames, f)))

    scene_kit.add_area_light(
        "Jawline_Cyan_UnderBounce",
        loc=(0.0, -0.52, 1.22),
        target=(0.0, -0.05, 1.52),
        energy=12.0,
        size=0.45,
        color=(0.14, 0.85, 1.0),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Hair_Shoulder_BackRim",
        loc=(0.0, 1.6, 2.15),
        target=(0.0, 0.0, 1.50),
        energy=140.0,
        size=1.8,
        color=(0.35, 0.72, 1.0),
        coll=col_lit,
    )

    scene_kit.add_volumetric_box(
        "Vajra_Close_Mist",
        loc=(0.0, 0.8, 1.4),
        scale=(6.0, 6.0, 4.0),
        density=0.004,
        color=(0.12, 0.65, 1.0, 1.0),
        anisotropy=0.58,
        coll=col_vfx,
    )

    # Locked 85mm close-up framed squarely on lower face & raised glowing wrists
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0033",
        loc_start=(0.0, -1.62, 1.44),
        loc_end=(0.0, -1.58, 1.45),
        target_start=(0.0, -0.02, 1.54),
        target_end=(0.0, -0.04, 1.54),
        lens_mm=85.0,
        frames=frames,
        roll_start_deg=0.0,
        roll_end_deg=0.0,
        shake_amp=0.003,
        fstop=2.2,
        coll=col_lit,
    )

    return hero_frame
