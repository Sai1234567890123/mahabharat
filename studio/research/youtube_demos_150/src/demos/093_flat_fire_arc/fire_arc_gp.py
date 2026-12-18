# Study 093 demo: flat 2D fire arc on twos as Grease Pencil (Blender 5.x, GP v3 API).
# blender -b -P fire_arc_gp.py -- [--start 1] [--end 24] [--radius 1.2] [--sweep 200] [--palette sacred_fire] [--save out.blend]
import bpy, sys, math, random, os

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d): return type(d)(argv[argv.index(n) + 1]) if n in argv else d
START, END = opt("--start", 1), opt("--end", 24)
R, SWEEP = opt("--radius", 1.2), math.radians(opt("--sweep", 200.0))
PAL = opt("--palette", "sacred_fire")

PALETTES = {  # (base arc, outer tongue, inner stripe) from studio/bible.md
    "sacred_fire": ("#E8792E", "#FFB02E", "#FFE9A8"),
    "karna_sun":   ("#14110E", "#FFB02E", "#FFE9A8"),
    "arjuna_blue": ("#3E5A86", "#6FC3FF", "#FFFFFF"),
}

def hex_rgba(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (1.0,)

def gp_mat(name, hexcol):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    bpy.data.materials.create_gpencil_data(m)       # turns it into a GP material
    m.grease_pencil.show_stroke = False
    m.grease_pencil.show_fill = True
    m.grease_pencil.fill_color = hex_rgba(hexcol)
    return m

gp = (bpy.data.grease_pencils_v3 if hasattr(bpy.data, "grease_pencils_v3") else bpy.data.grease_pencils).new("D093_FireArc")
obj = bpy.data.objects.new("D093_FireArc", gp)
bpy.context.scene.collection.objects.link(obj)
mats = [gp_mat(f"D093_{k}_{PAL}", c) for k, c in zip(("base", "outer", "inner"), PALETTES[PAL])]
for m in mats: gp.materials.append(m)

def add_poly(drawing, pts, mat_index):
    # one filled, closed stroke; pts are (x, z) in the object's XZ plane (camera looks down -Y)
    drawing.add_strokes([len(pts)])
    s = drawing.strokes[-1]
    s.cyclic = True
    s.material_index = mat_index
    for p, (x, z) in zip(s.points, pts):
        p.position = (x, 0.0, z)
        p.radius = 0.005

def crescent(t_open, thick=0.18, n=40):
    # outer arc then inner arc back: a crescent that grows with t_open (0..1)
    a1 = SWEEP * t_open
    outer = [(R * math.cos(a), R * math.sin(a)) for a in [a1 * i / n for i in range(n + 1)]]
    inner = [((R - thick * math.sin(math.pi * i / n)) * math.cos(a1 * i / n),
              (R - thick * math.sin(math.pi * i / n)) * math.sin(a1 * i / n)) for i in range(n, -1, -1)]
    return outer + inner

def tongue(a, length, width, lean):
    # one flame tongue standing on the arc at angle a, pointing outward and leaning back along the swing
    cx, cz = R * math.cos(a), R * math.sin(a)
    nx, nz = math.cos(a), math.sin(a)          # outward normal
    tx, tz = -math.sin(a), math.cos(a)         # tangent (swing direction)
    tipx = cx + nx * length - tx * lean
    tipz = cz + nz * length - tz * lean
    return [(cx - tx * width, cz - tz * width),
            ((cx + tipx) / 2 - tx * width * 0.6, (cz + tipz) / 2 - tz * width * 0.6),
            (tipx, tipz),
            ((cx + tipx) / 2 + tx * width * 0.2, (cz + tipz) / 2 + tz * width * 0.2),
            (cx + tx * width, cz + tz * width)]

base = gp.layers.new("arc_base")
outer = gp.layers.new("flame_outer")
inner = gp.layers.new("flame_inner")
OPEN_FRAMES = 6
for f in range(START, END + 1, 2):             # on twos: a new drawing every 2 frames
    rnd = random.Random(f)
    t_open = min(1.0, (f - START + 2) / OPEN_FRAMES)
    add_poly(base.frames.new(f).drawing, crescent(t_open), 0)
    d_out, d_in = outer.frames.new(f).drawing, inner.frames.new(f).drawing
    n = int(10 * t_open) + 2
    for i in range(n):
        a = SWEEP * t_open * (i + rnd.uniform(0.2, 0.8)) / n
        L = rnd.uniform(0.25, 0.55) * (0.4 + 0.6 * math.sin(math.pi * a / max(SWEEP, 1e-3)))
        lean = rnd.uniform(0.05, 0.25)
        add_poly(d_out, tongue(a, L, 0.08, lean), 1)
        add_poly(d_in, tongue(a, L * 0.55, 0.03, lean * 0.6), 2)   # lighter inner stripe

cam_data = bpy.data.cameras.new("D093_Cam")
cam = bpy.data.objects.new("D093_Cam", cam_data)
bpy.context.scene.collection.objects.link(cam)
cam.location = (0.0, -5.0, 0.4); cam.rotation_euler = (math.radians(90), 0, 0)
sc = bpy.context.scene
sc.camera, sc.frame_start, sc.frame_end = cam, START, END
print(f"D093: fire arc {PAL}, frames {START}-{END} on twos")
if "--save" in argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(argv[argv.index("--save") + 1]))
