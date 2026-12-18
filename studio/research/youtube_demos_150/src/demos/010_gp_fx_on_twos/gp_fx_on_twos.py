"""Procedural Grease Pencil FX on twos (S09 impact flash + dust burst), Blender 5.x Grease Pencil v3 API.
blender -b -P gp_fx_on_twos.py -- --out <file.blend>
Not run here (no Blender in the study container). API used: bpy.data.grease_pencils (v3 since 4.3),
layer.frames.new(n), frame.drawing.add_strokes([...]), stroke.points[i].position / radius / opacity,
bpy.data.materials.create_gpencil_data(mat)."""
import bpy, sys, os, math, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", default="//gp_fx_library.blend")
a = ap.parse_args(argv)

def rgb(h, alpha=1.0):
    h = h.lstrip("#"); return (*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)), alpha)

def gp_mat(name, stroke=None, fill=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    bpy.data.materials.create_gpencil_data(m)
    g = m.grease_pencil
    g.show_stroke = stroke is not None; g.show_fill = fill is not None
    if stroke: g.color = rgb(stroke)
    if fill: g.fill_color = rgb(fill)
    return m

def gp_object(name, mats):
    data = bpy.data.grease_pencils.new(name)
    ob = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(90), 0, 0)  # drawing plane faces -Y (the camera)
    for m in mats: ob.data.materials.append(m)
    layers = {}
    for lname in ("SHADOW", "FILL", "LINES"):  # created bottom to top
        L = data.layers.new(lname); L.use_lights = False; layers[lname] = L
    # shadow masked by fill, as in the video (layer mask list on v3 layers)
    try:
        layers["SHADOW"].use_masks = True; layers["SHADOW"].mask_layers.add(layers["FILL"])
    except Exception as err:
        print("mask setup skipped, set it by hand:", err)
    try:  # onion skin colours: red before, green after
        data.onion_mode = "RELATIVE"; data.before_color = (1, 0.2, 0.2); data.after_color = (0.2, 1, 0.3)
    except Exception: pass
    return ob, layers

def poly(layer, frame, pts, mat_index, radius=0.01, opacity=1.0, cyclic=True):
    """Add one stroke (list of (x, y)) to the drawing on `frame` of `layer` (x right, y up on the drawing plane)."""
    fr = layer.get_frame_at(frame) if hasattr(layer, "get_frame_at") else None
    if fr is None or fr.frame_number != frame:
        fr = layer.frames.new(frame)
    dr = fr.drawing
    dr.add_strokes([len(pts)])
    s = dr.strokes[-1]; s.cyclic = cyclic; s.material_index = mat_index
    for p, (x, y) in zip(s.points, pts):
        p.position = (x, y, 0.0); p.radius = radius; p.opacity = opacity

def star(n, r_out, r_in, cx=0.0, cy=0.0, rot=0.0):
    return [(cx + (r_out if i % 2 == 0 else r_in) * math.cos(rot + i * math.pi / n),
             cy + (r_out if i % 2 == 0 else r_in) * math.sin(rot + i * math.pi / n)) for i in range(2 * n)]

def circle(r, cx, cy, k=16, squash=1.0):
    return [(cx + r * math.cos(t), cy + r * squash * math.sin(t)) for t in (2 * math.pi * i / k for i in range(k))]

# --- S09 impact flash: ones, two drawings then clear ------------------------------------------------------
m_gold_line = gp_mat("FX_gold_line", stroke="#FFB02E")
m_white_fill = gp_mat("FX_whitegold_fill", fill="#FFF1C2")
m_black_fill = gp_mat("FX_black_fill", fill="#14110E")
m_gold_fill = gp_mat("FX_gold_fill", fill="#D9A21B")
imp, L = gp_object("FX_S09_impact", [m_gold_line, m_white_fill, m_black_fill, m_gold_fill])
s1 = star(9, 0.9, 0.28, rot=0.15)
poly(L["FILL"], 1, s1, 1); poly(L["LINES"], 1, s1, 0, radius=0.012)
poly(L["FILL"], 2, circle(1.4, 0, 0, 24), 3)                 # frame 2: gold field...
poly(L["SHADOW"], 2, star(9, 1.0, 0.3, rot=0.3), 2)          # ...with a black star (two-tone inversion)
for lname in ("FILL", "LINES", "SHADOW"): L[lname].frames.new(3)  # frame 3: empty keys clear the flash

# --- Dust burst on twos -----------------------------------------------------------------------------------
m_dust_fill = gp_mat("FX_dust_fill", fill="#B8743C")
m_dust_shadow = gp_mat("FX_dust_shadow", fill="#7A4A26")
m_dust_line = gp_mat("FX_dust_line", stroke="#5E3A1E")
dust, D = gp_object("FX_dust_burst", [m_dust_line, m_dust_fill, m_dust_shadow])
dust.location = (2.5, 0, 0)
for f in range(1, 17, 2):                                     # a new drawing every 2 frames
    u = (f - 1) / 15.0
    for i in range(9):
        ang = i * 2 * math.pi / 9 + 0.2
        cx, cy = math.cos(ang) * (0.3 + 1.4 * u), 0.25 * math.sin(ang) * (0.3 + 1.4 * u) + 0.4 * u
        r = 0.18 + 0.35 * u; op = max(0.0, 1.0 - u * 1.1)
        poly(D["FILL"], f, circle(r, cx, cy, 12, 0.8), 1, opacity=op)
        poly(D["SHADOW"], f, circle(r * 0.9, cx, cy - r * 0.35, 12, 0.6), 2, opacity=op)
        poly(D["LINES"], f, circle(r, cx, cy, 12, 0.8), 0, radius=0.006, opacity=op)
for lname in ("FILL", "LINES", "SHADOW"): D[lname].frames.new(17)

sc = bpy.context.scene; sc.frame_start, sc.frame_end, sc.render.fps = 1, 17, 24
out = bpy.path.abspath(a.out); os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=out); print("saved", out)
