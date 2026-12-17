"""Bespoke scene module for REF-0024: Neon-Green Lightning Cards & Crouched Hero VFX Breakdown.

Matches REF-0024_Dfn-cXuxtpd.jpg & manifest spec:
- F1 (frames 1..18, hero_frame=12): Low-angle dynamic diagonal shot behind/beside crouched hero
  (`arjuna_bare` + `SM_krk_great_bow`) firing bright neon-green lightning bolts via angled
  VFX quad cards diagonally upward past navy-grey storm mist, snow drifts, and warm amber
  courtyard/street archways.
- F2 (frames 19..32): Pulled-back oblique breakdown camera revealing the layered angled flat
  quad planes ('Cards!!!') placed in Z-depth in front of the hero and camera, with keyframed
  card border outlines illuminating their spatial placement.
- F3 (frames 33..48): Tight low close-up brace on crouched hero's hands and snowy ground driven
  by looping animated alpha snow, spark, and hand-lightning planes plus a flickering green
  point light synced near the hero's weapon/hand for real armor & snow bounce illumination.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_snowy_street_mat(name: str = "Mat_Snowy_Navy_Street") -> bpy.types.Material:
    """Dark wet storm-slate stone street with patchy soft white snow accumulation."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns_snow = nt.nodes.new("ShaderNodeTexNoise")
    ns_snow.inputs["Scale"].default_value = 0.65
    ns_snow.inputs["Detail"].default_value = 6.0
    ns_snow.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns_snow.inputs["Vector"])

    ns_grit = nt.nodes.new("ShaderNodeTexNoise")
    ns_grit.inputs["Scale"].default_value = 12.0
    ns_grit.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns_grit.inputs["Vector"])

    # Snow mask ramp
    snow_mask = nt.nodes.new("ShaderNodeValToRGB")
    snow_mask.color_ramp.elements[0].position = 0.44
    snow_mask.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    snow_mask.color_ramp.elements[1].position = 0.60
    snow_mask.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ns_snow.outputs["Fac"], snow_mask.inputs["Fac"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs[6].default_value = (0.025, 0.032, 0.048, 1.0)  # wet storm slate
    mix_col.inputs[7].default_value = (0.78, 0.83, 0.88, 1.0)     # soft snow white
    nt.links.new(snow_mask.outputs["Color"], mix_col.inputs["Factor"])
    nt.links.new(mix_col.outputs[2], bsdf.inputs["Base Color"])

    mix_rough = nt.nodes.new("ShaderNodeMix")
    mix_rough.data_type = "FLOAT"
    mix_rough.inputs[2].default_value = 0.24  # wet slate sheen
    mix_rough.inputs[3].default_value = 0.86  # powdery snow
    nt.links.new(snow_mask.outputs["Color"], mix_rough.inputs["Factor"])
    nt.links.new(mix_rough.outputs[0], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.32
    nt.links.new(ns_grit.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_lightning_card_mat(
    name: str,
    frames: int,
    seed: int = 1,
    bolt_color: tuple[float, float, float, float] = (0.22, 1.0, 0.34, 1.0),
    core_color: tuple[float, float, float, float] = (0.86, 1.0, 0.90, 1.0),
    strength: float = 24.0,
) -> bpy.types.Material:
    """Procedural animated neon-green crackling lightning bolt on transparent quad card."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    # Animate UV jitter & scroll across frames for crackling 2D loop feel
    rng = random.Random(seed)
    for f in range(1, frames + 1):
        mp.inputs["Location"].default_value = (
            rng.uniform(-0.18, 0.18),
            ((f - 1) / max(1, frames)) * 1.4 + rng.uniform(-0.08, 0.08),
            0.0,
        )
        mp.inputs["Location"].keyframe_insert("default_value", frame=f)

    # Organic jagged displacement on U coordinate
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 5.5 + seed * 0.7
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.68
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Distance from diagonal bolt centerline perturbed by noise
    sub_center = nt.nodes.new("ShaderNodeMath")
    sub_center.operation = "SUBTRACT"
    sub_center.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["X"], sub_center.inputs[0])

    disp = nt.nodes.new("ShaderNodeMath")
    disp.operation = "SUBTRACT"
    disp.inputs[1].default_value = 0.5
    nt.links.new(ns.outputs["Fac"], disp.inputs[0])

    disp_scale = nt.nodes.new("ShaderNodeMath")
    disp_scale.operation = "MULTIPLY"
    disp_scale.inputs[1].default_value = 0.38
    nt.links.new(disp.outputs["Value"], disp_scale.inputs[0])

    jagged = nt.nodes.new("ShaderNodeMath")
    jagged.operation = "ADD"
    nt.links.new(sub_center.outputs["Value"], jagged.inputs[0])
    nt.links.new(disp_scale.outputs["Value"], jagged.inputs[1])

    abs_d = nt.nodes.new("ShaderNodeMath")
    abs_d.operation = "ABSOLUTE"
    nt.links.new(jagged.outputs["Value"], abs_d.inputs[0])

    # Taper near top/bottom UV edges so card edges never clip harshly
    sub_y = nt.nodes.new("ShaderNodeMath")
    sub_y.operation = "SUBTRACT"
    sub_y.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["Y"], sub_y.inputs[0])
    abs_y = nt.nodes.new("ShaderNodeMath")
    abs_y.operation = "ABSOLUTE"
    nt.links.new(sub_y.outputs["Value"], abs_y.inputs[0])

    edge_fade = nt.nodes.new("ShaderNodeMapRange")
    edge_fade.inputs["From Min"].default_value = 0.34
    edge_fade.inputs["From Max"].default_value = 0.49
    edge_fade.inputs["To Min"].default_value = 1.0
    edge_fade.inputs["To Max"].default_value = 0.0
    nt.links.new(abs_y.outputs["Value"], edge_fade.inputs["Value"])

    # Bolt core & outer green aura ramp (crisp thin jagged lightning arc + tight neon aura)
    bolt_ramp = nt.nodes.new("ShaderNodeValToRGB")
    bolt_ramp.color_ramp.elements[0].position = 0.004
    bolt_ramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    bolt_ramp.color_ramp.elements[1].position = 0.042
    bolt_ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(abs_d.outputs["Value"], bolt_ramp.inputs["Fac"])

    alpha_mul = nt.nodes.new("ShaderNodeMath")
    alpha_mul.operation = "MULTIPLY"
    nt.links.new(bolt_ramp.outputs["Color"], alpha_mul.inputs[0])
    nt.links.new(edge_fade.outputs["Result"], alpha_mul.inputs[1])

    # Color ramp from crisp white-green core to saturated neon green aura
    col_ramp = nt.nodes.new("ShaderNodeValToRGB")
    col_ramp.color_ramp.elements[0].position = 0.006
    col_ramp.color_ramp.elements[0].color = core_color
    col_ramp.color_ramp.elements[1].position = 0.032
    col_ramp.color_ramp.elements[1].color = bolt_color
    nt.links.new(abs_d.outputs["Value"], col_ramp.inputs["Fac"])

    nt.links.new(col_ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(alpha_mul.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(em.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _make_particle_card_mat(
    name: str,
    frames: int,
    color: tuple[float, float, float, float],
    scale: float,
    strength: float,
    drift_x: float,
    drift_y: float,
    threshold: float = 0.16,
) -> bpy.types.Material:
    """Procedural looping alpha snow / spark card material on a flat quad plane."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    mp.inputs["Location"].default_value = (0.0, 0.0, 0.0)
    mp.inputs["Location"].keyframe_insert("default_value", frame=1)
    mp.inputs["Location"].default_value = (drift_x, drift_y, 0.0)
    mp.inputs["Location"].keyframe_insert("default_value", frame=frames)

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = scale
    vor.inputs["Randomness"].default_value = 0.95
    nt.links.new(mp.outputs["Vector"], vor.inputs["Vector"])

    dot_ramp = nt.nodes.new("ShaderNodeValToRGB")
    dot_ramp.color_ramp.elements[0].position = threshold * 0.45
    dot_ramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    dot_ramp.color_ramp.elements[1].position = threshold
    dot_ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(vor.outputs["Distance"], dot_ramp.inputs["Fac"])

    nt.links.new(dot_ramp.outputs["Color"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(em.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _build_vfx_card(
    name: str,
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    width: float,
    height: float,
    card_mat: bpy.types.Material,
    border_mat: bpy.types.Material,
    f_cut1: int,
    f_cut2: int,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a flat quad VFX card with a breakdown border strip shown only in F2 ('Cards!!!')."""
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc)
    card = bpy.context.active_object
    card.name = name
    card.scale = (width, height, 1.0)
    card.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    card.visible_shadow = False
    scene_kit.link_to(card, coll)
    card.data.materials.append(card_mat)

    # Thin outer border frame (hidden in F1/F3, visibly highlights 'Cards!!!' during F2 breakdown)
    bm = bmesh.new()
    hw, hh = 0.5, 0.5
    t = 0.012
    for cx, cy, sx, sy in (
        (0.0, hh, 1.0, t),
        (0.0, -hh, 1.0, t),
        (hw, 0.0, t, 1.0),
        (-hw, 0.0, t, 1.0),
    ):
        bmesh.ops.create_cube(
            bm,
            size=1.0,
            matrix=Matrix.Translation((cx, cy, 0.0)) @ Matrix.Diagonal((sx, sy, 0.008, 1.0)),
        )
    mesh = bpy.data.meshes.new(f"{name}_BorderMesh")
    bm.to_mesh(mesh)
    bm.free()
    border = bpy.data.objects.new(f"{name}_Border", mesh)
    bpy.context.scene.collection.objects.link(border)
    scene_kit.link_to(border, coll)
    border.visible_shadow = False
    border.data.materials.append(border_mat)
    border.parent = card

    for fk, hide in ((1, True), (f_cut1, True), (f_cut1 + 1, False), (f_cut2, False), (min(frames, f_cut2 + 1), True)):
        border.hide_render = hide
        border.keyframe_insert("hide_render", frame=max(1, min(frames, fk)))

    return card


def build(spec: dict, frames: int = 48) -> int:
    # Ensure sufficient transparent bounces for stacked VFX alpha cards
    bpy.context.scene.cycles.transparent_max_bounces = 16

    col_env = scene_kit.make_collection("REF0024_StormStreet")
    col_hero = scene_kit.make_collection("REF0024_CrouchedHero")
    col_cards = scene_kit.make_collection("REF0024_VFXCards")
    col_lit = scene_kit.make_collection("REF0024_Lights")

    # Storm navy-grey night sky
    scene_kit.setup_world_sky(
        horizon_col=(0.045, 0.060, 0.095, 1.0),
        mid_col=(0.025, 0.036, 0.062, 1.0),
        zenith_col=(0.010, 0.015, 0.028, 1.0),
        strength=0.72,
        sun_dir=(0.45, 0.65, 0.45),
        sun_col=(0.35, 0.52, 0.72, 1.0),
        sun_glow_power=16.0,
    )

    mat_street = _make_snowy_street_mat()
    mat_pillar = scene_kit.make_painterly_mat(
        "Mat_NightCourtyardStone",
        (0.025, 0.030, 0.042, 1.0),
        (0.065, 0.075, 0.095, 1.0),
        (0.14, 0.16, 0.20, 1.0),
        roughness=0.82,
        bump_strength=0.35,
    )
    mat_amber_win = scene_kit.make_emissive_mat("Mat_Amber_StreetLamp", (1.0, 0.52, 0.14, 1.0), strength=3.8)
    mat_neon_armor = scene_kit.make_painterly_mat(
        "Mat_Hero_NeonArmor",
        (0.015, 0.020, 0.028, 1.0),
        (0.045, 0.060, 0.075, 1.0),
        (0.12, 0.22, 0.18, 1.0),
        roughness=0.38,
        metallic=0.68,
    )
    mat_green_core = scene_kit.make_emissive_mat("Mat_Green_Discharge_Core", (0.30, 1.0, 0.42, 1.0), strength=22.0)
    mat_border = scene_kit.make_emissive_mat("Mat_Card_Breakdown_Border", (0.85, 0.90, 0.98, 1.0), strength=2.8)

    f_cut1 = max(8, round(frames * 0.38))
    f_cut2 = max(f_cut1 + 6, round(frames * 0.67))

    # Snowy street / courtyard terrain + flanking warm-lit architectural structures
    scene_kit.add_terrain("Snowy_Street_Ground", size=140.0, subdivisions=56, hill_amp=0.45, seed=24, mat=mat_street, coll=col_env)
    scene_kit.import_mesh("SM_SFA_ArmoryBuilding_001", "Left_Courtyard_Wing", loc=(-8.8, 6.5, 0.0), rot_deg=(0, 0, 88), target_height=9.5, mat=mat_pillar, coll=col_env)
    scene_kit.import_mesh("SM_SFA_ArmoryBuilding_001", "Right_Courtyard_Wing", loc=(9.6, 8.5, 0.0), rot_deg=(0, 0, -92), target_height=9.5, mat=mat_pillar, coll=col_env)
    scene_kit.import_mesh("SM_Dwaraka_gopuram_0", "Overhead_Target_Tower", loc=(3.8, 12.5, 0.0), rot_deg=(0, 0, -24), target_height=10.5, ground=True, mat=mat_pillar, coll=col_env)

    # Warm amber street/courtyard window sconces recessed along flanking walls
    for sx, sy, sz in ((-8.1, 5.2, 2.8), (-8.1, 8.4, 3.2), (8.9, 7.2, 2.9)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, sy, sz))
        win = bpy.context.active_object
        win.name = f"Warm_Sconce_{sx:+.1f}_{sy:.1f}"
        win.scale = (0.35, 0.85, 1.4)
        scene_kit.link_to(win, col_env)
        win.data.materials.append(mat_amber_win)

    # Crouched hero (`karna_fulldraw` raised-aim stance pitched into low crouch on snowy street)
    hero_root = bpy.data.objects.new("Crouched_Hero_Pivot", None)
    bpy.context.scene.collection.objects.link(hero_root)
    scene_kit.link_to(hero_root, col_hero)

    hero = scene_kit.import_hero(
        "karna_fulldraw",
        "Crouched_Lightning_Hero",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(24.0, -8.0, 152.0),
        target_height=1.75,
        ground=True,
        mat=mat_neon_armor,
        coll=col_hero,
    )
    if hero:
        hero.parent = hero_root

    bow = scene_kit.import_mesh(
        "SM_krk_great_bow",
        "Hero_Energy_Bow",
        loc=(0.42, 0.62, 0.98),
        rot_deg=(-38.0, 22.0, -28.0),
        target_size=1.45,
        ground=False,
        mat=mat_neon_armor,
        coll=col_hero,
    )
    if bow:
        bow.parent = hero_root

    # Glowing green hand energy orb + core diagonal bolt anchor
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.11, location=(0.45, 0.72, 1.06))
    hand_orb = bpy.context.active_object
    hand_orb.name = "Hero_Hand_Lightning_Orb"
    scene_kit.link_to(hand_orb, col_cards)
    hand_orb.data.materials.append(mat_green_core)
    hand_orb.parent = hero_root

    scene_kit.key_transform(
        hero_root,
        1,
        frames,
        loc_start=(0.0, 0.0, 0.0),
        loc_end=(0.08, 0.14, 0.02),
        rot_start_deg=(0.0, 0.0, 0.0),
        rot_end_deg=(-3.0, 2.0, 4.0),
    )

    # Layered angled flat quad VFX cards ('Cards!!!') in Z-depth along diagonal lightning vector
    mat_bolt_1 = _make_lightning_card_mat("Mat_BoltCard_1", frames, seed=1, strength=28.0)
    mat_bolt_2 = _make_lightning_card_mat("Mat_BoltCard_2", frames, seed=4, strength=22.0)
    mat_bolt_3 = _make_lightning_card_mat("Mat_BoltCard_3", frames, seed=9, strength=26.0)
    mat_snow_fg = _make_particle_card_mat("Mat_SnowCard_FG", frames, (0.92, 0.96, 1.0, 1.0), scale=18.0, strength=2.4, drift_x=0.45, drift_y=-1.25, threshold=0.09)
    mat_spark_card = _make_particle_card_mat("Mat_SparkCard_Green", frames, (0.28, 1.0, 0.42, 1.0), scale=14.0, strength=18.0, drift_x=-0.55, drift_y=1.6, threshold=0.08)

    # Diagonal lightning cards bridging hero hand -> overhead target in layered Z-depth
    card_specs = [
        ("Card_Lightning_Near",  (0.95, 2.1, 2.25), (66.0, -18.0, -34.0), 2.4, 3.8, mat_bolt_1),
        ("Card_Lightning_Mid",   (1.85, 4.4, 3.95), (62.0,  14.0, -24.0), 3.1, 4.8, mat_bolt_2),
        ("Card_Lightning_Far",   (2.75, 7.2, 5.85), (58.0, -12.0, -38.0), 3.8, 5.4, mat_bolt_3),
        ("Card_Hand_Sparks",     (0.45, 0.95, 1.25), (72.0, 10.0, -18.0), 2.2, 2.2, mat_spark_card),
        ("Card_Snow_Foreground", (-0.6, -1.35, 1.45), (78.0, -8.0, -12.0), 4.8, 3.4, mat_snow_fg),
        ("Card_Snow_Midground",  (0.8, 3.2, 2.65), (82.0, 12.0, -28.0), 6.5, 4.6, mat_snow_fg),
        ("Card_Snow_Background", (1.6, 6.4, 4.20), (80.0, -6.0, -20.0), 9.0, 6.2, mat_snow_fg),
    ]
    for cname, cloc, crot, cw, ch, cmat in card_specs:
        _build_vfx_card(cname, cloc, crot, cw, ch, cmat, mat_border, f_cut1, f_cut2, frames, col_cards)

    # Core 3D jagged lightning tendril connecting hero hand directly to overhead target
    scene_kit.add_energy_trail(
        "Core_Diagonal_Lightning_Vector",
        p0=(0.45, 0.72, 1.06),
        p1=(3.15, 9.60, 6.80),
        arc_lift=0.65,
        radius=0.026,
        mat=mat_green_core,
        coll=col_cards,
    )

    # Subtle storm mist volume + flickering hand-synced neon-green bounce Point Light
    scene_kit.add_volumetric_box("Storm_Mist_Volume", loc=(0.5, 4.5, 3.5), scale=(24.0, 26.0, 12.0), density=0.010, color=(0.24, 0.34, 0.48, 1.0), anisotropy=0.65, coll=col_cards)

    scene_kit.add_sun("Storm_Moon_Backlight", rot_deg=(54.0, -18.0, 148.0), energy=1.6, color=(0.45, 0.60, 0.85), angle_deg=6.0, coll=col_lit)
    scene_kit.add_area_light("Warm_Courtyard_Amber", loc=(-4.5, 4.5, 3.2), target=(0.2, 1.0, 1.0), energy=360.0, size=3.5, color=(1.0, 0.56, 0.18), coll=col_lit)
    scene_kit.add_area_light("Navy_Storm_Fill", loc=(4.5, -3.5, 3.8), target=(0.0, 0.5, 1.2), energy=260.0, size=5.0, color=(0.28, 0.44, 0.72), coll=col_lit)

    pt_green = scene_kit.add_point_light("Hand_Green_Flicker_Bounce", loc=(0.58, 0.92, 1.15), energy=260.0, color=(0.22, 1.0, 0.34), radius=0.35, coll=col_lit)
    rng_pt = random.Random(2424)
    for f in range(1, frames + 1):
        # Crackling flickering green bounce energy synced near weapon/hand
        flicker = 180.0 + 340.0 * (0.5 + 0.5 * math.sin(f * 1.45)) * rng_pt.uniform(0.55, 1.15)
        pt_green.data.energy = flicker
        pt_green.data.keyframe_insert("energy", frame=f)

    # Multi-beat camera: F1 diagonal hero push -> F2 oblique 'Cards!!!' breakdown -> F3 close-up hand/snow brace
    cam_data = bpy.data.cameras.new("REF0024_Cam")
    cam_data.clip_end = 400.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new("REF0024_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    hero_frame = min(f_cut1, max(2, round(frames * 0.25)))

    for f in range(1, frames + 1):
        if f <= f_cut1:
            t = (f - 1) / max(1, f_cut1 - 1)
            pos = Vector((-1.65 + 0.25 * t, -3.35 + 0.55 * t, 0.92 + 0.08 * t))
            tgt = Vector((0.85, 2.80, 2.15))
            lens = 24.0
        elif f <= f_cut2:
            # Elevated oblique breakdown angle unveiling all angled flat quad cards in Z-depth
            t = (f - f_cut1 - 1) / max(1, f_cut2 - f_cut1 - 1)
            pos = Vector((-6.20 - 0.65 * t, -4.60 + 0.40 * t, 4.45 + 0.35 * t))
            tgt = Vector((1.20, 3.20, 2.65))
            lens = 28.0
        else:
            # Tight low-angle close-up brace on crouched hero & snow/spark cards
            t = (f - f_cut2 - 1) / max(1, frames - f_cut2 - 1)
            pos = Vector((-0.95 + 0.20 * t, -1.65 + 0.30 * t, 0.78 + 0.08 * t))
            tgt = Vector((0.35, 0.75, 1.12))
            lens = 38.0

        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        cam_data.dof.focus_distance = max(0.8, (tgt - pos).length * 0.92)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.keyframe_insert("lens", frame=f)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return hero_frame
