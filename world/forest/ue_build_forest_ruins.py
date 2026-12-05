"""Build /Game/Forest/L_ForestRuins: a misty Mahabharat-era forest clearing
with old stone ruins and a small campfire.

Run inside the Unreal Editor (Python). It finds the Fab/Megascans assets
listed in fab_asset_licences.md by name anywhere under /Game, so it works
whether they came in through the Fab panel, the 5.9 Fab toolset or a manual
import. Missing assets are reported and skipped.

Look: cool blue-teal mist, low dawn light, warm campfire glow.
Canon: no idols, no modern objects.
"""

import math
import random

import unreal

LEVEL_PATH = "/Game/Forest/L_ForestRuins"
SEED = 108
SHOT_PATH = "C:/Users/dharm/MahabharatBuild/forest/L_ForestRuins_shot.png"

# keyword groups -> (asset class, keywords that must all be in the asset path)
WANTED = {
    "ficus": ("StaticMesh", ["ficus"]),
    "roots": ("StaticMesh", ["jungle", "roots"]),
    "rock_big": ("StaticMesh", ["mossy", "rock", "formation"]),
    "rock": ("StaticMesh", ["mossy", "rock"]),
    "wall": ("StaticMesh", ["mossy", "stone", "wall"]),
    "temple_stones": ("StaticMesh", ["temple", "stones"]),
    "campfire": ("StaticMesh", ["campfire"]),
    "fern": ("StaticMesh", ["fern"]),
    "floor_mat": ("MaterialInstanceConstant", ["jungle", "floor"]),
    "moss_mat": ("MaterialInstanceConstant", ["mossy", "forest", "floor"]),
    "leaves_decal": ("MaterialInstanceConstant", ["dead", "leaves"]),
    "fire_fx": ("NiagaraSystem", ["torchfire", "standard"]),
}

EXCLUDE = ["/hastinapur/", "/kurukshetra/", "/cities/", "/forestruins/"]
# CC0 Poly Haven canopy tree imported earlier into the 5.9 copy (licence: CC0 1.0)
CANOPY_TREE = (
    "/Game/ForestRuins/PolyHaven/tree_small_02/tree_small_02/StaticMeshes/tree_small_02"
)

ell = unreal.EditorLevelLibrary
eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


CAM = (-320.0, -900.0, 85.0)
TARGET = (40.0, 520.0, 260.0)


def blocks_camera(x, y, margin=420.0):
    """True when (x, y) sits in the corridor between the shot camera and its target."""
    ax, ay, bx, by = CAM[0], CAM[1], TARGET[0], TARGET[1]
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    px, py = ax + t * dx, ay + t * dy
    behind = (x - ax) * dx + (y - ay) * dy < 0 and (x - ax) ** 2 + (
        y - ay
    ) ** 2 < 600**2
    return (x - px) ** 2 + (y - py) ** 2 < margin**2 or behind


def find_assets_by_words(words):
    """StaticMesh package paths under /Game/Fab whose path contains every word."""
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    out = []
    for ad in reg.get_assets_by_path("/Game/Fab", recursive=True):
        p = str(ad.package_name)
        if str(ad.asset_class_path.asset_name) == "StaticMesh" and all(
            w in p.lower() for w in words
        ):
            out.append(p)
    return sorted(out)


def find_assets():
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    found = {}
    all_assets = reg.get_assets_by_path("/Game", recursive=True)
    for key, (cls, words) in WANTED.items():
        hits = []
        for ad in all_assets:
            path = str(ad.package_name).lower()
            if any(x in path for x in EXCLUDE):
                continue
            if str(ad.asset_class_path.asset_name) != cls:
                continue
            if all(w in path for w in words):
                hits.append(str(ad.package_name))
        # a plain "mossy rock" should not pick up the formation
        if key == "rock":
            hits = [h for h in hits if "formation" not in h.lower()]
        found[key] = sorted(set(hits))
    return found


def load(paths):
    return [eal.load_asset(p) for p in paths if eal.does_asset_exist(p)]


