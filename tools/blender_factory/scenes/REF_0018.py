"""Bespoke Blender scene module for REF-0018: Kinetic Freefall -> Macro Hide Grip -> Dutch Facade Whip.

Matches REF-0018_DeM8VfaBLYa.jpg & manifest spec:
- F1 (frames 1..15): 90-deg downward freefall past crumbling carved stone ledges &
  fractured vertical facades into cold overcast sky-blue abyss haze.
- F2 (frames 16..32, hero_frame=24): Extreme macro tactile scale shot — 75% of frame
  filled by a colossal muted olive-green pore-and-wrinkle textured creature shoulder/hand
  pressing onto a pale crumbling stone ledge while a tiny crimson-clad warrior's gloved
  hand and head brace/grip against the giant hide.
- F3 (frames 33..48): Dutch-tilted (+30 deg roll) high-speed vertical whip scraping past
  shattering stone facade slabs & flying rubble debris.
- Cool overcast diffused daylight with crisp micro-specular pore/hide & crimson cloth-weave
  highlights, cold sky-blue volumetric haze, and stone-grey / olive / crimson palette.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


# ---------------------------------------------------------------------------
# Procedural Shaders (Pore-Textured Olive Hide, Crimson Cloth Weave, Stone)
# ---------------------------------------------------------------------------

def _make_colossal_hide_mat(name: str = "Mat_Colossal_Olive_Hide") -> bpy.types.Material:
    """High-detail muted olive-green creature skin with multi-scale pores & crease bump."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.42)
    scene_kit._set_bsdf(bsdf, "Specular IOR Level", 0.62)
    scene_kit._set_bsdf(bsdf, "Subsurface Weight", 0.18)
    scene_kit._set_bsdf(bsdf, "Subsurface Scale", 0.04)

    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Macro skin tone variation (muted olive, bruised moss-grey, pale crease highlight)
    ns_macro = nt.nodes.new("ShaderNodeTexNoise")
    ns_macro.inputs["Scale"].default_value = 5.5
    ns_macro.inputs["Detail"].default_value = 8.0
    ns_macro.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns_macro.inputs["Vector"])

    ramp_col = nt.nodes.new("ShaderNodeValToRGB")
    ramp_col.color_ramp.elements[0].position = 0.24
    ramp_col.color_ramp.elements[0].color = (0.055, 0.075, 0.038, 1.0)
    ramp_col.color_ramp.elements[1].position = 0.82
    ramp_col.color_ramp.elements[1].color = (0.175, 0.210, 0.115, 1.0)
    mid_e = ramp_col.color_ramp.elements.new(0.55)
    mid_e.color = (0.105, 0.135, 0.070, 1.0)
    nt.links.new(ns_macro.outputs["Fac"], ramp_col.inputs["Fac"])
    nt.links.new(ramp_col.outputs["Color"], bsdf.inputs["Base Color"])

    # Fine skin pores (Voronoi) + deep skin folds (Wave/Noise)
    vor_pores = nt.nodes.new("ShaderNodeTexVoronoi")
    vor_pores.inputs["Scale"].default_value = 42.0
    vor_pores.inputs["Randomness"].default_value = 0.88
    nt.links.new(tc.outputs["Object"], vor_pores.inputs["Vector"])

    ns_wrinkle = nt.nodes.new("ShaderNodeTexNoise")
    ns_wrinkle.inputs["Scale"].default_value = 14.0
    ns_wrinkle.inputs["Detail"].default_value = 10.0
    ns_wrinkle.inputs["Distortion"].default_value = 1.4
    nt.links.new(tc.outputs["Object"], ns_wrinkle.inputs["Vector"])

    # Combine fine pores and wrinkles into micro-bump height
    mul_pore = nt.nodes.new("ShaderNodeMath")
    mul_pore.operation = "MULTIPLY"
    mul_pore.inputs[1].default_value = 0.42
    nt.links.new(vor_pores.outputs["Distance"], mul_pore.inputs[0])

    add_h = nt.nodes.new("ShaderNodeMath")
    add_h.operation = "ADD"
    nt.links.new(mul_pore.outputs["Value"], add_h.inputs[0])
    nt.links.new(ns_wrinkle.outputs["Fac"], add_h.inputs[1])

    # Pore oily specular variation
    r_map = nt.nodes.new("ShaderNodeMapRange")
    r_map.inputs["From Min"].default_value = 0.2
    r_map.inputs["From Max"].default_value = 1.2
    r_map.inputs["To Min"].default_value = 0.56
    r_map.inputs["To Max"].default_value = 0.28
    nt.links.new(add_h.outputs["Value"], r_map.inputs["Value"])
    nt.links.new(r_map.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.88
    bmp.inputs["Distance"].default_value = 0.035
    nt.links.new(add_h.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_crimson_weave_mat(name: str = "Mat_Crimson_Cloth_Weave") -> bpy.types.Material:
    """Stark crimson woven fabric with micro cloth-weave specular highlights."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.52)
    scene_kit._set_bsdf(bsdf, "Sheen Weight", 0.45)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave_u = nt.nodes.new("ShaderNodeTexWave")
    wave_u.wave_type = "BANDS"
    wave_u.bands_direction = "X"
    wave_u.inputs["Scale"].default_value = 65.0
    wave_u.inputs["Distortion"].default_value = 0.4
    nt.links.new(tc.outputs["Object"], wave_u.inputs["Vector"])

    wave_v = nt.nodes.new("ShaderNodeTexWave")
    wave_v.wave_type = "BANDS"
    wave_v.bands_direction = "Y"
    wave_v.inputs["Scale"].default_value = 65.0
    wave_v.inputs["Distortion"].default_value = 0.4
    nt.links.new(tc.outputs["Object"], wave_v.inputs["Vector"])

    mul_w = nt.nodes.new("ShaderNodeMath")
    mul_w.operation = "MULTIPLY"
    nt.links.new(wave_u.outputs["Fac"], mul_w.inputs[0])
    nt.links.new(wave_v.outputs["Fac"], mul_w.inputs[1])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.22, 0.008, 0.012, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.56, 0.028, 0.024, 1.0)
    nt.links.new(mul_w.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.35
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(mul_w.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------------------
# Custom Geometry Builders (Crumbling Ledge, Colossal Hand/Shoulder, Facades)
# ---------------------------------------------------------------------------

def _build_crumbling_ledge(
    name: str,
    loc: tuple[float, float, float],
    size_xyz: tuple[float, float, float],
    seed: int,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a fractured stone ledge slab with chipped overhang faces."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    scene_kit.link_to(obj, coll)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True)
    rng = random.Random(seed)
    sx, sy, sz = size_xyz
    for v in bm.verts:
        vx, vy, vz = v.co.x * sx, v.co.y * sy, v.co.z * sz
        jag = (
            math.sin(vx * 2.1 + vy * 1.4) * 0.12
            + math.cos(vy * 2.7 - vz * 1.9) * 0.09
            + rng.uniform(-0.045, 0.045)
        )
        # Bevel / overhang edge wear
        if vz < 0.0:
            vx *= 0.88
            vy *= 0.90
        v.co = Vector((vx + jag, vy + jag * 0.8, vz + jag * 0.35))
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def _build_colossal_shoulder_and_hand(
    loc: tuple[float, float, float],
    hide_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Build a colossal pore-creased creature shoulder/neck + gripping giant fist."""
    root = bpy.data.objects.new("Colossal_Creature_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    # Massive shoulder & deltoid-trapezius ridge filling the upper-right macro frame
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.0, location=(1.15, 0.85, 1.35))
    shoulder = bpy.context.active_object
    shoulder.name = "Colossal_Shoulder_Mass"
    scene_kit.link_to(shoulder, coll)
    shoulder.parent = root

    bm = bmesh.new()
    bm.from_mesh(shoulder.data)
    for v in bm.verts:
        x, y, z = v.co.x * 1.55, v.co.y * 1.15, v.co.z * 1.25
        # Muscle striations & anatomical clavicle ridge
        ridge = math.sin(x * 3.8 + z * 2.4) * 0.065 + math.cos(y * 5.2 - x * 2.1) * 0.035
        v.co = Vector((x + ridge, y + ridge * 0.6, z + ridge * 0.5))
    bm.normal_update()
    bm.to_mesh(shoulder.data)
    bm.free()
    shoulder.data.materials.append(hide_mat)
    for p in shoulder.data.polygons:
        p.use_smooth = True

    # Colossal gripping hand/knuckles pressing onto the crumbling stone ledge
    hand_root = bpy.data.objects.new("Colossal_Hand_Root", None)
    bpy.context.scene.collection.objects.link(hand_root)
    scene_kit.link_to(hand_root, coll)
    hand_root.parent = root
    hand_root.location = (-0.18, -0.35, 0.34)
    hand_root.rotation_euler = Euler((math.radians(12.0), math.radians(-8.0), math.radians(18.0)), "XYZ")

    # Broad palm/knuckle ridge
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=0.48, location=(0.15, 0.25, 0.14))
    palm = bpy.context.active_object
    palm.name = "Colossal_Palm_Ridge"
    palm.scale = (1.35, 0.92, 0.65)
    scene_kit.link_to(palm, coll)
    palm.parent = hand_root
    palm.data.materials.append(hide_mat)
    for p in palm.data.polygons:
        p.use_smooth = True

    # 4 heavy curled knuckles/fingers + thumb gripping over the ledge edge
    finger_specs = [
        ("Thumb", (-0.42, -0.14, 0.04), (0.38, 0.22, 0.22), (0.0, 22.0, -32.0)),
        ("Index", (-0.12, -0.28, 0.12), (0.20, 0.42, 0.21), (28.0, 0.0, 6.0)),
        ("Middle", (0.16, -0.30, 0.14), (0.21, 0.45, 0.22), (32.0, 0.0, 0.0)),
        ("Ring", (0.43, -0.26, 0.11), (0.19, 0.40, 0.20), (26.0, 0.0, -8.0)),
    ]
    for fname, floc, fscale, frot in finger_specs:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.5, location=floc)
        fobj = bpy.context.active_object
        fobj.name = f"Colossal_Finger_{fname}"
        fobj.scale = fscale
        fobj.rotation_euler = Euler(tuple(math.radians(a) for a in frot), "XYZ")
        scene_kit.link_to(fobj, coll)
        fobj.parent = hand_root
        fobj.data.materials.append(hide_mat)
        for p in fobj.data.polygons:
            p.use_smooth = True

    return root, hand_root


