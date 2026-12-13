"""Previz set blockouts for the two choreography sequences.

Builds, lights and saves two Blender 5.3 scenes and renders a few Cycles stills:
  A  set_a_samantapanchaka.blend  (S6E22 sc09-sc10, the mace duel ground)
  B  set_b_virata_dance_hall.blend (S4E15 sc03, Virata's dancing hall)

Usage (headless, bpy module or blender -b):
  python3 build_sets.py --set A [--no-render] [--blend-dir DIR] [--render-dir DIR]
  python3 build_sets.py --set B
  python3 build_sets.py --set all

Units: metres, Z up. Both sets are centred on the world origin to match the
shared brief (duel ring centre / dance formation centre at (0, 0, 0)).
Primitives only, flat Principled materials, no external assets.
"""
import argparse
import math
import os
import sys

import bpy  # noqa: E402  (bpy must be imported before bmesh in the bpy module)
import bmesh
from mathutils import Vector

BLEND_DIR = "/mnt/project-files/choreography/blend/sets"
RENDER_DIR = "/mnt/project-files/choreography/renders/sets"


# ---------------------------------------------------------------- helpers
def hexc(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (lin[0], lin[1], lin[2], a)


_MATS = {}


def mat(name, color, rough=0.8, metal=0.0, emit=None, emit_strength=0.0):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hexc(color)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = hexc(emit)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    m.diffuse_color = hexc(color)
    _MATS[name] = m
    return m


def checker_mat(name, c1, c2, scale, rough=0.85):
    """Stone slab floor: a checker of two close tones (cheap stand-in for slabs)."""
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Color1"].default_value = hexc(c1)
    chk.inputs["Color2"].default_value = hexc(c2)
    chk.inputs["Scale"].default_value = scale
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    m.diffuse_color = hexc(c1)
    return m


def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def obj_from_bm(name, bm, collection, material=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    if material:
        me.materials.append(material)
    collection.objects.link(ob)
    return ob


def box(name, size, loc, collection, material, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    return obj_from_bm(name, bm, collection, material, loc, rot)


def cyl(name, r1, r2, depth, loc, collection, material, segs=16, rot=(0, 0, 0), smooth=False):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=r1, radius2=r2, depth=depth)
    return obj_from_bm(name, bm, collection, material, loc, rot, smooth)


def sphere(name, r, loc, collection, material, segs=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(8, segs // 2), radius=r)
    return obj_from_bm(name, bm, collection, material, loc, smooth=True)


def annulus(name, r_in, r_out, z, collection, material, segs=128):
    verts, faces = [], []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        verts.append((r_in * math.cos(a), r_in * math.sin(a), z))
        verts.append((r_out * math.cos(a), r_out * math.sin(a), z))
    for i in range(segs):
        j = (i + 1) % segs
        faces.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob


def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(name, loc, target, lens, collection, sensor=36.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    cd.clip_end = 500
    ob = bpy.data.objects.new(name, cd)
    ob.location = loc
    look_at(ob, target)
    collection.objects.link(ob)
    return ob


def light(name, kind, loc, collection, energy, color, target=None, size=None, angle=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = hexc(color)[:3]
    if size is not None and hasattr(ld, "shadow_soft_size"):
        ld.shadow_soft_size = size
    if angle is not None and kind == "SUN":
        ld.angle = angle
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    if target is not None:
        look_at(ob, target)
    collection.objects.link(ob)
    return ob


def proxy(name, loc, height, body_hex, collection, face_deg=0.0, head_hex=None):
    """Proxy watcher: a capsule-ish pillar (body cylinder + head sphere) under one empty."""
    root = bpy.data.objects.new("PRX_" + name, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(face_deg))
    collection.objects.link(root)
    body_h = height * 0.80
    r = height * 0.13
    b = cyl(name + "_body", r, r * 0.85, body_h, (0, 0, body_h / 2), collection,
            mat("M_prx_" + body_hex, body_hex, 0.7), segs=12, smooth=True)
    h = sphere(name + "_head", height * 0.075, (0, 0, body_h + height * 0.09), collection,
               mat("M_prx_head_" + (head_hex or "C68E5E"), head_hex or "C68E5E", 0.6), segs=12)
    # facing marker (nose block) so direction reads in the top view
    n = box(name + "_facing", (0.08, 0.12, 0.08), (0, -height * 0.075, body_h + height * 0.09),
            collection, mat("M_prx_mark", "14110E"))
    for o in (b, h, n):
        o.parent = root
    return root


def render_setup(scene, samples=16, res=(960, 540), bounces=3, denoise=False):
    scene.render.engine = "CYCLES"
    cy = scene.cycles
    cy.device = "CPU"
    cy.samples = samples
    cy.use_adaptive_sampling = False
    cy.use_denoising = denoise  # off by default (brief); on for the dim interior stills
    try:
        cy.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    cy.max_bounces = bounces
    cy.diffuse_bounces = 2
    cy.glossy_bounces = 1
    cy.transmission_bounces = 1
    cy.volume_bounces = 0
    cy.sample_clamp_indirect = 3.0
    cy.transparent_max_bounces = 2
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2
    scene.render.fps = 24
    scene.render.image_settings.file_format = "PNG"
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    try:
        scene.view_layers[0].use_pass_mist = True
    except Exception:
        pass


def gradient_world(name, horizon, zenith, strength):
    w = bpy.data.worlds.new(name)
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = hexc(horizon)
    ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = hexc(zenith)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return w


def new_scene(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    sc = bpy.context.scene
    sc.name = name
    sc.unit_settings.system = "METRIC"
    sc.frame_start, sc.frame_end = 1, 24
    return sc


def render_cams(scene, cams, prefix, render_dir):
    os.makedirs(render_dir, exist_ok=True)
    out = []
    for cam in cams:
        scene.camera = cam
        path = os.path.join(render_dir, f"{prefix}_{cam.name}.png")
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        out.append(path)
        print("rendered", path, flush=True)
    return out


# ---------------------------------------------------------------- set A
def build_set_a():
    sc = new_scene("SET_A_Samantapanchaka")
    root = coll("SET_A_Samantapanchaka")
    c_ground = coll("SET_A_ground", root)
    c_river = coll("SET_A_river_bank", root)
    c_watch = coll("SET_A_watchers", root)
    c_wreck = coll("SET_A_wrecks", root)
    c_guide = coll("GUIDE_A_duellists", root)
    c_lgt = coll("LGT_A_late_afternoon")
    c_cam = coll("CAM_A")

    # ground: firm, unsandy, trampled earth (Ganguli 7390-7391), disc r = 40 m
    earth = mat("M_A_earth_trampled", "9C6A3E", 0.95)
    cyl("A_ground_disc", 40, 40, 0.2, (0, 0, -0.1), c_ground, earth, segs=96)
    outer = mat("M_A_earth_outer", "B8743C", 0.95)
    cyl("A_ground_outer", 140, 140, 0.2, (0, 0, -0.12), c_ground, outer, segs=64)
    # the 9 m duel ring, chalk/lime line 12 cm wide, plus faint mandala ticks
    chalk = mat("M_A_ring_chalk", "E9CF9A", 0.9)
    annulus("A_ring_9m", 8.94, 9.06, 0.004, c_ground, chalk)
    annulus("A_ring_inner_3m", 2.97, 3.03, 0.004, c_ground, mat("M_A_ring_faint", "B88A5A", 0.95))
    for sx in (-1.75, 1.75):
        box(f"A_mark_{'L' if sx < 0 else 'R'}", (0.5, 0.06, 0.01), (sx, 0, 0.005), c_ground, chalk)
    # trampled patches inside the ring (lighter dust)
    dust = mat("M_A_dust_patch", "C9A06A", 1.0)
    for i, (x, y, r) in enumerate([(-3, 2, 2.2), (2.5, -1.5, 2.6), (0.5, 3.5, 1.6), (-4.5, -3, 1.8), (5, 3, 1.5)]):
        cyl(f"A_dust_patch_{i}", r, r, 0.01, (x, y, 0.002), c_ground, dust, segs=24)

    # river strip behind (north, +Y): the duel is on the Sarasvati's south bank
    bank = mat("M_A_bank", "8A5A32", 1.0)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((110, 4.0, 1.0)), verts=bm.verts)
    for v in bm.verts:  # slope the bank: top edge narrower
        if v.co.z > 0:
            v.co.y *= 0.35
    obj_from_bm("A_earth_bank", bm, c_river, bank, (0, 25.5, -0.05))
    water = mat("M_A_river_water", "6F8FA8", 0.08)
    box("A_river_sarasvati", (140, 14, 0.06), (0, 34.5, 0.0), c_river, water)
    box("A_far_bank", (140, 30, 0.6), (0, 56.5, -0.2), c_river, mat("M_A_far_bank", "A98A5A", 1.0))
    reeds = mat("M_A_reeds", "6E6A3A", 0.9)
    for i in range(18):
        x = -50 + i * 6 + (i % 3)
        cyl(f"A_reeds_{i:02d}", 0.4, 0.05, 1.2 + (i % 4) * 0.3, (x, 27.6 + (i % 2), 0.5), c_river, reeds, segs=6)

    # watchers at the ring edge (south side, facing the ring = +Y / inward)
    # Balarama raised seat at the back with his palmyra (tala) banner
    dais = mat("M_A_dais_wood", "6B4426", 0.7)
    gold = mat("M_A_gold", "D9A21B", 0.35, 0.8)
    box("A_balarama_dais", (3.2, 2.4, 0.9), (0, -14.2, 0.45), c_watch, dais)
    box("A_balarama_seat", (1.2, 0.9, 0.5), (0, -14.5, 1.15), c_watch, gold)
    proxy("Balarama", (0, -14.0, 0.9), 1.90, "3E5A86", c_watch, face_deg=180, head_hex="F1DCC0")
    pole = mat("M_A_banner_pole", "4A3220", 0.8)
    cyl("A_palmyra_banner_pole", 0.09, 0.07, 14.0, (1.9, -14.8, 7.0), c_watch, pole, segs=8)
    flag = mat("M_A_banner_cloth", "F4E6C8", 0.9)
    box("A_palmyra_banner_cloth", (0.04, 2.2, 3.0), (1.9, -13.7, 11.8), c_watch, flag)
    # palmyra emblem: a stylised palm crown at the top of the pole
    frond = mat("M_A_palm_emblem", "D9A21B", 0.4, 0.6)
    cyl("A_palmyra_emblem_trunk", 0.08, 0.06, 1.2, (1.9, -14.8, 14.6), c_watch, frond, segs=8)
    for k in range(8):
        a = 2 * math.pi * k / 8
        box(f"A_palmyra_emblem_frond_{k}", (1.1, 0.12, 0.03),
            (1.9 + 0.5 * math.cos(a), -14.8 + 0.5 * math.sin(a), 15.25), c_watch, frond,
            rot=(0, math.radians(-25), a))
    # Krishna and the Pandavas (Yudhishthira, Arjuna, Nakula, Sahadeva) on the SW arc
    seat = mat("M_A_seat_mat", "B8743C", 0.9)
    watchers = [("Krishna", -4.5, 1.85, "8C96C8", "8C96C8"),
                ("Yudhishthira", -6.5, 1.85, "F4E6C8", None),
                ("Arjuna", -8.3, 1.86, "1F3F6B", None),
                ("Nakula", -9.9, 1.80, "7A3B2E", None),
                ("Sahadeva", -11.3, 1.78, "6B5A2E", None)]
    for nm, x, h, c, head in watchers:
        y = -math.sqrt(max(0.0, 12.0 ** 2 - x ** 2)) if abs(x) < 12 else -1.0
        ang = math.degrees(math.atan2(-y, -x)) + 90  # face the centre
        box(f"A_mat_{nm}", (1.2, 1.2, 0.08), (x, y, 0.04), c_watch, seat)
        proxy(nm, (x, y, 0.08), h, c, c_watch, face_deg=ang, head_hex=head)
    # ring of seats for the kings (low benches on the SE / E arc), crowd stands in later
    bench = mat("M_A_bench", "7A5230", 0.8)
    for k in range(9):
        a = math.radians(-70 + k * 16)
        x, y = 13.5 * math.cos(a), 13.5 * math.sin(a)
        box(f"A_kings_bench_{k}", (2.2, 0.7, 0.45), (x, y, 0.225), c_watch, bench, rot=(0, 0, a + math.pi / 2))

    # wrecked chariots far off (boxes + tilted wheels), the eighteenth day's field
    wood = mat("M_A_wreck_wood", "4A3220", 0.85)
    for i, (x, y, rz, tilt) in enumerate([(-30, -18, 20, 12), (-24, -30, 75, -8), (26, -26, -30, 15),
                                           (33, -10, 60, 0), (-36, 4, 110, 20)]):
        box(f"A_wreck_{i}_car", (2.4, 1.6, 1.0), (x, y, 0.5), c_wreck, wood,
            rot=(math.radians(tilt), 0, math.radians(rz)))
        cyl(f"A_wreck_{i}_wheel", 0.9, 0.9, 0.12, (x + 1.6, y + 0.8, 0.35), c_wreck, wood, segs=12,
            rot=(math.radians(80), 0, math.radians(rz)))
        cyl(f"A_wreck_{i}_pole", 0.06, 0.06, 4.0, (x - 1.5, y - 0.4, 0.4), c_wreck, wood, segs=6,
            rot=(math.radians(85), 0, math.radians(rz + 90)))

    # scale guides for the duellists at the 45.0 s hand-off marks (hide in renders if wanted)
    proxy("GUIDE_Bhima", (-1.75, 0, 0), 1.98, "5A6E46", c_guide, face_deg=90)
    proxy("GUIDE_Duryodhana", (1.75, 0, 0), 1.86, "7A2E2E", c_guide, face_deg=-90)
    for o in c_guide.all_objects:  # guides show in the viewport only
        o.hide_render = True

    # light: late afternoon, warm sun 15 deg from the west, cool sky fill
    sc.world = gradient_world("W_A_late_afternoon", "F4D8B0", "7F93B8", 0.9)
    az, el = math.radians(200), math.radians(15)
    sun_dir = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    light("LGT_A_sun_key", "SUN", tuple(sun_dir * 50), c_lgt, 4.0, "FFC27A", target=(0, 0, 0), angle=math.radians(1.5))
    light("LGT_A_sky_fill", "SUN", (0, 0, 60), c_lgt, 0.6, "3E5A86", target=(0.2, 0.4, 0), angle=math.radians(30))
    sc.world.mist_settings.start = 15
    sc.world.mist_settings.depth = 90

    cams = [
        camera("CAM_A_wide_high", (-22, -26, 11), (1, 4, 0), 24, c_cam),
        camera("CAM_A_ground_river", (0, -7.5, 1.1), (0, 25, 1.6), 28, c_cam),
        camera("CAM_A_watchers_reverse", (6, 7, 2.2), (-3, -13, 2.0), 32, c_cam),
    ]
    top = camera("CAM_A_top_ortho", (0, 0, 80), (0, 0, 0), 50, c_cam)
    top.data.type = "ORTHO"
    top.data.ortho_scale = 34
    sc.camera = cams[0]
    render_setup(sc)
    return sc, cams


# ---------------------------------------------------------------- set B
def build_set_b():
    sc = new_scene("SET_B_ViratDanceHall")
    root = coll("SET_B_ViratDanceHall")
    c_arch = coll("SET_B_architecture", root)
    c_pil = coll("SET_B_pillars", root)
    c_prop = coll("SET_B_props", root)
    c_guide = coll("GUIDE_B_dancers", root)
    c_lgt = coll("LGT_B_late_light_lamps")
    c_cam = coll("CAM_B")

    W, D, H = 14.0, 10.0, 4.6
    stone = checker_mat("M_B_floor_stone", "B9A584", "A89270", 0.6)
    box("B_floor_stone", (W, D, 0.2), (0, 0, -0.1), c_arch, stone)
    plaster = mat("M_B_lime_plaster", "E6D6B8", 0.9)
    ochre = mat("M_B_dado_red_ochre", "8E3B22", 0.85)
    timber = mat("M_B_timber", "5A3A22", 0.7)
    dark_timber = mat("M_B_timber_dark", "3A2516", 0.7)
    t = 0.35
    # north wall (+Y, behind the teacher's seat), south wall (-Y, entrance), west wall (-X)
    box("B_wall_N", (W + 2 * t, t, H), (0, D / 2 + t / 2, H / 2), c_arch, plaster)
    box("B_wall_W", (t, D, H), (-W / 2 - t / 2, 0, H / 2), c_arch, plaster)
    # south wall with a central doorway 2.2 m wide, 3.0 m high
    box("B_wall_S_left", ((W - 2.2) / 2, t, H), (-(W + 2.2) / 4, -D / 2 - t / 2, H / 2), c_arch, plaster)
    box("B_wall_S_right", ((W - 2.2) / 2, t, H), ((W + 2.2) / 4, -D / 2 - t / 2, H / 2), c_arch, plaster)
    box("B_wall_S_lintel", (2.6, t + 0.05, H - 3.0), (0, -D / 2 - t / 2, 3.0 + (H - 3.0) / 2), c_arch, timber)
    # east wall (+X) with three lattice windows (jali of timber) letting in the low sun
    win_w, win_h, sill = 1.6, 1.9, 1.0
    xs = W / 2 + t / 2
    centers = [-3.0, 0.0, 3.0]
    edges = [-D / 2] + sum([[c - win_w / 2, c + win_w / 2] for c in centers], []) + [D / 2]
    for i in range(0, len(edges), 2):
        y0, y1 = edges[i], edges[i + 1]
        box(f"B_wall_E_pier_{i // 2}", (t, y1 - y0, H), (xs, (y0 + y1) / 2, H / 2), c_arch, plaster)
    for j, c in enumerate(centers):
        box(f"B_wall_E_sill_{j}", (t, win_w, sill), (xs, c, sill / 2), c_arch, plaster)
        top_h = H - sill - win_h
        box(f"B_wall_E_head_{j}", (t, win_w, top_h), (xs, c, H - top_h / 2), c_arch, plaster)
        # lattice: a square timber grid in the opening
        n = 6
        for k in range(n + 1):
            yy = c - win_w / 2 + k * win_w / n
            box(f"B_jali_{j}_v{k}", (0.06, 0.05, win_h), (xs, yy, sill + win_h / 2), c_prop, dark_timber)
        for k in range(int(n * win_h / win_w) + 1):
            zz = sill + k * win_w / n
            box(f"B_jali_{j}_h{k}", (0.06, win_w, 0.05), (xs, c, zz), c_prop, dark_timber)
    # red-ochre dado band along the inner walls
    box("B_dado_N", (W, 0.02, 0.9), (0, D / 2 - 0.01, 0.45), c_arch, ochre)
    box("B_dado_W", (0.02, D, 0.9), (-W / 2 + 0.01, 0, 0.45), c_arch, ochre)
    # timber ceiling with exposed beams
    box("B_ceiling", (W + 2 * t, D + 2 * t, 0.2), (0, 0, H + 0.1), c_arch, timber)
    for k in range(8):
        x = -W / 2 + 0.9 + k * (W - 1.8) / 7
        box(f"B_beam_{k}", (0.28, D, 0.32), (x, 0, H - 0.16), c_arch, dark_timber)

    # carved pillar rows: two rows at y = +-3.6, x = -5.2, -2.6, 2.6, 5.2 (centre bay kept open)
    base_m = mat("M_B_pillar_stone_base", "A8906A", 0.8)
    for row, y in (("N", 3.6), ("S", -3.6)):
        for i, x in enumerate((-5.2, -2.6, 2.6, 5.2)):
            p = f"B_pillar_{row}{i}"
            box(p + "_plinth", (0.6, 0.6, 0.35), (x, y, 0.175), c_pil, base_m)
            cyl(p + "_vase", 0.26, 0.2, 0.5, (x, y, 0.6), c_pil, timber, segs=16, smooth=True)
            cyl(p + "_shaft", 0.17, 0.15, 2.6, (x, y, 2.15), c_pil, timber, segs=8)
            for z in (1.2, 2.0, 2.8):  # carved bands
                cyl(p + f"_band_{z:.1f}", 0.2, 0.2, 0.08, (x, y, z), c_pil, dark_timber, segs=8)
            cyl(p + "_capital", 0.18, 0.3, 0.35, (x, y, 3.62), c_pil, timber, segs=16)
            box(p + "_bracket", (1.1, 0.32, 0.22), (x, y, 3.9), c_pil, dark_timber)
            box(p + "_bracket_x", (0.32, 0.9, 0.22), (x, y, 4.12), c_pil, dark_timber)
        box(f"B_architrave_{row}", (W - 1.0, 0.34, 0.26), (0, y, 4.35), c_pil, timber)

    # raised seat for Brihannala, behind her start mark (0, 3, 0), centre bay of the north side
    box("B_teacher_dais", (2.4, 1.3, 0.4), (0, 4.25, 0.2), c_prop, mat("M_B_dais_stone", "9C8460", 0.7))
    box("B_teacher_seat", (1.1, 0.8, 0.35), (0, 4.4, 0.575), c_prop, timber)
    box("B_teacher_seat_back", (1.1, 0.12, 0.7), (0, 4.78, 0.95), c_prop, timber)
    cushion = mat("M_B_cushion", "8E2A22", 0.9)
    box("B_teacher_cushion", (0.95, 0.65, 0.1), (0, 4.38, 0.8), c_prop, cushion)
    # drum and cymbal stand-ins beside the seat (music for the lesson)
    cyl("B_mridanga_proxy", 0.16, 0.16, 0.6, (1.6, 4.2, 0.2), c_prop, timber, segs=16,
        rot=(0, math.radians(90), 0), smooth=True)
    # heavy wooden bedstead in the NW corner, long axis along Y (pays off in sc07)
    bx, by = -6.3, 3.45
    box("B_bedstead_frame", (1.2, 2.1, 0.22), (bx, by, 0.55), c_prop, dark_timber)
    box("B_bedstead_webbing", (1.05, 1.95, 0.05), (bx, by, 0.68), c_prop, mat("M_B_webbing", "B49A6A", 1.0))
    for dx in (-0.52, 0.52):
        for dy in (-0.97, 0.97):
            cyl(f"B_bedstead_leg_{dx:+.0f}{dy:+.0f}", 0.08, 0.07, 0.6, (bx + dx, by + dy, 0.3), c_prop,
                dark_timber, segs=12, smooth=True)
    box("B_bedstead_headboard", (1.2, 0.1, 0.55), (bx, by + 1.0, 0.95), c_prop, dark_timber)
    box("B_bedstead_cloth", (1.0, 1.4, 0.04), (bx, by - 0.2, 0.72), c_prop, mat("M_B_bed_cloth", "D8C7A0", 1.0))

    # oil lamps on bronze stands (emissive flame + small warm point light each)
    bronze = mat("M_B_bronze", "8A5A2A", 0.35, 0.9)
    flame = mat("M_B_flame", "FFB24A", 0.5, emit="FFB24A", emit_strength=25.0)
    lamps = [(-6.3, -1.0), (6.3, -1.0), (-6.3, 1.2), (6.3, 1.2), (-1.3, 4.5), (1.3, 4.5), (-3.9, -4.4), (3.9, -4.4)]
    for i, (x, y) in enumerate(lamps):
        cyl(f"B_lamp_{i}_foot", 0.22, 0.18, 0.08, (x, y, 0.04), c_prop, bronze, segs=12)
        cyl(f"B_lamp_{i}_stem", 0.03, 0.03, 1.35, (x, y, 0.75), c_prop, bronze, segs=8)
        cyl(f"B_lamp_{i}_dish", 0.05, 0.16, 0.06, (x, y, 1.45), c_prop, bronze, segs=12)
        sphere(f"B_lamp_{i}_flame", 0.035, (x, y, 1.53), c_prop, flame, segs=8)
        light(f"LGT_B_lamp_{i}", "POINT", (x, y, 1.62), c_lgt, 40.0, "FF9A3C", size=0.05)

    # late warm light through the lattice: low sun from the east-ish side, 12 deg elevation
    az, el = math.radians(-15), math.radians(14)
    sun_dir = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    light("LGT_B_sun_late", "SUN", tuple(sun_dir * 30), c_lgt, 6.0, "FFC27A", target=(0, 0, 0), angle=math.radians(0.8))
    # soft bounce standing in for light off the floor patches, and cool door spill
    light("LGT_B_bounce_fill", "AREA", (0, 0, 4.2), c_lgt, 120.0, "E9CF9A", target=(0, 0, 0)).data.size = 8.0
    light("LGT_B_door_spill", "AREA", (0, -6.2, 1.6), c_lgt, 60.0, "7F93B8", target=(0, 0, 1.0)).data.size = 2.0
    sc.world = gradient_world("W_B_outside_late", "F4D8B0", "A9C4DD", 1.2)

    # guides at the formation marks of the brief (teacher + line of five)
    proxy("GUIDE_Brihannala", (0, 3, 0), 1.80, "8E2A22", c_guide, face_deg=0)
    for k, x in enumerate((-2, -1, 0, 1, 2)):
        nm = "GUIDE_Uttara" if x == 0 else f"GUIDE_maiden_{k}"
        proxy(nm, (x, -1, 0), 1.55, "B7A6C9" if x == 0 else "C9A06A", c_guide, face_deg=180)

    cams = [
        camera("CAM_B_wide_entrance", (0, -4.7, 1.55), (0, 3.5, 1.5), 18, c_cam),
        camera("CAM_B_side_lattice", (-6.2, -4.3, 2.6), (2.5, 1.5, 1.0), 20, c_cam),
        camera("CAM_B_bedstead_corner", (-2.2, 0.6, 1.4), (-6.3, 3.6, 0.7), 28, c_cam),
    ]
    sc.camera = cams[0]
    render_setup(sc, bounces=3, denoise=True)
    for o in c_guide.all_objects:  # guides show in the viewport only
        o.hide_render = True
    return sc, cams


# ---------------------------------------------------------------- main
def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="all", choices=["A", "B", "all"])
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--blend-dir", default=BLEND_DIR)
    ap.add_argument("--render-dir", default=RENDER_DIR)
    a = ap.parse_args(argv)
    os.makedirs(a.blend_dir, exist_ok=True)
    jobs = []
    if a.set in ("A", "all"):
        jobs.append(("A", build_set_a, "set_a_samantapanchaka"))
    if a.set in ("B", "all"):
        jobs.append(("B", build_set_b, "set_b_virata_dance_hall"))
    for key, fn, stem in jobs:
        sc, cams = fn()
        path = os.path.join(a.blend_dir, stem + ".blend")
        bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
        print("saved", path, flush=True)
        if not a.no_render:
            render_cams(sc, cams, stem, a.render_dir)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    main(argv)
