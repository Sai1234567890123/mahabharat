import bpy
import sys

def inspect():
    print("=== SCENE OBJECTS ===")
    for o in bpy.data.objects:
        sk_count = len(o.data.shape_keys.key_blocks) if o.type == 'MESH' and o.data.shape_keys else 0
        v_count = len(o.data.vertices) if o.type == 'MESH' else 0
        mods = [f"{m.name}:{m.type}" for m in o.modifiers]
        print(f"Object: {o.name:<25} | Type: {o.type:<10} | Verts: {v_count:<10} | Keys: {sk_count:<3} | Mods: {mods}")

    armatures = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    if armatures:
        print("\n=== ARMATURES ===")
        for a in armatures:
            print(f"Armature: {a.name} with {len(a.data.bones)} bones")

if __name__ == "__main__":
    inspect()
