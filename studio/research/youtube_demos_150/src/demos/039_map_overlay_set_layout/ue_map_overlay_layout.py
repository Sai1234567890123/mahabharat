"""Unreal 5.9 editor Python (study 039): lay a top-down plan into the open level at true scale, drop named zone
markers from our set manifest, and add the cheap game-dev helpers FilmCore used: a trigger box per interior and a
procedural foliage volume for the jungle edge.
Run in the editor: Tools > Execute Python Script, with the level open
  (or UnrealEditor-Cmd.exe <project> -run=pythonscript -script="ue_map_overlay_layout.py").
Inputs: PLAN_PNG / PLAN_JSON from render_topdown_plan.py, ZONES below (metres, Blender axes, from
studio/episodes/s1e01_the_scribe/sc01/set_cameras.md). Blender metres -> Unreal cm, Blender +Y -> Unreal -Y.
Not run in the study container."""
import json, os
import unreal

BUILD = r"C:\Users\dharm\MahabharatBuild"
PLAN_PNG = os.path.join(BUILD, r"plans\hermitage_plan.png")
PLAN_JSON = PLAN_PNG + ".json"
DEST = "/Game/Layout/Hermitage"

ZONES = {                                   # name: (x, y, z) metres, Blender axes
    "Vyasa_mat": (-1.45, 0.08, 0.03),
    "Homa_kunda": (0.0, 0.35, 0.0),
    "Ganesha_mat": (1.45, 0.08, 0.03),
    "Scribe_board": (0.96, -0.24, 0.03),
    "Diya": (0.48, -0.68, 0.0),
    "Kusa_hut": (-4.9, -2.0, 0.0),
    "Banyan": (-5.2, 5.2, 0.0),
}
INTERIORS = {"Kusa_hut": (3.0, 3.0, 2.6)}  # trigger box size in metres: show hut interior only when inside
FOLIAGE_EDGE = ((-12.0, 6.0, 0.0), (24.0, 6.0, 6.0))   # centre, size (m): jungle band behind the river


def ue(p):  # Blender metres -> Unreal centimetres (flip Y)
    return unreal.Vector(p[0] * 100.0, -p[1] * 100.0, p[2] * 100.0)


eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()

# 1 import the plan texture and put it on a flat plane at true scale, slightly below ground so it never z-fights
task = unreal.AssetImportTask()
task.filename, task.destination_path, task.automated, task.replace_existing = PLAN_PNG, DEST, True, True
tools.import_asset_tasks([task])
tex = unreal.load_asset(DEST + "/" + os.path.splitext(os.path.basename(PLAN_PNG))[0])
meta = json.load(open(PLAN_JSON))
size_cm = meta["size_m"] * 100.0

mat = tools.create_asset("M_PlanOverlay", DEST, unreal.Material, unreal.MaterialFactoryNew())
mel = unreal.MaterialEditingLibrary
mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
s = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -300, 0)
s.texture = tex
mel.connect_material_property(s, "RGB", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
mel.recompile_material(mat)

plane = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"),
                                    ue((meta["centre_m"][0], meta["centre_m"][1], -0.02)))
plane.set_actor_label("PLAN_OVERLAY_hermitage")
plane.set_actor_scale3d(unreal.Vector(size_cm / 100.0, size_cm / 100.0, 1.0))  # engine plane is 100x100 cm
plane.static_mesh_component.set_material(0, mat)
plane.set_folder_path("Layout")

# 2 one TargetPoint per staging zone, labelled, so sculpting and set dressing follow the locked manifest
for name, p in ZONES.items():
    tp = eas.spawn_actor_from_class(unreal.TargetPoint, ue(p))
    tp.set_actor_label("ZONE_" + name)
    tp.set_folder_path("Layout/Zones")

# 3 trigger boxes for interiors (FilmCore's visitor-centre trick: swap interior / exterior visibility on overlap)
for name, size in INTERIORS.items():
    tb = eas.spawn_actor_from_class(unreal.TriggerBox, ue(ZONES[name]) + unreal.Vector(0, 0, size[2] * 50))
    tb.set_actor_label("TRIG_interior_" + name)
    tb.get_component_by_class(unreal.BoxComponent).set_box_extent(unreal.Vector(size[0] * 50, size[1] * 50, size[2] * 50), True)
    tb.tags = ["interior_swap", name]
    tb.set_folder_path("Layout/Triggers")

# 4 procedural foliage volume for the jungle band (assign a FoliageSpawner with our CC0 trees, then Resimulate)
c, sz = FOLIAGE_EDGE
pf = eas.spawn_actor_from_class(unreal.ProceduralFoliageVolume, ue(c))
pf.set_actor_label("PFV_jungle_edge")
pf.set_actor_scale3d(unreal.Vector(sz[0], sz[1], sz[2]))   # brush is 200 cm; scale ~ metres/2*2
pf.set_folder_path("Layout")
unreal.log("[039] plan overlay %s m, %d zones, %d triggers, 1 foliage volume" % (meta["size_m"], len(ZONES), len(INTERIORS)))
