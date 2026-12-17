"""Bespoke Blender scene module for REF-0034: Colossal Gada Cavern Skylight & Panchmukhi Hanuman.

Matches work/contact_sheets/REF-0034_DgJ5YGwGgQs.jpg & manifest spec:
- Extreme low-angle deity/temple scale composition inside a deeply carved ancient
  stone temple cavern pierced by a circular rocky skylight oculus.
- Volumetric golden god-rays pouring down onto a colossal suspended high-relief
  Vishwakarma golden Gada and illuminating a robed foreground acolyte seen from behind.
- Towering five-headed Panchmukhi Hanuman (`hanuman` + sculpted Lion, Boar, Garuda,
  and Hayagriva flanking heads + ornate Panchmukhi crown & sunburst halo) gripping
  a massive embossed golden Gada (`SM_krk_gada` + custom filigree mace head) amidst
  rising fire embers and crumbling cavern debris.
- Burnished antique gold, deep temple umber, crimson vermilion, and sunlit ivory palette.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_vishwakarma_gada(
    name: str,
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    scale_factor: float,
    gold_mat: bpy.types.Material,
    bronze_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a sculpted high-relief Vishwakarma Gada with fluted lobes, filigree collars, and finial."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    root.scale = (scale_factor, scale_factor, scale_factor)

    # Tapered shaft with carved grip rings
    bpy.ops.mesh.primitive_cone_add(
        vertices=16,
        radius1=0.09,
        radius2=0.14,
        depth=3.4,
        location=(0.0, 0.0, 0.0),
    )
    shaft = bpy.context.active_object
    shaft.name = f"{name}_Shaft"
    shaft.data.materials.append(bronze_mat)
    scene_kit.link_to(shaft, coll)
    shaft.parent = root

    for z_ring, r_ring in ((-1.45, 0.13), (-0.75, 0.12), (0.35, 0.16), (0.95, 0.24), (2.15, 0.22)):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r_ring,
            minor_radius=0.036,
            major_segments=24,
            minor_segments=8,
            location=(0.0, 0.0, z_ring),
        )
        ring = bpy.context.active_object
        ring.name = f"{name}_Collar_{z_ring:+.2f}"
        ring.data.materials.append(gold_mat)
        scene_kit.link_to(ring, coll)
        ring.parent = root

    # Ornate fluted bulbous mace head (16 vertical relief ribs + embossed lotus studs)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=0.68)
    for v in bm.verts:
        ang = math.atan2(v.co.y, v.co.x)
        rib = 1.0 + 0.11 * math.cos(ang * 12.0)
        lotus = 1.0 + 0.06 * math.sin((v.co.z / 0.68) * math.pi * 4.0)
        v.co.x *= rib * lotus
        v.co.y *= rib * lotus
        v.co.z *= 1.18
    bm.normal_update()
    head_mesh = bpy.data.meshes.new(f"{name}_BulbMesh")
    bm.to_mesh(head_mesh)
    bm.free()

    bulb = bpy.data.objects.new(f"{name}_MaceBulb", head_mesh)
    bpy.context.scene.collection.objects.link(bulb)
    bulb.location = (0.0, 0.0, 1.55)
    bulb.data.materials.append(gold_mat)
    scene_kit.link_to(bulb, coll)
    bulb.parent = root

    # Top kalasha spire finial
    bpy.ops.mesh.primitive_cone_add(
        vertices=16,
        radius1=0.20,
        radius2=0.015,
        depth=0.72,
        location=(0.0, 0.0, 2.52),
    )
    finial = bpy.context.active_object
    finial.name = f"{name}_Finial"
    finial.data.materials.append(gold_mat)
    scene_kit.link_to(finial, coll)
    finial.parent = root

    return root


def _build_cavern_skylight_shaft(
    stone_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build carved stone temple cavern walls & jagged circular ceiling oculus shaft."""
    bm = bmesh.new()
    rng = random.Random(3401)

    # Ringed stepped temple cavern shaft walls opening at wide circular skylight (z ~ 17.5)
    # Leave front -Y arch open for unobstructed extreme low-angle framing
    rings = 8
    segs = 24
    verts_grid = []
    for r_idx in range(rings):
        t = r_idx / (rings - 1)
        z = t * 17.5
        rad = 13.5 - 6.0 * (t ** 1.25)
        row = []
        for s in range(segs):
            ang = -math.pi * 0.18 + (s / (segs - 1)) * math.pi * 1.36
            jag = rng.uniform(-0.45, 0.45) * (0.4 + 0.6 * t)
            x = math.cos(ang) * (rad + jag)
            y = math.sin(ang) * (rad + jag) + 4.0
            row.append(bm.verts.new((x, y, z)))
        verts_grid.append(row)

    for r_idx in range(rings - 1):
        for s in range(segs - 1):
            bm.faces.new((
                verts_grid[r_idx][s],
                verts_grid[r_idx][s + 1],
                verts_grid[r_idx + 1][s + 1],
                verts_grid[r_idx + 1][s],
            ))

    # Carved overhead ceiling rim around the bright circular oculus opening
    for s in range(segs - 1):
        ang0 = -math.pi * 0.18 + (s / (segs - 1)) * math.pi * 1.36
        ang1 = -math.pi * 0.18 + ((s + 1) / (segs - 1)) * math.pi * 1.36
        v0 = bm.verts.new((math.cos(ang0) * 7.2, math.sin(ang0) * 7.2 + 4.0, 17.5))
        v1 = bm.verts.new((math.cos(ang1) * 7.2, math.sin(ang1) * 7.2 + 4.0, 17.5))
        v2 = bm.verts.new((math.cos(ang1) * 18.0, math.sin(ang1) * 18.0 + 4.0, 18.5))
        v3 = bm.verts.new((math.cos(ang0) * 18.0, math.sin(ang0) * 18.0 + 4.0, 18.5))
        bm.faces.new((v0, v1, v2, v3))

    bm.normal_update()
    mesh = bpy.data.meshes.new("Cavern_Skylight_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    cavern = bpy.data.objects.new("Cavern_Skylight_Shaft", mesh)
    bpy.context.scene.collection.objects.link(cavern)
    cavern.data.materials.append(stone_mat)
    scene_kit.link_to(cavern, coll)

    # Carved temple pillars & broken plinths flanking the inner sanctum
    for px, py, h, yaw in (
        (-5.2, 1.5, 8.8, 12.0),
        (5.2, 1.5, 8.8, -12.0),
        (-4.2, 6.2, 9.6, 20.0),
        (4.2, 6.2, 9.6, -20.0),
    ):
        scene_kit.import_mesh(
            "SM_colossal_plinth",
            f"Sanctum_PillarBase_{px:+.0f}_{py:+.0f}",
            loc=(px, py, 0.0),
            rot_deg=(0.0, 0.0, yaw),
            target_height=2.2,
            mat=stone_mat,
            coll=coll,
        )
        scene_kit.import_mesh(
            "amalaka-spire-stone-optimized",
            f"Sanctum_CarvedSpire_{px:+.0f}_{py:+.0f}",
            loc=(px, py, 2.0),
            rot_deg=(0.0, 0.0, yaw),
            target_height=h,
            mat=stone_mat,
            coll=coll,
        )

    # Central stepped rock altar dais for Panchmukhi Hanuman
    scene_kit.import_mesh(
        "SM_colossal_plinth",
        "Panchmukhi_Altar_Dais",
        loc=(0.0, 2.8, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=1.15,
        mat=gold_mat,
        coll=coll,
    )


def _build_panchmukhi_crown_and_halo(
    loc: tuple[float, float, float],
    gold_mat: bpy.types.Material,
    bronze_mat: bpy.types.Material,
    crimson_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Sculpt the flanking four deity heads (Narasimha, Varaha, Garuda, Hayagriva) + ornate sunburst halo."""
    root = bpy.data.objects.new("Panchmukhi_Aspect_Crown", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    # Four flanking sacred animal-deity heads & tiered golden mukutas
    flank_specs = [
        ("Narasimha_L", (-0.52, 0.06, 0.04), -26.0),
        ("Varaha_IL",   (-0.27, 0.02, 0.08), -12.0),
        ("Garuda_IR",   (0.27, 0.02, 0.08),   12.0),
        ("Hayagriva_R", (0.52, 0.06, 0.04),   26.0),
    ]
    for tag, pos, yaw in flank_specs:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.145, location=pos)
        hd = bpy.context.active_object
        hd.name = f"Panchmukhi_{tag}_Head"
        hd.scale = (0.90, 1.25, 1.05)
        hd.rotation_euler = Euler((0.0, 0.0, math.radians(yaw)), "XYZ")
        hd.data.materials.append(bronze_mat)
        scene_kit.link_to(hd, coll)
        hd.parent = root

        # Crown mukuta spire on each head
        bpy.ops.mesh.primitive_cone_add(
            vertices=12,
            radius1=0.11,
            radius2=0.015,
            depth=0.34,
            location=(pos[0], pos[1], pos[2] + 0.25),
        )
        cr = bpy.context.active_object
        cr.name = f"Panchmukhi_{tag}_Crown"
        cr.data.materials.append(gold_mat)
        scene_kit.link_to(cr, coll)
        cr.parent = root

    # Ornate Prabhavali sunburst halo behind the 5 heads (matching Slide 6)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.18,
        minor_radius=0.055,
        major_segments=48,
        minor_segments=10,
        location=(0.0, 0.28, 0.15),
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    halo_ring = bpy.context.active_object
    halo_ring.name = "Panchmukhi_Sunburst_Ring"
    halo_ring.data.materials.append(gold_mat)
    scene_kit.link_to(halo_ring, coll)
    halo_ring.parent = root

    for i in range(24):
        ang = -math.pi * 0.12 + (i / 23.0) * math.pi * 1.24
        rx = math.cos(ang) * 1.38
        rz = math.sin(ang) * 1.38 + 0.15
        bpy.ops.mesh.primitive_cone_add(
            vertices=6,
            radius1=0.055,
            radius2=0.006,
            depth=0.48,
            location=(rx, 0.30, rz),
            rotation=(0.0, math.radians(90.0) - ang, 0.0),
        )
        ray = bpy.context.active_object
        ray.name = f"Sunburst_Ray_{i:02d}"
        ray.data.materials.append(gold_mat if i % 2 == 0 else crimson_mat)
        scene_kit.link_to(ray, coll)
        ray.parent = root

    return root


def _build_robed_watcher_cloak(mat: bpy.types.Material, coll: bpy.types.Collection) -> bpy.types.Object:
    """Sculpt a dramatic crimson-gold temple robe trailing behind the foreground watcher."""
    bm = bmesh.new()
    rows, cols = 10, 8
    grid = []
    for r in range(rows):
        u = r / (rows - 1)
        row = []
        hw = 0.24 + 0.65 * (u ** 0.85)
        y_off = -u * 1.35
        z_off = -u * 1.38
        for c in range(cols):
            v = (c / (cols - 1)) * 2.0 - 1.0
            fold = 0.06 * math.sin(v * 4.5 + u * 3.0)
            row.append(bm.verts.new((v * hw, y_off + fold, z_off)))
        grid.append(row)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bm.normal_update()
    mesh = bpy.data.meshes.new("Robed_Watcher_Cloak_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Robed_Watcher_Cloak", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    scene_kit.link_to(obj, coll)
    return obj


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = 0.05
    col_env = scene_kit.make_collection("REF0034_TempleCavern")
    col_hero = scene_kit.make_collection("REF0034_Panchmukhi_Gada")
    col_vfx = scene_kit.make_collection("REF0034_GodRays_Embers")
    col_lit = scene_kit.make_collection("REF0034_CamLights")

    hero_frame = max(4, round(frames * 0.56))

    # Bright sunlit ivory oculus sky contrasted against dark stone shaft
    scene_kit.setup_world_sky(
        horizon_col=(0.45, 0.34, 0.22, 1.0),
        mid_col=(0.88, 0.78, 0.62, 1.0),
        zenith_col=(1.0, 0.96, 0.88, 1.0),
        strength=1.55,
        sun_dir=(0.12, 0.18, 0.96),
        sun_col=(1.0, 0.92, 0.76, 1.0),
        sun_glow_power=14.0,
    )

    mat_stone = scene_kit.make_painterly_mat(
        "Mat_Cavern_UmberStone",
        (0.035, 0.025, 0.018, 1.0),
        (0.14, 0.10, 0.072, 1.0),
        (0.32, 0.24, 0.17, 1.0),
        roughness=0.84,
        bump_strength=0.44,
        noise_scale=6.5,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Vishwakarma_Gold",
        (0.24, 0.14, 0.03, 1.0),
        (0.76, 0.54, 0.16, 1.0),
        (1.0, 0.88, 0.45, 1.0),
        roughness=0.26,
        metallic=0.88,
        bump_strength=0.24,
        noise_scale=14.0,
    )
    mat_bronze = scene_kit.make_painterly_mat(
        "Mat_Hero_BronzePatina",
        (0.08, 0.04, 0.02, 1.0),
        (0.36, 0.18, 0.08, 1.0),
        (0.72, 0.46, 0.22, 1.0),
        roughness=0.38,
        metallic=0.45,
        bump_strength=0.22,
    )
    mat_crimson = scene_kit.make_painterly_mat(
        "Mat_Vermilion_Drapery",
        (0.14, 0.02, 0.015, 1.0),
        (0.56, 0.08, 0.04, 1.0),
        (0.86, 0.22, 0.09, 1.0),
        roughness=0.62,
        bump_strength=0.20,
    )
    mat_ember = scene_kit.make_emissive_mat("Mat_Temple_Ember", (1.0, 0.46, 0.08, 1.0), strength=20.0)

    scene_kit.add_terrain("Cavern_Floor", size=60.0, subdivisions=40, hill_amp=0.6, seed=34, mat=mat_stone, coll=col_env)
    _build_cavern_skylight_shaft(mat_stone, mat_gold, col_env)

    # Colossal suspended Vishwakarma Gada descending vertically through the skylight shaft (Slides 1-2)
    sky_gada = _build_vishwakarma_gada(
        "Colossal_Skylight_Gada",
        loc=(0.0, 5.4, 9.8),
        rot_deg=(180.0, 0.0, 12.0),
        scale_factor=1.15,
        gold_mat=mat_gold,
        bronze_mat=mat_bronze,
        coll=col_hero,
    )
    scene_kit.key_transform(
        sky_gada,
        1,
        frames,
        loc_start=(0.0, 5.4, 10.2),
        loc_end=(0.0, 5.4, 9.4),
        rot_start_deg=(180.0, 0.0, 0.0),
        rot_end_deg=(180.0, 0.0, 22.0),
    )

    # Panchmukhi Hanuman hero standing tall on the altar dais (Slides 3, 5, 6)
    hanuman = scene_kit.import_hero(
        "hanuman",
        "Panchmukhi_Hanuman_Hero",
        loc=(0.0, 2.8, 1.12),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=3.15,
        ground=True,
        mat=mat_bronze,
        coll=col_hero,
    )
    if hanuman is not None:
        scene_kit.key_transform(
            hanuman,
            1,
            frames,
            loc_start=(0.0, 2.8, 1.12),
            loc_end=(0.0, 2.8, 1.22),
            rot_start_deg=(0.0, 0.0, 4.0),
            rot_end_deg=(0.0, 0.0, -4.0),
        )

    # Five-headed Panchmukhi flanking deity heads + ornate sunburst halo above Hanuman's shoulders
    crown = _build_panchmukhi_crown_and_halo(
        loc=(0.0, 2.85, 3.95),
        gold_mat=mat_gold,
        bronze_mat=mat_bronze,
        crimson_mat=mat_crimson,
        coll=col_hero,
    )
    scene_kit.key_transform(crown, 1, frames, loc_start=(0.0, 2.85, 3.92), loc_end=(0.0, 2.85, 4.04))

    # Embossed golden Gada gripped diagonally across Hanuman's foreground without obscuring chest/heads
    hand_gada = scene_kit.import_mesh(
        "SM_krk_gada",
        "Hanuman_Embossed_Gada",
        loc=(-0.45, 2.05, 1.65),
        rot_deg=(12.0, 66.0, -14.0),
        target_height=1.55,
        ground=False,
        mat=mat_gold,
        coll=col_hero,
    )
    if hand_gada is not None:
        scene_kit.key_transform(
            hand_gada,
            1,
            frames,
            rot_start_deg=(14.0, 72.0, -8.0),
            rot_end_deg=(18.0, 78.0, -4.0),
        )

    # Foreground robed acolyte seen from behind gazing up in awe (Slides 1-2)
    watcher = scene_kit.import_hero(
        "arjuna_bare",
        "Robed_Cavern_Watcher",
        loc=(1.15, -2.35, 0.0),
        rot_deg=(0.0, 0.0, 165.0),
        target_height=1.72,
        ground=True,
        coll=col_hero,
    )
    if watcher is not None:
        cloak = _build_robed_watcher_cloak(mat_crimson, col_hero)
        inv_s = 1.0 / max(0.05, watcher.scale[0])
        cloak.parent = watcher
        cloak.scale = (inv_s, inv_s, inv_s)
        cloak.location = (0.0, -0.08 * inv_s, 1.42 * inv_s)

    # Volumetric golden skylight box & rising temple fire embers
    scene_kit.add_volumetric_box(
        "Skylight_GodRay_Mist",
        loc=(0.0, 3.5, 7.5),
        scale=(18.0, 16.0, 16.0),
        density=0.0042,
        color=(1.0, 0.84, 0.58, 1.0),
        anisotropy=0.72,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Sanctum_Fire_Ember",
        count=72,
        origin_box=((-4.5, 4.5), (-2.8, 5.2), (0.05, 5.5)),
        vel_range=((-0.18, 0.18), (-0.15, 0.15), (0.45, 1.35)),
        radius=0.016,
        mat=mat_ember,
        frames=frames,
        seed=34,
        streak_scale=(0.8, 0.8, 2.2),
        coll=col_vfx,
    )

    # Dramatic skylight sun beam + bronze key/rim + warm ember floor uplights
    scene_kit.add_sun(
        "Oculus_GodRay_Sun",
        rot_deg=(16.0, -14.0, 18.0),
        energy=12.0,
        color=(1.0, 0.90, 0.72),
        angle_deg=2.2,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Skylight_Shaft_Down",
        loc=(0.0, 3.2, 14.5),
        target=(0.0, 2.8, 1.5),
        energy=22000.0,
        size=5.5,
        color=(1.0, 0.92, 0.76),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Panchmukhi_Hero_FrontKey",
        loc=(-2.5, -2.8, 3.2),
        target=(0.0, 2.8, 3.0),
        energy=4200.0,
        size=4.5,
        color=(1.0, 0.76, 0.42),
        coll=col_lit,
    )
    scene_kit.add_point_light(
        "Floor_Ember_Glow_L",
        loc=(-1.8, 0.6, 0.45),
        energy=1200.0,
        color=(1.0, 0.42, 0.10),
        radius=0.8,
        coll=col_lit,
    )
    scene_kit.add_point_light(
        "Floor_Ember_Glow_R",
        loc=(1.9, 0.4, 0.45),
        energy=1200.0,
        color=(1.0, 0.42, 0.10),
        radius=0.8,
        coll=col_lit,
    )

    # Extreme low-angle monumental camera framing watcher, Panchmukhi Hanuman, sunburst halo & colossal skylight Gada
    scene_kit.add_animated_camera(
        "Hero_Cam_REF0034",
        loc_start=(0.55, -7.4, 0.92),
        loc_end=(-0.35, -6.2, 1.18),
        target_start=(0.0, 3.0, 4.7),
        target_end=(0.0, 3.0, 4.2),
        lens_mm=20.0,
        frames=frames,
        roll_start_deg=-1.5,
        roll_end_deg=1.0,
        shake_amp=0.0,
        fstop=4.0,
        coll=col_lit,
    )

    return hero_frame
