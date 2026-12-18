"""Bespoke scene module for CON-0022: Divyastra Radial God-Ray Detonation (S6E14 / EP01).

Matches REF-0008_DdTgmcXhVrp.jpg & manifest spec:
- Locked wide battlefield sky impact cut as a golden Brahmastra/Indrastra arrow
  detonates inside dark swirling black illusion clouds, throwing crisp 360-degree
  radial golden god-rays past silhouetted warriors and shattered chariot wreckage.
- Real assets: `arjuna`, `krishna`, `karna`, `BowArrow`, `SM_krk_arjuna_chariot`,
  `SM_krk_chariot_wreck`, `SM_krk_pandava_archer`, `SM_krk_kaurava_soldier`,
  `SM_krk_conch`, `SM_Dwaraka_gold_shikhara_0`.
- Radial light rig: blinding central point light surge + volumetric storm fog +
  perforated black illusion cloud ring + expanding radial god-ray starburst &
  golden shockwave rings.
- Wide 21mm camera with targeted brief recoil tremor at the moment of impact.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_godray_blade_mat(name: str = "Mat_Divyastra_GodRay") -> bpy.types.Material:
    """Translucent additive golden god-ray blade material fading along length."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.80, 0.32, 1.0)
    em.inputs["Strength"].default_value = 9.5

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    # Generated Z runs 0 (tip/outer) .. 1 (center) or vice versa depending on cone
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.02, 0.02, 0.02, 1.0)
    ramp.color_ramp.elements[1].position = 0.88
    ramp.color_ramp.elements[1].color = (0.48, 0.48, 0.48, 1.0)
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])

    nt.links.new(ramp.outputs["Color"], mix_sh.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(em.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _build_illusion_storm_clouds(
    center: tuple[float, float, float],
    cloud_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build dark swirling black illusion storm clouds with radial gaps around detonation core."""
    root = bpy.data.objects.new("Illusion_Storm_Clouds", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = center

    rng = random.Random(808)
    # Two concentric swirling rings of dark displaced cloud banks framing the starburst
    for ring_idx, (count, r_min, r_max, s_mul) in enumerate([
        (16, 4.8, 8.8, 1.0),
        (20, 10.5, 19.0, 1.55),
    ]):
        for i in range(count):
            ang = (math.tau * i) / count + rng.uniform(-0.12, 0.12)
            rad = rng.uniform(r_min, r_max)
            px = math.cos(ang) * rad
            py = rng.uniform(-2.8, 3.8) + ring_idx * 2.2
            pz = math.sin(ang) * rad * 0.65
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2,
                radius=rng.uniform(1.8, 3.4) * s_mul,
                location=(px, py, pz),
            )
            cld = bpy.context.active_object
            cld.name = f"IllusionCloud_R{ring_idx}_{i:02d}"
            cld.scale = (rng.uniform(1.2, 1.9), rng.uniform(0.65, 1.1), rng.uniform(0.7, 1.3))
            bpy.ops.object.shade_smooth()

            bm = bmesh.new()
            bm.from_mesh(cld.data)
            ox, oy = rng.uniform(0, 40), rng.uniform(0, 40)
            for v in bm.verts:
                n = 1.0 + 0.30 * math.sin((v.co.x + ox) * 1.1) * math.cos((v.co.z + oy) * 1.1)
                v.co *= n
            bm.normal_update()
            bm.to_mesh(cld.data)
            bm.free()

            cld.data.materials.append(cloud_mat)
            scene_kit.link_to(cld, coll)
            cld.parent = root

    return root


def _build_radial_godray_rig(
    center: tuple[float, float, float],
    frames: int,
    core_mat: bpy.types.Material,
    ray_mat: bpy.types.Material,
    ring_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Build blazing central Divyastra core, 26 radial starburst rays, and shockwave rings."""
    rig = bpy.data.objects.new("Divyastra_Radial_LightRig", None)
    bpy.context.scene.collection.objects.link(rig)
    scene_kit.link_to(rig, coll)
    rig.location = center

    # Blinding white-gold plasma core sphere
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.35)
    core = bpy.context.active_object
    core.name = "Divyastra_Core_Sphere"
    core.data.materials.append(core_mat)
    scene_kit.link_to(core, coll)
    core.parent = rig

    # 26 crisp radial god-ray cones fanning outward in 360 degrees
    rng = random.Random(2208)
    for i in range(26):
        ang = (math.tau * i) / 26.0 + rng.uniform(-0.04, 0.04)
        tilt_y = rng.uniform(-16.0, 14.0)
        ray_len = rng.uniform(16.0, 28.0)
        bpy.ops.mesh.primitive_cone_add(
            vertices=10,
            radius1=rng.uniform(0.55, 1.35),
            radius2=0.06,
            depth=ray_len,
            location=(0.0, 0.0, 0.0),
        )
        ray = bpy.context.active_object
        ray.name = f"Divyastra_GodRay_{i:02d}"
        # Shift geometry so tip starts at core and flares outward
        for v in ray.data.vertices:
            v.co.z -= ray_len * 0.5
        ray.rotation_euler = Euler((math.radians(90.0 + tilt_y), 0.0, ang), "XYZ")
        ray.data.materials.append(ray_mat)
        scene_kit.link_to(ray, coll)
        ray.parent = rig

    # Concentric expanding golden shockwave torus rings
    rings: list[bpy.types.Object] = []
    for idx, (r_maj, r_min) in enumerate([(2.2, 0.14), (3.4, 0.08)]):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r_maj,
            minor_radius=r_min,
            major_segments=48,
            minor_segments=10,
            rotation=(math.radians(90.0), 0.0, 0.0),
        )
        rg = bpy.context.active_object
        rg.name = f"Divyastra_Shockwave_Ring_{idx}"
        rg.data.materials.append(ring_mat)
        scene_kit.link_to(rg, coll)
        rg.parent = rig
        rings.append(rg)

    # Blinding center POINT light surging at impact
    pt = scene_kit.add_point_light(
        "Divyastra_Center_PointLight",
        loc=(center[0], center[1] - 1.2, center[2]),
        energy=1200.0,
        color=(1.0, 0.80, 0.36),
        radius=1.5,
        coll=coll,
    )

    f_impact = max(2, round(frames * 0.33))
    f_peak = max(f_impact + 2, round(frames * 0.52))

    # Animate starburst growth & shockwave ring expansion
    for fc, sc_val, p_energy in [
        (1,      0.04,  800.0),
        (f_impact - 1, 0.08, 2500.0),
        (f_impact + 2, 0.72, 160000.0),
        (f_peak, 1.15,  240000.0),
        (frames, 0.96,  140000.0),
    ]:
        fc_c = max(1, min(frames, fc))
        rig.scale = (sc_val, sc_val, sc_val)
        rig.keyframe_insert("scale", frame=fc_c)
        pt.data.energy = p_energy
        pt.data.keyframe_insert("energy", frame=fc_c)

    for idx, rg in enumerate(rings):
        rg.scale = (0.1, 0.1, 0.1)
        rg.keyframe_insert("scale", frame=max(1, f_impact - 1))
        rg.scale = (2.8 + idx * 1.4, 2.8 + idx * 1.4, 2.8 + idx * 1.4)
        rg.keyframe_insert("scale", frame=frames)

    return rig, pt


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0022_StormSky")
    col_army = scene_kit.make_collection("CON0022_Silhouettes")
    col_vfx = scene_kit.make_collection("CON0022_RadialDetonation")
    col_lit = scene_kit.make_collection("CON0022_Lights")

    # Apocalyptic storm slate-charcoal sky with warm amber detonation glow center
    scene_kit.setup_world_sky(
        horizon_col=(0.06, 0.055, 0.06, 1.0),
        mid_col=(0.025, 0.030, 0.045, 1.0),
        zenith_col=(0.008, 0.012, 0.022, 1.0),
        strength=0.45,
        sun_dir=(0.0, 0.92, 0.38),
        sun_col=(1.0, 0.78, 0.34, 1.0),
        sun_glow_power=32.0,
    )

    mat_earth = scene_kit.make_painterly_mat(
        "Mat_Apocalyptic_Earth",
        (0.015, 0.012, 0.010, 1.0),
        (0.045, 0.036, 0.028, 1.0),
        (0.11, 0.085, 0.06, 1.0),
        roughness=0.92,
        bump_strength=0.42,
        noise_scale=7.0,
    )
    mat_cloud_black = scene_kit.make_painterly_mat(
        "Mat_Black_Illusion_Cloud",
        (0.004, 0.005, 0.008, 1.0),
        (0.016, 0.018, 0.026, 1.0),
        (0.065, 0.052, 0.042, 1.0),
        roughness=0.96,
        bump_strength=0.45,
        noise_scale=2.8,
    )
    mat_silhouette = scene_kit.make_painterly_mat(
        "Mat_Warrior_Silhouette",
        (0.012, 0.012, 0.016, 1.0),
        (0.04, 0.038, 0.045, 1.0),
        (0.18, 0.14, 0.10, 1.0),
        roughness=0.52,
        metallic=0.35,
    )
    mat_core = scene_kit.make_emissive_mat("Mat_Divyastra_Core", (1.0, 0.94, 0.72, 1.0), strength=28.0)
    mat_ray = _make_godray_blade_mat("Mat_Divyastra_GodRay")
    mat_ring = scene_kit.make_emissive_mat("Mat_Divyastra_ShockRing", (1.0, 0.72, 0.24, 1.0), strength=14.0)
    mat_spark = scene_kit.make_emissive_mat("Mat_Divyastra_Sparks", (1.0, 0.76, 0.28, 1.0), strength=16.0)

    # Battlefield terrain & distant temple/chariot silhouettes
    scene_kit.add_terrain("Kurukshetra_ImpactRidge", size=240.0, subdivisions=72, hill_amp=2.2, seed=22, mat=mat_earth, coll=col_env)
    scene_kit.import_mesh("SM_krk_chariot_wreck", "Wrecked_Chariot_L", loc=(-5.8, 3.2, 0.0), rot_deg=(4, 12, -32), target_height=2.6, mat=mat_silhouette, coll=col_army)
    scene_kit.import_mesh("SM_krk_arjuna_chariot", "Sil_Chariot_R", loc=(7.5, 8.5, 0.0), rot_deg=(0, 0, 155), target_height=5.6, mat=mat_silhouette, coll=col_army)
    scene_kit.import_mesh("SM_Dwaraka_gold_shikhara_0", "Distant_Shikhara_L", loc=(-16.0, 26.0, 0.0), rot_deg=(0, 0, 15), target_height=11.0, mat=mat_silhouette, coll=col_env)
    scene_kit.import_mesh("SM_krk_conch", "Fore_Conch_Relic", loc=(-2.2, -4.4, 0.1), rot_deg=(12, -25, 40), target_height=0.45, mat=mat_silhouette, coll=col_army)

    # Foreground & Midground Silhouetted Warriors braced against the sky detonation
    arjuna = scene_kit.import_hero("arjuna", "Hero_Arjuna_Defiance", loc=(-1.85, -2.4, 0.0), rot_deg=(0, 0, 165), target_height=1.92, mat=mat_silhouette, coll=col_army)
    krishna = scene_kit.import_hero("krishna", "Hero_Krishna_Witness", loc=(-3.25, -1.6, 0.0), rot_deg=(0, 0, -156), target_height=1.84, mat=mat_silhouette, coll=col_army)
    karna = scene_kit.import_hero("karna_fulldraw", "Hero_Karna_Horizon", loc=(2.6, 1.8, 0.0), rot_deg=(0, 0, 162), target_height=1.94, mat=mat_silhouette, coll=col_army)

    for idx, (stem, sx, sy, yaw) in enumerate([
        ("SM_krk_pandava_archer", -5.2, 2.5, 12),
        ("SM_krk_pandava_archer", 4.6, 4.8, -14),
        ("SM_krk_kaurava_soldier", -7.8, 6.2, 18),
        ("SM_krk_kaurava_soldier", 6.8, 7.2, -22),
    ]):
        scene_kit.import_mesh(stem, f"Warrior_Sil_{idx}", loc=(sx, sy, 0.0), rot_deg=(0, 0, yaw), target_height=1.85, mat=mat_silhouette, coll=col_army)

    # Golden Divyastra arrow streaking into the cloud vortex before detonation
    det_center = (0.0, 24.0, 11.2)
    astra = scene_kit.import_mesh("BowArrow", "Divyastra_Arrow", loc=(-1.4, -1.2, 1.8), rot_deg=(-36, 0, 8), target_size=1.4, ground=False, mat=mat_core, coll=col_vfx)
    f_impact = max(2, round(frames * 0.33))
    if astra:
        scene_kit.key_transform(astra, 1, f_impact, loc_start=(-1.4, -1.2, 1.8), loc_end=det_center, rot_start_deg=(-36, 0, 8), rot_end_deg=(-36, 0, 8))
    scene_kit.add_energy_trail("Divyastra_Streak_Trail", p0=(-1.4, -1.2, 1.8), p1=det_center, arc_lift=0.65, radius=0.045, mat=mat_ring, coll=col_vfx)

    # Swirling Black Illusion Cloud Ring + Radial God-Ray Light Rig
    cloud_ring = _build_illusion_storm_clouds(det_center, mat_cloud_black, col_env)
    scene_kit.key_transform(cloud_ring, 1, frames, rot_start_deg=(0, 0, 0), rot_end_deg=(0, 14.0, 0))
    _build_radial_godray_rig(det_center, frames, mat_core, mat_ray, mat_ring, col_vfx)

    # Volumetric storm fog & outward blast embers
    scene_kit.add_volumetric_box(
        "Storm_GodRay_Fog",
        loc=(0.0, 12.0, 8.5),
        scale=(48.0, 44.0, 26.0),
        density=0.016,
        color=(0.76, 0.64, 0.42, 1.0),
        anisotropy=0.72,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Detonation_Sparks",
        count=72,
        origin_box=((-4.5, 4.5), (16.0, 26.0), (6.0, 16.0)),
        vel_range=((-5.5, 5.5), (-7.0, 2.0), (-3.5, 4.5)),
        radius=0.048,
        mat=mat_spark,
        frames=frames,
        seed=808,
        streak_scale=(0.25, 0.25, 3.2),
        coll=col_vfx,
    )

    # Subtle cold desaturated rim on warrior silhouettes from storm horizon
    scene_kit.add_area_light("Storm_Slate_Fill", loc=(-8.0, -6.0, 4.5), target=(0.0, 1.0, 1.2), energy=220.0, size=8.0, color=(0.42, 0.56, 0.80), coll=col_lit)

    # Wide static 21mm impact cut with brief recoil tremor during detonation (f_impact..f_impact+10)
    cam_data = bpy.data.cameras.new("Hero_Cam_CON0022")
    cam_data.lens = 21.0
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 4.5
    cam = bpy.data.objects.new("Hero_Cam_CON0022", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    base_pos = Vector((0.0, -9.2, 1.25))
    base_tgt = Vector((0.0, 14.0, 7.6))
    cam_data.dof.focus_distance = (base_tgt - base_pos).length * 0.65

    rng = random.Random(22)
    for f in range(1, frames + 1):
        recoil = 0.0
        if f_impact <= f <= f_impact + 10:
            decay = 1.0 - (f - f_impact) / 10.0
            recoil = 0.14 * decay
        pos = base_pos + Vector((rng.uniform(-recoil, recoil), rng.uniform(-recoil * 1.5, recoil * 0.5), rng.uniform(-recoil, recoil)))
        cam.location = pos
        rot = (base_tgt - pos).to_track_quat("-Z", "Y").to_euler()
        roll_deg = rng.uniform(-recoil * 14.0, recoil * 14.0)
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_deg), 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

    # Hero frame at full starburst god-ray detonation climax
    return max(1, round(frames * 0.52))
