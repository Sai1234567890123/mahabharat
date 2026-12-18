"""Study 134 (why prehistoric animals were bigger, off-topic): a scale lineup for our giant beings. A 1.8 m man,
an elephant (3.2 m), Airavata (8 m), Garuda (16 m wingspan) and Kumbhakarna-style giant (40 m), as stand-in
shapes on one ground line, each with a height tag and distance haze, rendered from a low human eye height.
blender -b --factory-startup -P giants_lineup.py -- --out <dir>"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import scene_kit as K
A = K.args(); OUT = bpy.path.abspath(A.get("out", "//out")); os.makedirs(OUT, exist_ok=True)
K.clear()
SKIN = K.mat("M_clay", (0.7, 0.62, 0.55))
rows = [("Man", 1.8, 0), ("Elephant", 3.2, 6), ("Airavata", 8, 16), ("Garuda", 12, 34), ("Giant", 40, 70)]
for name, h, x in rows:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=h * 0.18, location=(x, 0, h * 0.82)); bpy.context.object.data.materials.append(SKIN)
    bpy.ops.mesh.primitive_cylinder_add(radius=h * 0.16, depth=h * 0.65, location=(x, 0, h * 0.33)); b = bpy.context.object; b.name = "SIZE_" + name; b.data.materials.append(SKIN)
    if name == "Garuda":
        K.box("Garuda_wings", (x, 0, h * 0.6), (16, 0.3, 1.2), SKIN)
    bpy.ops.object.text_add(location=(x - h * 0.2, -h * 0.25 - 0.5, 0.05)); t = bpy.context.object; t.data.body = f"{name} {h:g} m"; t.data.size = max(0.4, h * 0.08)
K.box("Ground", (40, 20, -0.05), (300, 200, 0.1), K.mat("M_earth", (0.45, 0.35, 0.22)))
sc = bpy.context.scene; w = K.bible_light(); sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "AgX"; sc.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
K.look((-6, -38, 1.6), (40, 0, 9), lens=24)
K.render(os.path.join(OUT, "giants_lineup.png"))
