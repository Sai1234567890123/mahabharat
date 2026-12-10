import bpy

for path, label in [
    (r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\krishna_joined_v5body.blend", "ORIGINAL JOINED"),
    (r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\v5_01_decimated.blend", "DECIMATED"),
    (r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\v5_04_rigged.blend", "RIGGED")
]:
    bpy.ops.wm.open_mainfile(filepath=path)
    head = bpy.data.objects.get("KRISHNA_head")
    if head:
        print(f"{label}: head verts={len(head.data.vertices)}, faces={len(head.data.polygons)}")
