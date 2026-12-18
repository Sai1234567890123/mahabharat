"""Calm painted river (Ocean modifier tiles + riders + boat camera), EP02 Ganga test (study 130). Blender 5.x, EEVEE.
blender -b -P ganga_water.py -- --out <dir> [--frames 120] [--norender]"""
import bpy, math, os, sys, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//ganga_test/"); ap.add_argument("--frames", type=int, default=120); ap.add_argument("--fine-res", type=int, default=48)
ap.add_argument("--norender", action="store_true")
a = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, a.frames
engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
SIZE = 1.0; SPATIAL = 40   # one tile = 40 m


def ocean_tile(name, x, y, res):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, 0)); ob = bpy.context.object; ob.name = name
    m = ob.modifiers.new("ocean", "OCEAN")
    m.geometry_mode = "GENERATE"; m.size = SIZE; m.spatial_size = SPATIAL
    m.resolution = res; m.viewport_resolution = min(res, 12)
    m.wave_scale = 0.35; m.wave_scale_min = 0.01; m.choppiness = 0.6; m.wind_velocity = 6
    m.use_foam = True; m.foam_layer_name = "foam"; m.foam_coverage = 0.1
    fc = m.driver_add("time"); fc.driver.expression = "frame/48"   # slow river swell
    return ob


fine = ocean_tile("WATER_fine", 0, 0, a.fine_res)   # 48 needs >8 GB RAM; 20 on small machines
tiles = [fine] + [ocean_tile(f"WATER_far_{i}", dx * SPATIAL, dy * SPATIAL, 12)
                  for i, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, 1), (1, 1)))]

# water material: teal-blue body, gold glints come from the sun, foam as thin streaks
mat = bpy.data.materials.new("WATER_ganga"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
water = nt.nodes.new("ShaderNodeBsdfPrincipled")
water.inputs["Base Color"].default_value = (0.05, 0.16, 0.20, 1); water.inputs["Roughness"].default_value = 0.08
foam = nt.nodes.new("ShaderNodeBsdfPrincipled"); foam.inputs["Base Color"].default_value = (0.92, 0.88, 0.78, 1)
attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_name = "foam"
ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.55; ramp.color_ramp.elements[1].position = 0.7
mix = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(attr.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], mix.inputs[0])
nt.links.new(water.outputs[0], mix.inputs[1]); nt.links.new(foam.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
for t in tiles:
    t.data.materials.append(mat)


def rider(name, x, y):
    """small plane that follows the water; things copy its vertex group (video 4:00 and 8:54)"""
    bpy.ops.mesh.primitive_plane_add(size=0.6, location=(x, y, 0.5)); p = bpy.context.object; p.name = name
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=2); bpy.ops.object.mode_set(mode="OBJECT")
    g = p.vertex_groups.new(name="ride"); g.add(range(len(p.data.vertices)), 1.0, "REPLACE")
    sw = p.modifiers.new("ride", "SHRINKWRAP"); sw.target = fine; sw.wrap_method = "PROJECT"
    sw.use_project_z = True; sw.use_negative_direction = True; sw.use_positive_direction = True
    p.hide_render = True; p.display_type = "WIRE"
    return p


def follow(ob, plane, offset_z):
    c = ob.constraints.new("COPY_LOCATION"); c.target = plane; c.subtarget = "ride"; c.use_offset = True
    ob.location = (0, 0, offset_z)


# placeholder diya: a shallow bowl and a flame card
r_diya = rider("RIDE_diya", 0, 8)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(0, 0, 0)); diya = bpy.context.object; diya.name = "DIYA"
diya.scale = (1, 1, 0.45)
dm = bpy.data.materials.new("DIYA_clay"); dm.use_nodes = True
dm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.30, 0.16, 1); diya.data.materials.append(dm)
follow(diya, r_diya, 0.02)
bpy.ops.mesh.primitive_plane_add(size=0.05, location=(0, 0, 0.06), rotation=(math.radians(90), 0, 0)); flame = bpy.context.object
flame.name = "DIYA_flame"; flame.parent = diya
fm = bpy.data.materials.new("DIYA_flame"); fm.use_nodes = True; fnt = fm.node_tree; fnt.nodes.clear()
em = fnt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (1.0, 0.7, 0.25, 1); em.inputs[1].default_value = 25
fnt.links.new(em.outputs[0], fnt.nodes.new("ShaderNodeOutputMaterial").inputs[0]); flame.data.materials.append(fm)
pl = bpy.data.lights.new("DIYA_glow", "POINT"); pl.energy = 3; pl.color = (1.0, 0.7, 0.3)
plo = bpy.data.objects.new("DIYA_glow", pl); sc.collection.objects.link(plo); plo.parent = diya; plo.location = (0, 0, 0.1)
diya.location.y = 0  # drift is the rider's job
r_diya.keyframe_insert("location", frame=1); r_diya.location.x += 1.5; r_diya.keyframe_insert("location", frame=a.frames)

# boat-height camera riding the water, gentle hand-held roll
r_cam = rider("RIDE_camera", 0, 0)
cam_d = bpy.data.cameras.new("CAM_boat"); cam_d.lens = 28
cam = bpy.data.objects.new("CAM_boat", cam_d); sc.collection.objects.link(cam); sc.camera = cam
follow(cam, r_cam, 0.9)
cam.rotation_euler = (math.radians(86), 0, 0)
cam.keyframe_insert("rotation_euler", frame=1)
for i, fc in enumerate(cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []):
    n = fc.modifiers.new("NOISE"); n.scale = 40; n.strength = 0.05; n.phase = 500 * i

# dawn light: warm sun low in the east, gradient sky (bible: gold key, blue shadow)
sun_d = bpy.data.lights.new("SUN_dawn", "SUN"); sun_d.energy = 3.5; sun_d.color = (1.0, 0.78, 0.5); sun_d.angle = math.radians(1.5)
sun = bpy.data.objects.new("SUN_dawn", sun_d); sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(80), 0, math.radians(200))
world = bpy.data.worlds.new("DAWN"); sc.world = world; world.use_nodes = True; wn = world.node_tree
bg = wn.nodes["Background"]; tc = wn.nodes.new("ShaderNodeTexCoord"); sep = wn.nodes.new("ShaderNodeSeparateXYZ")
wr = wn.nodes.new("ShaderNodeValToRGB")
wr.color_ramp.elements[0].color = (0.95, 0.70, 0.40, 1); wr.color_ramp.elements[1].color = (0.25, 0.38, 0.62, 1)
wr.color_ramp.elements[1].position = 0.35
wn.links.new(tc.outputs["Generated"], sep.inputs[0]); wn.links.new(sep.outputs["Z"], wr.inputs[0]); wn.links.new(wr.outputs[0], bg.inputs[0])
try:
    sc.view_settings.view_transform = "AgX"
except TypeError:
    sc.view_settings.view_transform = "Filmic"

outdir = bpy.path.abspath(a.out); os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, "ganga_water.blend"))
if not a.norender:
    sc.render.filepath = os.path.join(outdir, "ganga_"); bpy.ops.render.render(animation=True)
