"""Study 106 demo: place the plan-built hut in the open Unreal 5.9 level (editor Python).
Tools > Execute Python Script. Edit FBX / PLAN below. Re-running replaces only HMTP_ actors.
"""
import json
import unreal

FBX = r"C:\Users\dharm\MahabharatBuild\demo106\SM_kusa_hut.fbx"
PLAN = r"C:\Users\dharm\MahabharatBuild\youtube-study\demos\106_plan_to_set_agent_loop\hut_plan.json"
DEST = "/Game/Hermitage/Proc"
plan = json.load(open(PLAN))

task = unreal.AssetImportTask()
task.filename, task.destination_path = FBX, DEST
task.automated, task.replace_existing, task.save = True, True, True
opts = unreal.FbxImportUI()
opts.import_mesh, opts.import_materials = True, False
opts.static_mesh_import_data.combine_meshes = True
opts.static_mesh_import_data.build_nanite = True
task.options = opts
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
mesh = unreal.EditorAssetLibrary.load_asset(f"{DEST}/SM_{plan['name']}")

# map slots to master materials by name if they exist (MAT_Sandstone, MAT_Wood, ...)
for i, slot in enumerate(mesh.get_editor_property("static_materials")):
    name = str(slot.material_slot_name)
    for root in ("/Game/Hastinapur/Proc/Materials", "/Game/Materials"):
        m = unreal.EditorAssetLibrary.load_asset(f"{root}/{name}") if unreal.EditorAssetLibrary.does_asset_exist(f"{root}/{name}") else None
        if m:
            mesh.set_material(i, m)
            break

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in actors.get_all_level_actors():
    if a.get_actor_label().startswith("HMTP_"):
        actors.destroy_actor(a)

x, y, z = (v * 100 for v in plan["world_position"])        # metres -> cm; Blender -Y front becomes +Y in UE
hut = actors.spawn_actor_from_object(mesh, unreal.Vector(x, -y, z), unreal.Rotator(0, 0, -plan["world_rotation_deg"]))
hut.set_actor_label("HMTP_kusa_hut"); hut.set_folder_path("Hermitage/Proc")

# check camera + SceneCapture still (HighResShot fails with the editor in the background)
loc = unreal.Vector(x + 650, -y - 700, z + 320)
rot = unreal.MathLibrary.find_look_at_rotation(loc, unreal.Vector(x, -y, z + 130))
cap = actors.spawn_actor_from_class(unreal.SceneCapture2D, loc, rot)
cap.set_actor_label("HMTP_CHK_kusa_hut")
rt = unreal.RenderingLibrary.create_render_target2d(unreal.EditorLevelLibrary.get_editor_world(), 1280, 720)
comp = cap.capture_component2d
comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.capture_scene()
unreal.RenderingLibrary.export_render_target(unreal.EditorLevelLibrary.get_editor_world(), rt,
                                             r"C:\Users\dharm\MahabharatBuild\demo106", "ue_check_kusa_hut.png")
unreal.log("[demo106] placed HMTP_kusa_hut and wrote ue_check_kusa_hut.png")
