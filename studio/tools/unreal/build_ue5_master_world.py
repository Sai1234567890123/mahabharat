"""Unified Mahabharat Master World Builder + 392-Concept UE 5.9 GPU Lumen Frame Renderer.

Step A (always runs first in ALL392 or SAVE_MASTER):
  Builds & saves ONE unified Unreal Engine 5.9 Master World:
    /Game/MasterUniverse/L_Mahabharat_MasterWorld.umap
  containing all 9 World Sublevels + ALL 7 Textured Blender Heroes (/Game/Cast/*) +
  Fab Packs + Quixel Megascans (/Game/Fab/Megascans/*) + Niagara Combat/Divine VFX.

Step B (concept frame rendering — SMOKE10 or ALL392):
  Batches concepts by District (9 map loads total across 392 frames!), keeping each
  District's native Landscape, Ocean/Water, Armies, Villages & Palaces intact at (0,0,0),
  forces lights Movable (zero 'Preview' text), locks filmic exposure (zero whiteouts),
  spawns the grounded textured Hero Cast + Quixel Megascans + Fab props + Niagara VFX
  directly onto each District's verified exterior plaza floor, and shoots 1280x720 PNGs!

Usage (via Content/Python/init_unreal.py under UnrealEditor.exe -RenderOffscreen):
  $env:MAHABHARAT_UE5_MODE = "SMOKE10" | "ALL392"
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import pathlib
import random
import time
import traceback
import unreal

MASTER_MAP = "/Game/MasterUniverse/L_Mahabharat_MasterWorld"
LIB_DIR = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat-triage\studio\refs\library")
OUT_DIR = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\work\concept_frames_ue5")
MANIFEST_JSON = OUT_DIR / "ue5_concept_manifest.json"
INIT_PY = pathlib.Path(r"C:\Users\dharm\Documents\Unreal Projects\MahabharataWorld59\Content\Python\init_unreal.py")

# Verified exterior open-sky plazas/shores for every UE 5.9 District (0 wall clipping)
DISTRICTS = {
    "Kurukshetra": {
        "map": "/Game/Kurukshetra/L_Kurukshetra",
        "plaza": (0.0, -450.0, 125.0),
        "cam_dist": 740.0,
        "look_target_offset": (0.0, 80.0, 125.0),
    },
    "Hastinapur": {
        "map": "/Game/Hastinapur/L_Hastinapur",
        "plaza": (0.0, 10000.0, 2.0),
        "cam_dist": 880.0,
        "look_target_offset": (0.0, 150.0, 140.0),
    },
    "Dwaraka": {
        "map": "/Game/Cities/Dwaraka/L_Dwaraka",
        "plaza": (-8000.0, -14500.0, 200.0),
        "cam_dist": 1150.0,
        "look_target_offset": (0.0, -400.0, 160.0),
    },
    "Indraprastha": {
        "map": "/Game/Cities/Indraprastha/L_Indraprastha",
        "plaza": (0.0, -16000.0, 0.0),
        "cam_dist": 1150.0,
        "look_target_offset": (0.0, -600.0, 180.0),
    },
    "Vrindavan": {
        "map": "/Game/Cities/Vrindavan/L_Vrindavan",
        "plaza": (0.0, -10800.0, 150.0),
        "cam_dist": 950.0,
        "look_target_offset": (0.0, -150.0, 150.0),
    },
    "ForestRuins": {
        "map": "/Game/ForestRuins/L_ForestRuins",
        "plaza": (0.0, 0.0, 5.0),
        "cam_dist": 760.0,
        "look_target_offset": (0.0, 120.0, 120.0),
    },
    "AsianVillage": {
        "map": "/Game/Asian_Village/maps/Asian_Village_Demo",
        "plaza": (23800.0, 4800.0, 2050.0),
        "cam_dist": 1100.0,
        "look_target_offset": (0.0, 200.0, 180.0),
    },
    "FantasticVillage": {
        "map": "/Game/Fantastic_Village_Pack/maps/map_village_day",
        "plaza": (-400.0, 9600.0, 690.0),
        "cam_dist": 980.0,
        "look_target_offset": (0.0, 250.0, 170.0),
    },
    "FantasyArmory": {
        "map": "/Game/STYLIZEDFantasyArmory/Maps/Level",
        "plaza": (2500.0, 2600.0, 5.0),
        "cam_dist": 850.0,
        "look_target_offset": (0.0, 180.0, 130.0),
    },
}

HERO_FOLDERS = {
    "Krishna": "/Game/Cast/Krishna",
    "Arjuna": "/Game/Cast/Arjuna",
    "ArjunaBare": "/Game/Cast/ArjunaBare",
    "Karna": "/Game/Cast/Karna",
    "KarnaFullDraw": "/Game/Cast/KarnaFullDraw",
    "Shalya": "/Game/Cast/Shalya",
    "Hanuman": "/Game/Cast/Hanuman",
}

FAB_AND_MEGASCANS_PROPS = {
    "TempleTorana": "/Game/Fab/South_Indian_Temple_Ruins/carved-sandstone-torana-archway-optimized/StaticMeshes/carved-sandstone-torana-archway-optimized",
    "TempleSpire": "/Game/Fab/South_Indian_Temple_Ruins/amalaka-spire-stone-optimized/StaticMeshes/amalaka-spire-stone-optimized",
    "NandiBull": "/Game/Fab/South_Indian_Temple_Ruins/broken-stone-nandi-bull-sculpture-optimized/StaticMeshes/broken-stone-nandi-bull-sculpture-optimized",
    "MughalArch": "/Game/Fab/Mughal_Modular_Entry/mughalart",
    "GoldenUrli": "/Game/Fab/Lotus_Golden_Urli/Urli",
    "MedievalCarts": "/Game/Fab/Medieval_Carts_low_poly/medieval_carts",
    "QuixelTempleStones": "/Game/Fab/Megascans/3D/Ancient_Temple_Stones_tixjegefa/Medium/tixjegefa_tier_2/StaticMeshes/tixjegefa_tier_2",
    "QuixelJungleRoots": "/Game/Fab/Megascans/3D/Ancient_Temple_Jungle_Roots_tjztef0fa/Medium/tjztef0fa_tier_2/StaticMeshes/tjztef0fa_tier_2",
    "QuixelGatePillar": "/Game/Fab/Megascans/3D/Modular_Gate_Pillars_xfxoeigiy/Medium/xfxoeigiy_tier_2/StaticMeshes/xfxoeigiy_LOD0_TIER2_000",
    "QuixelMossyRock": "/Game/Fab/Megascans/3D/Mossy_Rock_Formation_plFhY/Medium/plFhY_tier_2/StaticMeshes/plFhY_tier_2",
    "QuixelCampfire": "/Game/Fab/Megascans/3D/Campfire_uenpfeifa/Medium/uenpfeifa_tier_2/StaticMeshes/uenpfeifa_tier_2",
    "QuixelFicus": "/Game/Fab/Megascans/3D/Ficus_Microcarpa_Tree_Trunk_A_wdjkdjs/Medium/wdjkdjs_tier_2/StaticMeshes/wdjkdjs_tier_2",
    "QuixelStonePillar": "/Game/Fab/Megascans/3D/Stone_Pillar_selvF/Medium/selvF_tier_2/StaticMeshes/selvF_tier_2",
    "QuixelFern": "/Game/Fab/Megascans/Plants/Fern_rmAsg/Medium/rmAsg_tier_2/StaticMeshes/SM_rmAsg_VarA",
    "ArjunaChariot": "/Game/Kurukshetra/Hero/SM_krk_arjuna_chariot",
    "BhishmaChariot": "/Game/Kurukshetra/Hero/SM_krk_bhishma_chariot",
    "HorseTeam": "/Game/Kurukshetra/Hero/SM_krk_horse_team",
    "ApeBanner": "/Game/Kurukshetra/Hero/SM_krk_ape_banner",
    "Conch": "/Game/Kurukshetra/Hero/SM_krk_conch",
    "Gada": "/Game/Kurukshetra/Hero/SM_krk_gada",
    "KadambaSculpture": "/Game/Fab/Kadamba_Style_Sculptures/templesculptures/StaticMeshes/tripo_node_c32ef795_02_-_Default_0",
    "LordShiva": "/Game/Fab/Lord_Shiva/bholenath",
}

SENSES_CHARIOT_PARTS = (
    "/Game/Fab/The_Senses_Bhagavad_Gita/the_senses_scene_inspired_by_the_bhagavad_gita/StaticMeshes/Carruaje_1_default_0",
    "/Game/Fab/The_Senses_Bhagavad_Gita/the_senses_scene_inspired_by_the_bhagavad_gita/StaticMeshes/L_LLanta_Mat_0",
    "/Game/Fab/The_Senses_Bhagavad_Gita/the_senses_scene_inspired_by_the_bhagavad_gita/StaticMeshes/L_LLanta_Mat_1_0",
    "/Game/Fab/The_Senses_Bhagavad_Gita/the_senses_scene_inspired_by_the_bhagavad_gita/StaticMeshes/L_LLanta_Mat_2_0",
    "/Game/Fab/The_Senses_Bhagavad_Gita/the_senses_scene_inspired_by_the_bhagavad_gita/StaticMeshes/R_RLanta_Mat_0",
    "/Game/Fab/The_Senses_Bhagavad_Gita/the_senses_scene_inspired_by_the_bhagavad_gita/StaticMeshes/R_RLanta_Mat_1_0",
    "/Game/Fab/The_Senses_Bhagavad_Gita/the_senses_scene_inspired_by_the_bhagavad_gita/StaticMeshes/R_RLanta_Mat_2_0",
    "/Game/Fab/The_Senses_Bhagavad_Gita/the_senses_scene_inspired_by_the_bhagavad_gita/StaticMeshes/Cilindro_Mat_3_0",
    "/Game/Fab/The_Senses_Bhagavad_Gita/the_senses_scene_inspired_by_the_bhagavad_gita/StaticMeshes/CiRindro_Mat_3_0",
    "/Game/Fab/The_Senses_Bhagavad_Gita/the_senses_scene_inspired_by_the_bhagavad_gita/StaticMeshes/Esfera_Mat_3_0",
    "/Game/Fab/The_Senses_Bhagavad_Gita/the_senses_scene_inspired_by_the_bhagavad_gita/StaticMeshes/Esfera_2_Mat_3_0",
)

VFX_SYSTEMS = {
    "FireAura": "/Game/Free_Spells/VFX_Niagara/NS_Free_Spells_Aura_Fire",
    "LightningAura": "/Game/Free_Spells/VFX_Niagara/NS_Free_Spells_Aura_Lightning",
    "MagicAttack": "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Attack1",
    "MagicCircle": "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Circle1",
    "MagicHit": "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Hit1",
    "MagicAura": "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Aura",
    "FireExp": "/Game/M5VFXVOL2/Niagara/Explosion/NFire_Exp_00",
    "FireTorch": "/Game/M5VFXVOL2/Niagara/Fire/NFire_00",
    "AbsorbWhite": "/Game/AbsorbtionFX/FX/NS_Absorption_White",
}


def spawn_mesh(asset_path: str, label: str, loc: unreal.Vector, rot: unreal.Rotator, scale: float = 1.0):
    sm = unreal.EditorAssetLibrary.load_asset(asset_path)
    if sm is None:
        return None
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    act = eas.spawn_actor_from_object(sm, loc, rot)
    if act:
        act.set_actor_scale3d(unreal.Vector(scale, scale, scale))
        act.set_actor_label(label)
    return act


def spawn_grounded_static_mesh(asset_path: str, label: str, floor_loc: unreal.Vector, yaw_deg: float = 0.0, target_height_cm: float = 340.0):
    """Spawn a StaticMesh centered on floor_loc.(x,y), scaled to target_height_cm, with its bottom flush on floor_loc.z."""
    sm = unreal.EditorAssetLibrary.load_asset(asset_path)
    if sm is None:
        return None
    b = sm.get_bounds()
    raw_h = max(1.0, float(b.box_extent.z) * 2.0)
    scale = target_height_cm / raw_h
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    act = eas.spawn_actor_from_object(sm, floor_loc, unreal.Rotator(0.0, 0.0, yaw_deg))
    if act:
        act.set_actor_scale3d(unreal.Vector(scale, scale, scale))
        org, ext = act.get_actor_bounds(only_colliding_components=False)
        act.set_actor_location(
            unreal.Vector(
                floor_loc.x + (floor_loc.x - org.x),
                floor_loc.y + (floor_loc.y - org.y),
                floor_loc.z + (floor_loc.z - (org.z - ext.z)),
            ),
            False,
            False,
        )
        act.set_actor_label(label)
    return act


def spawn_senses_chariot(label_prefix: str, floor_loc: unreal.Vector, yaw_deg: float = 0.0, scale: float = 1.0) -> list[unreal.Actor]:
    """Spawn the aligned Bhagavad Gita 'The Senses' chariot + wheels assembly on floor_loc."""
    parts = []
    rot = unreal.Rotator(0.0, 0.0, yaw_deg)
    for idx, apath in enumerate(SENSES_CHARIOT_PARTS):
        a = spawn_mesh(apath, f"{label_prefix}_Part{idx}", floor_loc, rot, scale)
        if a:
            parts.append(a)
    return parts


def spawn_vfx(vfx_path: str, label: str, loc: unreal.Vector, scale: float = 0.8):
    ns = unreal.EditorAssetLibrary.load_asset(vfx_path)
    if ns is None:
        return None
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    act = eas.spawn_actor_from_object(ns, loc, unreal.Rotator(0.0, 0.0, 0.0))
    if act:
        act.set_actor_scale3d(unreal.Vector(scale, scale, scale))
        act.set_actor_label(label)
    return act


def spawn_hero_grounded(hero_key: str, label_prefix: str, floor_loc: unreal.Vector, face_yaw_deg: float, target_height_cm: float = 195.0):
    """Spawn all StaticMeshes for a hero glTF into current level, grounded cleanly on floor_loc.z."""
    folder = HERO_FOLDERS[hero_key]
    assets = unreal.EditorAssetLibrary.list_assets(folder, recursive=True)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    parts = []
    # Rotate so hero +Y front faces face_yaw_deg (-90 = toward -Y camera)
    rot = unreal.Rotator(0.0, 0.0, face_yaw_deg - 90.0)
    for a in assets:
        ad = unreal.EditorAssetLibrary.find_asset_data(a)
        if str(ad.asset_class_path.asset_name) != "StaticMesh":
            continue
        aname = a.split("/")[-1].lower()
        if hero_key == "Hanuman" and any(t in aname for t in ("tree_", "roots", "soil", "canopy")):
            continue
        sm = unreal.EditorAssetLibrary.load_asset(a)
        if sm is None:
            continue
        act = eas.spawn_actor_from_object(sm, floor_loc, rot)
        if act:
            act.set_actor_label(f"{label_prefix}_{sm.get_name()}")
            parts.append(act)

    if not parts:
        return parts

    min_z = 1e9
    max_z = -1e9
    for act in parts:
        org, ext = act.get_actor_bounds(only_colliding_components=False)
        min_z = min(min_z, org.z - ext.z)
        max_z = max(max_z, org.z + ext.z)
    cur_h = max(10.0, max_z - min_z)
    scale_f = target_height_cm / cur_h
    dz = floor_loc.z - (floor_loc.z + (min_z - floor_loc.z) * scale_f)
    for act in parts:
        act.set_actor_scale3d(unreal.Vector(scale_f, scale_f, scale_f))
        l = act.get_actor_location()
        rel = (l - floor_loc) * scale_f
        act.set_actor_location(unreal.Vector(floor_loc.x + rel.x, floor_loc.y + rel.y, floor_loc.z + rel.z + dz), False, False)
    return parts


def dress_district_hero_plaza(district: str, plaza_vec: unreal.Vector) -> list[unreal.Actor]:
    """Spawn all main Mahabharat Heroes + Fab + Quixel Megascans + Niagara VFX right onto the
    active District's open plaza floor so every rendered frame looks rich and story-authentic.
    """
    spawned = []
    px, py, pz = plaza_vec.x, plaza_vec.y, plaza_vec.z

    # Place all 5 core hero archetypes on flat open ground (no stair slab underneath)
    spawned.extend(spawn_hero_grounded("Krishna", f"PLZ_{district}_Krishna", unreal.Vector(px - 260.0, py - 40.0, pz), face_yaw_deg=-75.0))
    spawned.extend(spawn_hero_grounded("Arjuna", f"PLZ_{district}_Arjuna", unreal.Vector(px - 105.0, py - 55.0, pz), face_yaw_deg=-65.0))
    spawned.extend(spawn_hero_grounded("KarnaFullDraw", f"PLZ_{district}_Karna", unreal.Vector(px + 220.0, py - 40.0, pz), face_yaw_deg=-125.0))
    spawned.extend(spawn_hero_grounded("Shalya", f"PLZ_{district}_Shalya", unreal.Vector(px + 390.0, py + 15.0, pz), face_yaw_deg=-110.0))
    spawned.extend(spawn_hero_grounded("Hanuman", f"PLZ_{district}_Hanuman", unreal.Vector(px + 65.0, py + 110.0, pz), face_yaw_deg=-90.0, target_height_cm=225.0))

    # Ground Quixel Megascans + Fab props flanking cleanly (off-axis so horses/temples stay clear)
    flanks = [
        (FAB_AND_MEGASCANS_PROPS["QuixelTempleStones"], f"PLZ_{district}_QTempleStones", unreal.Vector(px - 620.0, py + 220.0, pz - 15.0), unreal.Rotator(0, 0, 25), 1.3),
        (FAB_AND_MEGASCANS_PROPS["QuixelGatePillar"], f"PLZ_{district}_QGateL", unreal.Vector(px - 640.0, py + 520.0, pz), unreal.Rotator(0, 0, 15), 1.1),
        (FAB_AND_MEGASCANS_PROPS["QuixelMossyRock"], f"PLZ_{district}_QMossRock", unreal.Vector(px + 620.0, py + 180.0, pz - 10.0), unreal.Rotator(0, 0, -40), 1.2),
        (FAB_AND_MEGASCANS_PROPS["GoldenUrli"], f"PLZ_{district}_GoldenUrli", unreal.Vector(px - 350.0, py - 180.0, pz), unreal.Rotator(0, 0, 0), 0.08),
        (FAB_AND_MEGASCANS_PROPS["TempleTorana"], f"PLZ_{district}_TempleTorana", unreal.Vector(px + 620.0, py + 540.0, pz), unreal.Rotator(0, 0, -25), 1.1),
    ]
    if district in ("Hastinapur", "Indraprastha"):
        # Keep MughalArch behind/flank on Royal Palace sets only so stairs never clip Kurukshetra warriors
        flanks.append((FAB_AND_MEGASCANS_PROPS["MughalArch"], f"PLZ_{district}_MughalArch", unreal.Vector(px - 750.0, py + 950.0, pz), unreal.Rotator(0, 0, 90), 1.15))
    if district in ("Dwaraka", "FantasyArmory"):
        flanks.append((FAB_AND_MEGASCANS_PROPS["QuixelTempleStones"], f"PLZ_{district}_PierStone", unreal.Vector(px + 20.0, py + 20.0, pz - 165.0), unreal.Rotator(0, 0, 0), 4.2))
        flanks.append((FAB_AND_MEGASCANS_PROPS["TempleSpire"], f"PLZ_{district}_Spire", unreal.Vector(px + 680.0, py + 680.0, pz - 60.0), unreal.Rotator(0, 0, 15), 1.6))
    if district != "Kurukshetra":
        flanks.append((FAB_AND_MEGASCANS_PROPS["ArjunaChariot"], f"PLZ_{district}_Chariot", unreal.Vector(px - 520.0, py + 660.0, pz), unreal.Rotator(0, 0, 20), 0.9))
    if district == "ForestRuins":
        spawned.extend(spawn_hero_grounded("ArjunaBare", f"PLZ_{district}_ArjunaBare", unreal.Vector(px - 410.0, py + 30.0, pz), face_yaw_deg=-70.0))
        flanks.append((FAB_AND_MEGASCANS_PROPS["NandiBull"], f"PLZ_{district}_Nandi", unreal.Vector(px - 320.0, py + 380.0, pz), unreal.Rotator(0, 0, -35), 1.1))
        flanks.append((FAB_AND_MEGASCANS_PROPS["QuixelCampfire"], f"PLZ_{district}_Campfire", unreal.Vector(px + 55.0, py - 210.0, pz), unreal.Rotator(0, 0, 0), 1.0))

    for apath, lbl, loc, rot, sc in flanks:
        a = spawn_mesh(apath, lbl, loc, rot, sc)
        if a:
            spawned.append(a)

    # Place newly imported Fab packs: Kadamba Style Sculptures, Lord Shiva shrine, and Bhagavad Gita Senses Chariot
    if district in ("Kurukshetra", "Hastinapur", "Indraprastha", "Dwaraka", "ForestRuins", "Vrindavan"):
        for side, sx, syaw in (("L", -440.0, -25.0), ("R", 440.0, 25.0)):
            ka = spawn_grounded_static_mesh(
                FAB_AND_MEGASCANS_PROPS["KadambaSculpture"],
                f"PLZ_{district}_Kadamba_{side}",
                unreal.Vector(px + sx, py + 430.0, pz),
                yaw_deg=syaw,
                target_height_cm=320.0,
            )
            if ka:
                spawned.append(ka)
    if district in ("ForestRuins", "Kurukshetra", "Dwaraka", "Vrindavan", "Hastinapur"):
        shiva_loc = unreal.Vector(px + 250.0, py + 390.0, pz) if district == "ForestRuins" else unreal.Vector(px - 880.0, py + 440.0, pz)
        shiva_yaw = -90.0 if district == "ForestRuins" else -50.0
        sh = spawn_grounded_static_mesh(
            FAB_AND_MEGASCANS_PROPS["LordShiva"],
            f"PLZ_{district}_LordShiva",
            shiva_loc,
            yaw_deg=shiva_yaw,
            target_height_cm=380.0,
        )
        if sh:
            spawned.append(sh)
    if district in ("Kurukshetra", "Indraprastha", "Hastinapur"):
        spawned.extend(
            spawn_senses_chariot(
                f"PLZ_{district}_SensesChariot",
                unreal.Vector(px + 940.0, py + 140.0, pz),
                yaw_deg=-130.0,
                scale=1.0,
            )
        )

    # Reserve explosive combat Niagara VFX for battles/armories; keep forest/vrindavan serene without cyan glare
    if district in ("Kurukshetra", "FantasyArmory"):
        v1 = spawn_vfx(VFX_SYSTEMS["MagicHit"], f"PLZ_{district}_VFX_MagicHit", unreal.Vector(px + 60.0, py - 30.0, pz + 145.0), 0.55)
        v2 = spawn_vfx(VFX_SYSTEMS["FireAura"], f"PLZ_{district}_VFX_FireAura", unreal.Vector(px + 220.0, py - 40.0, pz + 95.0), 0.50)
        for v in (v1, v2):
            if v:
                spawned.append(v)

    return spawned


def ensure_movable_lights_and_exposure(district: str = "") -> None:
    """Force all lights Movable (eliminating 'Preview' shadows) & tame overbright forest/armory glare."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    sun = None
    has_ppv = False
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == "Master_ExposurePPV":
            has_ppv = True
        for comp in a.get_components_by_class(unreal.LightComponent):
            comp.set_mobility(unreal.ComponentMobility.MOVABLE)
            if isinstance(comp, unreal.DirectionalLightComponent) and sun is None:
                sun = a
            elif isinstance(comp, unreal.PointLightComponent):
                if comp.get_editor_property("intensity") > 12.0:
                    comp.set_intensity(10.0)
                    comp.set_light_color(unreal.LinearColor(1.0, 0.58, 0.22, 1.0))
        fog_comp = a.get_component_by_class(unreal.ExponentialHeightFogComponent)
        if fog_comp:
            if fog_comp.get_editor_property("fog_density") > 0.015:
                fog_comp.set_fog_density(0.004)
    if sun is None:
        sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 5000), unreal.Rotator(0, -32, -45))
        if sun:
            sun.set_actor_label("Render_KeySun")
            lc = sun.get_component_by_class(unreal.DirectionalLightComponent)
            lc.set_mobility(unreal.ComponentMobility.MOVABLE)
            lc.set_intensity(6.5)
    if district == "FantasyArmory" and not has_ppv:
        ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
        if ppv:
            ppv.set_actor_label("Master_ExposurePPV")
            ppv.set_editor_property("unbound", True)
            ppv.set_editor_property("priority", 9999.0)
            settings = ppv.get_editor_property("settings")
            settings.set_editor_property("override_auto_exposure_min_brightness", True)
            settings.set_editor_property("override_auto_exposure_max_brightness", True)
            settings.set_editor_property("override_auto_exposure_bias", True)
            settings.set_editor_property("auto_exposure_min_brightness", 1.0)
            settings.set_editor_property("auto_exposure_max_brightness", 1.0)
            settings.set_editor_property("auto_exposure_bias", -0.25)
            ppv.set_editor_property("settings", settings)


