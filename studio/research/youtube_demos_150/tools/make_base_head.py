"""Stand-in base head for 129: the hero head saved alone as BASE_head."""
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
h = bpy.data.objects["KRISHNA_head"]; h.name = "BASE_head"; h.parent = None
h.modifiers.clear()
bpy.data.libraries.write(out, {h}, fake_user=True); print("BASE_OK", out)
