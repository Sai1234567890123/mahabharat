"""Unreal Engine 5.9 Real-Asset Assembly & Sequencer Builder for MahabharataWorld59.

Duplicates `/Game/Kurukshetra/L_Kurukshetra` safely to `/Game/Demo_StyleBible/L_StyleBible_KurukshetraDemo`
(never overwriting existing maps or L_ForestRuins), spawns REAL Quixel Megascans,
Fab Ruins/Urli/Bow, Kurukshetra Hero meshes, and REAL Niagara VFX systems, and builds
`/Game/Demo_StyleBible/LS_Kurukshetra_StyleDemo` (4 shots, frames 1-384 @ 24fps).
"""

import unreal

FPS = 24
DEMO_PKG = "/Game/Demo_StyleBible"
LEVEL_PATH = f"{DEMO_PKG}/L_StyleBible_KurukshetraDemo"
SEQ_NAME = "LS_Kurukshetra_StyleDemo"

REAL_MESH_SPAWNS = [
    # Shot S01: Quixel Megascans Temple Stones, Gate Pillars, Stone Pillars & Fab South Indian Temple Ruins + Urli
    ("MS_GatePillar_L", "/Game/Fab/Megascans/3D/Modular_Gate_Pillars_xfxoeigiy/Medium/xfxoeigiy_tier_2/StaticMeshes/xfxoeigiy_LOD0_TIER2_000", unreal.Vector(-420.0, -1600.0, 0.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.4, 1.4, 1.4)),
    ("MS_GatePillar_R", "/Game/Fab/Megascans/3D/Modular_Gate_Pillars_xfxoeigiy/Medium/xfxoeigiy_tier_2/StaticMeshes/xfxoeigiy_LOD0_TIER2_001", unreal.Vector(420.0, -1600.0, 0.0), unreal.Rotator(0.0, 0.0, 180.0), unreal.Vector(1.4, 1.4, 1.4)),
    ("MS_TempleStones_01", "/Game/Fab/Megascans/3D/Ancient_Temple_Stones_tixjegefa/Medium/tixjegefa_tier_2/StaticMeshes/tixjegefa_tier_2", unreal.Vector(-580.0, -900.0, 0.0), unreal.Rotator(0.0, 0.0, 25.0), unreal.Vector(1.5, 1.5, 1.5)),
    ("MS_StonePillar_01", "/Game/Fab/Megascans/3D/Stone_Pillar_selvF/Medium/selvF_tier_2/StaticMeshes/selvF_tier_2", unreal.Vector(580.0, -900.0, 0.0), unreal.Rotator(0.0, 0.0, -15.0), unreal.Vector(1.3, 1.3, 1.3)),
    ("Fab_AmalakaSpire", "/Game/Fab/South_Indian_Temple_Ruins/amalaka-spire-stone-optimized/StaticMeshes/amalaka-spire-stone-optimized", unreal.Vector(-680.0, -1250.0, 0.0), unreal.Rotator(0.0, 0.0, 10.0), unreal.Vector(1.2, 1.2, 1.2)),
    ("Fab_GoldenUrli", "/Game/Fab/Lotus_Golden_Urli/Urli", unreal.Vector(0.0, -1350.0, 0.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.2, 1.2, 1.2)),
    ("MS_Campfire", "/Game/Fab/Megascans/3D/Campfire_uenpfeifa/Medium/uenpfeifa_tier_2/StaticMeshes/uenpfeifa_tier_2", unreal.Vector(180.0, -1350.0, 0.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.2, 1.2, 1.2)),

    # Shot S02: Kurukshetra Hero Arjuna & Bhishma Chariots + Horse Teams + Ape Banner
    ("Hero_ArjunaChariot", "/Game/Kurukshetra/Hero/SM_krk_arjuna_chariot", unreal.Vector(0.0, 300.0, 0.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.0, 1.0, 1.0)),
    ("Hero_HorseTeam", "/Game/Kurukshetra/Hero/SM_krk_horse_team", unreal.Vector(0.0, 680.0, 0.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.0, 1.0, 1.0)),
    ("Hero_ApeBanner", "/Game/Kurukshetra/Hero/SM_krk_ape_banner", unreal.Vector(0.0, 260.0, 220.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.0, 1.0, 1.0)),
    ("Hero_BhishmaChariot", "/Game/Kurukshetra/Hero/SM_krk_bhishma_chariot", unreal.Vector(650.0, 1200.0, 0.0), unreal.Rotator(0.0, 0.0, 180.0), unreal.Vector(1.0, 1.0, 1.0)),

    # Shot S03 & S04: Krishna Conch, Pandava Archer, Great Bow, Arrow Cluster, Kaurava Soldiers
    ("Hero_Conch", "/Game/Kurukshetra/Hero/SM_krk_conch", unreal.Vector(0.0, 1800.0, 160.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.5, 1.5, 1.5)),
    ("Hero_PandavaArcher", "/Game/Kurukshetra/Hero/SM_krk_pandava_archer", unreal.Vector(-200.0, 3200.0, 0.0), unreal.Rotator(0.0, 0.0, -18.0), unreal.Vector(1.0, 1.0, 1.0)),
    ("Hero_GreatBow", "/Game/Kurukshetra/Hero/SM_krk_great_bow", unreal.Vector(-145.0, 3255.0, 148.0), unreal.Rotator(0.0, 0.0, -18.0), unreal.Vector(1.0, 1.0, 1.0)),
    ("Hero_ArrowCluster", "/Game/Kurukshetra/Hero/SM_krk_arrow_cluster", unreal.Vector(280.0, 4500.0, 175.0), unreal.Rotator(0.0, 0.0, -18.0), unreal.Vector(1.3, 1.3, 1.3)),
    ("Hero_KauravaRank_01", "/Game/Kurukshetra/Hero/SM_krk_kaurava_soldier", unreal.Vector(320.0, 4700.0, 0.0), unreal.Rotator(0.0, 0.0, 180.0), unreal.Vector(1.0, 1.0, 1.0)),
]

