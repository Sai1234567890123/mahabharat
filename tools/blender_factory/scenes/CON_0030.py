"""Bespoke scene module for CON-0030: Avian Wing-Feather SSS Shader Standard.

Matches CON-0030 spec & REF-0010_Dflb6FNzBAf.jpg:
- Overlapping primary, secondary, and covert feather card kit with cambered vanes,
  central rachis ridges, and clean UVs built via BMesh.
- Thin-sheet subsurface scattering + Translucent BSDF lookdev shader allowing
  rose-gold sunset sky backlighting to illuminate translucent amber feather edges.
- Rhythmic wingbeats above swirling bird boid swarm trails and cloud-piercing
  Kurukshetra stone pillars (`selvF_tier_2`).
- Turntable & aerial rim lighting validation camera arc.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_thin_sheet_feather_sss_mat(name: str = "Mat_Feather_ThinSheet_SSS") -> bpy.types.Material:
    """Thin-sheet SSS + Translucent BSDF shader for backlit primary wing feathers."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    trans = nt.nodes.new("ShaderNodeBsdfTranslucent")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Barb striation bump along feather vane
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 32.0
    wave.inputs["Distortion"].default_value = 3.5
    nt.links.new(tc.outputs["UV"], wave.inputs["Vector"])

    # Color gradient from espresso quill base (V=0) to rich amber-peach vane tip (V=1)
    col_ramp = nt.nodes.new("ShaderNodeValToRGB")
    col_ramp.color_ramp.elements[0].position = 0.10
    col_ramp.color_ramp.elements[0].color = (0.045, 0.020, 0.014, 1.0)
    col_ramp.color_ramp.elements[1].position = 0.94
    col_ramp.color_ramp.elements[1].color = (0.86, 0.38, 0.12, 1.0)
    mid = col_ramp.color_ramp.elements.new(0.58)
    mid.color = (0.24, 0.085, 0.032, 1.0)
    nt.links.new(sep.outputs["Y"], col_ramp.inputs["Fac"])

    nt.links.new(col_ramp.outputs["Color"], bsdf.inputs["Base Color"])
    scene_kit._set_bsdf(bsdf, "Roughness", 0.44)
    scene_kit._set_bsdf(bsdf, "Subsurface Weight", 0.72)
    scene_kit._set_bsdf(bsdf, "Subsurface Scale", 0.24)
    scene_kit._set_bsdf(bsdf, "Specular IOR Level", 0.42)

    # Translucent BSDF tinted warm rose-gold/amber for backlit thin feather rims
    trans_ramp = nt.nodes.new("ShaderNodeValToRGB")
    trans_ramp.color_ramp.elements[0].position = 0.25
    trans_ramp.color_ramp.elements[0].color = (0.48, 0.14, 0.04, 1.0)
    trans_ramp.color_ramp.elements[1].position = 0.95
    trans_ramp.color_ramp.elements[1].color = (1.0, 0.62, 0.28, 1.0)
    nt.links.new(sep.outputs["Y"], trans_ramp.inputs["Fac"])
    nt.links.new(trans_ramp.outputs["Color"], trans.inputs["Color"])

    # Thin-sheet translucency increases toward feather tips (V -> 1)
    t_fac = nt.nodes.new("ShaderNodeMapRange")
    t_fac.inputs["From Min"].default_value = 0.15
    t_fac.inputs["From Max"].default_value = 1.0
    t_fac.inputs["To Min"].default_value = 0.14
    t_fac.inputs["To Max"].default_value = 0.52
    nt.links.new(sep.outputs["Y"], t_fac.inputs["Value"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22
    nt.links.new(wave.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bmp.outputs["Normal"], trans.inputs["Normal"])

    nt.links.new(t_fac.outputs["Result"], mix_sh.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _build_feather_card_layer(
    name: str,
    side: int,
    count: int,
    span_x: float,
    length_base: float,
    width_base: float,
    fan_spread_rad: float,
    z_offset: float,
    mat: bpy.types.Material,
    parent_obj: bpy.types.Object,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build cambered overlapping feather cards with central rachis ridge and clean UVs."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    rows = 5
    cols = 4
    for i in range(count):
        t = i / max(1, count - 1)
        fx = side * (t * span_x)
        flen = length_base * (0.70 + 0.45 * math.sin(t * math.pi * 0.88))
        fw = width_base * (1.0 - 0.25 * t)
        yaw = side * (t * fan_spread_rad)
        pitch = -0.09 * t
        z_overlap = z_offset + 0.012 * (i % 3)

        rot_m = Matrix.Translation((fx, 0.0, z_overlap)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "X")

        grid_verts: list[list[bmesh.types.BMVert]] = []
        for r in range(rows + 1):
            v_param = r / rows
            # Aerodynamic feather silhouette taper toward tip
            taper = math.sin(max(0.08, v_param) * math.pi * 0.85) * (1.0 - 0.38 * (v_param ** 2))
            y_pos = -v_param * flen
            camber_z = 0.06 * math.sin(v_param * math.pi)
            row_v = []
            for c in range(cols + 1):
                u_param = c / cols
                x_local = (u_param - 0.5) * fw * max(0.22, taper)
                # Slight rachis ridge along center u=0.5
                ridge = 0.014 * (1.0 - abs(u_param - 0.5) * 2.0) * (1.0 - v_param * 0.7)
                pt = rot_m @ Vector((x_local, y_pos, camber_z + ridge))
                row_v.append(bm.verts.new(pt))
            grid_verts.append(row_v)

        for r in range(rows):
            for c in range(cols):
                v00 = grid_verts[r][c]
                v10 = grid_verts[r][c + 1]
                v11 = grid_verts[r + 1][c + 1]
                v01 = grid_verts[r + 1][c]
                f = bm.faces.new((v00, v10, v11, v01))
                uvs = [
                    (c / cols, r / rows),
                    ((c + 1) / cols, r / rows),
                    ((c + 1) / cols, (r + 1) / rows),
                    (c / cols, (r + 1) / rows),
                ]
                for loop, uv in zip(f.loops, uvs):
                    loop[uv_layer].uv = uv

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.data.materials.append(mat)
    obj.parent = parent_obj
    return obj


def _build_articulated_avian_wing(
    side: int,
    mat: bpy.types.Material,
    parent_body: bpy.types.Object,
    coll: bpy.types.Collection,
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Assemble 3-tier articulated wing (coverts, secondaries, primary pinions)."""
    tag = "L" if side < 0 else "R"
    shoulder = bpy.data.objects.new(f"Garuda_Shoulder_{tag}", None)
    bpy.context.scene.collection.objects.link(shoulder)
    scene_kit.link_to(shoulder, coll)
    shoulder.parent = parent_body
    shoulder.location = (side * 0.38, 0.15, 0.25)

    wrist = bpy.data.objects.new(f"Garuda_Wrist_{tag}", None)
    bpy.context.scene.collection.objects.link(wrist)
    scene_kit.link_to(wrist, coll)
    wrist.parent = shoulder
    wrist.location = (side * 2.15, -0.08, 0.18)

    _build_feather_card_layer(f"Wing_Coverts_{tag}", side, 12, 2.0, 1.05, 0.28, 0.18, 0.06, mat, shoulder, coll)
    _build_feather_card_layer(f"Wing_Secondaries_{tag}", side, 14, 2.1, 1.85, 0.27, 0.24, 0.0, mat, shoulder, coll)
    _build_feather_card_layer(f"Wing_Primaries_{tag}", side, 16, 3.15, 2.55, 0.25, 0.68, -0.02, mat, wrist, coll)
    return shoulder, wrist


def _build_boid_swarm(
    bird_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Create 150 swirling bird silhouettes in layered cloud haze below the wingspan."""
    bm = bmesh.new()
    v_n = bm.verts.new((0.0, 0.34, 0.0))
    v_t = bm.verts.new((0.0, -0.22, 0.0))
    v_l = bm.verts.new((-0.46, -0.05, 0.11))
    v_r = bm.verts.new((0.46, -0.05, 0.11))
    bm.faces.new((v_n, v_l, v_t))
    bm.faces.new((v_n, v_t, v_r))
    mesh = bpy.data.meshes.new("CON0030_BoidBird_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(bird_mat)

    rng = random.Random(3001)
    for i in range(150):
        b = bpy.data.objects.new(f"Boid_Bird_{i:03d}", mesh)
        bpy.context.scene.collection.objects.link(b)
        scene_kit.link_to(b, coll)

        z_layer = rng.uniform(-16.0, -3.5)
        ang0 = rng.uniform(-math.pi, math.pi)
        rad = rng.uniform(4.5, 26.0)
        p0 = Vector((rad * math.cos(ang0), rad * math.sin(ang0) + 12.0, z_layer))
        ang1 = ang0 + rng.uniform(0.35, 0.85)
        p1 = Vector((rad * math.cos(ang1), rad * math.sin(ang1) + 18.0, z_layer + rng.uniform(1.8, 4.5)))

        s = rng.uniform(0.35, 0.82)
        b.scale = (s, s, s)
        b.rotation_euler = (p1 - p0).normalized().to_track_quat("Y", "Z").to_euler()
        b.location = p0
        b.keyframe_insert("location", frame=1)
        b.location = p1
        b.keyframe_insert("location", frame=frames)


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0030_Sky_Pillars")
    col_wing = scene_kit.make_collection("CON0030_Feather_Lookdev")
    col_flock = scene_kit.make_collection("CON0030_Boid_Swarm")
    col_lit = scene_kit.make_collection("CON0030_Lights_Cam")

    # Rose-gold sunset sky backlighting translucent feather edges
    scene_kit.setup_world_sky(
        horizon_col=(0.98, 0.62, 0.42, 1.0),
        mid_col=(0.76, 0.44, 0.48, 1.0),
        zenith_col=(0.24, 0.28, 0.46, 1.0),
        strength=1.65,
        sun_dir=(0.15, 0.94, 0.24),
        sun_col=(1.0, 0.86, 0.68, 1.0),
        sun_glow_power=26.0,
    )

    mat_feather_sss = _make_thin_sheet_feather_sss_mat()
    mat_bird_dark = scene_kit.make_painterly_mat(
        "Mat_Swarm_Silhouette",
        (0.05, 0.025, 0.03, 1.0),
        (0.14, 0.07, 0.06, 1.0),
        (0.28, 0.14, 0.10, 1.0),
        roughness=0.72,
    )
    mat_pillar = scene_kit.make_painterly_mat(
        "Mat_Cloud_Pillar_Stone",
        (0.08, 0.05, 0.06, 1.0),
        (0.26, 0.16, 0.16, 1.0),
        (0.54, 0.36, 0.28, 1.0),
        roughness=0.78,
        bump_strength=0.32,
    )
    mat_cloud = scene_kit.make_painterly_mat(
        "Mat_RoseGold_CloudBank",
        (0.45, 0.24, 0.26, 1.0),
        (0.84, 0.56, 0.44, 1.0),
        (1.0, 0.86, 0.74, 1.0),
        roughness=0.95,
        emission_col=(0.95, 0.55, 0.36, 1.0),
        emission_strength=0.35,
    )

    # Distant cloud-piercing temple pillars (`selvF_tier_2`) & sunlit cloud strata far below
    for idx, (px, py, pz, h) in enumerate(((-14.0, 22.0, -24.0, 18.0), (16.0, 28.0, -26.0, 20.0), (2.0, 42.0, -25.0, 22.0))):
        scene_kit.import_mesh("selvF_tier_2", f"Cloud_Pillar_{idx}", loc=(px, py, pz), rot_deg=(0, 0, idx * 35.0), target_height=h, mat=mat_pillar, coll=col_env)

    rng = random.Random(303)
    for idx in range(14):
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=2,
            radius=rng.uniform(4.5, 9.5),
            location=(rng.uniform(-28.0, 28.0), rng.uniform(6.0, 48.0), rng.uniform(-22.0, -10.0)),
        )
        cl = bpy.context.active_object
        cl.name = f"Cloud_Stratum_{idx:02d}"
        cl.scale = (1.9, 1.4, 0.35)
        cl.data.materials.append(mat_cloud)
        scene_kit.link_to(cl, col_env)

    # Soaring Garuda Hero Torso + Tail Fan + Articulated Wing-Feather SSS Kit
    garuda_root = bpy.data.objects.new("Garuda_Flight_Root", None)
    bpy.context.scene.collection.objects.link(garuda_root)
    scene_kit.link_to(garuda_root, col_wing)

    hero_body = scene_kit.import_hero(
        "hanuman",
        "Garuda_Avian_Torso",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(-72.0, 0.0, 180.0),
        target_height=1.95,
        ground=False,
        mat=mat_bird_dark,
        coll=col_wing,
    )
    if hero_body:
        hero_body.parent = garuda_root

    # Tail feather fan anchored to lower torso
    _build_feather_card_layer("Garuda_Tail_Fan", 1, 9, 0.55, 1.55, 0.24, 0.55, -0.15, mat_feather_sss, garuda_root, col_wing)

    sh_l, wr_l = _build_articulated_avian_wing(-1, mat_feather_sss, garuda_root, col_wing)
    sh_r, wr_r = _build_articulated_avian_wing(1, mat_feather_sss, garuda_root, col_wing)

    # Powerful rhythmic wingbeat cycle + gentle soaring climb
    steps = max(4, frames // 3)
    for i in range(steps + 1):
        t = i / steps
        f = 1 + round(t * (frames - 1))
        phase = t * math.tau * 2.2
        flap = 28.0 * math.sin(phase)
        wrist_lag = 18.0 * math.sin(phase - 0.65)
        garuda_root.location = (0.0, t * 6.5, 0.5 + 1.8 * t + 0.25 * math.cos(phase))
        garuda_root.rotation_euler = Euler((math.radians(8.0 + 4.0 * math.sin(phase)), math.radians(6.0 * math.sin(t * math.pi)), 0.0), "XYZ")
        garuda_root.keyframe_insert("location", frame=f)
        garuda_root.keyframe_insert("rotation_euler", frame=f)

        sh_l.rotation_euler = Euler((0.0, math.radians(-flap), math.radians(-8.0)), "XYZ")
        sh_r.rotation_euler = Euler((0.0, math.radians(flap), math.radians(8.0)), "XYZ")
        wr_l.rotation_euler = Euler((0.0, math.radians(-wrist_lag), math.radians(-6.0)), "XYZ")
        wr_r.rotation_euler = Euler((0.0, math.radians(wrist_lag), math.radians(6.0)), "XYZ")
        for jnt in (sh_l, sh_r, wr_l, wr_r):
            jnt.keyframe_insert("rotation_euler", frame=f)

    # Swirling organic boid swarm trails below
    _build_boid_swarm(mat_bird_dark, frames=frames, coll=col_flock)

    # Rose-gold sunset backlight driving thin-sheet SSS + soft aerial fill
    scene_kit.add_sun("RoseGold_Backlight_Sun", rot_deg=(76.0, 10.0, 172.0), energy=8.5, color=(1.0, 0.72, 0.45), angle_deg=3.5, coll=col_lit)
    scene_kit.add_area_light("Aerial_Rim_Key", loc=(2.5, 8.5, 3.8), target=(0.0, 2.0, 1.2), energy=2200.0, size=6.0, color=(1.0, 0.64, 0.34), coll=col_lit)
    scene_kit.add_area_light("Cool_Sky_Bounce", loc=(-5.0, -4.0, -3.5), target=(0.0, 2.0, 1.0), energy=420.0, size=8.0, color=(0.56, 0.62, 0.88), coll=col_lit)

    # Soft hazy atmospheric scatter separating flock strata
    scene_kit.add_volumetric_box(
        "RoseGold_Aerial_Haze",
        loc=(0.0, 14.0, -6.0),
        scale=(64.0, 72.0, 32.0),
        density=0.0085,
        color=(0.98, 0.70, 0.56, 1.0),
        anisotropy=0.72,
        coll=col_env,
    )

    # Turntable & aerial rim lighting validation camera sweeping past overlapping primary feathers
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0030",
        loc_start=(-4.6, -4.8, 0.35),
        loc_end=(1.8, 0.8, 1.25),
        target_start=(-0.6, 1.2, 0.9),
        target_end=(0.4, 6.2, 2.1),
        lens_mm=42.0,
        frames=frames,
        roll_start_deg=-4.0,
        roll_end_deg=3.0,
        fstop=3.2,
        coll=col_lit,
    )

    return max(1, round(frames * 0.56))
