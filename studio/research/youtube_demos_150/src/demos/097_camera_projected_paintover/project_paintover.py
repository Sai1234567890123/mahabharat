"""Study 097 demo: camera-projected paint-over for one shot camera (Blender 5.x).
blender -b hermitage_set.blend -P project_paintover.py -- --stage plate|project --cam CAM_S01_hermitage_dawn
        [--size 2048] [--collection NAME] [--skip Vyasa,Ganesha] [--save out.blend]"""
import os, sys, argparse, bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--stage", choices=["plate", "project"], required=True)
ap.add_argument("--cam", default="CAM_S01_hermitage_dawn")
ap.add_argument("--size", type=int, default=2048)
ap.add_argument("--collection", default=None)
ap.add_argument("--skip", default="Vyasa,Ganesha,Brahma,CAM_")   # name fragments left alone (animated characters)
ap.add_argument("--save", default=None)
a = ap.parse_args(argv)

scene = bpy.context.scene
cam = bpy.data.objects[a.cam]
scene.camera = cam
folder = bpy.path.abspath("//paintover")
os.makedirs(folder, exist_ok=True)
plate = os.path.join(folder, f"{a.cam}_plate.png")
paint = os.path.join(folder, f"{a.cam}_paint.png")
# Keep the 16:9 shot aspect but at paint resolution
scene.render.resolution_x = a.size
scene.render.resolution_y = round(a.size * 9 / 16)
scene.render.resolution_percentage = 100

def targets():
    skip = [s for s in a.skip.split(",") if s]
    objs = bpy.data.collections[a.collection].all_objects if a.collection else scene.objects
    return [o for o in objs if o.type == "MESH" and o.visible_get() and not any(s in o.name for s in skip)]

if a.stage == "plate":
    # Flat, readable plate: workbench, flat lighting + cavity + outline gives the painter clean shapes
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light = "FLAT"; sh.color_type = "MATERIAL"
    sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.show_object_outline = True
    scene.render.filepath = plate
    bpy.ops.render.render(write_still=True)
    print("[D097] plate:", plate, "-> paint over it and save as", paint)

else:
    if not os.path.exists(paint):
        sys.exit(f"[D097] missing {paint}; paint the plate first")
    img = bpy.data.images.load(paint, check_existing=True)
    img.reload()
    # One shared material, like La Nuit Rouge: painted colour does the work, light adds a little
    mat = bpy.data.materials.get("M_D097_paint") or bpy.data.materials.new("M_D097_paint")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = f"PROJ_{a.cam}"; uv.location = (-700, 0)
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.extension = "EXTEND"; tex.location = (-500, 0)
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse"); dif.location = (-200, 120)
    emi = nt.nodes.new("ShaderNodeEmission"); emi.location = (-200, -80)
    mix = nt.nodes.new("ShaderNodeMixShader"); mix.location = (50, 0)
    mix.inputs[0].default_value = 0.8          # 80% painted emission, 20% lit diffuse
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (250, 0)
    nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], dif.inputs["Color"])
    nt.links.new(tex.outputs["Color"], emi.inputs["Color"])
    nt.links.new(dif.outputs[0], mix.inputs[1]); nt.links.new(emi.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])

    for o in targets():
        if o.data.users > 1:                       # shared mesh (instanced props): give this object its own copy
            o.data = o.data.copy()
        me = o.data
        name = f"PROJ_{a.cam}"
        layer = me.uv_layers.get(name) or me.uv_layers.new(name=name)
        # UV Project modifier from the shot camera, then applied, gives a fixed camera-space UV
        mod = o.modifiers.new("D097_proj", "UV_PROJECT")
        mod.uv_layer = name
        mod.projector_count = 1
        mod.projectors[0].object = cam
        mod.aspect_x = scene.render.resolution_x / scene.render.resolution_y
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_apply(modifier=mod.name)
        me.materials.clear(); me.materials.append(mat)
        print("[D097] projected:", o.name)
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
    scene.render.filepath = os.path.join(folder, f"{a.cam}_projected_check.png")
    bpy.ops.render.render(write_still=True)
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=a.save if os.path.isabs(a.save) else bpy.path.abspath("//" + a.save))
