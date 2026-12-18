"""CON-0005: S6E14 Evening Duel — Armor Bracing Under Agneyastra.

Matches manifest CON-0005 & primary reference REF-0002 (F2 plasma close-up):
- Tight low 50mm hero close-up framing chest-and-head of armored Karna
  (Hero_Karna.glb) bracing under blinding golden-orange Agneyastra heat waves.
- Intense blinding golden-orange key light + sweeping thermal fire column/waves
  in front/side + crisp electric blue rim light on the opposite edge.
- Animated ember & hot spark particles washing past the lens, subtle camera shake.
"""

from __future__ import annotations

import bpy

import scene_kit


def _make_soft_fire_glow_mat(
    name: str,
    color: tuple[float, float, float, float],
    strength: float = 10.0,
) -> bpy.types.Material:
    """Fresnel-softened fire column shader so backlight flames feel atmospheric rather than hard-edged."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.72, 0.72, 0.72, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def build(spec: dict, frames: int = 48) -> int:
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.35

    env_coll = scene_kit.make_collection("ENV_DuelEvening")
    hero_coll = scene_kit.make_collection("HERO_KarnaCloseUp")
    vfx_coll = scene_kit.make_collection("VFX_HeatWavesAndEmbers")
    cam_coll = scene_kit.make_collection("CAM_And_Lights")

    # Deep nocturnal/dusk chiaroscuro duel sky
    scene_kit.setup_world_sky(
        horizon_col=(0.045, 0.012, 0.003, 1.0),
        mid_col=(0.004, 0.006, 0.014, 1.0),
        zenith_col=(0.0, 0.001, 0.005, 1.0),
        strength=0.16,
        sun_dir=(-0.75, -0.35, 0.45),
        sun_col=(1.0, 0.40, 0.06, 1.0),
        sun_glow_power=18.0,
    )

    # Light thermal heat-haze volume so background stays rich obsidian black
    scene_kit.add_volumetric_box(
        name="HeatWave_Vol",
        loc=(0.0, 0.5, 1.5),
        scale=(10.0, 10.0, 6.0),
        density=0.0028,
        color=(1.0, 0.48, 0.12, 1.0),
        anisotropy=0.72,
        coll=env_coll,
    )

    mat_ground = scene_kit.make_painterly_mat(
        "Mat_DuelGround_Dark",
        dark_col=(0.012, 0.010, 0.008, 1.0),
        mid_col=(0.032, 0.020, 0.012, 1.0),
        bright_col=(0.07, 0.04, 0.018, 1.0),
        roughness=0.85,
    )
    scene_kit.add_terrain("Duel_Ground", size=60.0, subdivisions=24, hill_amp=0.6, seed=5, mat=mat_ground, coll=env_coll)

    mat_bg_chariot = scene_kit.make_flat_mat("Mat_Shadow_Chariot", (0.03, 0.025, 0.02, 1.0), roughness=0.55, metallic=0.6)
    scene_kit.import_mesh(
        "SM_krk_arjuna_chariot",
        "BG_Chariot_Silhouette",
        loc=(1.8, 3.8, 0.0),
        rot_deg=(0.0, 0.0, -35.0),
        target_height=2.8,
        ground=True,
        mat=mat_bg_chariot,
        coll=env_coll,
    )

    # Hero Karna standing at origin facing -Y, angled slightly toward the Agneyastra key wave
    karna = scene_kit.import_hero(
        "karna",
        "Maharathi_Karna",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, -14.0),
        target_height=1.85,
        ground=True,
        coll=hero_coll,
    )
    if karna:
        for o in karna.children_recursive:
            if o.type == "MESH" and o.data:
                for m in o.data.materials:
                    if m and m.use_nodes:
                        bsdf = m.node_tree.nodes.get("Principled BSDF")
                        if bsdf and "Roughness" in bsdf.inputs:
                            bsdf.inputs["Roughness"].default_value = min(0.38, bsdf.inputs["Roughness"].default_value)
        scene_kit.key_transform(
            karna,
            1,
            frames,
            loc_start=(0.0, 0.0, 0.0),
            loc_end=(0.02, 0.04, -0.02),
            rot_start_deg=(0.0, 0.0, -13.0),
            rot_end_deg=(4.0, -2.0, -18.0),
        )

    # Incandescent golden-orange Agneyastra fire column & heat-wave ribbons
    mat_fire_amber = scene_kit.make_emissive_mat("Mat_HeatWave_Amber", (1.0, 0.36, 0.03, 1.0), strength=10.5)
    mat_fire_core = scene_kit.make_emissive_mat("Mat_HeatWave_Core", (1.0, 0.78, 0.30, 1.0), strength=15.0)
    mat_fire_col = _make_soft_fire_glow_mat("Mat_FireCol_Soft", (1.0, 0.42, 0.04, 1.0), strength=12.0)
    mat_fire_red = _make_soft_fire_glow_mat("Mat_HeatWave_Crimson", (0.95, 0.16, 0.02, 1.0), strength=7.0)
    mat_spark_cyan = scene_kit.make_emissive_mat("Mat_Rim_CyanSpark", (0.16, 0.80, 1.0, 1.0), strength=16.0)

    # Soft fiery column off Karna's left-back shoulder (REF-0002 F2 fire column)
    col_trail = scene_kit.add_energy_trail(
        "Agneyastra_FireColumn",
        p0=(-0.85, 1.65, 0.4),
        p1=(-0.75, 1.75, 3.2),
        arc_lift=0.0,
        radius=0.22,
        mat=mat_fire_col,
        coll=vfx_coll,
    )
    scene_kit.key_transform(col_trail, 1, frames, loc_start=(0.0, 0.0, 0.0), loc_end=(0.10, -0.08, 0.12))

    col_core = scene_kit.add_energy_trail(
        "Agneyastra_FireColumn_Core",
        p0=(-0.85, 1.58, 0.4),
        p1=(-0.75, 1.68, 3.2),
        arc_lift=0.0,
        radius=0.06,
        mat=mat_fire_core,
        coll=vfx_coll,
    )
    scene_kit.key_transform(col_core, 1, frames, loc_start=(0.0, 0.0, 0.0), loc_end=(0.10, -0.08, 0.12))

    # Soft translucent heat-wave wisps behind shoulders (keeps hero chest/face clean)
    wave_specs = [
        ("HeatRibbon_Chest", (-1.5, 0.35, 1.24), (1.4, 0.95, 1.38), 0.12, 0.032, mat_fire_red),
        ("HeatRibbon_Shoulder", (-1.6, 0.65, 1.48), (1.5, 1.15, 1.66), -0.08, 0.024, mat_fire_col),
    ]
    for wname, p0, p1, lift, rad, mat in wave_specs:
        rb = scene_kit.add_energy_trail(wname, p0, p1, arc_lift=lift, radius=rad, mat=mat, coll=vfx_coll)
        scene_kit.key_transform(rb, 1, frames, loc_start=(-0.6, -0.1, -0.05), loc_end=(0.7, 0.15, 0.08))

    # Animated ember & spark particles washing fast across front & sides of Karna
    scene_kit.add_animated_particles(
        prefix="Ember_Gold",
        count=88,
        origin_box=((-2.4, -0.4), (-1.25, 0.6), (1.05, 2.05)),
        vel_range=((1.8, 3.6), (0.2, 1.2), (-0.1, 0.8)),
        radius=0.008,
        mat=mat_fire_amber,
        frames=frames,
        seed=701,
        streak_scale=(0.28, 0.28, 3.6),
        coll=vfx_coll,
    )
    scene_kit.add_animated_particles(
        prefix="Ember_WhiteHot",
        count=44,
        origin_box=((-2.2, -0.2), (-1.20, 0.5), (1.15, 1.95)),
        vel_range=((2.2, 4.2), (0.2, 1.0), (0.0, 0.7)),
        radius=0.006,
        mat=mat_fire_core,
        frames=frames,
        seed=702,
        streak_scale=(0.24, 0.24, 4.0),
        coll=vfx_coll,
    )
    scene_kit.add_animated_particles(
        prefix="Spark_ElectricBlue",
        count=18,
        origin_box=((0.05, 0.85), (-0.4, 0.8), (1.15, 1.95)),
        vel_range=((-0.6, 0.6), (-0.8, 0.4), (0.4, 1.5)),
        radius=0.006,
        mat=mat_spark_cyan,
        frames=frames,
        seed=703,
        streak_scale=(0.30, 0.30, 2.6),
        coll=vfx_coll,
    )

    # Intense blinding golden-orange Agneyastra key light (front-left)
    key_orange = scene_kit.add_area_light(
        "Key_Agneyastra_BlindingOrange",
        loc=(-1.35, -1.55, 1.48),
        target=(0.0, 0.0, 1.52),
        energy=1350.0,
        size=1.25,
        color=(1.0, 0.42, 0.06),
        coll=cam_coll,
    )
    scene_kit.key_transform(key_orange, 1, frames, loc_start=(-1.55, -1.65, 1.42), loc_end=(-1.15, -1.40, 1.56))

    # Sweeping heat-wave point flash washing past Karna's face/shoulder
    heat_sweep = scene_kit.add_point_light(
        "HeatWave_Flash",
        loc=(-0.9, -0.9, 1.55),
        energy=550.0,
        color=(1.0, 0.54, 0.12),
        radius=0.35,
        coll=cam_coll,
    )
    scene_kit.key_transform(heat_sweep, 1, frames, loc_start=(-1.35, -0.85, 1.42), loc_end=(0.35, -0.95, 1.65))

    # Crisp electric blue rim light on opposite right-back edge
    scene_kit.add_area_light(
        "Rim_ElectricBlue",
        loc=(1.35, 0.95, 1.85),
        target=(0.0, 0.0, 1.55),
        energy=1300.0,
        size=0.75,
        color=(0.10, 0.68, 1.0),
        coll=cam_coll,
    )

    # Subtle warm armor-bounce fill under chin/chest
    scene_kit.add_point_light(
        "Fill_ArmorBounce",
        loc=(0.15, -0.85, 1.15),
        energy=90.0,
        color=(1.0, 0.36, 0.05),
        radius=0.3,
        coll=cam_coll,
    )

    # Low 50mm tight chest-and-head hero close-up with subtle thermal rumble shake
    scene_kit.add_animated_camera(
        name="Hero_Cam",
        loc_start=(0.18, -1.52, 1.32),
        loc_end=(0.24, -1.42, 1.36),
        target_start=(-0.05, -0.02, 1.55),
        target_end=(-0.04, 0.0, 1.57),
        lens_mm=50.0,
        frames=frames,
        roll_start_deg=-3.5,
        roll_end_deg=-6.0,
        shake_amp=0.024,
        fstop=2.4,
        coll=cam_coll,
    )

    return max(1, min(frames, round(frames * 0.50)))