def spawn(cls, loc, rot=(0, 0, 0), label=None):
    a = eas.spawn_actor_from_class(
        cls, unreal.Vector(*loc), unreal.Rotator(roll=rot[2], pitch=rot[0], yaw=rot[1])
    )
    if label:
        a.set_actor_label(label)
    return a


def place_mesh(mesh, loc, yaw=0.0, scale=1.0, label=None, folder="Props"):
    a = eas.spawn_actor_from_object(
        mesh, unreal.Vector(*loc), unreal.Rotator(0, 0, yaw)
    )
    a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    if label:
        a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


def ring_points(rng, n, r_min, r_max, avoid=None):
    pts = []
    tries = 0
    while len(pts) < n and tries < n * 50:
        tries += 1
        ang = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(r_min, r_max)
        x, y = r * math.cos(ang), r * math.sin(ang)
        if avoid and avoid(x, y):
            continue
        if all((x - px) ** 2 + (y - py) ** 2 > 350**2 for px, py in pts):
            pts.append((x, y))
    return pts


def build():
    rng = random.Random(SEED)
    assets = find_assets()
    report = {k: len(v) for k, v in assets.items()}
    unreal.log("Forest assets found: %s" % report)

    if not eal.does_directory_exist("/Game/Forest"):
        eal.make_directory("/Game/Forest")
    if eal.does_asset_exist(LEVEL_PATH):
        current = (
            unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
            .get_editor_world()
            .get_path_name()
        )
        if not current.startswith(LEVEL_PATH):
            les.load_level(LEVEL_PATH)
        for a in eas.get_all_level_actors():
            eas.destroy_actor(a)
    else:
        les.new_level(LEVEL_PATH)

    # ---------------- sky, sun, fog ----------------
    sun = spawn(unreal.DirectionalLight, (0, 0, 2000), (-9, -100, 0), "Sun_Dawn")
    sc = sun.light_component
    sc.set_intensity(4.0)
    sc.set_light_color(unreal.LinearColor(1.0, 0.8, 0.58))
    sc.set_editor_property("enable_light_shaft_occlusion", True)
    sc.set_editor_property("enable_light_shaft_bloom", True)
    sc.set_editor_property("bloom_scale", 0.1)
    sc.set_editor_property("bloom_threshold", 0.3)
    sc.set_editor_property("occlusion_mask_darkness", 0.25)
    sc.set_editor_property("bloom_max_brightness", 3.0)
    sc.set_editor_property(
        "atmosphere_sun_disk_color_scale", unreal.LinearColor(0.3, 0.3, 0.3, 1)
    )
    sc.set_editor_property("atmosphere_sun_light", True)
    sc.set_editor_property("cast_volumetric_shadow", True)
    sc.set_editor_property("volumetric_scattering_intensity", 3.0)
    sun.set_folder_path("Lighting")

    spawn(unreal.SkyAtmosphere, (0, 0, 0), label="SkyAtmosphere").set_folder_path(
        "Lighting"
    )
    sky = spawn(unreal.SkyLight, (0, 0, 500), label="SkyLight")
    sky.light_component.set_editor_property("real_time_capture", True)
    sky.light_component.set_intensity(0.6)
    sky.set_folder_path("Lighting")

    fog = spawn(unreal.ExponentialHeightFog, (0, 0, -100), label="Mist")
    fc = fog.component
    fc.set_editor_property("fog_density", 0.3)
    fc.set_editor_property("start_distance", 300.0)
    fc.set_editor_property("fog_height_falloff", 0.3)
    fc.set_editor_property(
        "fog_inscattering_luminance", unreal.LinearColor(0.35, 0.47, 0.56)
    )
    fc.set_editor_property("enable_volumetric_fog", False)
    fc.set_editor_property("volumetric_fog_scattering_distribution", 0.6)
    fc.set_editor_property("volumetric_fog_albedo", unreal.Color(205, 225, 235))
    fc.set_editor_property("volumetric_fog_extinction_scale", 1.2)
    fog.set_folder_path("Lighting")

    pp = spawn(unreal.PostProcessVolume, (0, 0, 0), label="Grade")
    pp.set_editor_property("unbound", True)
    s = pp.settings
    s.set_editor_property("override_auto_exposure_method", True)
    s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    s.set_editor_property("override_auto_exposure_apply_physical_camera_exposure", True)
    s.set_editor_property("auto_exposure_apply_physical_camera_exposure", False)
    s.set_editor_property("override_auto_exposure_bias", True)
    s.set_editor_property("auto_exposure_bias", 0.5)
    s.set_editor_property("override_bloom_intensity", True)
    s.set_editor_property("bloom_intensity", 0.9)
    s.set_editor_property("override_vignette_intensity", True)
    s.set_editor_property("vignette_intensity", 0.55)
    s.set_editor_property("override_color_saturation", True)
    s.set_editor_property("color_saturation", unreal.Vector4(1.0, 1.05, 1.12, 1.0))
    s.set_editor_property("override_white_temp", True)
    s.set_editor_property("white_temp", 6900.0)
    # Baahubali-style grade: warm gold highlights, teal shadows, punchy contrast
    grade = {
        "color_gain_highlights": unreal.Vector4(1.14, 1.0, 0.8, 1.0),
        "color_gain_shadows": unreal.Vector4(0.82, 0.97, 1.12, 1.0),
        "color_saturation_shadows": unreal.Vector4(1.0, 1.0, 1.0, 1.15),
        "color_contrast": unreal.Vector4(1.0, 1.0, 1.0, 1.12),
        "color_gamma_midtones": unreal.Vector4(1.03, 1.0, 0.96, 1.0),
    }
    for k, v in grade.items():
        s.set_editor_property("override_" + k, True)
        s.set_editor_property(k, v)
    pp.set_editor_property("settings", s)
    pp.set_folder_path("Lighting")

    # ---------------- ground ----------------
    plane = eal.load_asset("/Engine/BasicShapes/Plane")
    ground = place_mesh(plane, (0, 0, 0), scale=600.0, label="Ground", folder="Ground")
    mats = load(assets["floor_mat"]) or load(assets["moss_mat"])
    mel = unreal.MaterialEditingLibrary
    if mats:
        mel.set_material_instance_scalar_parameter_value(mats[0], "Tiling", 260.0)
        mel.set_material_instance_scalar_parameter_value(mats[0], "Min Roughness", 0.65)
        ground.static_mesh_component.set_material(0, mats[0])
    moss = load(assets["moss_mat"])
    if moss:
        mel.set_material_instance_scalar_parameter_value(moss[0], "Tiling", 8.0)
        mel.set_material_instance_scalar_parameter_value(moss[0], "Min Roughness", 0.65)
        for i, (x, y) in enumerate(ring_points(rng, 6, 600, 2200)):
            p = place_mesh(
                plane,
                (x, y, 1 + i * 0.2),
                rng.uniform(0, 360),
                rng.uniform(6, 11),
                "MossPatch_%d" % i,
                "Ground",
            )
            p.static_mesh_component.set_material(0, moss[0])

    leaves = []  # decals read as dark squares in the capture; off for now
    if leaves:
        for i, (x, y) in enumerate(ring_points(rng, 10, 100, 1800)):
            d = spawn(
                unreal.DecalActor,
                (x, y, 0),
                (-90, rng.uniform(0, 360), 0),
                "Leaves_%d" % i,
            )
            d.decal.set_decal_material(leaves[0])
            d.decal.set_editor_property("decal_size", unreal.Vector(64, 256, 256))
            d.set_folder_path("Ground")

    # ---------------- ruins (north side of the clearing) ----------------
    walls = load(assets["wall"])
    stones = load(assets["temple_stones"])
    roots = load(assets["roots"])
    ruin_y = 900
    if walls:
        for i, x in enumerate((-900, -380, 260, 820)):
            place_mesh(
                walls[i % len(walls)],
                (x, ruin_y + rng.uniform(-60, 60), 0),
                rng.uniform(-8, 8) + (90 if i % 2 else 0),
                rng.uniform(1.6, 2.2),
                "RuinWall_%d" % i,
                "Ruins",
            )
    if stones:
        for i, (x, y) in enumerate(
            [(-650, 650), (520, 700), (40, 1150), (-1150, 980), (1150, 860)]
        ):
            place_mesh(
                stones[i % len(stones)],
                (x, y, 0),
                rng.uniform(0, 360),
                rng.uniform(1.3, 2.4),
                "TempleStones_%d" % i,
                "Ruins",
            )
    if roots:
        for i, (x, y) in enumerate([(-420, 820), (300, 960), (900, 1000)]):
            place_mesh(
                roots[i % len(roots)],
                (x, y, 5),
                rng.uniform(0, 360),
                rng.uniform(1.8, 2.6),
                "Roots_%d" % i,
                "Ruins",
            )

    # broken gateway behind the fire, and toppled pillar stubs
    gate = load([p for p in find_assets_by_words(["modular", "gate", "pillars"])])
    if gate:
        place_mesh(gate[0], (-230, 860, -5), 3, 1.15, "Gate_L", "Ruins")
        g = place_mesh(gate[-1], (230, 880, -40), -4, 1.15, "Gate_R", "Ruins")
        g.set_actor_rotation(unreal.Rotator(roll=6, pitch=0, yaw=-4), False)
    stubs = load(find_assets_by_words(["stone_pillar"]))
    if stubs:
        spots = [
            (-700, 420, 0, 0),
            (640, 380, 0, 0),
            (520, -120, 0, 0),
            (900, 640, 0, 0),
        ]
        for i, (x, y, pitch, yaw) in enumerate(spots):
            a = place_mesh(
                stubs[0],
                (x, y, 20 if pitch else -5),
                yaw,
                rng.uniform(1.1, 1.6),
                "PillarStub_%d" % i,
                "Ruins",
            )
            a.set_actor_rotation(unreal.Rotator(roll=0, pitch=pitch, yaw=yaw), False)

    # ---------------- forest ----------------
    ficus = load(assets["ficus"])
    if ficus:
        clear = lambda x, y: x * x + y * y < 700**2 or blocks_camera(x, y, 700)
        for i, (x, y) in enumerate(ring_points(rng, 34, 700, 4200, clear)):
            place_mesh(
                ficus[i % len(ficus)],
                (x, y, -10),
                rng.uniform(0, 360),
                rng.uniform(2.6, 4.2),
                "Ficus_%02d" % i,
                "Forest",
            )
    alders = load(
        ["/Game/Mobile_Trees_44/Meshes/SM_Mobile44_%d" % n for n in range(1, 11)]
    )
    if alders:
        clear2 = lambda x, y: x * x + y * y < 1400**2 or blocks_camera(x, y, 900)
        for i, (x, y) in enumerate(ring_points(rng, 40, 1300, 6000, clear2)):
            place_mesh(
                alders[i % len(alders)],
                (x, y, -10),
                rng.uniform(0, 360),
                rng.uniform(0.9, 1.3),
                "CanopyTree_%02d" % i,
                "Forest",
            )
        # close the view through the gateway so bare ground never shows
        backdrop = [(0, 1700), (-380, 2100), (380, 2300), (120, 2800), (-150, 3400),
                    (520, 3100), (-600, 2700), (250, 4000)]
        for i, (x, y) in enumerate(backdrop):
            place_mesh(alders[(i * 3) % len(alders)], (x, y, -10), rng.uniform(0, 360),
                       rng.uniform(1.0, 1.35), "GateBackTree_%d" % i, "Forest")
        if ficus:
            for i, (x, y) in enumerate([(-220, 1450), (300, 1550), (60, 2400)]):
                place_mesh(ficus[i % len(ficus)], (x, y, -10), rng.uniform(0, 360),
                           rng.uniform(2.4, 3.2), "GateBackFicus_%d" % i, "Forest")
    rocks_big = load(assets["rock_big"])
    rocks = load(assets["rock"])
    if rocks_big:
        for i, (x, y) in enumerate(ring_points(rng, 6, 500, 2600, blocks_camera)):
            place_mesh(
                rocks_big[0],
                (x, y, -20),
                rng.uniform(0, 360),
                rng.uniform(0.9, 1.6),
                "MossBoulder_%d" % i,
                "Rocks",
            )
    if rocks:
        for i, (x, y) in enumerate(ring_points(rng, 18, 250, 2400, blocks_camera)):
            place_mesh(
                rocks[i % len(rocks)],
                (x, y, -5),
                rng.uniform(0, 360),
                rng.uniform(0.8, 2.0),
                "MossRock_%02d" % i,
                "Rocks",
            )
    ferns = load(assets["fern"])
    if ferns:
        for i, (x, y) in enumerate(
            ring_points(rng, 60, 300, 2600, lambda x, y: blocks_camera(x, y, 250))
        ):
            place_mesh(
                ferns[i % len(ferns)],
                (x, y, 0),
                rng.uniform(0, 360),
                rng.uniform(0.9, 1.6),
                "Fern_%02d" % i,
                "Undergrowth",
            )

    # ---------------- campfire ----------------
    camp = load(assets["campfire"])
    if camp:
        place_mesh(camp[0], (0, 0, 2), 20, 1.0, "Campfire", "Campfire")
    fx = load(assets["fire_fx"])
    if fx:
        flame = eas.spawn_actor_from_object(
            fx[0], unreal.Vector(0, 0, 8), unreal.Rotator(0, 0, 0)
        )
        flame.set_actor_scale3d(unreal.Vector(3.0, 3.0, 3.0))
        flame.set_actor_label("Campfire_Flames")
        flame.set_folder_path("Campfire")
    fire = spawn(unreal.PointLight, (0, 0, 60), label="Campfire_Light")
    lc = fire.point_light_component
    lc.set_intensity(60.0)
    lc.set_light_color(unreal.LinearColor(1.0, 0.48, 0.16))
    lc.set_attenuation_radius(1400.0)
    lc.set_editor_property("volumetric_scattering_intensity", 0.35)
    lc.set_editor_property("source_radius", 25.0)
    fire.set_folder_path("Campfire")
    ember = spawn(unreal.PointLight, (0, 0, 15), label="Campfire_Embers")
    ember.point_light_component.set_intensity(20.0)
    ember.point_light_component.set_light_color(unreal.LinearColor(1.0, 0.25, 0.05))
    ember.point_light_component.set_attenuation_radius(350.0)
    ember.set_folder_path("Campfire")

    # ---------------- camera + still ----------------
    cam_loc = unreal.Vector(*CAM)
    look = unreal.Vector(*TARGET)
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, look)
    cam = eas.spawn_actor_from_class(unreal.CineCameraActor, cam_loc, rot)
    cam.set_actor_label("Shot_Campfire")
    cc = cam.get_cine_camera_component()
    cc.set_editor_property("current_focal_length", 22.0)
    cam.set_folder_path("Cameras")

    # Fab imports stay in memory until saved; save them so a crash can't lose them.
    for folder in ("/Game/Fab", "/Game/Forest"):
        eal.save_directory(folder, only_if_is_dirty=True, recursive=True)
    les.save_current_level()
    return report


def capture(width=1600, height=900):
    """Render the Shot_Campfire view to SHOT_PATH (works with editor in background)."""
    cam = [
        a for a in eas.get_all_level_actors() if a.get_actor_label() == "Shot_Campfire"
    ][0]
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    rt = unreal.RenderingLibrary.create_render_target2d(
        world, width, height, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB
    )
    cap = eas.spawn_actor_from_class(
        unreal.SceneCapture2D, cam.get_actor_location(), cam.get_actor_rotation()
    )
    comp = cap.capture_component2d
    comp.set_editor_property("texture_target", rt)
    comp.set_editor_property(
        "capture_source", unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
    )
    comp.set_editor_property("fov_angle", 65.0)
    comp.capture_scene()
    folder, name = SHOT_PATH.rsplit("/", 1)
    unreal.RenderingLibrary.export_render_target(world, rt, folder, name)
    eas.destroy_actor(cap)
    return SHOT_PATH


if __name__ == "__main__":
    print(build())