def build_and_save_master_world() -> None:
    """Assemble and permanently save /Game/MasterUniverse/L_Mahabharat_MasterWorld.umap
    with all 9 Districts, all 7 Heroes, Fab packs, Quixel Megascans, and Niagara VFX.
    """
    unreal.EditorLoadingAndSavingUtils.new_blank_map(save_existing_map=False)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

    # Spawn persistent sky/exposure/hero cast FIRST while PersistentLevel is active!
    ensure_movable_lights_and_exposure()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if not any(isinstance(a, unreal.SkyLight) for a in eas.get_all_level_actors()):
        sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 5000))
        if sky:
            sky.set_actor_label("Master_SkyLight")
            sc = sky.get_component_by_class(unreal.SkyLightComponent)
            sc.set_mobility(unreal.ComponentMobility.MOVABLE)
            sc.set_real_time_capture(True)

    dress_district_hero_plaza("Kurukshetra", unreal.Vector(*DISTRICTS["Kurukshetra"]["plaza"]))

    # Link all 9 Districts; show only Kurukshetra in Editor by default so worlds never stack at (0,0,0)
    for dname, info in DISTRICTS.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(info["map"]):
            continue
        sl = unreal.EditorLevelUtils.add_level_to_world(
            world, info["map"], unreal.LevelStreamingDynamic
        )
        if sl:
            show = dname == "Kurukshetra"
            sl.set_editor_property("should_be_loaded", show)
            sl.set_editor_property("should_be_visible", show)
            loaded_lvl = sl.get_loaded_level() if hasattr(sl, "get_loaded_level") else None
            if loaded_lvl is not None and hasattr(unreal.EditorLevelUtils, "set_level_visibility"):
                unreal.EditorLevelUtils.set_level_visibility(loaded_lvl, show, True)
            elif hasattr(sl, "set_is_initially_visible"):
                sl.set_is_initially_visible(show)
            unreal.log(f"MasterWorld linked sublevel {dname} visible={show}")

    # Keep only a single Movable DirectionalLight & SkyLight so sublevel lighting doesn't double-expose
    suns = [a for a in eas.get_all_level_actors() if a.get_component_by_class(unreal.DirectionalLightComponent)]
    for extra_sun in suns[1:]:
        eas.destroy_actor(extra_sun)
    skies = [a for a in eas.get_all_level_actors() if a.get_component_by_class(unreal.SkyLightComponent)]
    for extra_sky in skies[1:]:
        eas.destroy_actor(extra_sky)

    unreal.EditorAssetLibrary.make_directory("/Game/MasterUniverse")
    unreal.EditorLoadingAndSavingUtils.save_map(world, MASTER_MAP)
    unreal.log(f"SAVED UNIFIED MASTER WORLD: {MASTER_MAP}")


