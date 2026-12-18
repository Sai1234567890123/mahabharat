"""Bespoke Blender scene module for CON-0008: Night War-Yajna Torch Line (EP01).

Matches REF-0003_DfGsllVuDTf.jpg & manifest spec:
- Foreground horizontal row of silhouetted priests and warriors (`SM_krk_pandava_archer`,
  `SM_krk_kaurava_soldier`, plus sculpted priest figures with raised reverent hands)
  holding flaming brass mashal torches framing the shot.
- Pre-dawn Kurukshetra camp (`SM_krk_war_tent`, `SM_krk_war_drum_cart`, `Urli` sacred
  yajna fire bowls with rising embers).
- Towering Pandava war-banner shrine (`SM_colossal_plinth` + `SM_krk_ape_banner` flanked
  by `SM_krk_arjuna_chariot`, `SM_krk_bhishma_chariot`, `SM_krk_horse_team` & luminous
  monumental deity silhouette `krishna`) veiled in thick amber dawn campfire/incense mist.
- Slow lateral dolly camera gliding horizontally along the foreground mashal torch row.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Euler

import scene_kit


def _build_mashal_torch(
    name: str,
    loc: tuple[float, float, float],
    tilt_deg: tuple[float, float, float],
    frames: int,
    seed: int,
    wood_mat: bpy.types.Material,
    brass_mat: bpy.types.Material,
    flame_mat: bpy.types.Material,
    coll_prop: bpy.types.Collection,
    coll_lit: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a flaming brass/hardwood mashal torch with flickering flame & warm point light."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll_prop)
    root.location = loc
    root.rotation_euler = Euler(tuple(math.radians(a) for a in tilt_deg), "XYZ")

    # Pole + brass brazier cup
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.032, depth=1.85, location=(0.0, 0.0, 0.92))
    pole = bpy.context.active_object
    pole.name = f"{name}_Pole"
    scene_kit.link_to(pole, coll_prop)
    pole.data.materials.append(wood_mat)
    pole.parent = root

    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.06, radius2=0.14, depth=0.22, location=(0.0, 0.0, 1.92))
    cup = bpy.context.active_object
    cup.name = f"{name}_BrassCup"
    scene_kit.link_to(cup, coll_prop)
    cup.data.materials.append(brass_mat)
    cup.parent = root

    # Teardrop mashal flame
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.12, location=(0.0, 0.0, 2.18))
    flame = bpy.context.active_object
    flame.name = f"{name}_Flame"
    scene_kit.link_to(flame, coll_prop)
    flame.data.materials.append(flame_mat)
    flame.parent = root

    rng = random.Random(seed)
    for f in range(1, frames + 1, 4):
        sx = rng.uniform(0.82, 1.18)
        sz = rng.uniform(1.65, 2.45)
        flame.scale = (sx, sx, sz)
        flame.keyframe_insert("scale", frame=f)

    # Warm torch fill light
    pt = scene_kit.add_point_light(
        f"{name}_Light",
        loc=(loc[0], loc[1], loc[2] + 2.25),
        energy=360.0,
        color=(1.0, 0.44, 0.12),
        radius=0.28,
        coll=coll_lit,
    )
    for f in range(1, frames + 1, 4):
        pt.data.energy = rng.uniform(290.0, 440.0)
        pt.data.keyframe_insert("energy", frame=f)

    return root


def _build_priest_silhouette(
    name: str,
    loc: tuple[float, float, float],
    height: float,
    raised_hands: bool,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a robed yajna priest / warrior silhouette gazing up toward the shrine."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.30, radius2=0.16, depth=height * 0.64, location=(0.0, 0.0, height * 0.32))
    robe = bpy.context.active_object
    robe.name = f"{name}_Robe"
    scene_kit.link_to(robe, coll)
    robe.data.materials.append(mat)
    robe.parent = root

    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.17, depth=height * 0.24, location=(0.0, 0.0, height * 0.72))
    torso = bpy.context.active_object
    torso.name = f"{name}_Torso"
    scene_kit.link_to(torso, coll)
    torso.data.materials.append(mat)
    torso.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.115, location=(0.0, 0.02, height * 0.91))
    head = bpy.context.active_object
    head.name = f"{name}_Head"
    scene_kit.link_to(head, coll)
    head.data.materials.append(mat)
    head.parent = root

    arm_pitch = math.radians(-140.0 if raised_hands else -38.0)
    for side in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.045,
            depth=height * 0.34,
            location=(side * 0.20, 0.08, height * (0.92 if raised_hands else 0.70)),
            rotation=(arm_pitch, side * math.radians(12.0), 0.0),
        )
        arm = bpy.context.active_object
        arm.name = f"{name}_Arm_{side:+.0f}"
        scene_kit.link_to(arm, coll)
        arm.data.materials.append(mat)
        arm.parent = root

    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0008_Env")
    col_line = scene_kit.make_collection("CON0008_TorchLine")
    col_shrine = scene_kit.make_collection("CON0008_BannerShrine")
    col_vfx = scene_kit.make_collection("CON0008_VFX")
    col_lit = scene_kit.make_collection("CON0008_Lights")

    # Pre-dawn indigo zenith grading into glowing amber dawn mist at the horizon
    scene_kit.setup_world_sky(
        horizon_col=(0.98, 0.62, 0.20, 1.0),
        mid_col=(0.34, 0.18, 0.14, 1.0),
        zenith_col=(0.022, 0.028, 0.078, 1.0),
        strength=1.05,
        sun_dir=(0.0, 0.96, 0.18),
        sun_col=(1.0, 0.76, 0.32, 1.0),
        sun_glow_power=16.0,
    )

    mat_earth = scene_kit.make_painterly_mat(
        "Mat_PreDawn_CampEarth",
        (0.025, 0.018, 0.014, 1.0),
        (0.09, 0.055, 0.032, 1.0),
        (0.22, 0.14, 0.065, 1.0),
        roughness=0.92,
        bump_strength=0.38,
    )
    mat_sil = scene_kit.make_painterly_mat(
        "Mat_Yajna_Silhouette",
        (0.015, 0.010, 0.012, 1.0),
        (0.048, 0.030, 0.022, 1.0),
        (0.14, 0.08, 0.04, 1.0),
        roughness=0.72,
    )
    mat_brass = scene_kit.make_painterly_mat(
        "Mat_Yajna_Brass",
        (0.16, 0.08, 0.02, 1.0),
        (0.58, 0.36, 0.10, 1.0),
        (0.95, 0.72, 0.25, 1.0),
        roughness=0.32,
        metallic=0.86,
    )
    mat_wood = scene_kit.make_painterly_mat(
        "Mat_TorchWood",
        (0.05, 0.025, 0.01, 1.0),
        (0.16, 0.08, 0.03, 1.0),
        (0.30, 0.16, 0.06, 1.0),
        roughness=0.78,
    )
    mat_flame = scene_kit.make_emissive_mat("Mat_Mashal_Flame", (1.0, 0.56, 0.12, 1.0), strength=24.0)
    mat_shrine_gold = scene_kit.make_painterly_mat(
        "Mat_Shrine_AmberGold",
        (0.24, 0.14, 0.03, 1.0),
        (0.82, 0.54, 0.14, 1.0),
        (1.0, 0.88, 0.44, 1.0),
        roughness=0.32,
        metallic=0.68,
        emission_col=(1.0, 0.65, 0.18, 1.0),
        emission_strength=0.65,
    )
    mat_ember = scene_kit.make_emissive_mat("Mat_Yajna_Ember", (1.0, 0.52, 0.14, 1.0), strength=16.0)

    scene_kit.add_terrain("PreDawn_Camp_Ground", size=220.0, subdivisions=72, hill_amp=1.3, seed=808, mat=mat_earth, coll=col_env)

    # Pre-dawn war camp tents, drum cart & sacred yajna Urli fire bowls
    scene_kit.import_mesh("SM_krk_war_tent", "Camp_Tent_L", loc=(-14.5, 4.0, 0.0), rot_deg=(0, 0, 28), target_height=5.2, mat=mat_sil, coll=col_env)
    scene_kit.import_mesh("SM_krk_war_tent", "Camp_Tent_R", loc=(15.0, 5.5, 0.0), rot_deg=(0, 0, -22), target_height=5.4, mat=mat_sil, coll=col_env)
    scene_kit.import_mesh("SM_krk_war_drum_cart", "War_Drum_Cart", loc=(-9.5, 2.5, 0.0), rot_deg=(0, 0, 18), target_height=3.2, mat=mat_sil, coll=col_env)

    for ux in (-2.4, 2.4):
        scene_kit.import_mesh("Urli", f"Yajna_Urli_{ux:+.1f}", loc=(ux, 4.2, 0.0), rot_deg=(0, 0, 0), target_height=0.95, mat=mat_brass, coll=col_env)
        scene_kit.add_point_light(f"Urli_Fire_{ux:+.1f}", loc=(ux, 4.2, 1.05), energy=650.0, color=(1.0, 0.45, 0.10), radius=0.4, coll=col_lit)

    # Towering War-Banner Shrine (y = +14.0) with chariot honor guard & luminous deity silhouette
    scene_kit.import_mesh("SM_colossal_plinth", "Banner_Shrine_Plinth", loc=(0.0, 14.0, 0.0), rot_deg=(0, 0, 0), target_height=2.2, mat=mat_sil, coll=col_shrine)
    scene_kit.import_mesh("SM_krk_ape_banner", "Towering_Pandava_Banner", loc=(0.0, 14.0, 2.1), rot_deg=(0, 0, 0), target_height=13.5, mat=mat_shrine_gold, coll=col_shrine)
    scene_kit.import_mesh("SM_krk_arjuna_chariot", "Shrine_Arjuna_Chariot", loc=(-5.8, 12.5, 0.0), rot_deg=(0, 0, 16), target_height=5.2, mat=mat_sil, coll=col_shrine)
    scene_kit.import_mesh("SM_krk_horse_team", "Shrine_Horse_Team", loc=(-5.2, 8.2, 0.0), rot_deg=(0, 0, 16), target_height=2.4, mat=mat_sil, coll=col_shrine)
    scene_kit.import_mesh("SM_krk_bhishma_chariot", "Shrine_Flank_Chariot", loc=(6.2, 12.8, 0.0), rot_deg=(0, 0, -18), target_height=5.2, mat=mat_sil, coll=col_shrine)

    # Monumental luminous divine presence rising behind the war-banner shrine in amber dawn mist
    deity_aura = scene_kit.import_hero(
        "krishna",
        "Dawn_Deity_Vision",
        loc=(0.0, 26.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=20.0,
        mat=mat_shrine_gold,
        coll=col_shrine,
    )
    if deity_aura:
        base_sc = deity_aura.scale[0]
        deity_aura.scale = (base_sc * 0.96, base_sc * 0.96, base_sc * 0.96)
        deity_aura.keyframe_insert("scale", frame=1)
        deity_aura.scale = (base_sc * 1.04, base_sc * 1.04, base_sc * 1.04)
        deity_aura.keyframe_insert("scale", frame=frames)

    # Foreground horizontal row of priests & warriors holding flaming mashals (y = -7.2 .. -6.2)
    row_x = [-5.8, -4.4, -3.0, -1.6, -0.3, 1.0, 2.3, 3.6, 5.0, 6.2]
    for idx, px in enumerate(row_x):
        py = -7.0 + 0.35 * math.sin(idx * 1.1)
        if idx % 2 == 0:
            stem = "SM_krk_pandava_archer" if idx % 4 == 0 else "SM_krk_kaurava_soldier"
            scene_kit.import_mesh(stem, f"Torch_Warrior_{idx:02d}", loc=(px, py, 0.0), rot_deg=(-5, 0, 180 + (idx - 4) * 3), target_height=1.84, mat=mat_sil, coll=col_line)
        else:
            p_sil = _build_priest_silhouette(
                f"Torch_Priest_{idx:02d}",
                loc=(px, py, 0.0),
                height=1.80,
                raised_hands=(idx in (3, 7)),
                mat=mat_sil,
                coll=col_line,
            )
            scene_kit.key_transform(p_sil, 1, frames, rot_start_deg=(-3.0, 0.0, 0.0), rot_end_deg=(-7.0, 0.0, 0.0))

        # Flaming mashal torch held beside each foreground figure
        if idx % 2 == 0 or idx in (1, 5, 9):
            _build_mashal_torch(
                f"Mashal_Torch_{idx:02d}",
                loc=(px + 0.38, py + 0.15, 0.25),
                tilt_deg=(6.0, -4.0 if px < 0 else 4.0, 0.0),
                frames=frames,
                seed=800 + idx,
                wood_mat=mat_wood,
                brass_mat=mat_brass,
                flame_mat=mat_flame,
                coll_prop=col_line,
                coll_lit=col_lit,
            )

    # Thick campfire/incense amber mist + rising yajna sparks
    scene_kit.add_volumetric_box(
        "Yajna_Amber_CampMist",
        loc=(0.0, 8.0, 5.5),
        scale=(58.0, 56.0, 15.0),
        density=0.017,
        color=(0.98, 0.64, 0.24, 1.0),
        anisotropy=0.68,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Yajna_Incense_Embers",
        count=90,
        origin_box=((-8.0, 8.0), (-7.5, 12.0), (0.6, 7.5)),
        vel_range=((-0.3, 0.3), (-0.15, 0.25), (0.65, 1.95)),
        radius=0.042,
        mat=mat_ember,
        frames=frames,
        seed=808,
        streak_scale=(0.7, 0.7, 1.8),
        coll=col_vfx,
    )

    # Dual warm torch fill vs amber dawn mist backlight
    scene_kit.add_sun("Amber_Dawn_Backlight", rot_deg=(78.0, 0.0, 180.0), energy=6.5, color=(1.0, 0.72, 0.28), angle_deg=4.5, coll=col_lit)
    scene_kit.add_area_light(
        "Shrine_Amber_Halo",
        loc=(0.0, 22.0, 11.0),
        target=(0.0, 10.0, 4.5),
        energy=26000.0,
        size=12.0,
        color=(1.0, 0.68, 0.24),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "PreDawn_Indigo_Fill",
        loc=(0.0, -14.5, 5.5),
        target=(0.0, -6.5, 1.4),
        energy=280.0,
        size=10.0,
        color=(0.24, 0.34, 0.78),
        coll=col_lit,
    )

    # Slow lateral dolly gliding along foreground mashal torch line
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0008",
        loc_start=(-4.6, -12.8, 1.42),
        loc_end=(4.6, -12.8, 1.54),
        target_start=(-0.6, 13.5, 5.8),
        target_end=(0.6, 13.5, 6.2),
        lens_mm=26.0,
        frames=frames,
        fstop=4.0,
        coll=col_lit,
    )

    return max(1, round(frames * 0.55))
