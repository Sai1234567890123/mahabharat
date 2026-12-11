"""CON-0174 Look: a virtual-set look-dev "editor viewport" capture: bare sculpted grid-textured terrain by a pale sea,
a tiered cobalt-slate Hastinapur watchtower prop (the pagoda-like tower of the text), a directional sun disc and soft
horizon scatter, framed by dark generic editor panels (no real UI / logos)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Virtual Set Blockout: Grid Terrain and Tiered Tower"
TARGET_CELL = (1, 6)
CHECKLIST = [
    dict(item="Sculpted landscape with a seafoam/slate grid texture", src="description / palette", tags=["terrain"], min=0.2),
    dict(item="Tiered tower / pagoda prop in cobalt-slate stone and timber", src="description", tags=["tower"], min=0.05),
    dict(item="Directional sky-sun disc with soft horizon scatter over pale water", src="description / lighting", tags=["sun", "sea"], min=0.0005),
    dict(item="Dark editor-viewport framing panels", src="description / palette", tags=["ui"], min=0.08),
    dict(item="Wide free-fly viewport framing", src="camera", cam=dict(lens_max=35)),
    dict(item="Cool-blue sky dome bounce, pale-cyan horizon mist, warm pinpoint solar highlight", src="lighting / palette", visual=True),
]
VISUAL = {5: "pass: cool sky dome and pale-cyan horizon haze, warm sun disc with glow, seafoam/slate checker grid terrain, dark generic editor panels (no real UI or logos)"}


def grid_mat(name, c1, c2, scale):
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = scale
    ch.inputs["Color1"].default_value = (*c1, 1)
    ch.inputs["Color2"].default_value = (*c2, 1)
    br = nt.nodes.new("ShaderNodeTexBrick")       # thin grid lines over the checker
    br.inputs["Scale"].default_value = scale * 2
    br.inputs["Mortar Size"].default_value = 0.01
    br.offset = 0.0
    br.inputs["Color1"].default_value = (1, 1, 1, 1)
    br.inputs["Color2"].default_value = (1, 1, 1, 1)
    br.inputs["Mortar"].default_value = (0.5, 0.5, 0.5, 1)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(tc.outputs["Object"], ch.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(ch.outputs["Color"], mix.inputs[6])
    nt.links.new(br.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    return m


def build(k):
    import bpy
    rnd = random.Random(6)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.45, 0.75), horizon=(0.75, 0.88, 0.95), ground=(0.4, 0.45, 0.5), strength=1.0,
                sun_dir=(-0.53, 0.84, 0.08), sun_color=(1.0, 0.85, 0.6), sun_glow=4, glow_size=0.03)
    k.sun(200, 22, color=(1.0, 0.92, 0.8), strength=4.0)
    # sea
    sea = k.mat("sea", (0.35, 0.6, 0.65), 0.1)
    k.tag(k.plane("sea", 3000, 3000, (0, 0, -0.5), sea), "sea")
    # terrain: subdivided grid plane with a sculpted rise + a ridge, grid material
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=160, location=(0, 40, 0))
    t = bpy.context.active_object
    t.name = "terrain"
    for v in t.data.vertices:
        x, y = v.co.x, v.co.y
        h = 10 * math.exp(-((x + 30) ** 2 + (y - 10) ** 2) / 900) + 7 * math.exp(-((x - 40) ** 2 + (y - 40) ** 2) / 500)
        h -= max(0.0, (y - 40) / 8) ** 1.5           # slopes down into the sea at the back
        v.co.z = h
    t.data.materials.append(grid_mat("worldgrid", (0.42, 0.55, 0.52), (0.3, 0.38, 0.4), 0.25))
    k.tag(t, "terrain")
    # the tiered tower prop: stone plinth, five shrinking timber/stone storeys each with a flared roof skirt
    slate = k.mat_noise("slate", (0.05, 0.08, 0.15), (0.14, 0.2, 0.32), scale=2, rough=0.7, bump=0.4)
    timber = k.mat("timber", (0.18, 0.1, 0.05), 0.6)
    tx, ty = -6, 26
    import bmesh
    z0 = 10 * math.exp(-((tx + 30) ** 2 + (ty - 40 - 10) ** 2) / 900)
    P = [k.box("plinth", (14, 14, 2.5), (tx, ty, z0 + 1.0), slate)]
    z = z0 + 2.25
    w = 9.5
    for i in range(5):
        hh = 5.0 - i * 0.5
        P.append(k.box(f"storey{i}", (w, w, hh), (tx, ty, z + hh / 2), timber if i % 2 else slate))
        P.append(k.cyl(f"roof{i}", w * 0.95, 1.6, (tx, ty, z + hh - 0.3), slate, seg=4, r2=w * 0.45, rot=(0, 0, 45), smooth=False))
        z += hh + 0.6
        w *= 0.8
    P.append(k.cyl("finial", 0.4, 6, (tx, ty, z), timber, seg=8, r2=0.05))
    tw = k.join(P, "tower")
    k.tag(tw, "tower")
    # a few blockout props (grey primitives) like a set dresser's first pass
    grey = k.mat("blockout", (0.6, 0.6, 0.6), 0.6)
    for i in range(5):
        k.box(f"prop{i}", (2, 2, 2), (rnd.uniform(5, 25), rnd.uniform(5, 25), 1), grey)
    # visible sun disc pinpoint (warm)
    from mathutils import Vector
    cl, la = Vector((22, -30, 14)), Vector((-4, 30, 6))
    sd = ((la - cl).normalized() + Vector((-0.18, 0, 0.2))).normalized()
    k.tag(k.sphere("sundisc", 22, cl + sd * 900, k.emission("sun_e", (1.0, 0.85, 0.6), 25), seg=16), "sun")
    cam = k.camera((22, -30, 14), (-4, 30, 6), lens=24)
    # dark generic editor panels parented to the camera (frame edges only)
    ui = k.emission("ui_dark", (0.03, 0.035, 0.04), 1.0)
    ui2 = k.emission("ui_mid", (0.09, 0.1, 0.11), 1.0)
    acc = k.emission("ui_acc", (0.15, 0.45, 1.0), 1.5)
    d, hw, hh = 1.0, 0.75, 0.422
    panels = [("ui_top", 2 * hw, 0.07, (0, hh - 0.035), ui), ("ui_bot", 2 * hw, 0.05, (0, -hh + 0.025), ui),
              ("ui_left", 0.1, 2 * hh, (-hw + 0.05, 0), ui2), ("ui_right", 0.22, 2 * hh, (hw - 0.11, 0), ui2)]
    for n, sx, sy, (x, y), m in panels:
        p = k.plane(n, sx, sy, (0, 0, 0), m)
        p.parent = cam
        p.location = (x, y, -d)
        p.rotation_euler = (0, 0, 0)
        k.tag(p, "ui")
    for i in range(14):   # slider rows / icons in the side panels
        p = k.plane(f"row{i}", 0.16, 0.008, (0, 0, 0), ui if i % 3 else acc)
        p.parent = cam
        p.location = (hw - 0.11, hh - 0.12 - i * 0.045, -d + 0.001)
        k.tag(p, "ui")
    k.post(bloom=0.5, contrast=4, vignette=0.0)
