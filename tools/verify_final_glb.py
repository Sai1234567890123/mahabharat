import bpy

glb_path = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\krishna_v5_master_rigged.glb"

# Reset Blender to clean empty state
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb_path)

print("\n================ FINAL MASTER GLB AUDIT ================")
print(f"File: {glb_path}")

objects = {o.name: o for o in bpy.data.objects}
print(f"Total objects imported: {len(objects)}")
for name, o in objects.items():
    if o.type == 'MESH':
        verts = len(o.data.vertices)
        z_min = min(v.co.z for v in o.data.vertices)
        z_max = max(v.co.z for v in o.data.vertices)
        avg_z = sum(v.co.z for v in o.data.vertices) / verts
        avg_y = sum(v.co.y for v in o.data.vertices) / verts
        avg_x = sum(v.co.x for v in o.data.vertices) / verts
        keys = len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0
        print(f"  {name:<26} | Verts: {verts:>7,} | Center: (X={avg_x:+.4f}, Y={avg_y:+.4f}, Z={avg_z:+.4f}) | ShapeKeys: {keys}")
    elif o.type == 'ARMATURE':
        print(f"  {name:<26} | Bones: {len(o.data.bones):>7}")

print("========================================================\n")
