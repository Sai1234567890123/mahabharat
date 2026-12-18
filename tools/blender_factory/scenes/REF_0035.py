"""Bespoke Blender scene module for REF-0035: Overgrown Mossy Ruin Pond & Wooden Boat.

Matches work/contact_sheets/REF-0035_DgMrfcFhEtw.jpg & manifest spec:
- Slightly elevated three-quarter top-down slow tranquil glide over an emerald-teal
  duckweed pond dotted with yellow blossoms and lily pads.
- Weathered oak wooden rowboat moored diagonally in center-midground, gently bobbing
  beside submerged carved stone blocks and mossy ruined temple archways
  (`SM_Dwaraka_gopuram_0`, `SM_colossal_plinth`, custom mossy stone arches).
- Overhanging jungle vines, foreground foliage framing (`SM_Vrindavan_banyan`),
  overhead canopy leaf gobo casting dappled golden-green forest sunlight,
  volumetric morning mist, and floating flower petals.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_mossy_stone_mat(name: str = "Mat_Mossy_Ruin_Stone") -> bpy.types.Material:
    """Weathered grey temple stone blended with bright emerald-chartreuse moss on upward faces."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.86)

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep.inputs["Vector"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 6.5
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    # Combine Normal.Z with organic noise so moss clings realistically to top & crevices
    add_n = nt.nodes.new("ShaderNodeMath")
    add_n.operation = "ADD"
    mul_n = nt.nodes.new("ShaderNodeMath")
    mul_n.operation = "MULTIPLY"
    mul_n.inputs[1].default_value = 0.55
    nt.links.new(ns.outputs["Fac"], mul_n.inputs[0])
    nt.links.new(sep.outputs["Z"], add_n.inputs[0])
    nt.links.new(mul_n.outputs["Value"], add_n.inputs[1])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = (0.11, 0.12, 0.10, 1.0)  # weathered stone grey
    ramp.color_ramp.elements[1].position = 0.86
    ramp.color_ramp.elements[1].color = (0.09, 0.22, 0.04, 1.0)  # deep forest moss
    e_mid = ramp.color_ramp.elements.new(0.64)
    e_mid.color = (0.06, 0.14, 0.04, 1.0)
    nt.links.new(add_n.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.42
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_pond_water_mat(name: str = "Mat_Emerald_PondWater") -> bpy.types.Material:
    """Dark glossy emerald-teal jungle pond water with gentle procedural ripple normals."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Base Color", (0.015, 0.065, 0.038, 1.0))
    scene_kit._set_bsdf(bsdf, "Roughness", 0.06)
    scene_kit._set_bsdf(bsdf, "IOR", 1.333)
    scene_kit._set_bsdf(bsdf, "Specular IOR Level", 0.75)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 14.0
    ns.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.08
    bmp.inputs["Distance"].default_value = 0.02
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_weathered_rowboat(
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    wood_mat: bpy.types.Material,
    moss_mat: bpy.types.Material,
    coll: bpy.types.Collection,
    frames: int,
) -> bpy.types.Object:
    """Build a sculpted weathered wooden rowboat moored in the duckweed pond."""
    root = bpy.data.objects.new("Moored_Wooden_Rowboat", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")

    bm = bmesh.new()
    # Sculpted curved canoe/rowboat hull ribs along X (-1.45 .. +1.45)
    sections = 11
    ring_pts = 7
    rings = []
    for i in range(sections):
        u = (i / (sections - 1)) * 2.0 - 1.0  # -1..+1
        x = u * 1.48
        beam = max(0.06, 0.56 * math.cos(u * math.pi * 0.44))
        sheer_z = 0.24 + 0.14 * (u * u)
        keel_z = -0.14 + 0.16 * (u * u)
        row = []
        for j in range(ring_pts):
            v = (j / (ring_pts - 1)) * 2.0 - 1.0  # -1 (port gunwale) .. +1 (starboard)
            y = v * beam
            z = keel_z + (sheer_z - keel_z) * (v * v)
            row.append(bm.verts.new((x, y, z)))
        rings.append(row)

    for i in range(sections - 1):
        for j in range(ring_pts - 1):
            bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][j + 1], rings[i][j + 1]))

    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.045)
    bm.normal_update()
    hull_mesh = bpy.data.meshes.new("Rowboat_Hull_Mesh")
    bm.to_mesh(hull_mesh)
    bm.free()

    hull = bpy.data.objects.new("Rowboat_Hull", hull_mesh)
    bpy.context.scene.collection.objects.link(hull)
    hull.data.materials.append(wood_mat)
    scene_kit.link_to(hull, coll)
    hull.parent = root

    # Wooden bench thwarts & resting oar
    for bx, bw in ((-0.52, 0.88), (0.05, 0.96), (0.58, 0.82)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, 0.0, 0.14))
        seat = bpy.context.active_object
        seat.name = f"Rowboat_Thwart_{bx:+.2f}"
        seat.scale = (0.20, bw, 0.035)
        seat.data.materials.append(wood_mat)
        scene_kit.link_to(seat, coll)
        seat.parent = root

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=10,
        radius=0.022,
        depth=2.1,
        location=(0.15, 0.18, 0.24),
        rotation=(0.0, math.radians(86.0), math.radians(12.0)),
    )
    oar = bpy.context.active_object
    oar.name = "Rowboat_Oar"
    oar.data.materials.append(moss_mat)
    scene_kit.link_to(oar, coll)
    oar.parent = root

    # Gentle tranquil pond bobbing across frames
    for idx in range(5):
        t = idx / 4.0
        f = 1 + round(t * (frames - 1))
        bob_z = loc[2] + 0.025 * math.sin(t * math.tau)
        roll_x = rot_deg[0] + 1.4 * math.sin(t * math.tau)
        pitch_y = rot_deg[1] + 0.9 * math.cos(t * math.tau)
        root.location = (loc[0], loc[1], bob_z)
        root.rotation_euler = Euler((math.radians(roll_x), math.radians(pitch_y), math.radians(rot_deg[2])), "XYZ")
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)

    return root


def _build_mossy_temple_arch(
    name: str,
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    scale: float,
    stone_mat: bpy.types.Material,
    vine_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a mossy carved ancient temple archway rising from the pond."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    root.scale = (scale, scale, scale)

    bm = bmesh.new()
    # Twin carved stepped piers
    for side in (-1.0, 1.0):
        bmesh.ops.create_cube(
            bm, size=1.0, matrix=Matrix.Translation((side * 1.45, 0.0, 1.6)) @ Matrix.Diagonal((0.95, 0.95, 3.8, 1.0))
        )
        bmesh.ops.create_cube(
            bm, size=1.0, matrix=Matrix.Translation((side * 1.45, 0.0, 0.25)) @ Matrix.Diagonal((1.25, 1.25, 0.9, 1.0))
        )
    # Corbelled arch stones & broken entablature lintel
    arch_segs = 9
    for i in range(arch_segs):
        u = i / (arch_segs - 1)
        ang = math.pi * (1.0 - u)
        ax = math.cos(ang) * 1.45
        az = 3.35 + math.sin(ang) * 1.35
        bmesh.ops.create_cube(
            bm,
            size=1.0,
            matrix=Matrix.Translation((ax, 0.0, az))
            @ Matrix.Rotation(-ang + math.pi * 0.5, 4, "Y")
            @ Matrix.Diagonal((0.68, 0.92, 0.58, 1.0)),
        )
    bm.normal_update()
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    arch = bpy.data.objects.new(f"{name}_Stone", mesh)
    bpy.context.scene.collection.objects.link(arch)
    arch.data.materials.append(stone_mat)
    scene_kit.link_to(arch, coll)
    arch.parent = root

    # Hanging jungle vine curtains draping down through the archway
    rng = random.Random(hash(name) & 0xFFFF)
    for v_idx in range(7):
        vx = rng.uniform(-1.1, 1.1)
        vy = rng.uniform(-0.35, 0.35)
        vz_top = 4.2 + rng.uniform(-0.3, 0.3)
        v_len = rng.uniform(1.6, 3.1)
        vine = scene_kit.add_energy_trail(
            f"{name}_Vine_{v_idx}",
            (vx, vy, vz_top),
            (vx + rng.uniform(-0.18, 0.18), vy + rng.uniform(-0.15, 0.15), vz_top - v_len),
            arc_lift=-0.12,
            radius=0.025,
            mat=vine_mat,
            coll=coll,
        )
        vine.parent = root

    return root


def _scatter_duckweed_and_blossoms(
    pond_radius: float,
    duckweed_mat: bpy.types.Material,
    lily_mat: bpy.types.Material,
    blossom_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build dense floating chartreuse duckweed mats, lily pads, and yellow water blossoms."""
    rng = random.Random(3501)

    # Chartreuse-green duckweed/algae surface clusters
    bm_dw = bmesh.new()
    for _ in range(520):
        px = rng.uniform(-pond_radius, pond_radius)
        py = rng.uniform(-pond_radius + 2.0, pond_radius + 4.0)
        # Keep small natural clear water channel right beside the boat
        if -1.6 < px < 1.6 and -1.0 < py < 1.0 and rng.random() < 0.55:
            continue
        r = rng.uniform(0.08, 0.34)
        rot = rng.uniform(0.0, math.tau)
        mat_p = (
            Matrix.Translation((px, py, 0.014))
            @ Matrix.Rotation(rot, 4, "Z")
            @ Matrix.Diagonal((r, r * rng.uniform(0.65, 1.2), 0.008, 1.0))
        )
        bmesh.ops.create_circle(bm_dw, cap_ends=True, cap_tris=False, segments=7, radius=1.0, matrix=mat_p)
    bm_dw.normal_update()
    dw_mesh = bpy.data.meshes.new("Pond_Duckweed_Mesh")
    bm_dw.to_mesh(dw_mesh)
    bm_dw.free()
    dw_obj = bpy.data.objects.new("Pond_Duckweed_Scatter", dw_mesh)
    bpy.context.scene.collection.objects.link(dw_obj)
    dw_obj.data.materials.append(duckweed_mat)
    scene_kit.link_to(dw_obj, coll)

    # Darker emerald lily pads
    bm_ly = bmesh.new()
    for _ in range(160):
        px = rng.uniform(-pond_radius, pond_radius)
        py = rng.uniform(-pond_radius + 2.0, pond_radius + 4.0)
        r = rng.uniform(0.11, 0.22)
        mat_p = Matrix.Translation((px, py, 0.020)) @ Matrix.Diagonal((r, r, 0.01, 1.0))
        bmesh.ops.create_circle(bm_ly, cap_ends=True, cap_tris=False, segments=9, radius=1.0, matrix=mat_p)
    bm_ly.normal_update()
    ly_mesh = bpy.data.meshes.new("Pond_LilyPads_Mesh")
    bm_ly.to_mesh(ly_mesh)
    bm_ly.free()
    ly_obj = bpy.data.objects.new("Pond_LilyPads", ly_mesh)
    bpy.context.scene.collection.objects.link(ly_obj)
    ly_obj.data.materials.append(lily_mat)
    scene_kit.link_to(ly_obj, coll)

    # Bright sunlit yellow floating blossoms dotted across the pond
    bm_fl = bmesh.new()
    for _ in range(145):
        px = rng.uniform(-pond_radius, pond_radius)
        py = rng.uniform(-pond_radius + 2.0, pond_radius + 4.0)
        r = rng.uniform(0.038, 0.072)
        bmesh.ops.create_icosphere(
            bm_fl,
            subdivisions=1,
            radius=r,
            matrix=Matrix.Translation((px, py, 0.036)) @ Matrix.Diagonal((1.0, 1.0, 0.55, 1.0)),
        )
    bm_fl.normal_update()
    fl_mesh = bpy.data.meshes.new("Pond_YellowBlossoms_Mesh")
    bm_fl.to_mesh(fl_mesh)
    bm_fl.free()
    fl_obj = bpy.data.objects.new("Pond_YellowBlossoms", fl_mesh)
    bpy.context.scene.collection.objects.link(fl_obj)
    fl_obj.data.materials.append(blossom_mat)
    scene_kit.link_to(fl_obj, coll)


def _build_canopy_gobo(coll: bpy.types.Collection) -> None:
    """Place overhead perforated leaf-gobo cards to cast real dappled forest sunlight onto pond & ruins."""
    mat_gobo = scene_kit.make_flat_mat("Mat_Canopy_ShadowGobo", (0.04, 0.08, 0.03, 1.0), roughness=0.9)
    rng = random.Random(3599)
    bm = bmesh.new()
    for _ in range(42):
        gx = rng.uniform(-12.0, 14.0)
        gy = rng.uniform(-8.0, 14.0)
        gz = rng.uniform(11.0, 15.0)
        sx = rng.uniform(0.8, 2.2)
        sy = rng.uniform(0.8, 2.2)
        rot = rng.uniform(0.0, math.tau)
        bmesh.ops.create_grid(
            bm,
            x_segments=1,
            y_segments=1,
            size=1.0,
            matrix=Matrix.Translation((gx, gy, gz)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Diagonal((sx, sy, 1.0, 1.0)),
        )
    bm.normal_update()
    mesh = bpy.data.meshes.new("Canopy_Gobo_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Canopy_Shadow_Gobo", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat_gobo)
    obj.visible_camera = False
    scene_kit.link_to(obj, coll)


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.10
    col_env = scene_kit.make_collection("REF0035_JunglePond")
    col_ruins = scene_kit.make_collection("REF0035_MossyRuins")
    col_vfx = scene_kit.make_collection("REF0035_MistPetals")
    col_lit = scene_kit.make_collection("REF0035_CamLights")

    hero_frame = max(4, round(frames * 0.50))

    # Misty golden-green morning sanctuary sky
    scene_kit.setup_world_sky(
        horizon_col=(0.56, 0.64, 0.42, 1.0),
        mid_col=(0.38, 0.48, 0.34, 1.0),
        zenith_col=(0.24, 0.34, 0.28, 1.0),
        strength=1.15,
        sun_dir=(0.42, 0.68, 0.58),
        sun_col=(1.0, 0.92, 0.64, 1.0),
        sun_glow_power=16.0,
    )

    mat_water = _make_pond_water_mat()
    mat_moss_stone = _make_mossy_stone_mat()
    mat_oak = scene_kit.make_painterly_mat(
        "Mat_Weathered_OakBoat",
        (0.10, 0.055, 0.025, 1.0),
        (0.28, 0.17, 0.085, 1.0),
        (0.48, 0.32, 0.16, 1.0),
        roughness=0.72,
        bump_strength=0.32,
        noise_scale=11.0,
    )
    mat_duckweed = scene_kit.make_painterly_mat(
        "Mat_Sunlit_Duckweed",
        (0.12, 0.28, 0.04, 1.0),
        (0.30, 0.54, 0.08, 1.0),
        (0.56, 0.74, 0.14, 1.0),
        roughness=0.68,
        noise_scale=16.0,
    )
    mat_lily = scene_kit.make_painterly_mat(
        "Mat_Emerald_LilyPad",
        (0.04, 0.16, 0.04, 1.0),
        (0.09, 0.28, 0.07, 1.0),
        (0.18, 0.42, 0.12, 1.0),
        roughness=0.52,
    )
    mat_blossom = scene_kit.make_painterly_mat(
        "Mat_Yellow_Blossom",
        (0.58, 0.46, 0.06, 1.0),
        (0.92, 0.78, 0.14, 1.0),
        (1.0, 0.94, 0.48, 1.0),
        roughness=0.45,
        emission_col=(1.0, 0.88, 0.30, 1.0),
        emission_strength=0.18,
    )
    mat_foliage = scene_kit.make_painterly_mat(
        "Mat_Jungle_Foliage",
        (0.03, 0.08, 0.02, 1.0),
        (0.08, 0.19, 0.04, 1.0),
        (0.20, 0.36, 0.08, 1.0),
        roughness=0.78,
        bump_strength=0.28,
    )

    # Emerald pond water plane
    bpy.ops.mesh.primitive_plane_add(size=70.0, location=(0.0, 2.0, 0.0))
    pond = bpy.context.active_object
    pond.name = "Sanctuary_Pond_Surface"
    pond.data.materials.append(mat_water)
    scene_kit.link_to(pond, col_env)

    # Scatter dense floating duckweed, lily pads, and yellow blossoms
    _scatter_duckweed_and_blossoms(12.5, mat_duckweed, mat_lily, mat_blossom, col_env)

    # Moored weathered wooden rowboat in midground (angled matching REF-0035)
    _build_weathered_rowboat(
        loc=(-0.55, -0.45, 0.04),
        rot_deg=(1.5, -1.0, -32.0),
        wood_mat=mat_oak,
        moss_mat=mat_moss_stone,
        coll=col_ruins,
        frames=frames,
    )

    # Mossy carved stone temple archways & submerged ruin plinths
    _build_mossy_temple_arch(
        "Ruined_Temple_Arch_Center",
        loc=(1.4, 4.6, -0.35),
        rot_deg=(0.0, 0.0, -18.0),
        scale=1.18,
        stone_mat=mat_moss_stone,
        vine_mat=mat_foliage,
        coll=col_ruins,
    )
    _build_mossy_temple_arch(
        "Ruined_Temple_Arch_Left",
        loc=(-3.4, 6.2, -0.45),
        rot_deg=(0.0, 0.0, 14.0),
        scale=1.05,
        stone_mat=mat_moss_stone,
        vine_mat=mat_foliage,
        coll=col_ruins,
    )
    _build_mossy_temple_arch(
        "Ruined_Temple_Arch_Right",
        loc=(5.4, 6.8, -0.40),
        rot_deg=(0.0, 0.0, -32.0),
        scale=1.10,
        stone_mat=mat_moss_stone,
        vine_mat=mat_foliage,
        coll=col_ruins,
    )

    # Carved temple gopuram / submerged stone blocks in misty background
    scene_kit.import_mesh(
        "SM_Dwaraka_gopuram_0",
        "Submerged_Sanctum_Gopuram",
        loc=(-0.5, 11.5, -1.8),
        rot_deg=(0.0, 0.0, 12.0),
        target_height=9.2,
        ground=False,
        mat=mat_moss_stone,
        coll=col_ruins,
    )
    for idx, (bx, by, bz, yaw, bh) in enumerate((
        (1.6, 1.3, -0.78, 28.0, 1.05),
        (-2.6, 2.4, -0.82, -15.0, 1.25),
        (3.8, 2.9, -0.70, 42.0, 1.35),
    )):
        scene_kit.import_mesh(
            "amalaka-spire-stone-optimized",
            f"Submerged_Ruins_Block_{idx}",
            loc=(bx, by, bz),
            rot_deg=(4.0, -3.0, yaw),
            target_height=bh,
            ground=False,
            mat=mat_moss_stone,
            coll=col_ruins,
        )

    # Sanctuary perimeter banyan trees placed cleanly outside central pond sightline
    for tag, loc, yaw, th in (
        ("FG_Banyan_Frame_R", (13.5, 4.5, -1.0), -35.0, 11.5),
        ("FG_Banyan_Frame_L", (-13.0, 3.5, -1.2), 48.0, 11.2),
        ("BG_Sanctuary_Tree_L", (-9.5, 11.5, -0.5), 15.0, 14.5),
        ("BG_Sanctuary_Tree_R", (9.8, 12.0, -0.5), -25.0, 14.8),
    ):
        scene_kit.import_mesh(
            "SM_Vrindavan_banyan",
            tag,
            loc=loc,
            rot_deg=(0.0, 0.0, yaw),
            target_height=th,
            ground=False,
            mat=mat_foliage,
            coll=col_env,
        )

    # Canopy gobo + dappled golden forest sunlight + misty volumetric box
    _build_canopy_gobo(col_lit)
    scene_kit.add_sun(
        "Morning_Canopy_Sun",
        rot_deg=(36.0, 22.0, -34.0),
        energy=7.5,
        color=(1.0, 0.92, 0.68),
        angle_deg=2.8,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Pond_Misty_Bounce",
        loc=(0.0, 5.5, 6.5),
        target=(0.0, 0.0, 0.2),
        energy=1200.0,
        size=8.0,
        color=(0.74, 0.92, 0.64),
        coll=col_lit,
    )
    scene_kit.add_volumetric_box(
        "Jungle_Morning_Mist",
        loc=(0.0, 4.0, 3.8),
        scale=(28.0, 30.0, 9.5),
        density=0.0045,
        color=(0.76, 0.88, 0.62, 1.0),
        anisotropy=0.64,
        coll=col_vfx,
    )

    # Drifting golden pollen & falling yellow petals
    scene_kit.add_animated_particles(
        "Floating_Forest_Petal",
        count=54,
        origin_box=((-5.5, 5.5), (-4.0, 6.5), (0.3, 4.5)),
        vel_range=((-0.12, 0.14), (-0.10, 0.12), (-0.28, -0.06)),
        radius=0.018,
        mat=mat_blossom,
        frames=frames,
        seed=35,
        streak_scale=(1.2, 0.8, 0.4),
        coll=col_vfx,
    )

    # Elevated 3/4 top-down slow hypnotic floating glide directly over the duckweed pond & moored boat
    scene_kit.add_animated_camera(
        "Hero_Cam_REF0035",
        loc_start=(3.6, -7.2, 3.85),
        loc_end=(2.8, -6.0, 3.45),
        target_start=(-0.3, 0.8, 0.55),
        target_end=(-0.3, 1.2, 0.65),
        lens_mm=34.0,
        frames=frames,
        roll_start_deg=0.0,
        roll_end_deg=0.0,
        shake_amp=0.0,
        fstop=3.5,
        coll=col_lit,
    )

    return hero_frame