def _build_shattering_facade_shaft(
    stone_mat: bpy.types.Material,
    dark_stone_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build towering fractured stone ledges & vertical facades for F1 plunge & F3 whip."""
    # Deep chasm walls flanking the drop zone
    wall_specs = [
        ("Facade_Wall_NW", (-6.8, 5.2, -10.0), (4.5, 4.5, 34.0), (0, 0, 12), dark_stone_mat),
        ("Facade_Wall_NE", (7.4, 5.8, -11.0), (4.8, 4.2, 36.0), (0, 0, -14), dark_stone_mat),
        ("Facade_Wall_SW", (-7.2, -6.5, -12.0), (4.2, 4.8, 34.0), (0, 0, -8), stone_mat),
        ("Facade_Wall_SE", (6.5, -6.0, -10.0), (4.4, 4.4, 32.0), (0, 0, 16), stone_mat),
    ]
    for wname, wloc, wscale, wrot, wmat in wall_specs:
        _build_crumbling_ledge(wname, wloc, wscale, seed=hash(wname) & 0xFFF, mat=wmat, coll=coll)
        obj = bpy.data.objects.get(wname)
        if obj:
            obj.rotation_euler = Euler(tuple(math.radians(a) for a in wrot), "XYZ")

    # Stepped diagonal crumbling ledges descending into the abyss (F1 diagonal cliff drop)
    ledge_coords = [
        (-2.8, 1.8, -4.2, (4.8, 3.2, 0.9)),
        (2.4, -1.6, -8.8, (5.2, 3.4, 1.1)),
        (-1.9, -2.8, -14.5, (5.6, 3.8, 1.2)),
        (1.6, 2.2, -20.0, (6.0, 4.0, 1.4)),
    ]
    for idx, (lx, ly, lz, lsz) in enumerate(ledge_coords):
        _build_crumbling_ledge(
            f"Abyss_Ledge_{idx:02d}",
            (lx, ly, lz),
            lsz,
            seed=700 + idx,
            mat=stone_mat if idx % 2 == 0 else dark_stone_mat,
            coll=coll,
        )


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def build(spec: dict, frames: int = 48) -> int:
    """Build REF-0018: kinetic freefall -> colossal macro hide grip -> Dutch facade whip."""
    col_env = scene_kit.make_collection("REF0018_Env")
    col_hero = scene_kit.make_collection("REF0018_Hero_Creature")
    col_vfx = scene_kit.make_collection("REF0018_Debris_VFX")
    col_lit = scene_kit.make_collection("REF0018_Lights_Cam")

    # Cool overcast diffused sky with cold sky-blue lower abyss haze
    scene_kit.setup_world_sky(
        horizon_col=(0.58, 0.72, 0.84, 1.0),
        mid_col=(0.44, 0.56, 0.68, 1.0),
        zenith_col=(0.24, 0.34, 0.48, 1.0),
        strength=1.35,
        sun_dir=(-0.45, -0.55, 0.70),
        sun_col=(0.88, 0.94, 1.0, 1.0),
        sun_glow_power=12.0,
    )

    mat_stone = scene_kit.make_painterly_mat(
        "Mat_Crumbled_Stone",
        (0.14, 0.15, 0.16, 1.0),
        (0.32, 0.34, 0.35, 1.0),
        (0.56, 0.58, 0.57, 1.0),
        roughness=0.84,
        bump_strength=0.45,
        noise_scale=11.0,
    )
    mat_dark_stone = scene_kit.make_painterly_mat(
        "Mat_Abyss_Stone",
        (0.05, 0.06, 0.075, 1.0),
        (0.14, 0.16, 0.18, 1.0),
        (0.28, 0.30, 0.33, 1.0),
        roughness=0.88,
        bump_strength=0.52,
        noise_scale=8.0,
    )
    mat_hide = _make_colossal_hide_mat("Mat_Colossal_Olive_Hide")
    mat_crimson = _make_crimson_weave_mat("Mat_Crimson_Cloth_Weave")
    mat_cyan_spark = scene_kit.make_emissive_mat("Mat_Kinetic_Cyan_Spark", (0.35, 0.90, 1.0, 1.0), strength=10.0)

    # 1. Fractured chasm facades, colossal monoliths & hero macro stone ledge
    _build_shattering_facade_shaft(mat_stone, mat_dark_stone, col_env)
    _build_crumbling_ledge("Hero_Macro_Ledge", (0.0, 0.0, -0.38), (5.8, 4.4, 0.78), seed=314, mat=mat_stone, coll=col_env)
    scene_kit.import_mesh(
        "SM_colossal_plinth",
        "Shattered_Plinth_Upper",
        loc=(-3.8, 3.5, 1.2),
        rot_deg=(14.0, -10.0, 25.0),
        target_height=5.2,
        ground=False,
        mat=mat_dark_stone,
        coll=col_env,
    )
    scene_kit.add_terrain("Abyss_Floor_Deep", size=140.0, subdivisions=48, hill_amp=2.2, seed=18, mat=mat_dark_stone, coll=col_env)
    abyss_floor = bpy.data.objects.get("Abyss_Floor_Deep")
    if abyss_floor:
        abyss_floor.location = (0.0, 0.0, -28.0)

    # 2. Colossal War-Behemoth / Rakshasa Shoulder & Giant Gripping Fist + Distant Elephant Silhouette
    creature_root, giant_hand = _build_colossal_shoulder_and_hand((0.45, 0.42, 0.0), mat_hide, col_hero)
    scene_kit.key_transform(
        giant_hand,
        14,
        32,
        loc_start=(-0.18, -0.35, 0.44),
        loc_end=(-0.18, -0.35, 0.30),
        rot_start_deg=(16.0, -8.0, 18.0),
        rot_end_deg=(10.0, -10.0, 16.0),
    )

    behemoth = scene_kit.import_mesh(
        "SM_krk_war_elephant",
        "Colossal_War_Behemoth",
        loc=(1.8, 2.2, -0.2),
        rot_deg=(4.0, 0.0, -135.0),
        target_height=7.5,
        ground=False,
        mat=mat_hide,
        coll=col_hero,
    )
    if behemoth:
        behemoth.parent = creature_root

    # 3. Tiny Crimson-Clad Warrior bracing/gripping right against the colossal knuckles/shoulder
    hero = scene_kit.import_hero(
        "arjuna_bare",
        "Tiny_Crimson_Warrior",
        loc=(-0.48, -0.56, 0.04),
        rot_deg=(46.0, -18.0, 28.0),
        target_height=0.72,
        ground=True,
        mat=mat_crimson,
        coll=col_hero,
    )
    if hero:
        scene_kit.key_transform(
            hero,
            1,
            frames,
            loc_start=(-0.54, -0.64, 0.16),
            loc_end=(-0.44, -0.52, 0.04),
            rot_start_deg=(52.0, -22.0, 34.0),
            rot_end_deg=(42.0, -14.0, 22.0),
        )

    # 4. Shattering Stone Debris & Kinetic Cyan-Dust Motes across the plunge & whip (outside F2 macro pocket)
    scene_kit.add_animated_particles(
        prefix="Shattered_Stone_Chunk",
        count=75,
        origin_box=((-5.5, 5.5), (-5.5, 5.5), (-16.0, -2.5)),
        vel_range=((-0.6, 0.6), (-0.6, 0.6), (-4.5, -1.5)),
        radius=0.14,
        mat=mat_stone,
        frames=frames,
        seed=1801,
        streak_scale=(1.2, 0.9, 1.5),
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        prefix="Kinetic_Shock_Spark",
        count=40,
        origin_box=((-4.5, 4.5), (-4.5, 4.5), (-10.0, -1.5)),
        vel_range=((-1.2, 1.2), (-1.2, 1.2), (-2.5, 2.5)),
        radius=0.018,
        mat=mat_cyan_spark,
        frames=frames,
        seed=1802,
        streak_scale=(0.5, 0.5, 2.6),
        coll=col_vfx,
    )

    # 5. Cool Overcast Diffused Daylight + Crisp Micro-Specular Pore & Weave Rim Lights
    scene_kit.add_sun("Overcast_Cool_Sun", rot_deg=(42.0, -18.0, 28.0), energy=4.2, color=(0.86, 0.93, 1.0), angle_deg=14.0, coll=col_lit)
    scene_kit.add_area_light(
        "Macro_Pore_Specular_Key",
        loc=(-2.4, -2.8, 2.2),
        target=(0.15, 0.0, 0.45),
        energy=320.0,
        size=2.6,
        color=(0.88, 0.94, 1.0),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Hide_Cyan_Rim",
        loc=(2.8, 1.6, 2.4),
        target=(-0.2, -0.2, 0.35),
        energy=260.0,
        size=2.2,
        color=(0.52, 0.80, 1.0),
        coll=col_lit,
    )
    scene_kit.add_volumetric_box(
        name="Abyss_Cool_Haze",
        loc=(0.0, 0.0, -8.0),
        scale=(36.0, 36.0, 42.0),
        density=0.010,
        color=(0.58, 0.74, 0.88, 1.0),
        anisotropy=0.45,
        coll=col_vfx,
    )

    # 6. Multi-beat Kinetic Camera:
    #    F1 (f=1..14): Steep 85-deg downward freefall dive past crumbling ledges
    #    F2 (f=15..32, hero_frame=24): Tactile macro lock on colossal olive hide + tiny crimson grip
    #    F3 (f=33..48): Dutch-tilted (+32 deg) high-speed vertical whip scraping past shattering facade
    cam_data = bpy.data.cameras.new("REF0018_Kinetic_Cam")
    cam_data.lens = 30.0
    cam_data.clip_end = 400.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new("REF0018_Kinetic_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    # Waypoints: (frame, loc, target, roll_deg, lens_mm)
    waypoints = [
        (1,  (-0.5, -1.2, 11.5), (0.0, 0.0, -8.0),   -12.0, 22.0),
        (10, (-0.8, -1.5, 4.2),  (-0.1, -0.1, -1.5),  -6.0, 26.0),
        (18, (-1.35, -1.75, 0.95), (0.05, 0.05, 0.42), 4.0, 38.0),
        (24, (-1.28, -1.62, 0.82), (0.08, 0.08, 0.45), 6.0, 42.0),  # HERO F2 MACRO
        (31, (-1.40, -1.80, 0.92), (0.02, 0.02, 0.40), 10.0, 36.0),
        (40, (-3.2, -4.4, 2.8),   (-4.5, 2.5, 6.5),   26.0, 24.0),
        (frames, (-4.2, -5.6, 8.2), (-5.2, 4.0, 12.5), 34.0, 22.0),
    ]
    for f, pos_t, tgt_t, roll_deg, lens_mm in waypoints:
        f_clamped = max(1, min(frames, int(round(f * frames / 48.0)) if f != 1 and f != frames else f))
        pos = Vector(pos_t)
        tgt = Vector(tgt_t)
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_deg), 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=f_clamped)
        cam.keyframe_insert("rotation_euler", frame=f_clamped)
        cam_data.lens = lens_mm
        cam_data.keyframe_insert("lens", frame=f_clamped)
        cam_data.dof.focus_distance = max(0.6, (tgt - pos).length)
        cam_data.dof.keyframe_insert("focus_distance", frame=f_clamped)

    hero_frame = max(1, min(frames, int(round(24 * frames / 48.0))))
    return hero_frame