REAL_NIAGARA_SPAWNS = [
    ("VFX_Campfire_Wild", "/Game/TorchFire/FX/NS_TorchFire_Wild", unreal.Vector(180.0, -1350.0, 20.0)),
    ("VFX_Krishna_ChakraCircle", "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Circle1", unreal.Vector(0.0, 1800.0, 240.0)),
    ("VFX_Krishna_SoulAura", "/Game/Free_Spells/VFX_Niagara/NS_Free_Spells_Aura_Soul", unreal.Vector(0.0, 1800.0, 120.0)),
    ("VFX_Astra_LightningAura", "/Game/Free_Spells/VFX_Niagara/NS_Free_Spells_Aura_Lightning", unreal.Vector(-145.0, 3255.0, 148.0)),
    ("VFX_Astra_Explosion", "/Game/M5VFXVOL2/Niagara/Explosion/NFire_Exp_00", unreal.Vector(280.0, 4500.0, 175.0)),
    ("VFX_Astra_FireBig", "/Game/Vefects/Free_Fire/Shared/Particles/NS_Fire_Big", unreal.Vector(280.0, 4500.0, 60.0)),
    ("VFX_Absorption_Orange", "/Game/AbsorbtionFX/FX/NS_Absorption_Orange", unreal.Vector(-145.0, 3255.0, 148.0)),
]

CAM_SHOTS = [
    ("CAM_S01_Establish", 1, 96, 32.0, unreal.Vector(-550.0, -2400.0, 320.0), unreal.Vector(0.0, -900.0, 180.0)),
    ("CAM_S02_Chariot", 97, 192, 18.0, unreal.Vector(-380.0, 200.0, 85.0), unreal.Vector(0.0, 520.0, 150.0)),
    ("CAM_S03_Chakra", 193, 288, 28.0, unreal.Vector(-180.0, 1150.0, 140.0), unreal.Vector(0.0, 1800.0, 190.0)),
    ("CAM_S04_Astra", 289, 384, 35.0, unreal.Vector(140.0, 2850.0, 160.0), unreal.Vector(120.0, 4000.0, 150.0)),
]