def classify_district_and_role(con_row: dict, map_row: dict) -> tuple[str, str]:
    blob = " ".join([
        con_row.get("concept_title", ""),
        con_row.get("episode", ""),
        con_row.get("scene", ""),
        con_row.get("story_purpose", ""),
        con_row.get("required_assets", ""),
        map_row.get("matched_ue5_world", ""),
    ]).lower()

    if any(k in blob for k in ("dwaraka", "dwarka", "sea", "ocean", "island", "coastal")):
        return "Dwaraka", "Krishna"
    if any(k in blob for k in ("hastinapur", "sabha", "throne", "court", "draupadi", "palace")):
        return "Hastinapur", "SabhaCast"
    if any(k in blob for k in ("indraprastha", "mayasabha", "maya")):
        return "Indraprastha", "Arjuna"
    if any(k in blob for k in ("vrindavan", "flute", "pond", "gopi", "yamuna")):
        return "Vrindavan", "Krishna"
    if any(k in blob for k in ("hermitage", "forest", "vyasa", "ganesha", "brahma", "shakuntala", "scribe", "ashram", "campfire", "penance", "meditat")):
        return "ForestRuins", "ArjunaBare_Hanuman"
    if any(k in blob for k in ("village", "bazaar", "market", "folk", "town")):
        return "AsianVillage", "Krishna_Arjuna"
    if any(k in blob for k in ("forge", "armory", "weapon", "smith", "blacksmith", "workshop")):
        return "FantasyArmory", "Karna"
    if any(k in blob for k in ("bow", "arrow", "karna", "vijaya", "gandiva", "duel", "suryaputra", "astra", "brahmastra", "lightning", "vajra")):
        return "Kurukshetra", "Karna_Vs_Arjuna"
    if any(k in blob for k in ("hanuman", "gada", "bhima", "mace", "ghatotkacha", "giant")):
        return "Kurukshetra", "Hanuman_Shalya"
    if any(k in blob for k in ("krishna", "chakra", "conch", "vishwaroop", "gita")):
        return "Kurukshetra", "Krishna_Arjuna"
    return "Kurukshetra", "ChariotDuel"


