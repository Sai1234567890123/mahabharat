"""Study 005 (GTA behind the scenes, off-topic): open-world streaming as a demo. A 20x20 block Hastinapur-style
grid where each block swaps LOD0/LOD1/LOD2 (and hides past 260 m) by distance to the camera, like a streamed city.
Prints the triangle count with and without LOD. blender -b --factory-startup -P lod_city.py -- --out <dir>"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import scene_kit as K
A = K.args(); OUT = bpy.path.abspath(A.get("out", "//out")); os.makedirs(OUT, exist_ok=True)
K.clear(); random.seed(5)
M = [K.mat("M_lime", (0.85, 0.8, 0.68)), K.mat("M_ochre", (0.75, 0.5, 0.25)), K.mat("M_red", (0.55, 0.2, 0.12))]
cam = K.look((-30, -30, 14), (40, 40, 0), lens=28)
full = lod = 0
for i in range(20):
    for j in range(20):
        x, y = i * 14, j * 14; d = math.dist((x, y), (-30, -30)); h = random.uniform(4, 16)
        level = 0 if d < 80 else 1 if d < 170 else 2 if d < 260 else 3
        seg = (48, 12, 4, 0)[level]
        if level == 3: full += 2 * 48 * 6; continue
        bpy.ops.mesh.primitive_cylinder_add(vertices=max(seg, 4), radius=3.5, depth=h, location=(x, y, h / 2))
        o = bpy.context.object; o.name = f"BLK_{i:02d}_{j:02d}_LOD{level}"; o.data.materials.append(random.choice(M))
        if level == 0:                                    # near: a shikhara cap and a torana slab
            bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=3.6, depth=4, location=(x, y, h + 2)); bpy.context.object.data.materials.append(M[1])
        lod += sum(len(p.vertices) - 2 for p in o.data.polygons); full += 2 * 48 * 6
K.bpy.ops.mesh.primitive_plane_add(size=600, location=(130, 130, 0)); bpy.context.object.data.materials.append(K.mat("M_ground", (0.4, 0.3, 0.18)))
K.bible_light()
print(f"[005] triangles with LOD ~{lod}, without ~{full} ({100 * lod / full:.0f}%)")
open(os.path.join(OUT, "lod_report.txt"), "w").write(f"tris_with_lod {lod}\ntris_full {full}\n")
K.render(os.path.join(OUT, "lod_city.png"))
