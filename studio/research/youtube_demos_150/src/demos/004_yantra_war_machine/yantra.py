"""Study 004 (Leonardo da Vinci's inventions, off-topic in the study) turned into a demo for us:
a geared war-machine (a 'yantra' scythe chariot axle) built from primitives, gears that really mesh
(tooth counts drive rotation speed ratios), animated 48 frames, rendered.
blender -b --factory-startup -P yantra.py -- --out <dir>"""
import bpy, sys, os, math
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = a[a.index("--out") + 1] if "--out" in a else "//yantra"
os.makedirs(bpy.path.abspath(OUT), exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 48

def mat(n, c, m=0.0, r=0.5):
    x = bpy.data.materials.new(n); b = x.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Metallic"].default_value = m; b.inputs["Roughness"].default_value = r
    return x
WOOD, BRONZE, IRON = mat("M_wood", (0.32, 0.18, 0.08)), mat("M_bronze", (0.8, 0.5, 0.2), 1, 0.3), mat("M_iron", (0.3, 0.3, 0.32), 1, 0.4)

def gear(name, teeth, module, loc, axis="Y", m=BRONZE):
    r = teeth * module / 2
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=0.06, location=loc)
    g = bpy.context.object; g.name = name; g.data.materials.append(m)
    for i in range(teeth):
        ang = 2 * math.pi * i / teeth
        bpy.ops.mesh.primitive_cube_add(size=1, location=(loc[0] + (r + module * 0.5) * math.cos(ang), loc[1], loc[2] + (r + module * 0.5) * math.sin(ang)))
        t = bpy.context.object; t.scale = (module * 0.9, 0.06, module * 0.5); t.rotation_euler = (0, -ang, 0)
        t.data.materials.append(m); t.parent = g; t.matrix_parent_inverse = g.matrix_world.inverted()
    g.rotation_euler = (math.radians(90), 0, 0)
    return g, r
# drive gear (on the wheel axle) and a small pinion that spins the scythe shaft faster
big, rb = gear("Gear_drive_36", 36, 0.05, (0, 0, 0.9))
small, rs = gear("Gear_pinion_12", 12, 0.05, (rb + 0.3 + 0.05, 0, 0.9))
small.location.x = rb + rs + 0.05
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
for g, deg in ((big, 360), (small, -360 * 36 / 12)):          # ratio = teeth ratio
    g.keyframe_insert("rotation_euler", index=1, frame=1)
    g.rotation_euler[1] = math.radians(deg); g.keyframe_insert("rotation_euler", index=1, frame=48)
# chassis, wheels and scythe blades on the pinion shaft
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.6, 0.5, 0.55)); ch = bpy.context.object; ch.scale = (2.4, 0.9, 0.12); ch.data.materials.append(WOOD)
for x in (-0.4, 1.6):
    for y in (-0.05, 1.05):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.45, minor_radius=0.05, location=(x, y, 0.45), rotation=(math.radians(90), 0, 0))
        bpy.context.object.data.materials.append(WOOD)
for i in range(4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(small.location.x, -0.25, 0.9)); b = bpy.context.object
    b.scale = (0.9, 0.02, 0.08); b.rotation_euler = (0, math.radians(45 * i), 0); b.data.materials.append(IRON)
    b.parent = small; b.matrix_parent_inverse = small.matrix_world.inverted()
bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(mat("M_earth", (0.35, 0.22, 0.12)))
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (3.6, -4.2, 2.2); cam.rotation_euler = (math.radians(68), 0, math.radians(38)); cam.data.lens = 35
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 4; sun.data.color = (1, 0.76, 0.48); sun.rotation_euler = (math.radians(45), 0, math.radians(-30))
w = bpy.data.worlds.new("W"); sc.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (0.24, 0.35, 0.52, 1)
sc.render.resolution_x, sc.render.resolution_y = 640, 360
for f in (1, 24):
    sc.frame_set(f); sc.render.filepath = os.path.join(bpy.path.abspath(OUT), f"yantra_{f:03d}.png"); bpy.ops.render.render(write_still=True)
print("[004] gear ratio 36:12 -> scythe shaft turns 3x per wheel turn")
