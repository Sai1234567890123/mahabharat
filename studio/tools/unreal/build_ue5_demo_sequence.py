"""Unreal Engine 5.9 Real-Asset Assembly & Sequencer Builder for MahabharataWorld59.

Duplicates `/Game/Kurukshetra/L_Kurukshetra` safely to `/Game/Demo_StyleBible/L_StyleBible_KurukshetraDemo`
(never overwriting existing maps or L_ForestRuins), spawns REAL Quixel Megascans,
Fab Ruins/Urli/Bow, Kurukshetra Hero meshes, and REAL Niagara VFX systems, and builds
`/Game/Demo_StyleBible/LS_Kurukshetra_StyleDemo` (4 shots, frames 1-384 @ 24fps).
"""

import os
import pathlib
import unreal

FPS = 24
DEMO_PKG = "/Game/Demo_StyleBible"
LEVEL_PATH = f"{DEMO_PKG}/L_StyleBible_KurukshetraDemo"
SEQ_NAME = "LS_Kurukshetra_StyleDemo"

# Tuple: (actor_suffix, asset_path, loc, rot, scale, ground_to_floor)
# z values are offsets relative to traced Kurukshetra terrain surface at (x, y)
REAL_MESH_SPAWNS = [
    # Shot S01: Quixel Megascans Temple Stones, Gate Pillars, Stone Pillars & Fab South Indian Temple Ruins + Urli (0.08 scale)
    ("MS_GatePillar_L", "/Game/Fab/Megascans/3D/Modular_Gate_Pillars_xfxoeigiy/Medium/xfxoeigiy_tier_2/StaticMeshes/xfxoeigiy_LOD0_TIER2_000", unreal.Vector(-320.0, -1550.0, 0.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.4, 1.4, 1.4), True),
    ("MS_GatePillar_R", "/Game/Fab/Megascans/3D/Modular_Gate_Pillars_xfxoeigiy/Medium/xfxoeigiy_tier_2/StaticMeshes/xfxoeigiy_LOD0_TIER2_001", unreal.Vector(320.0, -1550.0, 0.0), unreal.Rotator(0.0, 0.0, 180.0), unreal.Vector(1.4, 1.4, 1.4), True),
    ("MS_TempleStones_01", "/Game/Fab/Megascans/3D/Ancient_Temple_Stones_tixjegefa/Medium/tixjegefa_tier_2/StaticMeshes/tixjegefa_tier_2", unreal.Vector(-480.0, -1050.0, 0.0), unreal.Rotator(0.0, 0.0, 25.0), unreal.Vector(1.3, 1.3, 1.3), True),
    ("MS_StonePillar_01", "/Game/Fab/Megascans/3D/Stone_Pillar_selvF/Medium/selvF_tier_2/StaticMeshes/selvF_tier_2", unreal.Vector(480.0, -1050.0, 0.0), unreal.Rotator(0.0, 0.0, -15.0), unreal.Vector(1.3, 1.3, 1.3), True),
    ("Fab_AmalakaSpire", "/Game/Fab/South_Indian_Temple_Ruins/amalaka-spire-stone-optimized/StaticMeshes/amalaka-spire-stone-optimized", unreal.Vector(-620.0, -1280.0, 0.0), unreal.Rotator(0.0, 0.0, 10.0), unreal.Vector(1.2, 1.2, 1.2), True),
    ("Fab_GoldenUrli", "/Game/Fab/Lotus_Golden_Urli/Urli", unreal.Vector(-60.0, -1480.0, 22.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(0.12, 0.12, 0.12), True),
    ("MS_Campfire", "/Game/Fab/Megascans/3D/Campfire_uenpfeifa/Medium/uenpfeifa_tier_2/StaticMeshes/uenpfeifa_tier_2", unreal.Vector(110.0, -1460.0, 0.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.1, 1.1, 1.1), True),

    # Shot S02: Kurukshetra Hero Arjuna & Bhishma Chariots + Horse Teams + Ape Banner
    ("Hero_ArjunaChariot", "/Game/Kurukshetra/Hero/SM_krk_arjuna_chariot", unreal.Vector(0.0, 300.0, 0.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.0, 1.0, 1.0), True),
    ("Hero_HorseTeam", "/Game/Kurukshetra/Hero/SM_krk_horse_team", unreal.Vector(0.0, 680.0, 0.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.0, 1.0, 1.0), True),
    ("Hero_ApeBanner", "/Game/Kurukshetra/Hero/SM_krk_ape_banner", unreal.Vector(0.0, 260.0, 220.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.0, 1.0, 1.0), False),
    ("Hero_BhishmaChariot", "/Game/Kurukshetra/Hero/SM_krk_bhishma_chariot", unreal.Vector(650.0, 1200.0, 0.0), unreal.Rotator(0.0, 0.0, 180.0), unreal.Vector(1.0, 1.0, 1.0), True),

    # Shot S03 & S04: Krishna Conch, Arrow Cluster, Kaurava Soldiers (heroes come from HeroCast)
    ("Hero_Conch", "/Game/Kurukshetra/Hero/SM_krk_conch", unreal.Vector(-15.0, 1825.0, 132.0), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.2, 1.2, 1.2), False),
    ("Hero_ArrowCluster", "/Game/Kurukshetra/Hero/SM_krk_arrow_cluster", unreal.Vector(35.0, 3490.0, 150.0), unreal.Rotator(0.0, 0.0, -18.0), unreal.Vector(1.15, 1.15, 1.15), False),
    ("Hero_KauravaRank_01", "/Game/Kurukshetra/Hero/SM_krk_kaurava_soldier", unreal.Vector(390.0, 3880.0, 0.0), unreal.Rotator(0.0, 0.0, 180.0), unreal.Vector(1.0, 1.0, 1.0), True),
]

