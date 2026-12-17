"""Bespoke scene module for CON-0045: City-Over-Mist Establish Push (S2E01 — Indraprastha Arrival).

Matches work/contact_sheets/REF-0015_DgCYyshPE7v.jpg & manifest spec:
- High-altitude smooth forward drone push sweeping over sprawling Indraprastha
  stepwells (multi-tiered concentric baoris with diagonal staircases), dense temple
  spires, walled palace blocks, and a winding morning river valley.
- Exponential height fog depth tiers: 3 stacked volumetric mist strata (dense
  river-surface morning fog, mid-city spire haze, and high-altitude overcast veil)
  plus soft translucent morning river-mist wisps.
- Animated `hanuman` hero in smooth horizontal forward flight high above the city
  gripping golden `SM_krk_gada` at his side with slender trailing saffron-red dhoti sash.
- Overcast dawn-slate sky breaking warm gold on the distant horizon, throwing soft
  speculars across the golden shikhara finials, stepwell terraces, and river water.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_translucent_mist_mat(name: str = "Mat_Translucent_River_Mist") -> bpy.types.Material:
    """Create a soft translucent procedural mist material with alpha falloff (never opaque)."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Base Color", (0.78, 0.85, 0.92, 1.0))
    scene_kit._set_bsdf(bsdf, "Roughness", 0.95)
    scene_kit._set_bsdf(bsdf, "Emission Color", (0.72, 0.80, 0.88, 1.0))
    scene_kit._set_bsdf(bsdf, "Emission Strength", 0.35)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.6
    ns.inputs["Detail"].default_value = 4.0

    # Radial vignette falloff in object XY so mist edges feather smoothly to 0
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    vlen = nt.nodes.new("ShaderNodeVectorMath")
    vlen.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
    nt.links.new(comb.outputs["Vector"], vlen.inputs[0])

    edge_fade = nt.nodes.new("ShaderNodeMapRange")
    edge_fade.inputs["From Min"].default_value = 0.2
    edge_fade.inputs["From Max"].default_value = 1.0
    edge_fade.inputs["To Min"].default_value = 0.24
    edge_fade.inputs["To Max"].default_value = 0.0
    nt.links.new(vlen.outputs["Value"], edge_fade.inputs["Value"])

    mul_alpha = nt.nodes.new("ShaderNodeMath")
    mul_alpha.operation = "MULTIPLY"
    nt.links.new(ns.outputs["Fac"], mul_alpha.inputs[0])
    nt.links.new(edge_fade.outputs["Result"], mul_alpha.inputs[1])

    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    if "Alpha" in bsdf.inputs:
        nt.links.new(mul_alpha.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_stepwell_complex(
    name: str,
    loc: tuple[float, float, float],
    outer_size: float,
    depth: float,
    tiers: int,
    stone_mat: bpy.types.Material,
    trim_mat: bpy.types.Material,
    water_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a sprawling stepped Indian stepwell (baori/kund) with concentric terraces and water tank."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    # Outer courtyard retaining rim
    rim_h = 1.15
    for sx, sy, ox, oy in (
        (outer_size, 1.8, 0.0, outer_size * 0.5),
        (outer_size, 1.8, 0.0, -outer_size * 0.5),
        (1.8, outer_size, outer_size * 0.5, 0.0),
        (1.8, outer_size, -outer_size * 0.5, 0.0),
    ):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(ox, oy, rim_h * 0.45))
        wall = bpy.context.active_object
        wall.name = f"{name}_Rim_{ox:+.0f}_{oy:+.0f}"
        wall.scale = (sx, sy, rim_h)
        wall.data.materials.append(trim_mat)
        scene_kit.link_to(wall, coll)
        wall.parent = root

    # Concentric descending sandstone stepwell terraces
    tier_h = depth / max(1, tiers)
    for t in range(tiers):
        frac = t / max(1, tiers)
        span = outer_size * (0.94 - frac * 0.52)
        thickness = max(1.0, span * 0.11)
        tz = -t * tier_h
        for sx, sy, ox, oy in (
            (span, thickness, 0.0, (span - thickness) * 0.5),
            (span, thickness, 0.0, -(span - thickness) * 0.5),
            (thickness, span - thickness * 2.0, (span - thickness) * 0.5, 0.0),
            (thickness, span - thickness * 2.0, -(span - thickness) * 0.5, 0.0),
        ):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(ox, oy, tz))
            step = bpy.context.active_object
            step.name = f"{name}_Tier{t}_{ox:+.1f}_{oy:+.1f}"
            step.scale = (sx, sy, tier_h * 1.05)
            step.data.materials.append(stone_mat if t % 2 == 0 else trim_mat)
            scene_kit.link_to(step, coll)
            step.parent = root

        # Criss-crossing triangular/diagonal stepwell stair flights on north & south walls
        flight_w = span * 0.28
        for side in (-1.0, 1.0):
            bpy.ops.mesh.primitive_cube_add(
                size=1.0,
                location=(side * span * 0.16, (span - thickness) * 0.42, tz - tier_h * 0.35),
                rotation=(0.0, math.radians(side * 28.0), 0.0),
            )
            st = bpy.context.active_object
            st.name = f"{name}_Stair_{t}_{side:+.0f}"
            st.scale = (flight_w, thickness * 0.7, tier_h * 0.72)
            st.data.materials.append(trim_mat)
            scene_kit.link_to(st, coll)
            st.parent = root

    # Corner chhatri pavilions flanking the stepwell rim
    pav_off = outer_size * 0.47
    for px in (-pav_off, pav_off):
        for py in (-pav_off, pav_off):
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.1, depth=1.9, location=(px, py, 1.3))
            ch = bpy.context.active_object
            ch.name = f"{name}_Chhatri_{px:+.0f}_{py:+.0f}"
            ch.data.materials.append(trim_mat)
            scene_kit.link_to(ch, coll)
            ch.parent = root

    # Shimmering morning water pool at the bottom of the stepwell
    pool_span = outer_size * 0.44
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 0.0, -depth + 0.45))
    pool = bpy.context.active_object
    pool.name = f"{name}_Pool"
    pool.scale = (pool_span, pool_span, 1.0)
    pool.data.materials.append(water_mat)
    scene_kit.link_to(pool, coll)
    pool.parent = root

    return root


