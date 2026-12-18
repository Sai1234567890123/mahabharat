"""Cut a clean face-only mesh from one of OUR hero rigs and export it for Unreal's Mesh to MetaHuman (study 042,
Bad Decisions Studio: scan -> Blender cleanup -> MetaHuman Identity -> MetaHuman Creator). We start from our own
original sculpt instead of scanning a real person, so no real-person likeness enters the pipeline.

Blender 5.x, headless:
  blender -b studio/cast/arjuna/model/rig/arjuna_hero_v4.blend -P prepare_head_for_metahuman.py -- \
      --mesh arjuna_body --neck-z 1.52 --out C:/Users/dharm/MahabharatBuild/metahuman/arjuna_face.fbx
Steps (as in the video, 2:48-5:13): duplicate the mesh, apply modifiers, keep only the front of the face above the
neck line and in front of the ears, delete loose parts, degenerate dissolve, merge by distance, export selected
only as FBX with embedded textures. Prints vertex counts before/after. The source .blend is not saved.
Not run in the study container (no Blender there)."""
import bpy, bmesh, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--mesh", required=True, help="body or head mesh object of the hero")
ap.add_argument("--neck-z", type=float, required=True, help="world Z of the jaw/neck cut (metres)")
ap.add_argument("--ear-y", type=float, default=0.02, help="keep faces whose world Y is in front of head centre + this (front = -Y)")
ap.add_argument("--merge", type=float, default=0.0001)
ap.add_argument("--out", required=True)
a = ap.parse_args(argv)

src = bpy.data.objects[a.mesh]
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(src.evaluated_get(dg))      # modifiers (subsurf, armature pose) applied
ob = bpy.data.objects.new(src.name + "_MH_face", me)
bpy.context.scene.collection.objects.link(ob)
ob.matrix_world = src.matrix_world.copy()

bm = bmesh.new()
bm.from_mesh(me)
mw = ob.matrix_world
head = [v for v in bm.verts if (mw @ v.co).z > a.neck_z]
cy = sum((mw @ v.co).y for v in head) / max(len(head), 1)
n0 = len(bm.verts)
drop = [v for v in bm.verts if (mw @ v.co).z <= a.neck_z or (mw @ v.co).y > cy + a.ear_y]
bmesh.ops.delete(bm, geom=drop, context="VERTS")
# delete loose: keep the largest connected island only (scan cleanup "Delete Loose" equivalent for our mesh)
islands, seen = [], set()
for v in bm.verts:
    if v in seen:
        continue
    stack, isl = [v], []
    while stack:
        x = stack.pop()
        if x in seen:
            continue
        seen.add(x); isl.append(x)
        stack.extend(e.other_vert(x) for e in x.link_edges)
    islands.append(isl)
islands.sort(key=len, reverse=True)
for isl in islands[1:]:                                           # eyeballs, teeth, lashes go: MetaHuman makes its own
    bmesh.ops.delete(bm, geom=isl, context="VERTS")
bmesh.ops.dissolve_degenerate(bm, dist=a.merge, edges=bm.edges[:])
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=a.merge)
bm.to_mesh(me)
bm.free()
print("[042] %s: %d verts -> %d verts in face mesh" % (src.name, n0, len(me.vertices)))

for o in bpy.context.scene.objects:
    o.select_set(o == ob)
bpy.context.view_layer.objects.active = ob
os.makedirs(os.path.dirname(a.out), exist_ok=True)
bpy.ops.export_scene.fbx(filepath=a.out, use_selection=True, object_types={"MESH"}, path_mode="COPY",
                         embed_textures=True, bake_anim=False, apply_scale_options="FBX_SCALE_UNITS")
print("[042] wrote", a.out)
