"""Bespoke Blender scene module for REF-0041: Varanasi Sacred Riverfront Dawn & Ganga Aarti Montage.

Matches work/contact_sheets/REF-0041_Dephki1sP6I.jpg & manifest spec:
- Heavy teal-and-amber cinematic color grading: deep cyan-teal shadows paired with
  blazing golden-amber sunrise backlight, saffron orange flags, and warm torchlight gold.
- Dark reflective Ganges river plane catching shimmering amber sunrise reflections and
  glowing pools from 28 floating brass/leaf `diyas` drifting with the current.
- Modular stepped stone Varanasi ghats descending to the water, backed by misty temple
  shikhara spires (`SM_Dwaraka_gold_shikhara_0`, `SM_Dwaraka_gopuram_0`,
  `amalaka-spire-stone-optimized`).
- Wooden Varanasi rowboat (`nauka`) gliding across the river with a silhouetted boatman
  (`arjuna_bare`) and fluttering saffron-orange triangular flag, plus distant rowboats.
- Blazing multi-tiered brass Ganga Aarti oil lamps (`Urli` bowls + brass column +
  flickering flame cones) on the main ghat landing with priest & pilgrim silhouettes.
- Flock of soaring dawn river birds, volumetric incense/morning mist haze, and low
  river-level 28mm smooth gimbal glide skimming over floating diyas toward the ghats.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix

import scene_kit


def _make_ganges_water_mat(name: str = "Mat_Ganges_ReflectiveWater") -> bpy.types.Material:
    """Create dark cyan-teal reflective river water with gentle rippling normal waves."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Base Color", (0.012, 0.045, 0.058, 1.0))
    scene_kit._set_bsdf(bsdf, "Roughness", 0.08)
    scene_kit._set_bsdf(bsdf, "IOR", 1.333)
    scene_kit._set_bsdf(bsdf, "Specular IOR Level", 0.72)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns1 = nt.nodes.new("ShaderNodeTexNoise")
    ns1.inputs["Scale"].default_value = 4.2
    ns1.inputs["Detail"].default_value = 5.0
    ns2 = nt.nodes.new("ShaderNodeTexWave")
    ns2.wave_type = "BANDS"
    ns2.inputs["Scale"].default_value = 6.5
    ns2.inputs["Distortion"].default_value = 3.2

    add_h = nt.nodes.new("ShaderNodeMath")
    add_h.operation = "ADD"
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.09
    bmp.inputs["Distance"].default_value = 0.05

    nt.links.new(tc.outputs["Object"], ns1.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], ns2.inputs["Vector"])
    nt.links.new(ns1.outputs["Fac"], add_h.inputs[0])
    nt.links.new(ns2.outputs["Fac"], add_h.inputs[1])
    nt.links.new(add_h.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_varanasi_ghat_steps(
    stone_mat: bpy.types.Material,
    trim_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build modular stepped stone ghat terraces, river pavilions, and landing piers."""
    bm = bmesh.new()
    # Stepped ghats running along +Y riverbank (y = 6..26, x = -28..28)
    num_steps = 12
    for s in range(num_steps):
        y_pos = 7.0 + s * 0.95
        z_top = 0.25 + s * 0.36
        bmesh.ops.create_cube(
            bm,
            size=1.0,
            matrix=Matrix.Translation((0.0, y_pos, z_top * 0.5 - 0.35))
            @ Matrix.Diagonal((58.0, 1.05, z_top + 0.35, 1.0)),
        )

    # Upper ghat esplanade promenade & stone retaining wall
    bmesh.ops.create_cube(
        bm,
        size=1.0,
        matrix=Matrix.Translation((0.0, 24.0, 2.2)) @ Matrix.Diagonal((60.0, 12.0, 4.8, 1.0)),
    )

    # Carved riverside chhatri pavilion pillars along the landing
    for px in (-12.0, -5.5, 4.5, 11.5):
        bmesh.ops.create_cube(
            bm,
            size=1.0,
            matrix=Matrix.Translation((px, 11.5, 2.5)) @ Matrix.Diagonal((1.6, 1.6, 3.2, 1.0)),
        )
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            segments=12,
            radius1=1.45,
            radius2=0.18,
            depth=1.45,
            matrix=Matrix.Translation((px, 11.5, 4.8)),
        )

    bm.normal_update()
    mesh = bpy.data.meshes.new("Varanasi_Ghats_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    ghat = bpy.data.objects.new("Varanasi_Ghat_Steps", mesh)
    bpy.context.scene.collection.objects.link(ghat)
    ghat.data.materials.append(stone_mat)
    scene_kit.link_to(ghat, coll)

    # Low stone landing pier projecting into the Ganga for the Aarti lamps
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(1.8, 5.8, 0.32))
    pier = bpy.context.active_object
    pier.name = "Aarti_Landing_Pier"
    pier.scale = (7.2, 3.2, 0.72)
    pier.data.materials.append(trim_mat)
    scene_kit.link_to(pier, coll)


def _build_wooden_rowboat(
    name: str,
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    scale: float,
    wood_mat: bpy.types.Material,
    flag_mat: bpy.types.Material | None,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a curved wooden Varanasi rowboat (nauka) with optional saffron flag."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    root.scale = (scale, scale, scale)

    # Sculpted curved hull from subdivided cube
    bm = bmesh.new()
    segs_x = 12
    for i in range(segs_x):
        u0 = i / segs_x
        u1 = (i + 1) / segs_x
        um = 0.5 * (u0 + u1)
        x = (um - 0.5) * 4.2
        taper = math.sin(um * math.pi) ** 0.75
        w = max(0.08, 1.05 * taper)
        z_curve = 0.25 * ((um - 0.5) * 2.0) ** 2
        bmesh.ops.create_cube(
            bm,
            size=1.0,
            matrix=Matrix.Translation((x, 0.0, 0.12 + z_curve))
            @ Matrix.Diagonal((4.3 / segs_x, w, 0.34, 1.0)),
        )
    bm.normal_update()
    mesh = bpy.data.meshes.new(f"{name}_Hull_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    hull = bpy.data.objects.new(f"{name}_Hull", mesh)
    bpy.context.scene.collection.objects.link(hull)
    hull.data.materials.append(wood_mat)
    scene_kit.link_to(hull, coll)
    hull.parent = root

    # Wooden oar resting across gunwale
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=8,
        radius=0.025,
        depth=2.6,
        location=(0.2, -0.55, 0.45),
        rotation=(math.radians(62.0), math.radians(15.0), 0.0),
    )
    oar = bpy.context.active_object
    oar.name = f"{name}_Oar"
    oar.data.materials.append(wood_mat)
    scene_kit.link_to(oar, coll)
    oar.parent = root

    if flag_mat is not None:
        # Tall bamboo flagpole & triangular saffron banner
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.022, depth=2.1, location=(-1.55, 0.0, 1.25))
        pole = bpy.context.active_object
        pole.name = f"{name}_Flagpole"
        pole.data.materials.append(wood_mat)
        scene_kit.link_to(pole, coll)
        pole.parent = root

        bm_f = bmesh.new()
        v0 = bm_f.verts.new((-1.55, 0.0, 2.25))
        v1 = bm_f.verts.new((-1.55, 0.0, 1.65))
        v2 = bm_f.verts.new((-0.65, 0.14, 1.98))
        bm_f.faces.new((v0, v1, v2))
        bm_f.normal_update()
        mf = bpy.data.meshes.new(f"{name}_Flag_Mesh")
        bm_f.to_mesh(mf)
        bm_f.free()
        flag = bpy.data.objects.new(f"{name}_SaffronFlag", mf)
        bpy.context.scene.collection.objects.link(flag)
        flag.data.materials.append(flag_mat)
        scene_kit.link_to(flag, coll)
        flag.parent = root

    return root


def _build_aarti_lamp_stand(
    name: str,
    loc: tuple[float, float, float],
    brass_mat: bpy.types.Material,
    flame_mat: bpy.types.Material,
    frames: int,
    coll_hero: bpy.types.Collection,
    coll_lit: bpy.types.Collection,
) -> None:
    """Build a multi-tiered blazing brass Ganga Aarti lamp stand with animated flame glow."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll_hero)
    root.location = loc

    # Brass pedestal column
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.06, depth=1.35, location=(0.0, 0.0, 0.68))
    col = bpy.context.active_object
    col.name = f"{name}_Stem"
    col.data.materials.append(brass_mat)
    scene_kit.link_to(col, coll_hero)
    col.parent = root

    # Tiered flame bowls & blazing fire cones
    for tier_z, rad, n_flames in ((0.95, 0.28, 6), (1.35, 0.18, 4)):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rad,
            minor_radius=0.025,
            major_segments=24,
            minor_segments=8,
            location=(0.0, 0.0, tier_z),
        )
        ring = bpy.context.active_object
        ring.name = f"{name}_Ring_{tier_z:.2f}"
        ring.data.materials.append(brass_mat)
        scene_kit.link_to(ring, coll_hero)
        ring.parent = root

        for f_i in range(n_flames):
            ang = (f_i / n_flames) * math.tau
            fx = math.cos(ang) * rad
            fy = math.sin(ang) * rad
            bpy.ops.mesh.primitive_cone_add(
                vertices=8,
                radius1=0.045,
                radius2=0.004,
                depth=0.22,
                location=(fx, fy, tier_z + 0.10),
            )
            fl = bpy.context.active_object
            fl.name = f"{name}_Flame_{tier_z:.2f}_{f_i}"
            fl.visible_shadow = False
            fl.data.materials.append(flame_mat)
            scene_kit.link_to(fl, coll_hero)
            fl.parent = root

    # Flickering warm orange-gold point light
    pt = scene_kit.add_point_light(
        f"{name}_FireLight",
        loc=(loc[0], loc[1] - 0.15, loc[2] + 1.35),
        energy=520.0,
        color=(1.0, 0.45, 0.08),
        radius=0.45,
        coll=coll_lit,
    )
    for f, mul in ((1, 0.85), (max(2, frames // 3), 1.25), (max(3, (2 * frames) // 3), 0.92), (frames, 1.18)):
        pt.data.energy = 520.0 * mul
        pt.data.keyframe_insert("energy", frame=f)


def _add_floating_diyas(
    count: int,
    brass_mat: bpy.types.Material,
    flame_mat: bpy.types.Material,
    frames: int,
    coll_vfx: bpy.types.Collection,
    coll_lit: bpy.types.Collection,
) -> None:
    """Scatter glowing floating leaf-bowl diyas drifting slowly on the Ganges surface."""
    rng = random.Random(4109)
    for i in range(count):
        dx = rng.uniform(-7.5, 6.5)
        dy = rng.uniform(-7.0, 3.8)

        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.08, depth=0.035, location=(dx, dy, 0.015))
        cup = bpy.context.active_object
        cup.name = f"Diya_Cup_{i:02d}"
        cup.data.materials.append(brass_mat)
        scene_kit.link_to(cup, coll_vfx)

        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.025, radius2=0.003, depth=0.10, location=(dx, dy, 0.07))
        fl = bpy.context.active_object
        fl.name = f"Diya_Flame_{i:02d}"
        fl.visible_shadow = False
        fl.data.materials.append(flame_mat)
        scene_kit.link_to(fl, coll_vfx)
        fl.parent = cup

        # Gentle downstream river drift
        scene_kit.key_transform(
            cup,
            1,
            frames,
            loc_start=(dx, dy, 0.015),
            loc_end=(dx - rng.uniform(0.35, 0.85), dy + rng.uniform(-0.15, 0.20), 0.02),
        )

    # Warm foreground diya pool light reflecting on dark water
    scene_kit.add_point_light(
        "Foreground_Diyas_Glow",
        loc=(-0.5, -3.6, 0.45),
        energy=180.0,
        color=(1.0, 0.56, 0.14),
        radius=0.8,
        coll=coll_lit,
    )


def _add_soaring_dawn_birds(
    count: int,
    bird_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Create silhouetted river birds soaring across the golden-amber dawn sky."""
    rng = random.Random(4141)
    for i in range(count):
        bm = bmesh.new()
        v0 = bm.verts.new((-0.24, 0.0, 0.08))
        v1 = bm.verts.new((0.0, 0.05, 0.0))
        v2 = bm.verts.new((0.24, 0.0, 0.08))
        v3 = bm.verts.new((0.0, -0.10, 0.02))
        bm.faces.new((v0, v1, v3))
        bm.faces.new((v1, v2, v3))
        bm.normal_update()
        mesh = bpy.data.meshes.new(f"Dawn_Bird_{i:02d}_Mesh")
        bm.to_mesh(mesh)
        bm.free()

        b = bpy.data.objects.new(f"Dawn_Bird_{i:02d}", mesh)
        bpy.context.scene.collection.objects.link(b)
        b.data.materials.append(bird_mat)
        scene_kit.link_to(b, coll)
        bx = rng.uniform(-16.0, 14.0)
        by = rng.uniform(16.0, 34.0)
        bz = rng.uniform(4.8, 12.5)
        s = rng.uniform(0.65, 1.35)
        b.scale = (s, s, s)
        scene_kit.key_transform(
            b,
            1,
            frames,
            loc_start=(bx, by, bz),
            loc_end=(bx + rng.uniform(1.8, 4.2), by - rng.uniform(0.8, 2.0), bz + rng.uniform(0.3, 1.2)),
            rot_start_deg=(0.0, rng.uniform(-12.0, 12.0), 0.0),
            rot_end_deg=(0.0, rng.uniform(-18.0, 18.0), 0.0),
        )


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.25

    col_river = scene_kit.make_collection("REF0041_GangesRiver")
    col_ghats = scene_kit.make_collection("REF0041_VaranasiGhats")
    col_ritual = scene_kit.make_collection("REF0041_BoatsAndAarti")
    col_vfx = scene_kit.make_collection("REF0041_DiyasMistBirds")
    col_lit = scene_kit.make_collection("REF0041_TealAmberLights")

    # Golden-amber sunrise horizon transitioning up into deep teal-cyan dawn zenith
    scene_kit.setup_world_sky(
        horizon_col=(1.0, 0.56, 0.14, 1.0),
        mid_col=(0.45, 0.34, 0.28, 1.0),
        zenith_col=(0.04, 0.18, 0.26, 1.0),
        strength=1.15,
        sun_dir=(0.24, 0.94, 0.16),
        sun_col=(1.0, 0.72, 0.28, 1.0),
        sun_glow_power=26.0,
    )

    mat_water = _make_ganges_water_mat()
    mat_ghat_stone = scene_kit.make_painterly_mat(
        "Mat_Varanasi_Sandstone",
        (0.05, 0.11, 0.14, 1.0),
        (0.14, 0.22, 0.24, 1.0),
        (0.36, 0.30, 0.22, 1.0),
        roughness=0.78,
        bump_strength=0.35,
        noise_scale=7.0,
    )
    mat_ghat_trim = scene_kit.make_painterly_mat(
        "Mat_Ghat_WetStone",
        (0.03, 0.08, 0.11, 1.0),
        (0.08, 0.16, 0.19, 1.0),
        (0.20, 0.24, 0.24, 1.0),
        roughness=0.45,
        bump_strength=0.28,
    )
    mat_wood = scene_kit.make_painterly_mat(
        "Mat_Boat_WeatheredWood",
        (0.03, 0.02, 0.015, 1.0),
        (0.09, 0.06, 0.04, 1.0),
        (0.18, 0.12, 0.07, 1.0),
        roughness=0.72,
    )
    mat_saffron = scene_kit.make_painterly_mat(
        "Mat_Saffron_Flag",
        (0.68, 0.18, 0.02, 1.0),
        (0.96, 0.36, 0.04, 1.0),
        (1.0, 0.56, 0.12, 1.0),
        roughness=0.55,
        emission_col=(1.0, 0.36, 0.04, 1.0),
        emission_strength=0.45,
    )
    mat_brass = scene_kit.make_painterly_mat(
        "Mat_Aarti_Brass",
        (0.24, 0.14, 0.03, 1.0),
        (0.76, 0.52, 0.14, 1.0),
        (1.0, 0.82, 0.36, 1.0),
        roughness=0.28,
        metallic=0.88,
    )
    mat_flame = scene_kit.make_emissive_mat("Mat_Aarti_Diya_Flame", (1.0, 0.52, 0.08, 1.0), strength=20.0)
    mat_silhouette = scene_kit.make_flat_mat("Mat_Silhouette_Dark", (0.018, 0.026, 0.032, 1.0), roughness=0.85)

    # Dark reflective Ganges water surface
    bpy.ops.mesh.primitive_plane_add(size=240.0, location=(0.0, 0.0, 0.0))
    river = bpy.context.active_object
    river.name = "Ganges_River_Water"
    river.data.materials.append(mat_water)
    scene_kit.link_to(river, col_river)

    # Stepped Varanasi ghats & towering misty riverside temple spires
    _build_varanasi_ghat_steps(mat_ghat_stone, mat_ghat_trim, col_ghats)

    scene_kit.import_mesh(
        "SM_Dwaraka_gold_shikhara_0",
        "Varanasi_Main_Shikhara",
        loc=(-7.5, 16.5, 3.8),
        rot_deg=(0.0, 0.0, -10.0),
        target_height=12.5,
        ground=True,
        mat=mat_ghat_stone,
        coll=col_ghats,
    )
    scene_kit.import_mesh(
        "SM_Dwaraka_gopuram_0",
        "Varanasi_Ghat_Gopuram",
        loc=(10.5, 18.0, 3.8),
        rot_deg=(0.0, 0.0, 12.0),
        target_height=10.5,
        ground=True,
        mat=mat_ghat_stone,
        coll=col_ghats,
    )
    scene_kit.import_mesh(
        "amalaka-spire-stone-optimized",
        "Varanasi_Stone_Spire",
        loc=(-18.0, 22.0, 3.8),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=9.2,
        ground=True,
        mat=mat_ghat_stone,
        coll=col_ghats,
    )

    # Foreground saffron-flagged Varanasi rowboat gliding gently across the river
    hero_boat = _build_wooden_rowboat(
        "Ghat_Hero_Rowboat",
        loc=(-1.35, -0.85, 0.02),
        rot_deg=(0.0, 0.0, 14.0),
        scale=1.0,
        wood_mat=mat_wood,
        flag_mat=mat_saffron,
        coll=col_ritual,
    )
    boatman = scene_kit.import_hero(
        "arjuna_bare",
        "Silhouetted_Boatman",
        loc=(0.55, 0.0, 0.25),
        rot_deg=(12.0, 0.0, 75.0),
        target_height=1.65,
        ground=True,
        mat=mat_silhouette,
        coll=col_ritual,
    )
    if boatman:
        boatman.parent = hero_boat

    scene_kit.key_transform(
        hero_boat,
        1,
        frames,
        loc_start=(-1.75, -0.95, 0.02),
        loc_end=(-0.75, -0.35, 0.03),
        rot_start_deg=(-1.2, 0.8, 14.0),
        rot_end_deg=(1.2, -0.8, 11.0),
    )

    # Distant silhouetted rowboats in the dawn mist
    for idx, (bx, by, yaw) in enumerate(((5.8, 2.6, -22.0), (-9.2, 3.8, 8.0))):
        _build_wooden_rowboat(
            f"Distant_Rowboat_{idx}",
            loc=(bx, by, 0.02),
            rot_deg=(0.0, 0.0, yaw),
            scale=0.85,
            wood_mat=mat_silhouette,
            flag_mat=None,
            coll=col_ritual,
        )

    # Blazing Ganga Aarti multi-tiered brass lamps & priest silhouettes on the ghat pier
    for idx, lx in enumerate((0.4, 2.0, 3.6)):
        _build_aarti_lamp_stand(
            f"Ganga_Aarti_Lamp_{idx}",
            loc=(lx, 4.8, 0.68),
            brass_mat=mat_brass,
            flame_mat=mat_flame,
            frames=frames,
            coll_hero=col_ritual,
            coll_lit=col_lit,
        )

    for idx, (px, py, yaw, h, pz) in enumerate((
        (1.2, 5.6, 175.0, 1.78, 0.68),
        (2.8, 5.7, 165.0, 1.75, 0.68),
        (-3.6, 8.2, 180.0, 1.70, 0.62),
        (-4.9, 9.2, 172.0, 1.66, 0.98),
        (5.4, 8.8, -168.0, 1.72, 0.98),
    )):
        scene_kit.import_hero(
            "krishna" if idx < 2 else "arjuna_bare",
            f"Ghat_Pilgrim_Silhouette_{idx}",
            loc=(px, py, pz),
            rot_deg=(0.0, 0.0, yaw),
            target_height=h,
            ground=True,
            mat=mat_silhouette,
            coll=col_ritual,
        )

    # Floating glowing diyas on the dark water & soaring river birds
    _add_floating_diyas(28, mat_brass, mat_flame, frames, col_vfx, col_lit)
    _add_soaring_dawn_birds(18, mat_silhouette, frames, col_vfx)

    # Teal-and-amber lighting: blazing golden dawn backlight + cold cyan-teal ghat fill
    scene_kit.add_sun(
        "Amber_Dawn_Backlight",
        rot_deg=(81.0, 6.0, 166.0),
        energy=3.2,
        color=(1.0, 0.56, 0.14),
        angle_deg=3.5,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Cyan_Teal_Ghat_Fill",
        loc=(-10.0, -9.0, 5.5),
        target=(0.0, 8.0, 2.2),
        energy=1850.0,
        size=10.0,
        color=(0.06, 0.58, 0.78),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Teal_Water_SkimFill",
        loc=(8.0, -8.5, 3.2),
        target=(-1.5, 1.0, 1.0),
        energy=1150.0,
        size=7.0,
        color=(0.06, 0.52, 0.72),
        coll=col_lit,
    )

    # Volumetric teal-amber dawn & incense river mist
    scene_kit.add_volumetric_box(
        "Varanasi_Dawn_Mist",
        loc=(0.0, 8.0, 4.5),
        scale=(52.0, 46.0, 12.0),
        density=0.011,
        color=(0.45, 0.62, 0.66, 1.0),
        anisotropy=0.72,
        coll=col_vfx,
    )

    # Floating pyre/aarti golden sparks rising from the ghats
    scene_kit.add_animated_particles(
        "Aarti_Spark",
        count=38,
        origin_box=((-1.0, 4.8), (4.2, 6.2), (1.2, 2.8)),
        vel_range=((-0.25, 0.25), (-0.25, 0.15), (0.65, 1.65)),
        radius=0.020,
        mat=mat_flame,
        frames=frames,
        seed=41,
        coll=col_vfx,
    )

    # Low river-level 28mm gimbal glide skimming over floating diyas toward boat & Aarti ghats
    scene_kit.add_animated_camera(
        "Riverfront_Gimbal_Cam_REF0041",
        loc_start=(-0.6, -7.8, 0.78),
        loc_end=(0.4, -4.4, 1.15),
        target_start=(-0.4, 3.2, 1.45),
        target_end=(0.6, 5.5, 1.68),
        lens_mm=28.0,
        frames=frames,
        shake_amp=0.008,
        fstop=2.8,
        coll=col_lit,
    )

    return max(1, round(frames * 0.55))
