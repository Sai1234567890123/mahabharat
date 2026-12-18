# Study 095 demo: render each light alone per camera (Blender 5.x).
# blender -b set.blend -P light_audit.py -- [--cams CAM_S01_x,CAM_S02_y] [--out audit] [--res 640]
import bpy, sys, os

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d): return type(d)(argv[argv.index(n) + 1]) if n in argv else d
sc = bpy.context.scene
names = opt("--cams", "")
cams = [bpy.data.objects[n] for n in names.split(",") if n] or \
       [o for o in sc.objects if o.type == "CAMERA" and o.name.startswith("CAM_S")]
OUT = os.path.abspath(opt("--out", "audit")); RES = opt("--res", 640)

sc.render.resolution_x, sc.render.resolution_y = RES, int(RES * 9 / 16)
sc.render.resolution_percentage = 100
if hasattr(sc.eevee, "taa_render_samples"):
    sc.eevee.taa_render_samples = 16
lights = [o for o in sc.objects if o.type == "LIGHT"]
orig = {o.name: o.hide_render for o in lights}
world = sc.world
world_strength = None
if world and world.use_nodes and "Background" in world.node_tree.nodes:
    bg = world.node_tree.nodes["Background"].inputs["Strength"]
    world_strength = bg.default_value

def render(cam, tag):
    sc.camera = cam
    d = os.path.join(OUT, cam.name); os.makedirs(d, exist_ok=True)
    sc.render.filepath = os.path.join(d, f"{tag}.png")
    bpy.ops.render.render(write_still=True)

for cam in cams:
    # solo each light, world off
    if world_strength is not None:
        bg.default_value = 0.0
    for solo in lights:
        for o in lights:
            o.hide_render = (o is not solo)
        render(cam, solo.name)
    # world only
    for o in lights:
        o.hide_render = True
    if world_strength is not None:
        bg.default_value = world_strength
        render(cam, "world_only")
    # beauty
    for o in lights:
        o.hide_render = orig[o.name]
    render(cam, "beauty")
    print("D095 audited", cam.name, len(lights), "lights")
