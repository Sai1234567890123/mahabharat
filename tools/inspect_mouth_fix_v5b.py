import bpy
import sys

blend_path = r"C:\Users\dharm\AppData\Local\Temp\claude\C--Users-dharm-OneDrive-Desktop-claude-projects\94185024-0f53-413d-b4d2-6208b45777d2\scratchpad\mouth_fix_v5b.blend"
bpy.ops.wm.open_mainfile(filepath=blend_path)

print("\n=== OBJECTS IN SCENE ===")
for o in bpy.data.objects:
    print(f"- {o.name} (type: {o.type}, loc: {o.location}, visible: {not o.hide_render})")

print("\n=== COLLECTIONS ===")
for c in bpy.data.collections:
    print(f"- {c.name} (hide_render: {c.hide_render})")

head = bpy.data.objects.get("KRISHNA_head")
if head:
    print("\nKRISHNA_head shape keys:")
    if head.data.shape_keys:
        for k in head.data.shape_keys.key_blocks:
            print(f"  * {k.name}: {k.value}")
    else:
        print("  No shape keys on KRISHNA_head")

print("\n=== MOUTH OBJECTS ===")
for name in ["KRISHNA_mouth_cavity", "KRISHNA_teeth_upper", "KRISHNA_teeth_lower", "KRISHNA_tongue"]:
    o = bpy.data.objects.get(name)
    if o:
        print(f"{name}: loc={o.location}, matrix_world_trans={o.matrix_world.translation}")
    else:
        print(f"{name}: NOT FOUND")
