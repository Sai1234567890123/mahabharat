"""CON-0279 Krishna hair-rig lookdev in the Blender viewport: a tight 3/4 head-and-shoulders bust of Krishna with
chunky sculpted hair clumps (wind ripple + jiggle chains). The clumps on the near side show the cobalt-blue -> green ->
yellow -> crimson weight-paint heatmap (roots blue, tips red), the far ones stay solid dark indigo; octahedral bone
widgets run down each chain. Warm tan leather jacket, dark Blender-grey viewport with grid, header and side panels."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Krishna hair rig: weight-paint viewport"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna head-and-shoulders bust, centre frame", src="description", tags=["hero"], min=0.04, where="center"),
    dict(item="Chunky sculpted hair clumps with the blue-green-yellow-red weight-paint heatmap", src="description / lighting",
         tags=["hair_wp"], min=0.04),
    dict(item="Dark indigo solid-shaded hair chunks", src="palette", tags=["hair_solid"], min=0.01),
    dict(item="Bone widgets along the hair chains", src="lighting / vfx", tags=["bones"], min=0.003),
    dict(item="Dark grey Blender viewport with grid, header and side panels", src="style / palette", tags=["ui"], min=0.1),
    dict(item="Tight 3/4 close-up lens", src="camera", cam=dict(lens_min=45)),
    dict(item="Clean workbench/matcap shading with the weight-paint spectrum, indigo hair and a warm tan jacket",
         src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: grey workbench viewport, rainbow weight-paint on the left hair clumps and indigo solid hair on the right read well; the jacket renders as gold armour rather than warm tan, and the left heatmap shards look flat"}


def clump(k, root, dirn, L, r, n, color_fn, name, rnd, sway=0.05):
    """tapered hair clump: n cylinder segments following dirn with a gravity droop and a wind ripple"""
    P, pts = [], [Vector(root)]
    d = Vector(dirn).normalized()
    for i in range(n):
        t = (i + 1) / n
        d = (d + Vector((0, 0, -0.35)) / n * 3).normalized()
        side = Vector((math.sin(t * 7 + rnd.uniform(0, 1)) * sway, math.cos(t * 5) * sway * 0.5, 0))
        pts.append(pts[-1] + d * (L / n) + side * (L / n))
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        r0 = r * (1 - 0.8 * i / n)
        r1 = r * (1 - 0.8 * (i + 1) / n)
        c = k.cyl(f"{name}_{i}", r0, (b - a).length * 1.05, (0, 0, 0), color_fn(i, n), seg=10, r2=r1)
        c.location = a
        c.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        P.append(c)
    P.append(k.sphere(f"{name}_tip", r * 0.2, tuple(pts[-1]), color_fn(n - 1, n), seg=8))
    return k.join(P, name), pts


def bone(k, a, b, m, name):
    """Blender octahedral bone widget from a to b"""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    lo = k.cyl(name + "_lo", L * 0.001, L * 0.15, (0, 0, 0), m, seg=4, r2=L * 0.16, smooth=False)
    hi = k.cyl(name + "_hi", L * 0.16, L * 0.85, (0, 0, L * 0.15), m, seg=4, r2=L * 0.001, smooth=False)
    o = k.join([lo, hi], name)
    o.location = a
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return o


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(279)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.04, 0.04), horizon=(0.045, 0.045, 0.045), ground=(0.04, 0.04, 0.04), strength=1.0)
    # viewport backdrop wall with a faint grid, behind the bust
    g = bpy.data.materials.new("vp_grid")
    nt = g.node_tree
    bs = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick"); tc = nt.nodes.new("ShaderNodeTexCoord")
    br.offset = 0.0
    for n_, v in (("Scale", 3.0), ("Mortar Size", 0.008), ("Brick Width", 0.5), ("Row Height", 0.5)):
        br.inputs[n_].default_value = v
    br.inputs["Color1"].default_value = (0.045, 0.045, 0.045, 1); br.inputs["Color2"].default_value = (0.045, 0.045, 0.045, 1)
    br.inputs["Mortar"].default_value = (0.085, 0.085, 0.085, 1)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 1.0
    bs.inputs["Base Color"].default_value = (0, 0, 0, 1)
    k.tag(k.plane("vp_wall", 12, 8, (0.6, 2.2, 1.5), g, rot=(90, 0, 0)), "ui")

    # Krishna: one rigged hero, standing; the camera frames head and shoulders
    h = k.hero("krishna", (0, 0, 0), face=0, pose_name="stand", tag_name="hero")
    bpy.context.view_layer.update()
    hc = a4.head_point(h, 0.45)
    hr = 0.1
    # tan leather jacket shell over the shoulders
    tan = k.mat("tan_leather", (0.42, 0.24, 0.12), rough=0.45)
    jz = hc.z - 0.42
    k.tag(k.sphere("jacket", 1.0, (hc.x, hc.y + 0.02, jz), tan, seg=32, scale=(0.25, 0.14, 0.15)), "hero")
    k.tag(k.torus("collar", 0.075, 0.022, (hc.x, hc.y + 0.01, jz + 0.13), tan, rot=(0, 0, 0)), "hero")

    # hair clumps: near/left side weight-painted, far/right side solid dark indigo
    indigo = k.mat("hair_indigo", (0.025, 0.02, 0.07), rough=0.35)
    wp = {}

    def wpm(i, n):
        key = round(i / max(1, n - 1), 2)
        if key not in wp:
            wp[key] = k.mat(f"wp_{key}", a4.wp_color(key), rough=0.5, emit=a4.wp_color(key), emit_strength=0.35)
        return wp[key]

    bone_m = k.emission("bone_widget", (0.75, 0.78, 0.82), 1.2)
    bone_sel = k.emission("bone_active", (1.0, 0.6, 0.15), 2.0)
    chains = []
    for i in range(16):
        az = math.radians(-170 + i * 22.5 + rnd.uniform(-6, 6))      # around the head, 0 = facing -Y (front)
        el = math.radians(rnd.uniform(25, 60))
        dirv = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        if abs(math.degrees(az)) < 50:     # leave the face clear: short fringe over the brow only
            L, ddir = 0.1, dirv + Vector((0, -0.3, -0.6))
        else:
            L, ddir = rnd.uniform(0.38, 0.55), Vector((dirv.x * 0.8, dirv.y * 0.8 + 0.15, 0.15))
        root = hc + dirv * hr * 0.9
        near = dirv.x < 0.1
        fn = wpm if near else (lambda i_, n_: indigo)
        o, pts = clump(k, root, ddir, L, rnd.uniform(0.045, 0.062), 6, fn, f"clump{i}", rnd)
        k.tag(o, "hair_wp" if near else "hair_solid")
        if near and L > 0.2:
            chains.append(pts)
    # crown cap so the clumps read as one sculpted hairdo
    cap = k.sphere("hair_cap", hr * 1.02, tuple(hc + Vector((0, 0.035, 0.04))), indigo, seg=24, scale=(1.0, 1.0, 0.85))
    k.tag(cap, "hair_solid")
    # bone widgets, drawn just outside each weight-painted chain (X-ray style overlay)
    cam_loc = Vector((hc.x - 0.75, hc.y - 0.95, hc.z + 0.03))
    for ci, pts in enumerate(chains):
        off = (cam_loc - pts[0]).normalized() * 0.06
        for j in range(0, len(pts) - 2, 2):
            k.tag(bone(k, pts[j] + off, pts[j + 2] + off, bone_sel if ci == 0 else bone_m, f"bone{ci}_{j}"), "bones")
    k.tag(bone(k, hc + Vector((0, 0.03, -0.25)), hc + Vector((0, 0.03, -0.05)), bone_m, "bone_neck"), "bones")

    # workbench-style flat studio light: soft key from camera-left, top fill, cool rim
    k.light("AREA", (hc.x - 1.2, hc.y - 1.2, hc.z + 0.8), color=(1.0, 0.95, 0.9), energy=120, size=1.5, target=tuple(hc))
    k.light("AREA", (hc.x + 1.0, hc.y - 0.6, hc.z + 1.2), color=(0.9, 0.92, 1.0), energy=60, size=1.5, target=tuple(hc))
    k.light("AREA", (hc.x + 0.4, hc.y + 1.0, hc.z + 0.6), color=(0.8, 0.85, 1.0), energy=60, size=1.0, target=tuple(hc))

    cam = k.camera(tuple(cam_loc), tuple(hc + Vector((0.04, 0, -0.12))), lens=45)
    # Blender UI chrome: header strip, left toolbar, right properties panel with rows, bottom timeline
    ui = [(0.0, 0.94, 1.0, 1.0, (0.1, 0.1, 0.1), 1.0), (0.0, 0.0, 0.035, 0.94, (0.075, 0.075, 0.075), 1.0),
          (0.79, 0.0, 1.0, 0.94, (0.09, 0.09, 0.09), 1.0), (0.035, 0.0, 0.79, 0.07, (0.07, 0.07, 0.07), 1.0)]
    for r in range(12):
        y = 0.88 - r * 0.065
        ui.append((0.8, y, 0.99, y + 0.045, (0.16, 0.16, 0.16) if r % 3 else (0.22, 0.22, 0.22), 1.0))
    ui.append((0.81, 0.62, 0.98, 0.665, (0.25, 0.35, 0.6), 1.0))     # active (blue) property row
    for j in range(8):
        ui.append((0.005, 0.85 - j * 0.07, 0.03, 0.9 - j * 0.07, (0.15, 0.15, 0.15), 1.0))
    ui.append((0.4, 0.015, 0.403, 0.06, (0.3, 0.5, 0.9), 2.0))      # playhead
    for o in a4.cam_overlay(k, cam, ui, d=0.2, name="ui"):
        k.tag(o, "ui")
    k.post(bloom=0.0, vignette=0.0, contrast=4, saturation=1.05)