def main() -> None:
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    actor_subsys = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    level_subsys = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

    unreal.EditorAssetLibrary.make_directory(DEMO_PKG)
    if not unreal.EditorAssetLibrary.does_asset_exist(LEVEL_PATH):
        if unreal.EditorAssetLibrary.does_asset_exist("/Game/Kurukshetra/L_Kurukshetra"):
            unreal.EditorAssetLibrary.duplicate_asset("/Game/Kurukshetra/L_Kurukshetra", LEVEL_PATH)
            unreal.EditorAssetLibrary.save_asset(LEVEL_PATH)
        else:
            level_subsys.new_level(LEVEL_PATH)

    level_subsys.save_all_dirty_levels()
    level_subsys.load_level(LEVEL_PATH)

    # Clear previously tagged StyleDemo_ actors if re-run
    for act in actor_subsys.get_all_level_actors():
        if act.get_actor_label().startswith("StyleDemo_") or act.get_actor_label().startswith("CAM_S0"):
            actor_subsys.destroy_actor(act)

    spawned_meshes = 0
    for label, pkg, loc, rot, scl in REAL_MESH_SPAWNS:
        asset = unreal.load_asset(pkg)
        if not asset:
            unreal.log_warning(f"Missing UE5 StaticMesh: {pkg}")
            continue
        act = actor_subsys.spawn_actor_from_object(asset, loc, rot)
        if act:
            act.set_actor_label(f"StyleDemo_{label}")
            act.set_actor_scale3d(scl)
            spawned_meshes += 1

    spawned_vfx = 0
    for label, pkg, loc in REAL_NIAGARA_SPAWNS:
        sys_asset = unreal.load_asset(pkg)
        if not sys_asset:
            unreal.log_warning(f"Missing NiagaraSystem: {pkg}")
            continue
        act = actor_subsys.spawn_actor_from_object(sys_asset, loc, unreal.Rotator(0, 0, 0))
        if act:
            act.set_actor_label(f"StyleDemo_{label}")
            spawned_vfx += 1

    # Sunset DirectionalLight + Cool Indigo ExponentialHeightFog matching Style Bible
    sun = actor_subsys.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(-14.0, 65.0, 0.0))
    if sun:
        sun.set_actor_label("StyleDemo_SunsetKey")
        sun.light_component.set_intensity(6.5)
        sun.light_component.set_light_color(unreal.LinearColor(1.0, 0.68, 0.36, 1.0))

    fog = actor_subsys.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 120), unreal.Rotator(0, 0, 0))
    if fog:
        fog.set_actor_label("StyleDemo_CoolHaze")
        fog.component.set_fog_density(0.012)
        fog.component.set_fog_inscattering_color(unreal.LinearColor(0.22, 0.38, 0.65, 1.0))

    seq_path = f"{DEMO_PKG}/{SEQ_NAME}"
    if unreal.EditorAssetLibrary.does_asset_exist(seq_path):
        unreal.EditorAssetLibrary.delete_asset(seq_path)
    sequence = asset_tools.create_asset(SEQ_NAME, DEMO_PKG, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    sequence.set_display_rate(unreal.FrameRate(FPS, 1))
    sequence.set_playback_start(1)
    sequence.set_playback_end(384)

    cam_cut_track = sequence.add_track(unreal.MovieSceneCameraCutTrack)
    for cam_name, f_start, f_end, focal_mm, loc, target in CAM_SHOTS:
        rot = unreal.MathLibrary.find_look_at_rotation(loc, target)
        cam_actor = actor_subsys.spawn_actor_from_class(unreal.CineCameraActor, loc, rot)
        cam_actor.set_actor_label(cam_name)
        cam_actor.get_cine_camera_component().set_editor_property("current_focal_length", focal_mm)
        binding = sequence.add_possessable(cam_actor)
        cut_sec = cam_cut_track.add_section()
        cut_sec.set_range(f_start, f_end)
        # UE 5.9 Python binding ID helper
        if hasattr(sequence, "make_binding_id"):
            bid = sequence.make_binding_id(binding, unreal.MovieSceneObjectBindingSpace.LOCAL)
        elif hasattr(unreal.MovieSceneSequenceExtensions, "make_binding_id"):
            bid = unreal.MovieSceneSequenceExtensions.make_binding_id(sequence, binding, unreal.MovieSceneObjectBindingSpace.LOCAL)
        elif hasattr(binding, "get_binding_id"):
            bid = binding.get_binding_id()
        else:
            bid = unreal.MovieSceneObjectBindingID()
            bid.set_editor_property("guid", binding.get_id())
        cut_sec.set_camera_binding_id(bid)

    level_subsys.save_current_level()
    unreal.EditorAssetLibrary.save_asset(seq_path)
    print(f"UE5 REAL-ASSET DEMO READY: level={LEVEL_PATH}, seq={seq_path}, meshes={spawned_meshes}, vfx={spawned_vfx}")


if __name__ == "__main__":
    main()
