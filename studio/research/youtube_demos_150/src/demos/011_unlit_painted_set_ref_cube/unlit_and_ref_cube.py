"""Unlit painted-set A/B and reference-cube setup (Stay Tooned 2D+3D method) for our sets.
blender -b <set.blend> -P unlit_and_ref_cube.py -- [--lit-only | --unlit] [--shots S01,S06] [--ref-cube --size w,d,h --path "x,y,z@f;..."] --out <dir>
Blender 5.x. Not run here (no Blender in the study container)."""
import bpy, sys, os, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--unlit", action="store_true"); ap.add_argument("--lit-only", action="store_true")
ap.add_argument("--shots", default="S01,S06,S10"); ap.add_argument("--ref-cube", action="store_true")
ap.add_argument("--size", default="0.6,0.6,1.0"); ap.add_argument("--path", default="0,0,0@1;0,2,0@48")
ap.add_argument("--sky", default="0.95,0.86,0.62"); ap.add_argument("--out", default="//ab")
a = ap.parse_args(argv)
out = bpy.path.abspath(a.out); os.makedirs(out, exist_ok=True)
scene = bpy.context.scene
scene.render.image_settings.file_format = "PNG"

def render_shots(prefix):
    want = {s.strip() for s in a.shots.split(",")}
    for cam in sorted((o for o in scene.objects if o.type == "CAMERA" and o.name.startswith("CAM_S")), key=lambda o: o.name):
        shot = cam.name.split("_")[1]
        if shot not in want: continue
        scene.camera = cam; scene.render.filepath = os.path.join(out, f"{prefix}_{shot}.png")
        bpy.ops.render.render(write_still=True); print("rendered", prefix, shot)

def make_unlit():
    """Emission-only shading: whatever fed Base Color now feeds Emission Color; lights off; flat sky."""
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree: continue
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        outn = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if not bsdf or not outn: continue
        em = nt.nodes.new("ShaderNodeEmission"); em.location = bsdf.location + Vector((0, -300))
        base = bsdf.inputs["Base Color"]
        if base.is_linked: nt.links.new(base.links[0].from_socket, em.inputs["Color"])
        else: em.inputs["Color"].default_value = base.default_value
        em.inputs["Strength"].default_value = 1.0
        # keep alpha cut-outs (leaves, thatch) by mixing with Transparent via the BSDF's alpha input
        alpha = bsdf.inputs.get("Alpha")
        if alpha is not None and alpha.is_linked:
            tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(alpha.links[0].from_socket, mix.inputs[0])
            nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], outn.inputs["Surface"])
        else:
            nt.links.new(em.outputs[0], outn.inputs["Surface"])
    for o in scene.objects:
        if o.type == "LIGHT": o.hide_render = True
    w = scene.world
    if w and w.use_nodes:
        bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
        if bg:
            for l in list(bg.inputs[0].links): w.node_tree.links.remove(l)
            bg.inputs[0].default_value = (*[float(x) for x in a.sky.split(",")], 1); bg.inputs[1].default_value = 1.0
    try: scene.view_settings.view_transform = "Standard"  # painted colours should come out as painted
    except Exception: pass

if a.lit_only: render_shots("lit")
if a.unlit: make_unlit(); render_shots("unlit")

if a.ref_cube:
    w, d, h = (float(x) for x in a.size.split(","))
    bpy.ops.mesh.primitive_cube_add(size=1); cube = bpy.context.object; cube.name = "REF_cube"
    cube.scale = (w, d, h); cube.display_type = "SOLID"
    cube.hide_render = True  # it is a guide, like the video hides it before final
    for key in a.path.split(";"):
        xyz, f = key.split("@"); cube.location = Vector(float(v) for v in xyz.split(",")) + Vector((0, 0, h / 2))
        cube.keyframe_insert("location", frame=int(f))
    cam = bpy.data.objects.new("CAM_REF_follow", bpy.data.cameras.new("CAM_REF_follow")); scene.collection.objects.link(cam)
    cam.data.lens = 35; cam.location = Vector((0, -5.0, 0.4))  # offset from the cube (Copy Location below uses offset)
    tr = cam.constraints.new("DAMPED_TRACK"); tr.target = cube; tr.track_axis = "TRACK_NEGATIVE_Z"
    ch = cam.constraints.new("COPY_LOCATION"); ch.target = cube; ch.use_offset = True; ch.influence = 1.0
    ch.use_x = ch.use_y = ch.use_z = True  # camera rides with the cube at a fixed offset
    scene.camera = cam
    try:  # Grease Pencil v3 object for roughs, drawn in the camera's view like the video's 2D Animation workspace
        gp = bpy.data.grease_pencils.new("GP_rough"); gpo = bpy.data.objects.new("GP_rough", gp)
        scene.collection.objects.link(gpo); gp.layers.new("ROUGH"); gpo.parent = cube
    except Exception as err:
        print("add the Grease Pencil object by hand (Shift+A > Grease Pencil > Blank):", err)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "refcube_setup.blend"), copy=True)
    print("saved reference-cube setup")
