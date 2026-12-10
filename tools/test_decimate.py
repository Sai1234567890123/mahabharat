import bpy
import sys
import time

argv = sys.argv[sys.argv.index("--") + 1:]
in_blend = argv[0]
out_blend = argv[1]

print(f"Loading {in_blend}...")
t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=in_blend)
head = bpy.data.objects['KRISHNA_head']
v0 = len(head.data.vertices)
print(f"Original head vertices: {v0:,}")

# Clear legacy shape keys to allow clean decimation
if head.data.shape_keys:
    head.shape_key_clear()

mod = head.modifiers.new("Decimate_Face", "DECIMATE")
mod.decimate_type = 'COLLAPSE'
mod.ratio = 0.12

print("Evaluating depsgraph decimation...")
dg = bpy.context.evaluated_depsgraph_get()
eval_obj = head.evaluated_get(dg)
new_mesh = bpy.data.meshes.new_from_object(eval_obj)

head.modifiers.clear()
old_mesh = head.data
head.data = new_mesh
bpy.data.meshes.remove(old_mesh)

v1 = len(head.data.vertices)
dt = time.time() - t0
print(f"Decimated head vertices: {v1:,} (ratio {v1/v0:.3f}) in {dt:.1f}s")

# Ensure smooth shading
bpy.ops.object.select_all(action='DESELECT')
head.select_set(True)
bpy.context.view_layer.objects.active = head
bpy.ops.object.shade_smooth()

bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print("Saved:", out_blend)
