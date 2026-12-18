"""Shared helpers for the off-topic-video demos (004, 005, 051, 057, 112, 133, 134, 137, 138, 140, 144)."""
import bpy, os, math, sys
def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return {a[i][2:]: (a[i + 1] if i + 1 < len(a) and not a[i + 1].startswith("--") else True) for i in range(len(a)) if a[i].startswith("--")}
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def mat(n, c, m=0.0, r=0.6, e=0.0):
    x = bpy.data.materials.new(n); b = x.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Metallic"].default_value = m; b.inputs["Roughness"].default_value = r
    if e: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = e
    return x
def box(name, loc, scale, m=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = scale
    if m: o.data.materials.append(m)
    return o
def look(cam_loc, target, lens=35, name="CAM"):
    sc = bpy.context.scene
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name)); sc.collection.objects.link(cam); cam.location = cam_loc; cam.data.lens = lens
    from mathutils import Vector
    cam.rotation_euler = (Vector(target) - Vector(cam_loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
    return cam
def bible_light(sky=(0.24, 0.35, 0.52), sun_el=35, sun_az=-30, energy=4.0):
    sc = bpy.context.scene
    sun = bpy.data.objects.new("KEY_sun", bpy.data.lights.new("KEY_sun", "SUN")); sc.collection.objects.link(sun)
    sun.data.energy = energy; sun.data.color = (1, 0.76, 0.48); sun.rotation_euler = (math.radians(90 - sun_el), 0, math.radians(sun_az))
    w = bpy.data.worlds.new("W"); sc.world = w; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*sky, 1); bg.inputs[1].default_value = 0.7
    return sun
def render(path, res=(640, 360), frame=None):
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = res
    if frame: sc.frame_set(frame)
    os.makedirs(os.path.dirname(path), exist_ok=True); sc.render.filepath = path; bpy.ops.render.render(write_still=True); print("rendered", path)