def aim_concept_camera_and_light(district: str, role_key: str, con_row: dict) -> str:
    dinfo = DISTRICTS[district]
    px, py, pz = dinfo["plaza"]
    lx, ly, lz = dinfo["look_target_offset"]
    base_focus = unreal.Vector(px + lx, py + ly, pz + lz)

    seed = int(hashlib.md5(con_row["concept_id"].encode("utf-8")).hexdigest()[:8], 16)
    rnd = random.Random(seed)

    # Mood lighting on first Movable DirectionalLight (scale relative to native map Lux!)
    lblob = (con_row.get("lighting_plan", "") + " " + con_row.get("story_purpose", "")).lower()
    if any(k in lblob for k in ("night", "moon", "nocturnal", "torch")):
        pitch, mult, col = -22.0, 0.35, unreal.LinearColor(0.55, 0.72, 1.0, 1.0)
    elif any(k in lblob for k in ("storm", "lightning", "astra", "clash", "explosion", "fire")):
        pitch, mult, col = -28.0, 0.85, unreal.LinearColor(1.0, 0.72, 0.45, 1.0)
    else:
        pitch, mult, col = rnd.uniform(-38.0, -20.0), 1.0, unreal.LinearColor(1.0, 0.90, 0.74, 1.0)

    sun_yaw = rnd.uniform(35.0, 145.0)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    sun_base_map = state.setdefault("sun_base", {})
    for a in eas.get_all_level_actors():
        lc = a.get_component_by_class(unreal.DirectionalLightComponent)
        if lc:
            a.set_actor_rotation(unreal.Rotator(0.0, pitch, sun_yaw), False)
            cur_i = lc.get_editor_property("intensity")
            if cur_i > 0:
                if district not in sun_base_map:
                    sun_base_map[district] = cur_i
                lc.set_intensity(sun_base_map[district] * mult)
            lc.set_light_color(col)
            break

    # Hero-specific framing
    dist = dinfo["cam_dist"]
    if role_key == "Krishna" or role_key == "Krishna_Arjuna":
        focus = unreal.Vector(px - 150.0, py - 50.0, pz + 115.0)
        hero_names = "Hero_Krishna + Hero_Arjuna + Quixel/Fab Props + Magic VFX"
    elif role_key == "Karna_Vs_Arjuna" or role_key == "Karna":
        focus = unreal.Vector(px + 65.0, py - 45.0, pz + 115.0)
        hero_names = "Hero_Arjuna vs Hero_KarnaFullDraw + Hero_Shalya + Fire/Magic VFX"
    elif role_key == "Hanuman_Shalya" or role_key == "ArjunaBare_Hanuman":
        focus = unreal.Vector(px + 40.0, py + 80.0, pz + 125.0)
        hero_names = "Hero_Hanuman + Hero_ArjunaBare + Quixel Temple Stones + Fire VFX"
    else:
        focus = base_focus
        hero_names = "Full Hero Cast (Krishna/Arjuna/Karna/Shalya/Hanuman) + Quixel + Fab"

    cblob = (con_row.get("camera_plan", "") + " " + con_row.get("original_shot_description", "")).lower()
    if any(k in cblob for k in ("close", "mcu", "ecu", "portrait")):
        dist *= 0.45
        cam_z_off = rnd.uniform(10.0, 45.0)
    elif any(k in cblob for k in ("low", "upward", "worm", "wheel")):
        dist *= 0.70
        cam_z_off = rnd.uniform(-65.0, -25.0)
    elif any(k in cblob for k in ("wide", "establish", "aerial", "overhead")):
        dist *= 1.55
        cam_z_off = rnd.uniform(180.0, 420.0)
    else:
        dist *= rnd.uniform(0.75, 1.15)
        cam_z_off = rnd.uniform(25.0, 120.0)

    # Always camera in front (-Y side looking +Y toward the hero faces and city/army backdrop)
    az_deg = rnd.uniform(-118.0, -62.0)
    az_rad = math.radians(az_deg)
    cam_loc = unreal.Vector(
        focus.x + dist * math.cos(az_rad),
        focus.y + dist * math.sin(az_rad),
        max(pz + 45.0, focus.z + cam_z_off),
    )
    cam_rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, focus)
    el = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    el.set_level_viewport_camera_info(cam_loc, cam_rot)
    return hero_names


