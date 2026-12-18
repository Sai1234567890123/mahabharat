# Study 094 demo: procedural skin/bark brush textures via mist pass (Blender 5.x, headless).
# blender -b -P make_skin_brush.py -- --out brushes [--res 1024]
import bpy, sys, os

def _comp_tree(sc, name):
    """Empty compositor tree + output node: Blender 5.x node group, else 4.x scene.node_tree."""
    if hasattr(sc, "compositing_node_group"):
        t = bpy.data.node_groups.new(name, "CompositorNodeTree")
        t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        sc.compositing_node_group = t
        return t, t.nodes.new("NodeGroupOutput")
    sc.use_nodes = True; t = sc.node_tree; t.nodes.clear()
    return t, t.nodes.new("CompositorNodeComposite")


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d): return type(d)(argv[argv.index(n) + 1]) if n in argv else d
OUT = os.path.abspath(opt("--out", "brushes")); RES = opt("--res", 1024)
os.makedirs(OUT, exist_ok=True)

PRESETS = {  # voronoi feature, noise scale, displace strength, map-range low/high
    "bark":     ("DISTANCE_TO_EDGE", 0.35, 0.30, 0.55, 0.95),
    "thatch":   ("F2", 0.15, 0.20, 0.50, 0.90),
    "elephant": ("DISTANCE_TO_EDGE", 0.22, 0.18, 0.60, 0.98),  # Ganesha skin creases
}

def build(name, feature, size, strength, lo, hi):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=400, y_subdivisions=400, size=2)
    plane = bpy.context.active_object
    # vertex group: weight falls off from the centre so the stamp has soft edges
    vg = plane.vertex_groups.new(name="centre")
    for v in plane.data.vertices:
        r = (v.co.x ** 2 + v.co.y ** 2) ** 0.5
        vg.add([v.index], max(0.0, 1.0 - r / 0.9) ** 1.5, "REPLACE")
    tex = bpy.data.textures.new(f"T_{name}", type="VORONOI")
    tex.distance_metric = "DISTANCE"
    tex.color_mode = "INTENSITY"
    tex.noise_scale = size
    mod = plane.modifiers.new("Displace", "DISPLACE")
    mod.texture, mod.vertex_group, mod.strength = tex, "centre", strength
    bpy.ops.object.shade_smooth()
    # ortho camera looking down
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = "ORTHO", 2.0
    cam.location = (0, 0, 1.0)
    sc.camera = cam
    # mist pass from 0.5 m to 1.0 m below the camera
    sc.world = bpy.data.worlds.new("W")
    sc.world.mist_settings.start, sc.world.mist_settings.depth = 0.5, 0.6
    vl = sc.view_layers[0]; vl.use_pass_mist = True
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    sc.render.resolution_x = sc.render.resolution_y = RES
    sc.render.image_settings.color_mode = "BW"
    # compositor: mist -> invert via map range (smoother step) -> output
    tree, out = _comp_tree(sc, "D094_brush")
    n = tree.nodes
    rl = n.new("CompositorNodeRLayers")
    mr = n.new("ShaderNodeMapRange" if not hasattr(bpy.types, "CompositorNodeMapRange") else "CompositorNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = hi, lo  # inverted: near = white
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.0, 1.0
    setattr(mr, "use_clamp" if hasattr(mr, "use_clamp") else "clamp", True)
    if hasattr(mr, "interpolation_type"):
        mr.interpolation_type = "SMOOTHERSTEP"
    tree.links.new(rl.outputs["Mist"], mr.inputs[0])
    tree.links.new(mr.outputs[0], out.inputs["Image"])
    sc.render.filepath = os.path.join(OUT, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print("D094 brush:", sc.render.filepath)

for k, p in PRESETS.items():
    build(k, *p)