HERO_CAST_SPAWNS = [
    ("HeroCast_Krishna_S03", "/Game/Cast/Krishna", unreal.Vector(-55.0, 1860.0, 0.0), -85.0, 190.0),
    ("HeroCast_Arjuna_S03", "/Game/Cast/Arjuna", unreal.Vector(85.0, 1900.0, 0.0), -105.0, 195.0),
    ("HeroCast_Arjuna_S04", "/Game/Cast/Arjuna", unreal.Vector(-155.0, 3360.0, 0.0), -65.0, 195.0),
    ("HeroCast_Karna_S04", "/Game/Cast/KarnaFullDraw", unreal.Vector(175.0, 3420.0, 0.0), -125.0, 195.0),
    ("HeroCast_Shalya_S04", "/Game/Cast/Shalya", unreal.Vector(335.0, 3540.0, 0.0), -110.0, 195.0),
]

REAL_NIAGARA_SPAWNS = [
    ("VFX_Campfire_Wild", "/Game/TorchFire/FX/NS_TorchFire_Wild", unreal.Vector(110.0, -1460.0, 18.0)),
    ("VFX_Krishna_ChakraCircle", "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Circle1", unreal.Vector(-55.0, 1860.0, 210.0)),
    ("VFX_Krishna_SoulAura", "/Game/Free_Spells/VFX_Niagara/NS_Free_Spells_Aura_Soul", unreal.Vector(-55.0, 1860.0, 110.0)),
    ("VFX_Astra_LightningAura", "/Game/Free_Spells/VFX_Niagara/NS_Free_Spells_Aura_Lightning", unreal.Vector(-155.0, 3360.0, 130.0)),
    ("VFX_Astra_Explosion", "/Game/M5VFXVOL2/Niagara/Explosion/NFire_Exp_00", unreal.Vector(35.0, 3490.0, 150.0)),
    ("VFX_Astra_FireBig", "/Game/Vefects/Free_Fire/Shared/Particles/NS_Fire_Big", unreal.Vector(35.0, 3490.0, 45.0)),
    ("VFX_Absorption_Orange", "/Game/AbsorbtionFX/FX/NS_Absorption_Orange", unreal.Vector(175.0, 3420.0, 125.0)),
]

CAM_SHOTS = [
    ("CAM_S01_Establish", 1, 96, 28.0, unreal.Vector(-380.0, -2250.0, 240.0), unreal.Vector(0.0, -1250.0, 130.0)),
    ("CAM_S02_Chariot", 97, 192, 22.0, unreal.Vector(-580.0, 40.0, 180.0), unreal.Vector(0.0, 480.0, 155.0)),
    ("CAM_S03_Chakra", 193, 288, 28.0, unreal.Vector(-180.0, 1330.0, 125.0), unreal.Vector(15.0, 1880.0, 105.0)),
    ("CAM_S04_Astra", 289, 384, 30.0, unreal.Vector(-180.0, 2720.0, 130.0), unreal.Vector(45.0, 3420.0, 105.0)),
]