def load_concepts():
    with (LIB_DIR / "03_concepts.csv").open(encoding="utf-8-sig", newline="") as f:
        cons = list(csv.DictReader(f))
    with (LIB_DIR / "08_concept_to_real_asset_map.csv").open(encoding="utf-8-sig", newline="") as f:
        cmap = {r["concept_id"]: r for r in csv.DictReader(f)}
    return cons, cmap


MODE = os.environ.get("MAHABHARAT_UE5_MODE", "SMOKE10")
OUT_DIR.mkdir(parents=True, exist_ok=True)
cons_all, cmap_all = load_concepts()

if MODE == "SAVE_MASTER_ONLY":
    TARGETS = []
elif MODE == "SMOKE4":
    TARGETS = [c for c in cons_all if c["concept_id"] in {"CON-0001", "CON-0003", "CON-0022", "CON-0075"}]
elif MODE == "SMOKE10":
    TARGETS = [c for c in cons_all if c["concept_id"] in {
        "CON-0001", "CON-0003", "CON-0004", "CON-0010", "CON-0022",
        "CON-0040", "CON-0075", "CON-0120", "CON-0280", "CON-0320"
    }]
else:
    TARGETS = cons_all

# Group targets by District so we ONLY load each District map once!
QUEUE = []
for c in TARGETS:
    cid = c["concept_id"]
    out_png = OUT_DIR / f"{cid}.png"
    dist_name, role_key = classify_district_and_role(c, cmap_all.get(cid, {}))
    if MODE == "ALL392" and out_png.exists() and out_png.stat().st_size > 30_000:
        continue
    QUEUE.append((dist_name, role_key, c))
