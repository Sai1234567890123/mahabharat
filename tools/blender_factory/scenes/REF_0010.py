"""Bespoke scene module for REF-0010: Winged Garuda Aerial Climb, Translucent Feathers & Bird Swarm.

Matches REF-0010_Dflb6FNzBAf.jpg & manifest spec:
- F1: Clay viewport sculpt orbit showcasing folded wings & feathered limbs.
- F2: Final sunlit render banking upward through rose-gold sunset haze with translucent
  amber-orange wingtips while hundreds of birds swarm in layered cloud depth below.
- F3 (hero_frame): Rear symmetrical full-wingspan climb into the bright pale-peach cloud break.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_feather_sss_mat(frames: int, f_render_start: int) -> bpy.types.Material:
    """Feather shader transitioning from clay sculpt grey (F1) to backlit translucent amber-espresso (F2-F3)."""
    m = bpy.data.materials.new("Mat_Garuda_Feather_SSS")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Feather barb grain + warm translucent wingtip gradient along U
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 24.0
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    wing_ramp = nt.nodes.new("ShaderNodeValToRGB")
    wing_ramp.color_ramp.elements[0].position = 0.15
    wing_ramp.color_ramp.elements[0].color = (0.045, 0.022, 0.015, 1.0)  # deep espresso coverts
    wing_ramp.color_ramp.elements[1].position = 0.92
    wing_ramp.color_ramp.elements[1].color = (0.88, 0.34, 0.08, 1.0)     # translucent amber wingtips
    e_mid = wing_ramp.color_ramp.elements.new(0.62)
    e_mid.color = (0.24, 0.08, 0.035, 1.0)
    nt.links.new(sep.outputs["X"], wing_ramp.inputs["Fac"])

    # Animated Clay -> Lit shader transition across F1 -> F2
    clay_mix_val = nt.nodes.new("ShaderNodeValue")
    clay_mix_val.label = "Clay_To_Render_Factor"
    clay_mix_val.outputs[0].default_value = 0.0
    clay_mix_val.outputs[0].keyframe_insert("default_value", frame=1)
    clay_mix_val.outputs[0].default_value = 0.0
    clay_mix_val.outputs[0].keyframe_insert("default_value", frame=max(2, f_render_start - 1))
    clay_mix_val.outputs[0].default_value = 1.0
    clay_mix_val.outputs[0].keyframe_insert("default_value", frame=f_render_start)
    clay_mix_val.outputs[0].default_value = 1.0
    clay_mix_val.outputs[0].keyframe_insert("default_value", frame=frames)

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs[6].default_value = (0.42, 0.43, 0.45, 1.0)  # clean viewport clay grey
    nt.links.new(clay_mix_val.outputs[0], mix_col.inputs["Factor"])
    nt.links.new(wing_ramp.outputs["Color"], mix_col.inputs[7])
    nt.links.new(mix_col.outputs[2], bsdf.inputs["Base Color"])

    scene_kit._set_bsdf(bsdf, "Roughness", 0.56)
    scene_kit._set_bsdf(bsdf, "Subsurface Weight", 0.45)
    scene_kit._set_bsdf(bsdf, "Subsurface Scale", 0.18)

    # Rim translucency glow on wingtips during sunlit F2-F3
    mul_em = nt.nodes.new("ShaderNodeMath")
    mul_em.operation = "MULTIPLY"
    nt.links.new(sep.outputs["X"], mul_em.inputs[0])
    nt.links.new(clay_mix_val.outputs[0], mul_em.inputs[1])

    mul_str = nt.nodes.new("ShaderNodeMath")
    mul_str.operation = "MULTIPLY"
    mul_str.inputs[1].default_value = 0.95
    nt.links.new(mul_em.outputs["Value"], mul_str.inputs[0])

    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.42, 0.10, 1.0)
        nt.links.new(mul_str.outputs["Value"], bsdf.inputs["Emission Strength"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.24
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_layered_wing(
    side: int,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Build articulated two-joint feathered wing (inner arm + outer primary feather fan)."""
    shoulder = bpy.data.objects.new(f"Wing_Shoulder_{'L' if side < 0 else 'R'}", None)
    bpy.context.scene.collection.objects.link(shoulder)
    scene_kit.link_to(shoulder, coll)

    outer_hinge = bpy.data.objects.new(f"Wing_Outer_{'L' if side < 0 else 'R'}", None)
    bpy.context.scene.collection.objects.link(outer_hinge)
    scene_kit.link_to(outer_hinge, coll)
    outer_hinge.parent = shoulder
    outer_hinge.location = (side * 2.1, 0.0, 0.25)

    def _make_feather_fan(name: str, count: int, span_x: float, len_base: float, fan_spread: float, parent_obj):
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        for i in range(count):
            t = i / max(1, count - 1)
            fx = side * (t * span_x)
            flen = len_base * (0.72 + 0.55 * math.sin(t * math.pi * 0.85))
            fw = 0.24 - 0.06 * t
            yaw = side * (t * fan_spread)
            pitch = -0.08 * t
            z_step = 0.015 * (i % 3)

            # Single tapered feather card with U = 0..1 along feather length for SSS edge shader
            v0 = bm.verts.new((-fw * 0.5, 0.0, z_step))
            v1 = bm.verts.new(( fw * 0.5, 0.0, z_step))
            v2 = bm.verts.new(( fw * 0.35, -flen, z_step - 0.05))
            v3 = bm.verts.new((-fw * 0.35, -flen, z_step - 0.05))
            f = bm.faces.new((v0, v1, v2, v3))
            uvs = [(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)]
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv

            rot_m = Matrix.Translation((fx, 0.0, 0.0)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "X")
            bmesh.ops.transform(bm, matrix=rot_m, verts=[v0, v1, v2, v3])

        mesh = bpy.data.meshes.new(f"{name}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.data.materials.append(mat)
        obj.parent = parent_obj
        return obj

    # Inner secondary coverts + outer splayed primary pinions
    _make_feather_fan(f"Wing_InnerFeathers_{'L' if side < 0 else 'R'}", 14, 2.05, 1.75, 0.22, shoulder)
    _make_feather_fan(f"Wing_OuterPinions_{'L' if side < 0 else 'R'}", 18, 2.95, 2.45, 0.65, outer_hinge)
    return shoulder, outer_hinge


def _build_bird_flock(
    bird_mat: bpy.types.Material,
    frames: int,
    f_render_start: int,
    coll: bpy.types.Collection,
) -> None:
    """Create 160+ swirling bird boid silhouettes in layered cloud strata below Garuda."""
    bm = bmesh.new()
    # Sleek swept-wing bird silhouette
    v_nose = bm.verts.new((0.0, 0.32, 0.0))
    v_tail = bm.verts.new((0.0, -0.22, 0.0))
    v_lw = bm.verts.new((-0.42, -0.06, 0.10))
    v_rw = bm.verts.new((0.42, -0.06, 0.10))
    bm.faces.new((v_nose, v_lw, v_tail))
    bm.faces.new((v_nose, v_tail, v_rw))
    bird_mesh = bpy.data.meshes.new("Boid_Bird_Mesh")
    bm.to_mesh(bird_mesh)
    bm.free()
    bird_mesh.materials.append(bird_mat)

    rng = random.Random(1010)
    for i in range(165):
        b = bpy.data.objects.new(f"Sky_Bird_{i:03d}", bird_mesh)
        bpy.context.scene.collection.objects.link(b)
        scene_kit.link_to(b, coll)

        # Layered depth strata underneath the climbing winged hero
        layer_z = rng.uniform(-14.0, -1.5)
        ang0 = rng.uniform(-math.pi, math.pi)
        rad = rng.uniform(3.5, 22.0)
        p0 = Vector((rad * math.cos(ang0), rad * math.sin(ang0) + 6.0, layer_z))
        ang1 = ang0 + rng.uniform(0.35, 0.75)
        p1 = Vector((rad * math.cos(ang1), rad * math.sin(ang1) + 12.0, layer_z + rng.uniform(2.5, 5.5)))

        s = rng.uniform(0.32, 0.78)
        b.scale = (s, s, s)
        # Hide birds during F1 clay viewport sculpt, reveal for F2-F3 aerial swarm
        b.hide_render = False
        b.scale = (0.001, 0.001, 0.001)
        b.keyframe_insert("scale", frame=1)
        b.keyframe_insert("scale", frame=max(2, f_render_start - 1))
        b.scale = (s, s, s)
        b.keyframe_insert("scale", frame=f_render_start)

        tangent = (p1 - p0).normalized()
        b.rotation_euler = tangent.to_track_quat("Y", "Z").to_euler()
        b.location = p0
        b.keyframe_insert("location", frame=1)
        b.location = p1
        b.keyframe_insert("location", frame=frames)


def build(spec: dict, frames: int = 48) -> int:
    col_sky = scene_kit.make_collection("REF0010_Sky_Clouds")
    col_hero = scene_kit.make_collection("REF0010_Garuda_Rig")
    col_flock = scene_kit.make_collection("REF0010_Bird_Flock")
    col_lit = scene_kit.make_collection("REF0010_Lights_Cam")

    f_render_start = max(3, round(frames * 0.25))
    f_f3_start = max(f_render_start + 3, round(frames * 0.62))
    hero_frame = max(f_f3_start + 1, min(frames, round(frames * 0.76)))

    # Rose-gold sunset sky with bright pale peach cloud break zenith
    scene_kit.setup_world_sky(
        horizon_col=(0.88, 0.56, 0.48, 1.0),
        mid_col=(0.94, 0.72, 0.62, 1.0),
        zenith_col=(1.0, 0.88, 0.78, 1.0),
        strength=1.45,
        sun_dir=(0.0, 0.65, 0.76),
        sun_col=(1.0, 0.90, 0.76, 1.0),
        sun_glow_power=16.0,
    )

    feather_mat = _make_feather_sss_mat(frames=frames, f_render_start=f_render_start)
    bird_mat = scene_kit.make_flat_mat("Mat_Flock_Bird_Silhouette", (0.045, 0.025, 0.022, 1.0), roughness=0.85)

    # Winged Mythic Garuda Hero Root climbing skyward
    garuda_root = bpy.data.objects.new("Garuda_Flight_Root", None)
    bpy.context.scene.collection.objects.link(garuda_root)
    scene_kit.link_to(garuda_root, col_hero)

    hero_body = scene_kit.import_hero(
        "hanuman",
        "Garuda_Feathered_Body",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(-35.0, 0.0, 180.0),
        target_height=2.25,
        ground=False,
        mat=feather_mat,
        coll=col_hero,
    )
    if hero_body:
        hero_body.parent = garuda_root

    l_sh, l_out = _build_layered_wing(-1, feather_mat, col_hero)
    r_sh, r_out = _build_layered_wing(1, feather_mat, col_hero)
    for sh, side in ((l_sh, -1), (r_sh, 1)):
        sh.parent = garuda_root
        sh.location = (side * 0.25, 0.12, 0.52)

    # Keyframe wingbeat choreography: folded clay pose (F1) -> banking wingbeats (F2) -> wide symmetrical climb (F3)
    wing_keys = [
        (1,                    38.0, -52.0, -68.0),  # F1 folded sculpt pose
        (f_render_start - 1,   38.0, -52.0, -68.0),
        (f_render_start + 2,  -12.0,  28.0, -18.0),  # F2 banking upward sweep
        (round(frames * 0.42), 18.0, -24.0,  22.0),  # F2 powerful downstroke
        (round(frames * 0.55),-14.0,  22.0, -16.0),  # F2 upstroke
        (f_f3_start,            6.0, -10.0,  10.0),  # F3 full wingspan climb
        (hero_frame,            2.0,  -4.0,   6.0),  # F3 majestic spread crown
        (frames,               12.0, -16.0,  14.0),
    ]
    for f, y_flap, z_sweep, out_fold in wing_keys:
        fc = max(1, min(frames, f))
        for side, sh, out_j in ((-1, l_sh, l_out), (1, r_sh, r_out)):
            sh.rotation_euler = Euler((math.radians(10.0), math.radians(-side * y_flap), math.radians(side * z_sweep)), "XYZ")
            out_j.rotation_euler = Euler((0.0, math.radians(-side * out_fold * 0.45), math.radians(side * out_fold)), "XYZ")
            sh.keyframe_insert("rotation_euler", frame=fc)
            out_j.keyframe_insert("rotation_euler", frame=fc)

    # Garuda flight path: hovering for F1 orbit -> banking upward F2 -> soaring climb into cloud break F3
    flight_keys = [
        (1,                   (0.0, 0.0, 0.0),   (0.0,  0.0,  0.0)),
        (f_render_start - 1,  (0.0, 0.0, 0.0),   (0.0,  0.0,  0.0)),
        (f_render_start,      (0.0, 1.5, 1.8),   (22.0,-28.0, 14.0)),
        (round(frames * 0.48),(0.8, 5.0, 4.6),   (26.0,-18.0,  8.0)),
        (f_f3_start,          (0.0, 8.2, 7.6),   (32.0,  0.0,  0.0)),
        (frames,              (0.0, 13.5, 13.2), (34.0,  0.0,  0.0)),
    ]
    for f, pos, rot_d in flight_keys:
        fc = max(1, min(frames, f))
        garuda_root.location = pos
        garuda_root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
        garuda_root.keyframe_insert("location", frame=fc)
        garuda_root.keyframe_insert("rotation_euler", frame=fc)

    # Layered swirling bird flock below
    _build_bird_flock(bird_mat, frames=frames, f_render_start=f_render_start, coll=col_flock)

    # Volumetric rose-peach cloud strata separating bird layers
    for idx, (cx, cy, cz, sc) in enumerate([
        (0.0, 10.0, -6.0, (55.0, 55.0, 12.0)),
        (-14.0, 16.0, 5.0, (24.0, 26.0, 9.0)),
        ( 15.0, 16.0, 6.0, (24.0, 26.0, 9.0)),
    ]):
        scene_kit.add_volumetric_box(
            f"Rose_Cloud_Layer_{idx}",
            loc=(cx, cy, cz),
            scale=sc,
            density=0.012 if idx == 0 else 0.018,
            color=(0.98, 0.78, 0.72, 1.0),
            anisotropy=0.65,
            coll=col_sky,
        )

    # Lighting: studio orbit fill in F1 -> strong rose-gold sunset backlight in F2-F3
    sun = scene_kit.add_sun("Sunset_CloudBreak_Sun", rot_deg=(42.0, 0.0, 180.0), energy=6.5, color=(1.0, 0.78, 0.56), angle_deg=5.0, coll=col_lit)
    sun.data.energy = 2.2
    sun.data.keyframe_insert("energy", frame=1)
    sun.data.keyframe_insert("energy", frame=max(2, f_render_start - 1))
    sun.data.energy = 7.2
    sun.data.keyframe_insert("energy", frame=f_render_start)

    scene_kit.add_area_light(
        "Translucent_Wing_Rim",
        loc=(0.0, 18.0, 20.0),
        target=(0.0, 8.0, 7.5),
        energy=9000.0,
        size=12.0,
        color=(1.0, 0.68, 0.36),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Soft_Clay_Front_Fill",
        loc=(-4.5, -5.5, 2.5),
        target=(0.0, 0.0, 0.2),
        energy=450.0,
        size=6.0,
        color=(0.88, 0.90, 0.98),
        coll=col_lit,
    )

    # Camera: F1 clay inspect orbit -> F2 banking low aerial chase -> F3 rear symmetrical climb
    cam_data = bpy.data.cameras.new("Hero_Cam_REF0010")
    cam_data.clip_end = 600.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 4.0
    cam = bpy.data.objects.new("Hero_Cam_REF0010", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    cam_keys = [
        (1,                  Vector((-2.6, -3.2, 0.8)),  Vector((0.0, 0.0, 0.2)),  42.0, -4.0),
        (f_render_start - 1, Vector(( 2.4, -3.0, 0.9)),  Vector((0.0, 0.0, 0.2)),  42.0,  3.0),
        (f_render_start,     Vector((-4.2, -3.4, -0.8)), Vector((0.0, 1.8, 2.0)),  26.0, -8.0),
        (round(frames*0.50), Vector((-3.2,  0.4,  1.2)), Vector((0.6, 5.2, 4.8)),  26.0, -6.0),
        (f_f3_start,         Vector(( 0.0,  1.8,  2.8)), Vector((0.0, 8.6, 8.2)),  24.0,  0.0),
        (hero_frame,         Vector(( 0.0,  3.8,  4.8)), Vector((0.0, 10.6, 10.4)),24.0,  0.0),
        (frames,             Vector(( 0.0,  6.2,  7.4)), Vector((0.0, 13.8, 13.8)),24.0,  0.0),
    ]
    for f, pos, tgt, lens_mm, roll_d in cam_keys:
        fc = max(1, min(frames, f))
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_d), 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=fc)
        cam.keyframe_insert("rotation_euler", frame=fc)
        cam_data.lens = lens_mm
        cam_data.dof.focus_distance = max(1.0, (tgt - pos).length)
        cam_data.keyframe_insert("lens", frame=fc)
        cam_data.dof.keyframe_insert("focus_distance", frame=fc)

    if cam.animation_data and cam.animation_data.action:
        act = cam.animation_data.action
        fcurves = list(getattr(act, "fcurves", []))
        for layer in getattr(act, "layers", []):
            for strip in getattr(layer, "strips", []):
                for bag in getattr(strip, "channelbags", []):
                    fcurves.extend(getattr(bag, "fcurves", []))
        for fc_curve in fcurves:
            for kp in fc_curve.keyframe_points:
                if int(round(kp.co[0])) in (f_render_start - 1, round(frames * 0.50)):
                    kp.interpolation = "CONSTANT"

    return hero_frame
