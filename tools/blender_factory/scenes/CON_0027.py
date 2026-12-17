"""Bespoke scene module for CON-0027: Dusk Rim-Lit Portrait Reaction (EP01 / S1).

Matches REF-0009_Dcvw9xGz6lh.jpg & manifest spec:
- Tight 85mm shallow-DOF (f/1.8) portrait close-up of Krishna at the riverbank.
- Blazing golden rear sunset rim light sculpting dark curly hair, ear-ornaments,
  crown feather, and white Vishnu tilak against warm blurred dusk sky & river bokeh.
- Riverbank staging with `SM_krk_conch`, `Urli` lotus bowl, `SM_Vrindavan_banyan`,
  and distant `SM_Dwaraka_palace_0` / `SM_Dwaraka_gold_shikhara_0` silhouettes.
- Creeping dark curse shadow tendrils coiling behind in soft out-of-focus background
  as Krishna transitions from calm walking cadence -> startled recoil -> wide-eyed dread.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_dusk_water_mat(name: str = "Mat_Dusk_River_Bokeh") -> bpy.types.Material:
    """Calm golden-violet dusk river shader reflecting low sunset glow."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Base Color", (0.025, 0.018, 0.036, 1.0))
    scene_kit._set_bsdf(bsdf, "Roughness", 0.06)
    scene_kit._set_bsdf(bsdf, "Metallic", 0.14)
    scene_kit._set_bsdf(bsdf, "IOR", 1.333)
    scene_kit._set_bsdf(bsdf, "Specular IOR Level", 0.85)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 14.0
    ns.inputs["Detail"].default_value = 4.0
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.04
    bmp.inputs["Distance"].default_value = 0.02

    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_riverbank_ghat(
    stone_mat: bpy.types.Material,
    moss_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build wet stone riverbank ghat edge & mossy boulders."""
    bm = bmesh.new()
    rng = random.Random(2727)
    for ix in range(-4, 5):
        for iy in range(-3, 2):
            w = 1.45 + rng.uniform(-0.1, 0.1)
            d = 1.35 + rng.uniform(-0.1, 0.1)
            hz = rng.uniform(-0.04, 0.04)
            mat_s = (
                Matrix.Translation((ix * 1.42, iy * 1.32, -0.14 + hz))
                @ Matrix.Rotation(rng.uniform(-0.03, 0.03), 4, "Z")
                @ Matrix.Diagonal((w, d, 0.32, 1.0))
            )
            bmesh.ops.create_cube(bm, size=1.0, matrix=mat_s)
    mesh = bpy.data.meshes.new("Riverbank_Ghat_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    ghat = bpy.data.objects.new("Riverbank_Ghat", mesh)
    bpy.context.scene.collection.objects.link(ghat)
    scene_kit.link_to(ghat, coll)
    ghat.data.materials.append(stone_mat)

    bm_m = bmesh.new()
    for _ in range(22):
        mx = rng.uniform(-5.5, 5.5)
        my = rng.uniform(-3.0, 2.2)
        mat_m = Matrix.Translation((mx, my, 0.04)) @ Matrix.Diagonal((rng.uniform(0.3, 0.8), rng.uniform(0.3, 0.7), 0.12, 1.0))
        bmesh.ops.create_icosphere(bm_m, subdivisions=2, radius=0.45, matrix=mat_m)
    m_mesh = bpy.data.meshes.new("Riverbank_Moss_Mesh")
    bm_m.to_mesh(m_mesh)
    bm_m.free()
    moss = bpy.data.objects.new("Riverbank_Moss", m_mesh)
    bpy.context.scene.collection.objects.link(moss)
    scene_kit.link_to(moss, coll)
    moss.data.materials.append(moss_mat)


def _build_creeping_curse_tendrils(
    curse_mat: bpy.types.Material,
    eye_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build dark eerie curse shadow tendrils coiling behind Krishna in the dusk bokeh."""
    root = bpy.data.objects.new("Dark_Curse_Tendrils", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = (0.0, 13.0, 0.0)

    specs = [
        (-1.6, 0.4, 3.6, 0.24),
        ( 1.8, 0.8, 3.8, 0.26),
        (-0.4, 1.4, 4.1, 0.30),
        ( 0.7, 1.2, 3.3, 0.20),
        (-2.8, 0.0, 2.8, 0.18),
        ( 2.9, 0.1, 2.9, 0.18),
    ]
    for idx, (cx, cy, h_top, rad) in enumerate(specs):
        cdata = bpy.data.curves.new(f"Curse_Tendril_{idx}", "CURVE")
        cdata.dimensions = "3D"
        cdata.bevel_depth = rad
        cdata.bevel_resolution = 3
        sp = cdata.splines.new("BEZIER")
        pts = [
            Vector((cx, cy, -0.5)),
            Vector((cx * 0.82 - 0.35, cy - 0.4, h_top * 0.42)),
            Vector((cx * 0.75 + 0.35, cy + 0.2, h_top * 0.78)),
            Vector((cx * 0.68, cy - 0.2, h_top)),
        ]
        sp.bezier_points.add(len(pts) - 1)
        for pt, pos in zip(sp.bezier_points, pts):
            pt.co = pos
            pt.handle_left_type = "AUTO"
            pt.handle_right_type = "AUTO"
        c_obj = bpy.data.objects.new(f"Curse_Tendril_{idx}", cdata)
        bpy.context.scene.collection.objects.link(c_obj)
        scene_kit.link_to(c_obj, coll)
        cdata.materials.append(curse_mat)
        c_obj.parent = root

    # Faint eerie crimson curse sparks deep in the river mist
    for side in (-0.18, 0.18):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(-0.4 + side, 1.1, 2.35))
        orb = bpy.context.active_object
        orb.name = f"Curse_Omen_Spark_{side:+.2f}"
        scene_kit.link_to(orb, coll)
        orb.data.materials.append(eye_mat)
        orb.parent = root

    # Hidden below water in calm beat -> creeps ominously into dusk bokeh during recoil beat
    f_creep = max(2, round(frames * 0.35))
    f_rise = max(3, round(frames * 0.68))
    for f, z_val, rot_z in ((1, -4.4, -10.0), (f_creep, -4.0, -8.0), (f_rise, -0.3, 4.0), (frames, 0.15, 10.0)):
        root.location = (0.0, 13.0, z_val)
        root.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z)), "XYZ")
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0027_Riverbank")
    col_hero = scene_kit.make_collection("CON0027_Krishna")
    col_fx = scene_kit.make_collection("CON0027_DuskVFX")
    col_lit = scene_kit.make_collection("CON0027_LightsCam")

    # Warm dusk amber horizon -> rose-violet mid -> deep twilight indigo zenith
    scene_kit.setup_world_sky(
        horizon_col=(0.88, 0.34, 0.09, 1.0),
        mid_col=(0.40, 0.13, 0.26, 1.0),
        zenith_col=(0.05, 0.05, 0.16, 1.0),
        strength=0.82,
        sun_dir=(-0.18, 0.96, 0.13),
        sun_col=(1.0, 0.62, 0.22, 1.0),
        sun_glow_power=34.0,
    )

    mat_water = _make_dusk_water_mat()
    mat_stone = scene_kit.make_painterly_mat(
        "Mat_Ghat_Stone",
        (0.05, 0.045, 0.04, 1.0),
        (0.16, 0.14, 0.11, 1.0),
        (0.32, 0.26, 0.19, 1.0),
        roughness=0.42,
        bump_strength=0.32,
    )
    mat_moss = scene_kit.make_painterly_mat(
        "Mat_Ghat_Moss",
        (0.02, 0.05, 0.02, 1.0),
        (0.07, 0.14, 0.04, 1.0),
        (0.16, 0.24, 0.07, 1.0),
        roughness=0.85,
    )
    mat_tree = scene_kit.make_painterly_mat(
        "Mat_Distant_Banyan",
        (0.015, 0.02, 0.015, 1.0),
        (0.04, 0.05, 0.03, 1.0),
        (0.08, 0.09, 0.04, 1.0),
        roughness=0.88,
    )
    mat_curse = scene_kit.make_flat_mat("Mat_Dark_Curse", (0.005, 0.004, 0.008, 1.0), roughness=0.92)
    mat_omen_eye = scene_kit.make_emissive_mat("Mat_Curse_Spark", (0.95, 0.12, 0.06, 1.0), strength=10.0)
    mat_bokeh_orb = scene_kit.make_emissive_mat("Mat_Dusk_River_Firefly", (1.0, 0.68, 0.24, 1.0), strength=14.0)

    # Mirror-calm dusk river & foreground riverbank ghat
    bpy.ops.mesh.primitive_plane_add(size=240.0, location=(0.0, 20.0, -0.22))
    river = bpy.context.active_object
    river.name = "Dusk_River_Surface"
    scene_kit.link_to(river, col_env)
    river.data.materials.append(mat_water)

    _build_riverbank_ghat(mat_stone, mat_moss, col_env)

    # Foreground/side ritual props + distant Dwaraka & Vrindavan silhouettes for creamy 85mm bokeh
    scene_kit.import_mesh("Urli", "Ghat_Golden_Urli", loc=(-0.95, -0.35, 0.02), rot_deg=(0, 0, 20), target_height=0.45, ground=True, coll=col_env)
    scene_kit.import_mesh("SM_krk_conch", "Krishna_Conch", loc=(0.55, -0.55, 0.02), rot_deg=(12, -18, 40), target_height=0.22, ground=True, coll=col_env)
    for idx, (stem, bx, by, bh, rotz) in enumerate([
        ("SM_Vrindavan_banyan", -11.0, 24.0, 12.0, 25.0),
        ("SM_Vrindavan_banyan", 12.0, 26.0, 13.0, -35.0),
        ("SM_Dwaraka_palace_0", -22.0, 48.0, 18.0, 15.0),
        ("SM_Dwaraka_gold_shikhara_0", 16.0, 44.0, 16.0, -20.0),
    ]):
        scene_kit.import_mesh(
            stem,
            f"Distant_Riverbank_{idx:02d}",
            loc=(bx, by, -0.25),
            rot_deg=(0.0, 0.0, rotz),
            target_height=bh,
            ground=True,
            mat=mat_tree if "banyan" in stem.lower() else None,
            coll=col_env,
        )

    # Hero Krishna normalized to 1.80m facing -Y (camera is at y=-2.15 looking +Y)
    # Face/tilak/ear-ornaments sit around z = 1.48..1.60
    krishna = scene_kit.import_hero(
        "krishna",
        "Hero_Krishna_Portrait",
        loc=(0.0, 0.45, 0.0),
        rot_deg=(0.0, 0.0, 8.0),
        target_height=1.80,
        ground=True,
        coll=col_hero,
    )
    f_step = max(2, round(frames * 0.36))
    f_recoil = max(f_step + 2, round(frames * 0.56))
    hero_frame = max(f_recoil + 1, min(frames - 1, round(frames * 0.74)))

    if krishna is not None:
        # Calm walking cadence -> startled recoil -> subtle wide-eyed dread hold
        k_keys = [
            (1,                          (0.04, 0.48, 0.00), ( 2.0,  0.0, 14.0)),
            (round(frames * 0.18),       (0.02, 0.24, 0.02), ( 1.0,  1.5, 11.0)),
            (f_step,                     (0.00, 0.04, 0.00), ( 0.0, -1.0,  8.0)),
            (f_recoil,                   (-0.02, 0.14, 0.01), (-5.5,  0.0,  4.0)),
            (hero_frame,                 (-0.02, 0.13, 0.00), (-3.5,  0.0,  5.0)),
            (frames,                     (-0.02, 0.13, 0.00), (-3.0,  0.0,  6.0)),
        ]
        for f, pos, rot_d in k_keys:
            fc = max(1, min(frames, f))
            krishna.location = pos
            krishna.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
            krishna.keyframe_insert("location", frame=fc)
            krishna.keyframe_insert("rotation_euler", frame=fc)

    _build_creeping_curse_tendrils(mat_curse, mat_omen_eye, frames=frames, coll=col_fx)

    # Floating warm golden river fireflies/motes & dark ash wisps in background bokeh
    scene_kit.add_animated_particles(
        "Dusk_Bokeh_Mote",
        count=36,
        origin_box=((-3.5, 3.5), (3.0, 14.0), (0.6, 2.8)),
        vel_range=((-0.15, 0.15), (-0.1, 0.1), (0.08, 0.35)),
        radius=0.028,
        mat=mat_bokeh_orb,
        frames=frames,
        seed=270,
        coll=col_fx,
    )

    # Lighting: strong low rear sunset sun + blazing golden hair/ear-ornament rim lights + soft sky fill
    scene_kit.add_sun("Low_Sunset_Sun", rot_deg=(82.0, 6.0, 170.0), energy=4.2, color=(1.0, 0.58, 0.18), angle_deg=3.0, coll=col_lit)

    rim_l = scene_kit.add_area_light(
        "Golden_Rim_Left",
        loc=(-1.25, 1.75, 1.92),
        target=(0.0, 0.10, 1.54),
        energy=460.0,
        size=1.2,
        color=(1.0, 0.68, 0.18),
        coll=col_lit,
    )
    rim_l.visible_glossy = False

    rim_r = scene_kit.add_area_light(
        "Golden_Rim_Right",
        loc=(1.35, 1.65, 1.72),
        target=(0.0, 0.10, 1.50),
        energy=380.0,
        size=1.1,
        color=(1.0, 0.56, 0.14),
        coll=col_lit,
    )
    rim_r.visible_glossy = False

    sky_fill = scene_kit.add_area_light(
        "Soft_Dusk_Sky_Fill",
        loc=(-1.6, -2.6, 2.2),
        target=(0.0, 0.10, 1.52),
        energy=95.0,
        size=4.0,
        color=(0.56, 0.66, 1.0),
        coll=col_lit,
    )
    sky_fill.visible_glossy = False

    scene_kit.add_volumetric_box(
        "Dusk_River_Haze",
        loc=(0.0, 14.0, 3.5),
        scale=(44.0, 44.0, 10.0),
        density=0.0055,
        color=(0.98, 0.58, 0.30, 1.0),
        anisotropy=0.68,
        coll=col_fx,
    )

    # Locked intimate 85mm shallow-DOF close-up cutting across hair, ear-ornaments & tilak
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0027",
        loc_start=(0.14, -2.18, 1.55),
        loc_end=(0.12, -2.14, 1.54),
        target_start=(-0.01, 0.10, 1.53),
        target_end=(-0.02, 0.13, 1.52),
        lens_mm=85.0,
        frames=frames,
        roll_start_deg=-0.5,
        roll_end_deg=0.5,
        shake_amp=0.0,
        fstop=1.8,
        coll=col_lit,
    )

    return hero_frame
