"""Bespoke scene module for CON-0021: Carved Sandstone Backdrop Depth (S2E04 — Indraprastha Maya Sabha).

Matches REF-0007_Dc1BUYGPC9V.jpg & manifest spec:
- Deeply layered modular ornate floral/lotus carved sandstone palace columns
  receding across 4 architectural bays behind royal speakers.
- Real Maya Sabha kit integration (`SM_throne_hall`, `SM_royal_throne`,
  `amalaka-spire-stone-optimized`, `mughalart`, `Urli`, `SM_krk_great_bow`,
  `SM_krk_arrow_cluster`).
- 50mm f/1.8 medium portrait camera yielding creamy architectural bokeh across
  the deep colonnade rows.
- Lighting contrast: low-key indigo corridor shadows vs warm molten gold rim &
  pillar bounce, culminating in a blinding cosmic solar backlight as the hero
  transitions from low predatory stalk into weightless divine levitation.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Euler, Vector

import scene_kit


def _build_lotus_sandstone_pillar(
    name: str,
    loc: tuple[float, float, float],
    height: float,
    radius: float,
    stone_mat: bpy.types.Material,
    gold_trim_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a modular ornate carved floral/lotus Maya Sabha sandstone column."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    def _part(fn, tag, pz, rot_deg=(0, 0, 0), scale=(1, 1, 1), mat=stone_mat):
        fn()
        o = bpy.context.active_object
        o.name = f"{name}_{tag}"
        o.location = (0.0, 0.0, pz)
        o.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
        o.scale = scale
        bpy.ops.object.shade_smooth()
        o.data.materials.append(mat)
        scene_kit.link_to(o, coll)
        o.parent = root
        return o

    # Stepped carved square plinth base
    _part(
        lambda: bpy.ops.mesh.primitive_cube_add(size=1.0),
        "Plinth_Base",
        pz=height * 0.04,
        scale=(radius * 2.8, radius * 2.8, height * 0.08),
    )
    _part(
        lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=radius * 1.32, depth=height * 0.07),
        "Plinth_Octagon",
        pz=height * 0.11,
    )

    # Lower carved lotus petal ring (petals cupping upward)
    for i in range(10):
        ang = (math.tau * i) / 10.0
        px = math.cos(ang) * radius * 0.92
        py = math.sin(ang) * radius * 0.92
        bpy.ops.mesh.primitive_cone_add(
            vertices=6,
            radius1=radius * 0.28,
            radius2=radius * 0.06,
            depth=radius * 0.65,
            location=(px, py, height * 0.165),
            rotation=(math.radians(22.0), 0.0, ang + math.radians(90.0)),
        )
        pet = bpy.context.active_object
        pet.name = f"{name}_BaseLotus_{i:02d}"
        bpy.ops.object.shade_smooth()
        pet.data.materials.append(gold_trim_mat if i % 2 == 0 else stone_mat)
        scene_kit.link_to(pet, coll)
        pet.parent = root

    # Fluted / faceted main shaft
    _part(
        lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius * 0.86, depth=height * 0.62),
        "Shaft_Core",
        pz=height * 0.48,
    )

    # Recessed floral relief collar rings along the shaft
    for r_idx, rz_frac in enumerate((0.28, 0.48, 0.66, 0.77)):
        _part(
            lambda: bpy.ops.mesh.primitive_torus_add(
                major_radius=radius * (0.94 if r_idx % 2 == 0 else 0.90),
                minor_radius=radius * 0.085,
                major_segments=24,
                minor_segments=8,
            ),
            f"Floral_Ring_{r_idx}",
            pz=height * rz_frac,
            mat=gold_trim_mat if r_idx in (1, 3) else stone_mat,
        )

    # Ornate lotus-bell capital + carved bracket corbels
    _part(
        lambda: bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=radius * 0.85, radius2=radius * 1.48, depth=height * 0.11),
        "Lotus_Bell_Capital",
        pz=height * 0.84,
    )
    for i in range(12):
        ang = (math.tau * i) / 12.0
        px = math.cos(ang) * radius * 1.18
        py = math.sin(ang) * radius * 1.18
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=10,
            ring_count=8,
            radius=radius * 0.24,
            location=(px, py, height * 0.83),
        )
        cap_pet = bpy.context.active_object
        cap_pet.name = f"{name}_CapPetal_{i:02d}"
        cap_pet.scale = (0.7, 0.7, 1.45)
        bpy.ops.object.shade_smooth()
        cap_pet.data.materials.append(gold_trim_mat if i % 2 == 0 else stone_mat)
        scene_kit.link_to(cap_pet, coll)
        cap_pet.parent = root

    # Heavy bracket abacus supporting carved lintels
    _part(
        lambda: bpy.ops.mesh.primitive_cube_add(size=1.0),
        "Abacus_Capital",
        pz=height * 0.94,
        scale=(radius * 3.1, radius * 3.1, height * 0.09),
    )

    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0021_MayaSabha")
    col_pillars = scene_kit.make_collection("CON0021_LotusPillars")
    col_hero = scene_kit.make_collection("CON0021_RoyalSpeakers")
    col_vfx = scene_kit.make_collection("CON0021_CosmicVFX")
    col_lit = scene_kit.make_collection("CON0021_Lights")

    # Deep indigo corridor shadow sky with golden solar core far down the Sabha axis
    scene_kit.setup_world_sky(
        horizon_col=(0.45, 0.24, 0.06, 1.0),
        mid_col=(0.08, 0.06, 0.16, 1.0),
        zenith_col=(0.015, 0.022, 0.075, 1.0),
        strength=0.65,
        sun_dir=(0.0, 0.96, 0.22),
        sun_col=(1.0, 0.82, 0.42, 1.0),
        sun_glow_power=28.0,
    )

    mat_sandstone = scene_kit.make_painterly_mat(
        "Mat_Carved_Sandstone",
        dark_col=(0.10, 0.055, 0.035, 1.0),
        mid_col=(0.42, 0.25, 0.13, 1.0),
        bright_col=(0.78, 0.54, 0.28, 1.0),
        roughness=0.66,
        bump_strength=0.34,
        noise_scale=9.5,
    )
    mat_gold_inlay = scene_kit.make_painterly_mat(
        "Mat_Lotus_Gold_Inlay",
        dark_col=(0.24, 0.13, 0.03, 1.0),
        mid_col=(0.76, 0.48, 0.12, 1.0),
        bright_col=(1.0, 0.86, 0.36, 1.0),
        roughness=0.28,
        metallic=0.84,
        bump_strength=0.22,
        noise_scale=14.0,
    )
    mat_floor = scene_kit.make_painterly_mat(
        "Mat_MayaSabha_Floor",
        dark_col=(0.025, 0.028, 0.065, 1.0),
        mid_col=(0.085, 0.065, 0.095, 1.0),
        bright_col=(0.26, 0.18, 0.12, 1.0),
        roughness=0.24,
        metallic=0.12,
        bump_strength=0.10,
        noise_scale=6.0,
    )
    mat_solar_core = scene_kit.make_emissive_mat("Mat_Cosmic_Solar_Core", (1.0, 0.80, 0.36, 1.0), strength=3.5)
    mat_mote = scene_kit.make_emissive_mat("Mat_Sabha_GoldMote", (1.0, 0.78, 0.30, 1.0), strength=10.0)

    # Reflective Maya Sabha Hall Floor + Carved Ceilings / Lintels
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 9.0, -0.25))
    floor = bpy.context.active_object
    floor.name = "MayaSabha_Floor"
    floor.scale = (34.0, 44.0, 0.5)
    floor.data.materials.append(mat_floor)
    scene_kit.link_to(floor, col_env)

    # Deep layered carved floral/lotus palace columns (4 receding rows, flanking left/right aisles)
    row_configs = [
        (3.2,  (-2.6, 2.6, -5.8, 5.8), 7.2, 0.48),
        (6.8,  (-2.1, 2.1, -5.2, 5.2), 7.4, 0.50),
        (10.8, (-2.8, 2.8, -6.0, 6.0), 7.6, 0.52),
        (15.2, (-2.3, 2.3, -5.6, 5.6), 7.8, 0.54),
    ]
    for r_idx, (py, xs, h, rad) in enumerate(row_configs):
        for c_idx, px in enumerate(xs):
            _build_lotus_sandstone_pillar(
                f"Lotus_Pillar_R{r_idx}_{c_idx}",
                loc=(px, py, 0.0),
                height=h,
                radius=rad,
                stone_mat=mat_sandstone,
                gold_trim_mat=mat_gold_inlay,
                coll=col_pillars,
            )
        # Carved overhead transverse stone beam across each colonnade bay
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, py, h + 0.35))
        beam = bpy.context.active_object
        beam.name = f"Sabha_Carved_Lintel_R{r_idx}"
        beam.scale = (14.5, 1.15, 0.75)
        beam.data.materials.append(mat_sandstone)
        scene_kit.link_to(beam, col_pillars)

    # Enclosing side palace walls in deep indigo shadow + real UE architectural accents
    for side in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side * 9.5, 10.0, 4.5))
        wall = bpy.context.active_object
        wall.name = f"Corridor_Wall_{side:+.0f}"
        wall.scale = (1.2, 34.0, 10.0)
        wall.data.materials.append(mat_sandstone)
        scene_kit.link_to(wall, col_env)

        scene_kit.import_mesh(
            "amalaka-spire-stone-optimized",
            f"Sabha_Amalaka_Pedestal_{side:+.0f}",
            loc=(side * 3.8, 4.8, 0.0),
            rot_deg=(0, 0, side * 22.0),
            target_height=1.25,
            mat=mat_gold_inlay,
            coll=col_env,
        )
        scene_kit.import_mesh(
            "Urli",
            f"Sabha_Golden_Urli_{side:+.0f}",
            loc=(side * 1.85, 2.2, 0.0),
            rot_deg=(0, 0, 0),
            target_height=0.58,
            mat=mat_gold_inlay,
            coll=col_env,
        )

    # Distant throne hall & royal throne at deep Sabha focal end
    scene_kit.import_mesh(
        "SM_throne_hall",
        "MayaSabha_Vault_Backdrop",
        loc=(0.0, 22.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=16.0,
        mat=mat_sandstone,
        coll=col_env,
    )
    scene_kit.import_mesh(
        "SM_royal_throne",
        "MayaSabha_Royal_Throne",
        loc=(0.0, 13.4, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=2.6,
        mat=mat_gold_inlay,
        coll=col_env,
    )
    scene_kit.import_mesh(
        "mughalart",
        "Sabha_Carved_Screen",
        loc=(0.0, 17.5, 0.2),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=6.2,
        mat=mat_sandstone,
        coll=col_env,
    )

    # Royal Speakers & Hero Choreography:
    # Speaker 1 (krishna) poised in foreground-left near column; Speaker 2 / Hero (karna / arjuna)
    # executes low predatory stalk -> weightless divine levitation in front of layered lotus columns.
    speaker = scene_kit.import_hero(
        "krishna",
        "Royal_Speaker_Krishna",
        loc=(-1.05, 1.35, 0.0),
        rot_deg=(0.0, 0.0, -24.0),
        target_height=1.84,
        coll=col_hero,
    )
    if speaker:
        scene_kit.key_transform(
            speaker,
            1,
            frames,
            loc_start=(-1.12, 1.45, 0.0),
            loc_end=(-0.98, 1.25, 0.0),
            rot_start_deg=(0.0, 0.0, -28.0),
            rot_end_deg=(0.0, 0.0, -14.0),
        )

    hero_warrior = scene_kit.import_hero(
        "arjuna",
        "Royal_Hero_Levitator",
        loc=(0.55, 0.85, 0.0),
        rot_deg=(18.0, 0.0, 18.0),
        target_height=1.88,
        coll=col_hero,
    )
    bow = scene_kit.import_mesh(
        "SM_krk_great_bow",
        "Royal_Great_Bow",
        loc=(0.95, 0.95, 0.85),
        rot_deg=(15.0, 20.0, 25.0),
        target_size=1.35,
        ground=False,
        mat=mat_gold_inlay,
        coll=col_hero,
    )
    scene_kit.import_mesh(
        "SM_krk_arrow_cluster",
        "Royal_Quiver_Stand",
        loc=(1.42, 1.75, 0.0),
        rot_deg=(0.0, 0.0, -25.0),
        target_height=1.15,
        mat=mat_gold_inlay,
        coll=col_hero,
    )

    if hero_warrior:
        f_mid = max(2, round(frames * 0.48))
        hero_keys = [
            (1,      (0.75, 1.25, -0.15), (20.0, -6.0, 28.0)),    # Low predatory stalk
            (f_mid,  (0.50, 0.90, 0.12),  (6.0, 0.0, 16.0)),      # Coiled rise
            (frames, (0.42, 0.72, 0.58),  (-4.0, 2.0, 8.0)),      # Weightless divine levitation
        ]
        for fc, pos, rot_d in hero_keys:
            hero_warrior.location = pos
            hero_warrior.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
            hero_warrior.keyframe_insert("location", frame=fc)
            hero_warrior.keyframe_insert("rotation_euler", frame=fc)
        if bow:
            scene_kit.key_transform(
                bow,
                1,
                frames,
                loc_start=(1.05, 1.25, 0.65),
                loc_end=(0.78, 0.68, 1.55),
                rot_start_deg=(35.0, 15.0, 25.0),
                rot_end_deg=(-12.0, 28.0, 10.0),
            )

    # Cosmic Solar Backlight Halo disc deep behind colonnade
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=48,
        radius=3.8,
        depth=0.12,
        location=(0.0, 18.5, 4.2),
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    solar_disc = bpy.context.active_object
    solar_disc.name = "Cosmic_Solar_Disc"
    solar_disc.data.materials.append(mat_solar_core)
    scene_kit.link_to(solar_disc, col_vfx)

    # Lighting: Warm molten gold rim & pillar bounce -> low-key indigo corridor shadow -> blinding cosmic solar backlight
    scene_kit.add_sun(
        "Cosmic_Solar_Backlight",
        rot_deg=(72.0, 0.0, 180.0),
        energy=2.8,
        color=(1.0, 0.78, 0.36),
        angle_deg=2.8,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Molten_Gold_Rim_L",
        loc=(-4.2, 8.8, 3.8),
        target=(-1.4, 3.2, 1.8),
        energy=680.0,
        size=3.2,
        color=(1.0, 0.68, 0.20),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Molten_Gold_Rim_R",
        loc=(4.2, 8.8, 3.8),
        target=(1.4, 3.2, 1.8),
        energy=720.0,
        size=3.2,
        color=(1.0, 0.72, 0.24),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Pillar_Warm_Bounce",
        loc=(0.0, -1.2, 1.25),
        target=(0.0, 2.2, 1.4),
        energy=220.0,
        size=2.6,
        color=(1.0, 0.74, 0.42),
        coll=col_lit,
    )
    # Low-key indigo shadow fills in outer corridors
    for side in (-1.0, 1.0):
        scene_kit.add_area_light(
            f"Indigo_Corridor_ShadowFill_{side:+.0f}",
            loc=(side * 7.8, 6.5, 4.0),
            target=(side * 2.5, 6.5, 1.8),
            energy=420.0,
            size=6.0,
            color=(0.14, 0.24, 0.92),
            coll=col_lit,
        )

    # Cosmic backlight point surge keyframed across frames without blowing out lotus columns
    solar_pt = scene_kit.add_point_light(
        "Cosmic_Solar_Surge",
        loc=(0.0, 14.5, 3.6),
        energy=750.0,
        color=(1.0, 0.80, 0.38),
        radius=1.2,
        coll=col_lit,
    )
    solar_pt.data.energy = 650.0
    solar_pt.data.keyframe_insert("energy", frame=1)
    solar_pt.data.energy = 3200.0
    solar_pt.data.keyframe_insert("energy", frame=frames)

    # Volumetric golden dust & drifting divine motes between columns
    scene_kit.add_volumetric_box(
        "MayaSabha_Golden_Haze",
        loc=(0.0, 8.5, 3.6),
        scale=(18.0, 24.0, 9.0),
        density=0.006,
        color=(1.0, 0.76, 0.42, 1.0),
        anisotropy=0.66,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Sabha_Divine_Motes",
        count=64,
        origin_box=((-3.2, 3.2), (1.0, 14.0), (0.3, 4.8)),
        vel_range=((-0.18, 0.18), (-0.35, 0.15), (0.25, 0.95)),
        radius=0.024,
        mat=mat_mote,
        frames=frames,
        seed=707,
        coll=col_vfx,
    )

    # 50mm Medium Portrait with f/1.8 creamy architectural bokeh on deep lotus columns
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0021",
        loc_start=(-0.35, -3.95, 1.25),
        loc_end=(-0.18, -3.35, 1.52),
        target_start=(-0.15, 1.8, 1.35),
        target_end=(-0.10, 2.2, 1.55),
        lens_mm=50.0,
        frames=frames,
        roll_start_deg=-1.5,
        roll_end_deg=1.0,
        fstop=1.8,
        coll=col_lit,
    )

    return max(1, round(frames * 0.58))