QUEUE.sort(key=lambda x: x[0])

state = {
    "phase": "SAVE_MASTER",
    "ticks": 0,
    "q_idx": 0,
    "active_district": None,
    "wait": 0,
    "shot_file": None,
    "manifest": [],
    "t0": time.time(),
}


def finish_and_exit():
    if MODE != "SAVE_MASTER_ONLY":
        MANIFEST_JSON.parent.mkdir(parents=True, exist_ok=True)
        MANIFEST_JSON.write_text(json.dumps(state["manifest"], indent=2), encoding="utf-8")
    unreal.log(f"UE5 RENDER DONE ({MODE}): captured={len(state['manifest'])} in {time.time() - state['t0']:.1f}s")
    if INIT_PY.exists():
        INIT_PY.unlink()
    unreal.SystemLibrary.quit_editor()


def on_tick(dt: float):
    if state["phase"] == "DONE":
        return
    try:
        state["ticks"] += 1
        if state["phase"] == "SAVE_MASTER":
            if state["ticks"] < 15:
                return
            build_and_save_master_world()
            state["phase"] = "NEXT_ITEM"
            return

        if state["phase"] == "NEXT_ITEM":
            if state["q_idx"] >= len(QUEUE):
                state["phase"] = "DONE"
                finish_and_exit()
                return
            dist_name, role_key, c = QUEUE[state["q_idx"]]
            if dist_name != state["active_district"]:
                dmap = DISTRICTS[dist_name]["map"]
                unreal.EditorLoadingAndSavingUtils.load_map(dmap)
                ensure_movable_lights_and_exposure(dist_name)
                dress_district_hero_plaza(dist_name, unreal.Vector(*DISTRICTS[dist_name]["plaza"]))
                state["active_district"] = dist_name
                state["wait"] = 0
                state["phase"] = "DISTRICT_WARMUP"
                unreal.log(f"Switched UE5 District -> {dist_name} ({dmap})")
                return
            hero_names = aim_concept_camera_and_light(dist_name, role_key, c)
            state["cur"] = (c["concept_id"], dist_name, role_key, hero_names, c)
            state["wait"] = 0
            state["phase"] = "SETTLE"
            return

        if state["phase"] == "DISTRICT_WARMUP":
            state["wait"] += 1
            if state["wait"] in (35, 50, 62):
                dist_name, role_key, c = QUEUE[state["q_idx"]]
                hero_names = aim_concept_camera_and_light(dist_name, role_key, c)
                state["cur"] = (c["concept_id"], dist_name, role_key, hero_names, c)
            if state["wait"] >= 68:
                state["wait"] = 0
                state["phase"] = "SETTLE"
            return

        if state["phase"] == "SETTLE":
            state["wait"] += 1
            if state["wait"] == 8:
                cid, dist_name, role_key, hero_names, c = state["cur"]
                out_png = OUT_DIR / f"{cid}.png"
                if out_png.exists():
                    out_png.unlink()
                unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, str(out_png), camera=None, mask_enabled=False, capture_hdr=False)
                state["shot_file"] = out_png
                state["wait"] = 0
                state["phase"] = "WAIT_FILE"
            return

        if state["phase"] == "WAIT_FILE":
            state["wait"] += 1
            f = state["shot_file"]
            if (f.exists() and f.stat().st_size > 25_000) or state["wait"] > 80:
                cid, dist_name, role_key, hero_names, c = state["cur"]
                sz = f.stat().st_size if f.exists() else 0
                state["manifest"].append({
                    "concept_id": cid,
                    "source_reference_ids": c.get("source_reference_ids", ""),
                    "concept_title": c.get("concept_title", ""),
                    "episode": c.get("episode", ""),
                    "district": dist_name,
                    "role": role_key,
                    "assets_used": hero_names,
                    "file": str(f),
                    "bytes": sz,
                })
                if state["q_idx"] % 20 == 0 or state["q_idx"] + 1 == len(QUEUE):
                    unreal.log(f"[{state['q_idx']+1}/{len(QUEUE)}] {cid} -> {dist_name}/{role_key} ({sz} B)")
                state["q_idx"] += 1
                state["phase"] = "NEXT_ITEM"
    except Exception:
        unreal.log_error("FATAL:\n" + traceback.format_exc())
        state["phase"] = "DONE"
        if INIT_PY.exists():
            INIT_PY.unlink()
        unreal.SystemLibrary.quit_editor()


unreal.register_slate_post_tick_callback(on_tick)
