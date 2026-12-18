"""Study 144 (AI reverse-engineers corporate software, off-topic): x-ray a .blend we did not make ourselves.
Lists every datablock type with counts, the heaviest meshes, packed and missing files, scripts that would run on
load, drivers and app handlers, then writes an HTML report and a render where every object is coloured by its
collection. blender -b <file.blend> -P blend_xray.py -- --out <dir> [--cam CAM]"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import scene_kit as K
A = K.args(); OUT = bpy.path.abspath(A.get("out", "//out")); os.makedirs(OUT, exist_ok=True)
import html, colorsys
D = bpy.data; rep = []
for attr in ("objects", "meshes", "materials", "images", "actions", "node_groups", "texts", "libraries", "collections", "cameras", "lights"):
    rep.append((attr, len(getattr(D, attr))))
heavy = sorted(((o.name, len(o.data.polygons)) for o in D.objects if o.type == "MESH"), key=lambda t: -t[1])[:15]
packed = [i.name for i in D.images if i.packed_file]; missing = [i.name for i in D.images if i.source == "FILE" and not i.packed_file and i.filepath and not os.path.exists(bpy.path.abspath(i.filepath))]
risky = [t.name for t in D.texts if t.use_module] ; drivers = sum(len(o.animation_data.drivers) for o in D.objects if o.animation_data)
H = ["<h1>.blend x-ray</h1><p>%s</p><h2>Datablocks</h2><table>" % html.escape(os.path.basename(D.filepath))]
H += [f"<tr><td>{a}</td><td>{n}</td></tr>" for a, n in rep] + ["</table><h2>Heaviest meshes</h2><ol>"]
H += [f"<li>{html.escape(n)}: {p} faces</li>" for n, p in heavy] + ["</ol>"]
H += [f"<h2>Packed images</h2><p>{len(packed)}</p><h2>Missing files</h2><p>{html.escape(', '.join(missing) or 'none')}</p>",
      f"<h2>Auto-run scripts (registered text blocks)</h2><p>{html.escape(', '.join(risky) or 'none')}</p><h2>Object drivers</h2><p>{drivers}</p>"]
open(os.path.join(OUT, "xray.html"), "w", encoding="utf-8").write("\n".join(H))
cols = [c for c in D.collections]
for i, c in enumerate(cols):
    m = K.mat("XRAY_" + c.name, colorsys.hsv_to_rgb(i / max(len(cols), 1), 0.6, 0.9))
    for o in c.all_objects:
        if o.type == "MESH" and o.data.users == 1:
            o.data.materials.clear(); o.data.materials.append(m)
sc = bpy.context.scene
if A.get("cam") in D.objects: sc.camera = D.objects[A["cam"]]
K.render(os.path.join(OUT, "xray_collections.png"), frame=30)
print("[144]", rep, heavy[:3], "packed", len(packed), "missing", len(missing))
