"""Box-modelled mannequins at passport proportions (study 019), for sc01 layout.
Blender 5.x:  blender -b [set.blend] -P box_mannequin.py -- [--pose seated|standing] [--place] [--save out.blend]
Not run in the study container (no Blender there)."""
import bpy, bmesh, sys, os, math, argparse
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--pose", default="seated", choices=["seated", "standing"])
ap.add_argument("--place", action="store_true", help="use the sc01 staging marks")
ap.add_argument("--ganesha-head", type=float, default=1.0, help="extra head scale for Ganesha")
ap.add_argument("--save", default="")
a = ap.parse_args(argv)

# name: height m, heads tall, girth (x width factor), staging (x, y, z, facing deg) from sc01/set_cameras.md
CAST = {
    "vyasa":   (1.70, 7.5, 1.00, (-1.45, 0.08, 0.0, -60)),
    "ganesha": (1.95, 5.5, 1.35, (1.45, 0.08, 0.0, 60)),
    "brahma":  (2.00, 7.0, 1.10, (0.0, 1.9, 0.6, 0)),
}


def extrude_face(bm, f, offset):
    """E on one face: returns the new face moved by offset (Vector)"""
    r = bmesh.ops.extrude_discrete_faces(bm, faces=[f])
    nf = r["faces"][0]
    bmesh.ops.translate(bm, verts=nf.verts, vec=offset)
    return nf


def scale_face(f, sx, sy, sz):
    c = f.calc_center_median()
    for v in f.verts:
        d = v.co - c
        v.co = c + Vector((d.x * sx, d.y * sy, d.z * sz))


def face_toward(bm, direction, on_side=True):
    """face whose normal best matches direction (only the +X half when on_side)"""
    best, score = None, -2
    for f in bm.faces:
        if on_side and f.calc_center_median().x < 0.01:
            continue
        s = f.normal.dot(direction)
        if s > score:
            best, score = f, s
    return best


def mannequin(name, H, heads, girth, pose):
    hu = H / heads                                       # one head unit
    bm = bmesh.new()
    # torso slab: half width only (+X side), mirror makes the rest (video 10:49 - 12:55)
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((v.co.x + 0.5) * 0.17 * girth, v.co.y * 0.20 * girth, (v.co.z + 0.5) * 1.6 * hu + 4.0 * hu))
    centre = [f for f in bm.faces if all(abs(v.co.x) < 1e-6 for v in f.verts)]
    bmesh.ops.delete(bm, geom=centre, context="FACES")   # delete the face on the mirror line (video 12:24)
    # hips: extrude the bottom down, narrower (video 14:08)
    bottom = face_toward(bm, Vector((0, 0, -1)))
    hip = extrude_face(bm, bottom, Vector((0, 0, -1.0 * hu)))
    scale_face(hip, 0.85, 0.9, 1)
    # leg: rotate-out then extrude twice (thigh, shin), then the foot forward (video 15:03 - 21:05)
    leg_len = 4.0 * hu - 0.3 * hu
    thigh = extrude_face(bm, hip, Vector((0.02, 0, -leg_len * 0.5)))
    scale_face(thigh, 0.75, 0.8, 1)
    shin = extrude_face(bm, thigh, Vector((0.0, 0, -leg_len * 0.5)))
    scale_face(shin, 0.75, 0.75, 1)
    front = face_toward(bm, Vector((0, -1, 0)))
    # shoulder: arm from the top outer face (video 17:00 - 19:36)
    top = face_toward(bm, Vector((1, 0, 0.3)).normalized())
    upper = extrude_face(bm, top, Vector((0.25 * hu, 0, -0.1 * hu)))
    scale_face(upper, 1, 0.75, 0.75)
    fore = extrude_face(bm, upper, Vector((0.10, 0, -1.4 * hu)))
    hand = extrude_face(bm, fore, Vector((0.02, 0, -0.9 * hu)))
    scale_face(hand, 0.7, 0.9, 0.7)
    # neck and head (video 26:29 - 28:27)
    crown = face_toward(bm, Vector((0, 0, 1)))
    neck = extrude_face(bm, crown, Vector((0, 0, 0.35 * hu)))
    scale_face(neck, 0.45, 0.55, 1)
    head_scale = (1.3 if name == "ganesha" else 1.0) * (a.ganesha_head if name == "ganesha" else 1.0)
    head = extrude_face(bm, neck, Vector((0, 0, 0.9 * hu * head_scale)))
    scale_face(head, 1.6 * head_scale, 1.6 * head_scale, 1)
    if name == "ganesha":                                # belly: push the lower front out
        for v in bm.verts:
            if v.co.y < -0.05 and 3.6 * hu < v.co.z < 4.8 * hu:
                v.co.y -= 0.10
    me = bpy.data.meshes.new(f"MQ_{name}")
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(f"MQ_{name}", me)
    bpy.context.scene.collection.objects.link(ob)
    mir = ob.modifiers.new("Mirror", "MIRROR"); mir.use_clip = True; mir.use_mirror_merge = True
    sub = ob.modifiers.new("Subdivision", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    sub.show_on_cage = True                               # video 29:14
    for p in me.polygons:
        p.use_smooth = True
    if pose == "seated":                                  # fold the legs: lower body to the floor, shins inward
        knee_z = 2.0 * hu
        for v in me.vertices:
            if v.co.z < knee_z:                           # shins swing in under the thighs (cross-legged block)
                v.co = Vector((max(0.02, 0.45 * hu - (knee_z - v.co.z) * 0.6), v.co.y - 0.25 * hu, knee_z - 0.15 * hu))
        drop = knee_z - 0.25 * hu
        for v in me.vertices:
            v.co.z -= drop
    return ob


obs = []
for i, (name, (H, heads, girth, stage)) in enumerate(CAST.items()):
    ob = mannequin(name, H, heads, girth, a.pose)
    if a.place:
        x, y, z, facing = stage
        ob.location = (x, y, z); ob.rotation_euler = (0, 0, math.radians(facing))
    else:
        ob.location = (i * 1.2, 0, 0)
    if name == "brahma":                                 # lotus disc seat
        bpy.ops.mesh.primitive_cylinder_add(radius=0.55, depth=0.08, location=ob.location)
        bpy.context.active_object.name = "MQ_brahma_lotus"
    obs.append(ob)
    print(f"{ob.name}: {len(ob.data.vertices)} cage verts at {tuple(round(c, 2) for c in ob.location)}")

if a.save:
    path = bpy.path.abspath(a.save)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path, copy=True)
    print("saved", path)