def kurukshetra_sand_z(y: float) -> float:
    """Empirical sand surface elevation along the Kurukshetra battlefield (+Y)."""
    if y < -1500.0:
        return 0.0
    if y < -1000.0:
        return 22.0
    if y < 1400.0:
        return 42.0
    return 90.0


def ground_actor_to_z(act: unreal.Actor, target_z: float = 0.0) -> None:
    org, ext = act.get_actor_bounds(only_colliding_components=False)
    cur_min_z = org.z - ext.z
    if abs(cur_min_z - target_z) > 1.0:
        loc = act.get_actor_location()
        act.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z + (target_z - cur_min_z)), False, False)


def spawn_hero_grounded(label_prefix: str, folder: str, floor_loc: unreal.Vector, face_yaw_deg: float, target_height_cm: float = 195.0) -> int:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    rot = unreal.Rotator(0.0, 0.0, face_yaw_deg - 90.0)
    parts = []
    for a in unreal.EditorAssetLibrary.list_assets(folder, recursive=True):
        ad = unreal.EditorAssetLibrary.find_asset_data(a)
        if str(ad.asset_class_path.asset_name) != "StaticMesh":
            continue
        sm = unreal.EditorAssetLibrary.load_asset(a)
        if sm is None:
            continue
        act = eas.spawn_actor_from_object(sm, floor_loc, rot)
        if act:
            act.set_actor_label(f"StyleDemo_{label_prefix}_{sm.get_name()}")
            parts.append(act)
    if not parts:
        return 0
    min_z, max_z = 1e9, -1e9
    for act in parts:
        org, ext = act.get_actor_bounds(only_colliding_components=False)
        min_z = min(min_z, org.z - ext.z)
        max_z = max(max_z, org.z + ext.z)
    scale_f = target_height_cm / max(10.0, max_z - min_z)
    dz = floor_loc.z - (floor_loc.z + (min_z - floor_loc.z) * scale_f)
    for act in parts:
        act.set_actor_scale3d(unreal.Vector(scale_f, scale_f, scale_f))
        rel = (act.get_actor_location() - floor_loc) * scale_f
        act.set_actor_location(unreal.Vector(floor_loc.x + rel.x, floor_loc.y + rel.y, floor_loc.z + rel.z + dz), False, False)
    return len(parts)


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

    # Ensure all native lights are Movable so 'Preview' text never renders
    for act in actor_subsys.get_all_level_actors():
        for comp in act.get_components_by_class(unreal.LightComponent):
            comp.set_mobility(unreal.ComponentMobility.MOVABLE)

    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

    spawned_meshes = 0
    for label, pkg, loc, rot, scl, ground in REAL_MESH_SPAWNS:
        asset = unreal.load_asset(pkg)
        if not asset:
            unreal.log_warning(f"Missing UE5 StaticMesh: {pkg}")
            continue
        gz = kurukshetra_sand_z(loc.y)
        spawn_loc = unreal.Vector(loc.x, loc.y, gz + loc.z)
        act = actor_subsys.spawn_actor_from_object(asset, spawn_loc, rot)
        if act:
            act.set_actor_label(f"StyleDemo_{label}")
            act.set_actor_scale3d(scl)
            if ground:
                ground_actor_to_z(act, gz)
            spawned_meshes += 1

    for prefix, folder, floor_loc, yaw, h_cm in HERO_CAST_SPAWNS:
        gz = kurukshetra_sand_z(floor_loc.y)
        spawned_meshes += spawn_hero_grounded(prefix, folder, unreal.Vector(floor_loc.x, floor_loc.y, gz), yaw, h_cm)

    spawned_vfx = 0
    for label, pkg, loc in REAL_NIAGARA_SPAWNS:
        sys_asset = unreal.load_asset(pkg)
        if not sys_asset:
            unreal.log_warning(f"Missing NiagaraSystem: {pkg}")
            continue
        gz = kurukshetra_sand_z(loc.y)
        act = actor_subsys.spawn_actor_from_object(sys_asset, unreal.Vector(loc.x, loc.y, gz + loc.z), unreal.Rotator(0, 0, 0))
        if act:
            act.set_actor_label(f"StyleDemo_{label}")
            spawned_vfx += 1

    # Adjust native sun cleanly or spawn golden sunset DirectionalLight without duplicating sun
    native_sun = next((a for a in actor_subsys.get_all_level_actors() if a.get_component_by_class(unreal.DirectionalLightComponent)), None)
    if native_sun is None:
        sun = actor_subsys.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(-18.0, 65.0, 0.0))
        if sun:
            sun.set_actor_label("StyleDemo_SunsetKey")
            sun.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
            sun.light_component.set_intensity(6.5)
            sun.light_component.set_light_color(unreal.LinearColor(1.0, 0.72, 0.42, 1.0))

    if not any(a.get_component_by_class(unreal.ExponentialHeightFogComponent) for a in actor_subsys.get_all_level_actors()):
        fog = actor_subsys.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 120), unreal.Rotator(0, 0, 0))
        if fog:
            fog.set_actor_label("StyleDemo_CoolHaze")
            fog.component.set_fog_density(0.008)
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
        gz = kurukshetra_sand_z(target.y)
        cam_loc = unreal.Vector(loc.x, loc.y, gz + loc.z)
        cam_tgt = unreal.Vector(target.x, target.y, gz + target.z)
        rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, cam_tgt)
        cam_actor = actor_subsys.spawn_actor_from_class(unreal.CineCameraActor, cam_loc, rot)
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


