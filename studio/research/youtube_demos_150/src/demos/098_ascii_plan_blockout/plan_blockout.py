"""Study 098 demo: ASCII floor plan -> wall blockout with emissive ceiling lamps (Blender 5.x).
blender -b -P plan_blockout.py -- --plan plan.txt [--cell 1.5] [--height 2.8] [--save out.blend] [--render]
Legend: # wall  . floor  D doorway (floor, lintel kept)  L ceiling lamp  C camera start  T tunnel hatch (dark floor)."""
import os, sys, argparse, bpy, bmesh

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--plan", required=True)
ap.add_argument("--cell", type=float, default=1.5)
ap.add_argument("--height", type=float, default=2.8)
ap.add_argument("--save", default=None)
ap.add_argument("--render", action="store_true")
a = ap.parse_args(argv)

rows = [r.rstrip("\n") for r in open(a.plan) if r.strip()]
H, W, c = len(rows), max(len(r) for r in rows), a.cell
coll = bpy.data.collections.get("D098_blockout")
if coll:
    for o in list(coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    coll = bpy.data.collections.new("D098_blockout"); bpy.context.scene.collection.children.link(coll)

def pos(i, j):  # row i, column j -> world XY (row 0 at the back, +Y)
    return ((j - W / 2) * c, (H / 2 - i) * c)

def mat(name, rgb, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.9
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    return m

wall_m, floor_m = mat("D098_wall", (0.62, 0.55, 0.42)), mat("D098_floor", (0.35, 0.27, 0.18))
lamp_m, hatch_m = mat("D098_lamp", (1.0, 0.76, 0.48), emit=6.0), mat("D098_hatch", (0.05, 0.04, 0.03))

# One bmesh for all walls (and door lintels) keeps the file light and editable
bm = bmesh.new()
def box(x, y, z, sx, sy, sz):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co.x = v.co.x * sx + x; v.co.y = v.co.y * sy + y; v.co.z = v.co.z * sz + z
cam_at, lamps, hatches = None, [], []
for i, row in enumerate(rows):
    for j, ch in enumerate(row.ljust(W)):
        x, y = pos(i, j)
        if ch == "#":
            box(x, y, a.height / 2, c, c, a.height)
        elif ch == "D":
            box(x, y, a.height - 0.3, c, c, 0.6)          # lintel over a 2.2 m doorway
        elif ch == "L":
            lamps.append((x, y))
        elif ch == "C":
            cam_at = (x, y, i, j)
        elif ch == "T":
            hatches.append((x, y))
me = bpy.data.meshes.new("D098_walls"); bm.to_mesh(me); bm.free()
walls = bpy.data.objects.new("D098_walls", me); walls.data.materials.append(wall_m); coll.objects.link(walls)

bpy.ops.mesh.primitive_plane_add(size=1)
floor = bpy.context.active_object; floor.name = "D098_floor"
floor.scale = (W * c, H * c, 1); floor.data.materials.append(floor_m)
for o in floor.users_collection: o.objects.unlink(floor)
coll.objects.link(floor)

for k, (x, y) in enumerate(lamps):  # ceiling panels like the stream's emissive plane, plus a soft area light
    bpy.ops.mesh.primitive_plane_add(size=0.6, location=(x, y, a.height - 0.02))
    p = bpy.context.active_object; p.name = f"D098_lamp_{k}"; p.data.materials.append(lamp_m)
    for o in p.users_collection: o.objects.unlink(p)
    coll.objects.link(p)
    ld = bpy.data.lights.new(f"D098_lamp_{k}", "AREA"); ld.energy = 120; ld.size = 0.6; ld.color = (1.0, 0.76, 0.48)
    lo = bpy.data.objects.new(f"D098_lamp_light_{k}", ld); lo.location = (x, y, a.height - 0.05); coll.objects.link(lo)
for k, (x, y) in enumerate(hatches):
    bpy.ops.mesh.primitive_plane_add(size=c * 0.8, location=(x, y, 0.005))
    h = bpy.context.active_object; h.name = f"D098_tunnel_{k}"; h.data.materials.append(hatch_m)
    for o in h.users_collection: o.objects.unlink(h)
    coll.objects.link(h)

if cam_at:  # aim along the longest free run (east/west/north/south) from C
    x, y, i, j = cam_at
    def run(di, dj):
        n, ii, jj = 0, i + di, j + dj
        while 0 <= ii < H and 0 <= jj < len(rows[ii]) and rows[ii][jj] != "#":
            n, ii, jj = n + 1, ii + di, jj + dj
        return n
    di, dj = max([(0, 1), (0, -1), (1, 0), (-1, 0)], key=lambda d: run(*d))
    import math
    yaw = math.atan2(-di, dj) - math.pi / 2   # rows grow toward -Y
    cd = bpy.data.cameras.new("D098_cam"); cd.lens = 24
    co = bpy.data.objects.new("D098_cam", cd); co.location = (x, y, 1.6)
    co.rotation_euler = (math.radians(88), 0, yaw); coll.objects.link(co)
    bpy.context.scene.camera = co

sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
if a.save:
    out = a.save if os.path.isabs(a.save) else os.path.abspath(a.save)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    if a.render and sc.camera:
        sc.render.filepath = os.path.splitext(out)[0] + "_cam.png"
        bpy.ops.render.render(write_still=True)
print(f"[D098] walls from {a.plan}: {W}x{H} cells, {len(lamps)} lamps")
