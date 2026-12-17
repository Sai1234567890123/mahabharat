"""Bespoke scene module for REF-0032: Sunlit Citadel Courtyard & Colonnade Dolly-Back.

Matches REF-0032_DcwcsI5zcYU.jpg & manifest spec:
- Ornate sunlit sandstone citadel courtyard (`SM_Dwaraka_palace_0`, `SM_Dwaraka_gopuram_0`,
  `selvF_tier_2` carved colonnade columns, overhead archways, sandstone flagstones).
- Sculpted gilded bronze-gold lion statues perched on carved plinths lining the walkway.
- Swaying crimson-and-ivory vertical cloth banners animated in afternoon breeze.
- Foreground armored warrior (`karna`) stepping across frame + patrolling armored
  soldiers (`SM_krk_kaurava_soldier`, `SM_krk_pandava_archer`) down the colonnade.
- Warm directional afternoon sunlight casting crisp colonnade shadows, subtle `Urli`
  brazier embers, floating sunlit dust motes, and slow orbital dolly pull-back camera.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


def _make_flagstone_mat() -> bpy.types.Material:
    """Warm sunlit sandstone flagstone shader with Voronoi mortar seams."""
    m = bpy.data.materials.new("Mat_Citadel_Flagstone")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.72)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 3.2
    vor.inputs["Randomness"].default_value = 0.25
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 6.0
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    stone_ramp = nt.nodes.new("ShaderNodeValToRGB")
    stone_ramp.color_ramp.elements[0].position = 0.2
    stone_ramp.color_ramp.elements[0].color = (0.36, 0.24, 0.14, 1.0)
    stone_ramp.color_ramp.elements[1].position = 0.85
    stone_ramp.color_ramp.elements[1].color = (0.76, 0.58, 0.36, 1.0)
    nt.links.new(ns.outputs["Fac"], stone_ramp.inputs["Fac"])

    grout_ramp = nt.nodes.new("ShaderNodeValToRGB")
    grout_ramp.color_ramp.elements[0].position = 0.02
    grout_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    grout_ramp.color_ramp.elements[1].position = 0.07
    grout_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(vor.outputs["Distance"], grout_ramp.inputs["Fac"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs[6].default_value = (0.14, 0.09, 0.06, 1.0)
    nt.links.new(grout_ramp.outputs["Color"], mix_col.inputs["Factor"])
    nt.links.new(stone_ramp.outputs["Color"], mix_col.inputs[7])
    nt.links.new(mix_col.outputs[2], bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.26
    nt.links.new(grout_ramp.outputs["Color"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_crimson_ivory_banner_mat() -> bpy.types.Material:
    """Two-tone crimson and ivory ceremonial citadel banner shader."""
    m = bpy.data.materials.new("Mat_Crimson_Ivory_Banner")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.68)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Central ivory stripe flanked by deep crimson borders
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.26
    ramp.color_ramp.elements[0].color = (0.58, 0.05, 0.04, 1.0)
    ramp.color_ramp.elements[1].position = 0.74
    ramp.color_ramp.elements[1].color = (0.58, 0.05, 0.04, 1.0)
    e1 = ramp.color_ramp.elements.new(0.28)
    e1.color = (0.90, 0.84, 0.72, 1.0)
    e2 = ramp.color_ramp.elements.new(0.72)
    e2.color = (0.90, 0.84, 0.72, 1.0)
    nt.links.new(sep.outputs["X"], ramp.inputs["Fac"])

    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_gilded_lion_statue(
    name: str,
    loc: tuple[float, float, float],
    rot_z_deg: float,
    stone_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a sculpted gilded lion statue atop a carved sandstone plinth."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")

    # Stepped sandstone plinth
    for tag, sx, sy, sz, pz in (("Base", 1.5, 2.2, 0.45, 0.225), ("Shaft", 1.2, 1.85, 0.95, 0.92), ("Cap", 1.4, 2.05, 0.25, 1.52)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, pz))
        p = bpy.context.active_object
        p.name = f"{name}_Plinth_{tag}"
        p.scale = (sx, sy, sz)
        p.data.materials.append(stone_mat)
        scene_kit.link_to(p, coll)
        p.parent = root

    base_z = 1.65
    # Seated gilded lion torso, chest, head, radial mane crest, and forelegs
    parts = [
        ("Haunch", "SPHERE", (0.0, -0.35, base_z + 0.36), (0.34, 0.44, 0.36), (0, 0, 0)),
        ("Chest", "SPHERE", (0.0, 0.22, base_z + 0.62), (0.40, 0.42, 0.48), (0, 0, 0)),
        ("Head", "SPHERE", (0.0, 0.48, base_z + 1.05), (0.28, 0.30, 0.28), (0, 0, 0)),
        ("Snout", "CUBE", (0.0, 0.72, base_z + 0.98), (0.22, 0.22, 0.18), (0, 0, 0)),
        ("Leg_L", "CYL", (-0.22, 0.45, base_z + 0.32), (0.11, 0.11, 0.64), (10, 0, 0)),
        ("Leg_R", "CYL", (0.22, 0.45, base_z + 0.32), (0.11, 0.11, 0.64), (10, 0, 0)),
    ]
    for ptag, shape, ploc, pscale, prot in parts:
        if shape == "SPHERE":
            bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=1.0, location=ploc)
        elif shape == "CYL":
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=1.0, depth=1.0, location=ploc)
        else:
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=ploc)
        obj = bpy.context.active_object
        obj.name = f"{name}_Lion_{ptag}"
        obj.scale = pscale
        obj.rotation_euler = Euler(tuple(math.radians(a) for a in prot), "XYZ")
        obj.data.materials.append(gold_mat)
        scene_kit.link_to(obj, coll)
        obj.parent = root

    # Radial mane crest collar
    bpy.ops.mesh.primitive_torus_add(major_radius=0.34, minor_radius=0.14, major_segments=20, minor_segments=8, location=(0.0, 0.36, base_z + 1.02), rotation=(math.radians(78.0), 0.0, 0.0))
    mane = bpy.context.active_object
    mane.name = f"{name}_Lion_Mane"
    mane.data.materials.append(gold_mat)
    scene_kit.link_to(mane, coll)
    mane.parent = root
    return root


def _build_swaying_banner(
    name: str,
    loc: tuple[float, float, float],
    rot_z_deg: float,
    banner_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    phase: float,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a crimson-ivory vertical banner hanging from a crossbar with animated breeze sway."""
    pivot = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(pivot)
    scene_kit.link_to(pivot, coll)
    pivot.location = loc

    # Bronze crossbar
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.04, depth=1.55, location=(0.0, 0.0, 0.0), rotation=(0.0, math.radians(90.0), math.radians(rot_z_deg)))
    bar = bpy.context.active_object
    bar.name = f"{name}_Bar"
    bar.data.materials.append(gold_mat)
    scene_kit.link_to(bar, coll)
    bar.parent = pivot

    # Subdivided banner cloth plane with UVs
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    cols, rows = 4, 8
    w, h = 1.25, 3.6
    grid = []
    for r in range(rows + 1):
        v = r / rows
        row = []
        for c in range(cols + 1):
            u = c / cols
            x = (u - 0.5) * w
            z = -v * h
            # Swallowtail notch at bottom
            if r == rows and 0 < c < cols:
                z += 0.38 * (1.0 - abs(u - 0.5) * 2.0)
            y = 0.08 * math.sin(v * math.pi * 2.0)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)

    for r in range(rows):
        for c in range(cols):
            f = bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
            for lp, uv in zip(f.loops, ((c / cols, r / rows), ((c + 1) / cols, r / rows), ((c + 1) / cols, (r + 1) / rows), (c / cols, (r + 1) / rows))):
                lp[uv_layer].uv = uv
    mesh = bpy.data.meshes.new(f"{name}_Cloth_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    cloth = bpy.data.objects.new(f"{name}_Cloth", mesh)
    bpy.context.scene.collection.objects.link(cloth)
    scene_kit.link_to(cloth, coll)
    cloth.data.materials.append(banner_mat)
    cloth.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")
    cloth.parent = pivot

    steps = max(4, frames // 4)
    for i in range(steps + 1):
        t = i / steps
        f = 1 + round(t * (frames - 1))
        sway = 9.0 * math.sin(t * math.tau * 1.5 + phase) + 4.0
        twist = 4.5 * math.cos(t * math.tau * 2.0 + phase)
        cloth.rotation_euler = Euler((math.radians(sway), math.radians(twist), math.radians(rot_z_deg)), "XYZ")
        cloth.keyframe_insert("rotation_euler", frame=f)
    return pivot


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("REF0032_Courtyard_Arch")
    col_props = scene_kit.make_collection("REF0032_Statues_Banners")
    col_cast = scene_kit.make_collection("REF0032_Warriors_Guards")
    col_vfx = scene_kit.make_collection("REF0032_Sunlit_Dust")
    col_lit = scene_kit.make_collection("REF0032_Lights_Cam")

    # Warm afternoon golden sunlit sky
    scene_kit.setup_world_sky(
        horizon_col=(0.98, 0.78, 0.48, 1.0),
        mid_col=(0.82, 0.74, 0.62, 1.0),
        zenith_col=(0.34, 0.48, 0.70, 1.0),
        strength=1.35,
        sun_dir=(-0.62, 0.55, 0.56),
        sun_col=(1.0, 0.88, 0.64, 1.0),
        sun_glow_power=24.0,
    )

    mat_flagstone = _make_flagstone_mat()
    mat_sandstone = scene_kit.make_painterly_mat(
        "Mat_Warm_Sandstone",
        (0.24, 0.14, 0.07, 1.0),
        (0.62, 0.42, 0.24, 1.0),
        (0.92, 0.74, 0.48, 1.0),
        roughness=0.72,
        bump_strength=0.34,
        noise_scale=9.0,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Gilded_Bronze",
        (0.28, 0.16, 0.03, 1.0),
        (0.78, 0.56, 0.14, 1.0),
        (1.0, 0.86, 0.36, 1.0),
        roughness=0.26,
        metallic=0.88,
        bump_strength=0.14,
    )
    mat_banner = _make_crimson_ivory_banner_mat()
    mat_dust = scene_kit.make_emissive_mat("Mat_Sunlit_DustMote", (1.0, 0.86, 0.56, 1.0), strength=2.6)
    mat_ember = scene_kit.make_emissive_mat("Mat_Brazier_Ember", (1.0, 0.42, 0.08, 1.0), strength=14.0)

    # Courtyard flagstone floor + stepped walkway
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=64, size=72.0, location=(0.0, 12.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Citadel_Courtyard_Floor"
    floor.data.materials.append(mat_flagstone)
    scene_kit.link_to(floor, col_env)

    # Grand citadel backdrop palaces (`SM_Dwaraka_palace_0`, `SM_Dwaraka_gopuram_0`, `SM_throne_hall`)
    scene_kit.import_mesh("SM_Dwaraka_palace_0", "Citadel_Grand_Palace", loc=(0.0, 42.0, 0.0), rot_deg=(0, 0, 180), target_height=22.0, mat=mat_sandstone, coll=col_env)
    scene_kit.import_mesh("SM_Dwaraka_gopuram_0", "Citadel_Gopuram_Left", loc=(-16.0, 36.0, 0.0), rot_deg=(0, 0, -25), target_height=18.0, mat=mat_sandstone, coll=col_env)
    scene_kit.import_mesh("SM_throne_hall", "Citadel_Colonnade_EndHall", loc=(15.0, 34.0, 0.0), rot_deg=(0, 0, 90), target_height=15.0, mat=mat_sandstone, coll=col_env)

    # Modular sandstone colonnade along Left (-X) & Right (+X) arcade flanks
    for side_x, tag in ((-7.2, "L"), (7.2, "R")):
        # Upper architrave beam & parapet
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side_x, 12.0, 7.2))
        beam = bpy.context.active_object
        beam.name = f"Colonnade_Architrave_{tag}"
        beam.scale = (1.8, 44.0, 1.2)
        beam.data.materials.append(mat_sandstone)
        scene_kit.link_to(beam, col_env)

        for bay_idx in range(7):
            py = -6.0 + bay_idx * 6.0
            scene_kit.import_mesh(
                "selvF_tier_2",
                f"Colonnade_Pillar_{tag}_{bay_idx}",
                loc=(side_x, py, 0.0),
                rot_deg=(0.0, 0.0, 90.0 if side_x > 0 else -90.0),
                target_height=6.8,
                mat=mat_sandstone,
                coll=col_env,
            )
            # Swaying crimson-ivory banners hanging between colonnade pillars
            if bay_idx < 6:
                _build_swaying_banner(
                    f"Colonnade_Banner_{tag}_{bay_idx}",
                    loc=(side_x - (1.0 if side_x > 0 else -1.0), py + 3.0, 6.2),
                    rot_z_deg=90.0,
                    banner_mat=mat_banner,
                    gold_mat=mat_gold,
                    phase=bay_idx * 0.9 + (0.0 if side_x < 0 else 1.5),
                    frames=frames,
                    coll=col_props,
                )

    # Gilded bronze-gold lion statues & Urli fire braziers lining the sunlit courtyard walkway
    for idx, (lx, ly, rz) in enumerate((
        (-4.4, 2.0, -35.0),
        (4.4, 2.0, 35.0),
        (-4.4, 14.0, -35.0),
        (4.4, 14.0, 35.0),
    )):
        _build_gilded_lion_statue(f"Gilded_Lion_Statue_{idx}", (lx, ly, 0.0), rz, mat_sandstone, mat_gold, col_props)

    for idx, (ux, uy) in enumerate(((-4.6, 8.0), (4.6, 8.0), (-4.6, 20.0))):
        scene_kit.import_mesh("Urli", f"Courtyard_Brazier_{idx}", loc=(ux, uy, 0.0), target_height=0.95, mat=mat_gold, coll=col_props)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.22, location=(ux, uy, 0.92))
        fire_bed = bpy.context.active_object
        fire_bed.name = f"Brazier_Ember_{idx}"
        fire_bed.data.materials.append(mat_ember)
        scene_kit.link_to(fire_bed, col_props)

    # Foreground armored warrior anchor stepping diagonally across courtyard (`karna`)
    fg_warrior = scene_kit.import_hero("karna", "Foreground_Armored_Warrior", loc=(-1.4, -3.5, 0.0), rot_deg=(0.0, 0.0, 18.0), target_height=1.88, ground=True, coll=col_cast)
    if fg_warrior:
        scene_kit.key_transform(fg_warrior, 1, frames, loc_start=(-1.8, -3.8, 0.0), loc_end=(0.8, -1.6, 0.0), rot_start_deg=(0, 0, 22), rot_end_deg=(0, 0, 10))

    # Armored guards patrolling down the sunlit colonnade
    guard_specs = [
        ("SM_krk_kaurava_soldier", (-2.6, 8.0, 0.0), (-2.6, 12.8, 0.0), 0.0),
        ("SM_krk_kaurava_soldier", (2.4, 10.5, 0.0), (2.4, 6.2, 0.0), 180.0),
        ("SM_krk_pandava_archer", (-0.8, 17.0, 0.0), (1.8, 17.5, 0.0), -85.0),
        ("SM_krk_kaurava_soldier", (3.2, 20.0, 0.0), (3.2, 23.5, 0.0), 0.0),
    ]
    for idx, (stem, p0, p1, rz) in enumerate(guard_specs):
        g = scene_kit.import_mesh(stem, f"Patrol_Guard_{idx}", loc=p0, rot_deg=(0.0, 0.0, rz), target_height=1.84, ground=True, coll=col_cast)
        if g:
            scene_kit.key_transform(g, 1, frames, loc_start=p0, loc_end=p1)

    # Warm directional afternoon sunlight casting crisp diagonal colonnade shadows
    scene_kit.add_sun("Afternoon_Citadel_Sun", rot_deg=(54.0, -18.0, 128.0), energy=7.2, color=(1.0, 0.86, 0.58), angle_deg=1.8, coll=col_lit)
    scene_kit.add_area_light("Arcade_Shadow_Fill", loc=(6.5, 4.0, 5.5), target=(-2.0, 8.0, 1.5), energy=950.0, size=8.0, color=(0.56, 0.68, 0.94), coll=col_lit)

    # Volumetric sunlight shafts + floating sunlit dust motes
    scene_kit.add_volumetric_box("Citadel_SunShaft_Vol", loc=(0.0, 12.0, 5.5), scale=(28.0, 48.0, 14.0), density=0.0068, color=(1.0, 0.84, 0.58, 1.0), anisotropy=0.68, coll=col_vfx)
    scene_kit.add_animated_particles("Courtyard_DustMote", 80, ((-6.0, 6.0), (-4.0, 26.0), (0.3, 5.5)), ((-0.15, 0.25), (-0.1, 0.2), (0.05, 0.22)), 0.025, mat_dust, frames=frames, seed=322, coll=col_vfx)

    # Elevated three-quarter courtyard slow orbital dolly pull-back camera
    scene_kit.add_animated_camera(
        "Hero_Cam_REF0032",
        loc_start=(2.8, -7.8, 3.35),
        loc_end=(-2.4, -11.4, 4.45),
        target_start=(-0.6, 5.5, 1.65),
        target_end=(0.4, 11.5, 2.25),
        lens_mm=32.0,
        frames=frames,
        roll_start_deg=0.0,
        roll_end_deg=0.0,
        fstop=4.5,
        coll=col_lit,
    )

    return max(1, round(frames * 0.55))