_cap_dir = os.environ.get("STYLE_DEMO_CAPTURE_DIR", "").strip()
if _cap_dir:
    _out = pathlib.Path(_cap_dir)
    _out.mkdir(parents=True, exist_ok=True)
    _init = pathlib.Path(r"C:\Users\dharm\Documents\Unreal Projects\MahabharataWorld59\Content\Python\init_unreal.py")
    _st = {"phase": "BUILD", "ticks": 0, "wait": 0, "idx": 0, "file": None}

    def _tick(_dt: float):
        if _st["phase"] == "DONE":
            return
        try:
            _st["ticks"] += 1
            if _st["phase"] == "BUILD":
                if _st["ticks"] < 15:
                    return
                main()
                _st["wait"] = 0
                _st["phase"] = "WARM"
            elif _st["phase"] == "WARM":
                _st["wait"] += 1
                if _st["wait"] >= 45:
                    _st["phase"] = "NEXT"
            elif _st["phase"] == "NEXT":
                if _st["idx"] >= len(CAM_SHOTS):
                    _st["phase"] = "DONE"
                    if _init.exists():
                        _init.unlink()
                    unreal.SystemLibrary.quit_editor()
                    return
                name = CAM_SHOTS[_st["idx"]][0]
                eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
                cam_act = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == name), None)
                if cam_act:
                    loc, rot = cam_act.get_actor_location(), cam_act.get_actor_rotation()
                else:
                    _, _, _, _, loc, tgt = CAM_SHOTS[_st["idx"]]
                    rot = unreal.MathLibrary.find_look_at_rotation(loc, tgt)
                unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(loc, rot)
                _st["cur"] = f"{name}.png"
                _st["wait"] = 0
                _st["phase"] = "SETTLE"
            elif _st["phase"] == "SETTLE":
                _st["wait"] += 1
                if _st["wait"] == 10:
                    p = _out / _st["cur"]
                    if p.exists():
                        p.unlink()
                    unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, str(p), camera=None, mask_enabled=False, capture_hdr=False)
                    _st["file"] = p
                    _st["wait"] = 0
                    _st["phase"] = "WAIT"
            elif _st["phase"] == "WAIT":
                _st["wait"] += 1
                f = _st["file"]
                if (f.exists() and f.stat().st_size > 25_000) or _st["wait"] > 80:
                    _st["idx"] += 1
                    _st["phase"] = "NEXT"
        except Exception:
            import traceback
            unreal.log_error("STYLE DEMO FATAL:\n" + traceback.format_exc())
            _st["phase"] = "DONE"
            if _init.exists():
                _init.unlink()
            unreal.SystemLibrary.quit_editor()

    unreal.register_slate_post_tick_callback(_tick)
elif __name__ == "__main__":
    main()