def _build_winding_river(
    z_level: float,
    water_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a wide winding Indraprastha river ribbon sweeping toward the misty horizon."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=14, y_subdivisions=72, size=1.0, location=(0.0, 120.0, z_level))
    river = bpy.context.active_object
    river.name = "Indraprastha_Morning_River"

    bm = bmesh.new()
    bm.from_mesh(river.data)
    for v in bm.verts:
        t = v.co.y + 0.5
        y_world = (t - 0.15) * 280.0 - 120.0
        bend = math.sin(t * math.pi * 2.2 + 0.4) * 20.0 + (t - 0.35) * 10.0
        width = 16.0 + 12.0 * math.sin(t * math.pi * 0.85)
        v.co = Vector((bend + v.co.x * width, y_world, 0.0))
    bm.normal_update()
    bm.to_mesh(river.data)
    bm.free()

    river.data.materials.append(water_mat)
    scene_kit.link_to(river, coll)
    return river


def _build_city_district_blocks(
    z_datum: float,
    stone_mat: bpy.types.Material,
    palace_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    moss_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Populate sprawling Indraprastha city blocks, citadel walls, and towering temple spires."""
    landmarks = [
        ("SM_Dwaraka_palace_0", (-30.0, 52.0, z_datum), 15.0, 16.0, palace_mat),
        ("SM_Dwaraka_gopuram_0", (-22.0, 74.0, z_datum), -10.0, 22.0, stone_mat),
        ("SM_Dwaraka_gold_shikhara_0", (28.0, 58.0, z_datum), 12.0, 23.0, gold_mat),
        ("SM_throne_hall", (34.0, 82.0, z_datum), -25.0, 15.5, palace_mat),
        ("SM_gold_dome_cluster", (-36.0, 92.0, z_datum), 22.0, 14.0, gold_mat),
        ("SM_Dwaraka_gopuram_0", (22.0, 106.0, z_datum), 8.0, 25.0, stone_mat),
        ("SM_Dwaraka_gold_shikhara_0", (-20.0, 118.0, z_datum), -14.0, 27.0, gold_mat),
        ("SM_Dwaraka_palace_0", (-2.0, 138.0, z_datum), 4.0, 22.0, palace_mat),
        ("SM_Dwaraka_gold_shikhara_0", (14.0, 154.0, z_datum), 0.0, 30.0, gold_mat),
        ("SM_Dwaraka_gopuram_0", (-24.0, 164.0, z_datum), 18.0, 28.0, stone_mat),
        ("amalaka-spire-stone-optimized", (38.0, 124.0, z_datum), 0.0, 18.0, moss_mat),
        ("SM_SFA_ArmoryBuilding_001", (-42.0, 66.0, z_datum), 35.0, 11.0, stone_mat),
    ]
    for idx, (stem, loc, rz, th, mat_use) in enumerate(landmarks):
        scene_kit.import_mesh(
            stem,
            f"City_Landmark_{idx:02d}",
            loc=loc,
            rot_deg=(0.0, 0.0, rz),
            target_height=th,
            mat=mat_use,
            coll=coll,
        )

    # Modular terraced courtyard city blocks forming a dense ancient metropolis grid
    rng = random.Random(4508)
    for idx in range(76):
        by = rng.uniform(22.0, 200.0)
        t_est = max(0.0, min(1.0, by / 240.0))
        river_x = math.sin(t_est * math.pi * 2.2 + 0.4) * 20.0 + (t_est - 0.35) * 10.0
        side = -1.0 if idx % 2 == 0 else 1.0
        bx = river_x + side * rng.uniform(18.0, 74.0)

        w = rng.uniform(5.5, 13.5)
        d = rng.uniform(5.5, 13.5)
        h = rng.uniform(3.0, 10.0)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, by, z_datum + h * 0.5))
        blk = bpy.context.active_object
        blk.name = f"City_Block_{idx:02d}"
        blk.scale = (w, d, h)
        blk.rotation_euler = Euler((0.0, 0.0, math.radians(rng.choice([0.0, 90.0, 45.0, -20.0]))), "XYZ")
        blk.data.materials.append(palace_mat if idx % 3 == 0 else stone_mat)
        scene_kit.link_to(blk, coll)

        if idx % 4 == 0:
            spire_h = rng.uniform(6.0, 12.0)
            bpy.ops.mesh.primitive_cone_add(
                vertices=8,
                radius1=min(w, d) * 0.28,
                radius2=0.18,
                depth=spire_h,
                location=(bx, by, z_datum + h + spire_h * 0.5),
            )
            sp = bpy.context.active_object
            sp.name = f"City_Spire_{idx:02d}"
            sp.data.materials.append(gold_mat if idx % 8 == 0 else moss_mat)
            scene_kit.link_to(sp, coll)


def _build_mist_ribbons(mist_mat: bpy.types.Material, frames: int, coll: bpy.types.Collection) -> None:
    """Create thin translucent morning river-haze mist ribbons drifting across distant valley bends."""
    rng = random.Random(4519)
    for idx in range(14):
        mx = rng.uniform(-42.0, 42.0)
        my = rng.uniform(65.0, 195.0)
        mz = rng.uniform(-11.5, -5.5)
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(mx, my, mz))
        m = bpy.context.active_object
        m.name = f"Morning_Mist_Wisp_{idx:02d}"
        m.scale = (rng.uniform(22.0, 44.0), rng.uniform(12.0, 24.0), 1.0)
        m.data.materials.append(mist_mat)
        scene_kit.link_to(m, coll)
        scene_kit.key_transform(
            m,
            1,
            frames,
            loc_start=(mx, my, mz),
            loc_end=(mx + rng.uniform(1.5, 3.5), my + rng.uniform(-1.0, 1.0), mz + rng.uniform(0.1, 0.4)),
        )


def _build_dhoti_ribbon(mat: bpy.types.Material, coll: bpy.types.Collection, frames: int) -> bpy.types.Object:
    """Build a slender tapered saffron-red dhoti sash trailing behind flying Hanuman."""
    bm = bmesh.new()
    rows, cols = 12, 4
    grid: list[list[bmesh.types.BMVert]] = []
    for r in range(rows):
        t = r / (rows - 1)
        y = -t * 1.20
        z = math.sin(t * math.pi * 1.8) * 0.08 + t * 0.04
        w = 0.11 * (1.0 - 0.65 * t)
        row_v = []
        for c in range(cols):
            u = (c / (cols - 1)) - 0.5
            row_v.append(bm.verts.new((u * w * 2.0, y, z + math.cos(u * 3.0) * 0.015)))
        grid.append(row_v)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bm.normal_update()
    mesh = bpy.data.meshes.new("CON0045_Dhoti_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("CON0045_Dhoti_Tail", mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.data.materials.append(mat)
    for idx in range(7):
        f = 1 + round((idx / 6) * (frames - 1))
        obj.rotation_euler = Euler((math.radians(6.5 * math.sin(idx * 1.4)), 0.0, math.radians(8.0 * math.cos(idx * 1.2))), "XYZ")
        obj.keyframe_insert("rotation_euler", frame=f)
    return obj


def build(spec: dict, frames: int = 48) -> int:
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.10

    col_env = scene_kit.make_collection("CON0045_IndraprasthaValley")
    col_city = scene_kit.make_collection("CON0045_StepwellsAndSpires")
    col_hero = scene_kit.make_collection("CON0045_Hanuman")
    col_fog = scene_kit.make_collection("CON0045_HeightFogTiers")
    col_lit = scene_kit.make_collection("CON0045_LightsCam")

    # High-altitude overcast slate morning sky with soft golden dawn horizon glow
    scene_kit.setup_world_sky(
        horizon_col=(0.36, 0.40, 0.46, 1.0),
        mid_col=(0.15, 0.20, 0.27, 1.0),
        zenith_col=(0.042, 0.068, 0.12, 1.0),
        strength=1.08,
        sun_dir=(0.24, 0.92, 0.24),
        sun_col=(1.0, 0.85, 0.58, 1.0),
        sun_glow_power=16.0,
    )

    mat_valley = scene_kit.make_painterly_mat(
        "Mat_Indraprastha_Terrain",
        dark_col=(0.025, 0.055, 0.032, 1.0),
        mid_col=(0.065, 0.125, 0.062, 1.0),
        bright_col=(0.14, 0.22, 0.10, 1.0),
        roughness=0.88,
        bump_strength=0.38,
        noise_scale=5.0,
    )
    mat_sandstone = scene_kit.make_painterly_mat(
        "Mat_City_Sandstone",
        dark_col=(0.08, 0.058, 0.042, 1.0),
        mid_col=(0.26, 0.19, 0.135, 1.0),
        bright_col=(0.48, 0.36, 0.24, 1.0),
        roughness=0.70,
        bump_strength=0.34,
        noise_scale=8.5,
    )
    mat_palace = scene_kit.make_painterly_mat(
        "Mat_Indraprastha_Palace",
        dark_col=(0.095, 0.072, 0.055, 1.0),
        mid_col=(0.32, 0.25, 0.18, 1.0),
        bright_col=(0.58, 0.48, 0.35, 1.0),
        roughness=0.64,
        bump_strength=0.28,
        noise_scale=10.0,
    )
    mat_moss_stone = scene_kit.make_painterly_mat(
        "Mat_Stepwell_Stone",
        dark_col=(0.055, 0.06, 0.052, 1.0),
        mid_col=(0.19, 0.175, 0.145, 1.0),
        bright_col=(0.36, 0.32, 0.25, 1.0),
        roughness=0.76,
        bump_strength=0.36,
        noise_scale=9.0,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Spire_Gold",
        dark_col=(0.24, 0.14, 0.03, 1.0),
        mid_col=(0.76, 0.52, 0.14, 1.0),
        bright_col=(1.0, 0.88, 0.42, 1.0),
        roughness=0.22,
        metallic=0.90,
        bump_strength=0.14,
        noise_scale=14.0,
    )
    mat_river = scene_kit.make_painterly_mat(
        "Mat_Morning_River",
        dark_col=(0.09, 0.18, 0.26, 1.0),
        mid_col=(0.28, 0.44, 0.56, 1.0),
        bright_col=(0.74, 0.86, 0.94, 1.0),
        roughness=0.12,
        metallic=0.15,
        emission_col=(0.34, 0.50, 0.62, 1.0),
        emission_strength=0.38,
    )
    mat_dhoti = scene_kit.make_painterly_mat(
        "Mat_Saffron_Dhoti",
        dark_col=(0.28, 0.03, 0.02, 1.0),
        mid_col=(0.78, 0.14, 0.04, 1.0),
        bright_col=(1.0, 0.45, 0.08, 1.0),
        roughness=0.52,
    )
    mat_mist_sheet = _make_translucent_mist_mat("Mat_Morning_Mist_Ribbon")

    z_datum = -14.0

    # 1. Expansive green valley basin & distant hills flanking Indraprastha
    valley = scene_kit.add_terrain(
        "Indraprastha_Basin",
        size=380.0,
        subdivisions=80,
        hill_amp=6.5,
        seed=45,
        mat=mat_valley,
        coll=col_env,
    )
    valley.location = (0.0, 110.0, z_datum - 0.8)

    # 3. Sprawling geometric stepwells (baoris) clearly visible along the foreground/midground sweep
    stepwell_specs = [
        ("Stepwell_Royal_West", (-13.5, 48.0, z_datum + 2.2), 23.0, 5.4, 5),
        ("Stepwell_River_East", (16.5, 70.0, z_datum + 2.2), 25.0, 5.8, 6),
        ("Stepwell_Temple_North", (-10.0, 98.0, z_datum + 2.2), 20.0, 5.0, 5),
    ]
    # Carve clean sunken stepwell pits in the valley terrain so concentric tiers & pools are unobstructed
    bm_val = bmesh.new()
    bm_val.from_mesh(valley.data)
    for v in bm_val.verts:
        wx = v.co.x + valley.location.x
        wy = v.co.y + valley.location.y
        for _, (sx, sy, _), sw_size, sw_depth, _ in stepwell_specs:
            if abs(wx - sx) < sw_size * 0.56 and abs(wy - sy) < sw_size * 0.56:
                v.co.z = min(v.co.z, -sw_depth - 2.0)
    bm_val.normal_update()
    bm_val.to_mesh(valley.data)
    bm_val.free()

    for idx, (jx, jy, jh) in enumerate((
        (-36.0, 38.0, 15.0),
        (36.0, 42.0, 15.0),
        (-46.0, 90.0, 18.0),
        (46.0, 96.0, 18.0),
        (-54.0, 142.0, 20.0),
        (54.0, 148.0, 20.0),
    )):
        scene_kit.import_mesh(
            "SM_Vrindavan_banyan",
            f"Riverbank_Canopy_{idx:02d}",
            loc=(jx, jy, z_datum - 0.5),
            rot_deg=(0.0, 0.0, idx * 48.0),
            target_height=jh,
            mat=mat_valley,
            coll=col_env,
        )

    # 2. Winding morning river sweeping diagonally beneath the city
    _build_winding_river(z_datum - 0.30, mat_river, col_env)

    for sw_name, sw_loc, sw_size, sw_depth, sw_tiers in stepwell_specs:
        _build_stepwell_complex(
            sw_name,
            sw_loc,
            outer_size=sw_size,
            depth=sw_depth,
            tiers=sw_tiers,
            stone_mat=mat_sandstone,
            trim_mat=mat_moss_stone,
            water_mat=mat_river,
            coll=col_city,
        )

    # 4. City districts & towering temple spires
    _build_city_district_blocks(
        z_datum,
        stone_mat=mat_sandstone,
        palace_mat=mat_palace,
        gold_mat=mat_gold,
        moss_mat=mat_moss_stone,
        coll=col_city,
    )

    # 5. Exponential height fog depth tiers (3 stacked volumetric density strata + translucent wisps)
    scene_kit.add_volumetric_box(
        name="Fog_Tier1_RiverMist",
        loc=(0.0, 115.0, -12.5),
        scale=(220.0, 250.0, 7.0),
        density=0.0085,
        color=(0.74, 0.82, 0.89, 1.0),
        anisotropy=0.62,
        coll=col_fog,
    )
    scene_kit.add_volumetric_box(
        name="Fog_Tier2_SpireHaze",
        loc=(0.0, 120.0, -3.5),
        scale=(240.0, 270.0, 11.0),
        density=0.0032,
        color=(0.64, 0.72, 0.80, 1.0),
        anisotropy=0.58,
        coll=col_fog,
    )
    scene_kit.add_volumetric_box(
        name="Fog_Tier3_OvercastVeil",
        loc=(0.0, 125.0, 12.0),
        scale=(270.0, 290.0, 22.0),
        density=0.0012,
        color=(0.52, 0.60, 0.70, 1.0),
        anisotropy=0.50,
        coll=col_fog,
    )
    _build_mist_ribbons(mat_mist_sheet, frames, col_fog)

    # 6. Hero Hanuman in horizontal forward flight gripping golden Gada at side high over Indraprastha
    hero_frame = max(1, min(frames, round(frames * 0.55)))
    flight_root = bpy.data.objects.new("Hanuman_OverCity_Flight", None)
    bpy.context.scene.collection.objects.link(flight_root)
    scene_kit.link_to(flight_root, col_hero)

    hanuman = scene_kit.import_hero(
        "hanuman",
        "Hero_Hanuman",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(80.0, 0.0, 180.0),
        target_height=1.82,
        ground=False,
        coll=col_hero,
    )
    if hanuman:
        hanuman.parent = flight_root

    gada = scene_kit.import_mesh(
        "SM_krk_gada",
        "Hero_Golden_Gada",
        loc=(0.68, 0.24, -0.10),
        rot_deg=(82.0, 0.0, 168.0),
        target_size=1.05,
        ground=False,
        mat=mat_gold,
        coll=col_hero,
    )
    if gada:
        gada.parent = flight_root

    dhoti_tail = _build_dhoti_ribbon(mat_dhoti, col_hero, frames)
    dhoti_tail.parent = flight_root
    dhoti_tail.location = (0.0, -0.52, 0.12)

    # Smooth elevated forward trajectory above the stepwells & misty spires
    flight_start = Vector((0.0, 12.0, 14.2))
    flight_end = Vector((1.6, 54.0, 11.8))
    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        pos = flight_start.lerp(flight_end, t)
        pos.z += math.sin(t * math.pi) * 0.65
        flight_root.location = pos
        flight_root.rotation_euler = Euler((math.radians(-4.5), math.radians(-2.5 * math.sin(t * math.pi)), math.radians(-2.0)), "XYZ")
        flight_root.keyframe_insert("location", frame=f)
        flight_root.keyframe_insert("rotation_euler", frame=f)

    # 7. Overcast morning lighting + distant horizon sun break + golden spire/crown rim
    scene_kit.add_sun(
        "Overcast_Morning_Sun",
        rot_deg=(64.0, 16.0, 160.0),
        energy=4.0,
        color=(0.88, 0.90, 0.98),
        angle_deg=15.0,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Horizon_Dawn_Wash",
        loc=(18.0, 175.0, 28.0),
        target=(0.0, 66.0, -6.0),
        energy=7200.0,
        size=30.0,
        color=(1.0, 0.84, 0.56),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Valley_Mist_Ambient",
        loc=(-15.0, 50.0, 34.0),
        target=(0.0, 62.0, -14.0),
        energy=4600.0,
        size=24.0,
        color=(0.70, 0.82, 0.96),
        coll=col_lit,
    )

    hero_rim = scene_kit.add_point_light(
        "Hanuman_Sky_Rim",
        loc=(1.0, 12.0, 15.6),
        energy=440.0,
        color=(1.0, 0.80, 0.42),
        radius=0.6,
        coll=col_lit,
    )
    for f in (1, hero_frame, frames):
        t = (f - 1) / max(1, frames - 1)
        hp = flight_start.lerp(flight_end, t)
        hero_rim.location = (hp.x + 1.2, hp.y - 1.0, hp.z + 1.4)
        hero_rim.keyframe_insert("location", frame=f)

    # 8. Smooth 24mm forward drone push looking down & forward across stepwells & misty city
    scene_kit.add_animated_camera(
        "CON0045_DroneEstablishPush",
        loc_start=(-0.6, 4.5, 17.5),
        loc_end=(0.9, 46.5, 15.0),
        target_start=(0.2, 48.0, -5.5),
        target_end=(1.8, 98.0, -6.8),
        lens_mm=24.0,
        frames=frames,
        roll_start_deg=0.0,
        roll_end_deg=-1.2,
        shake_amp=0.0,
        fstop=5.6,
        coll=col_lit,
    )

    return hero_frame
