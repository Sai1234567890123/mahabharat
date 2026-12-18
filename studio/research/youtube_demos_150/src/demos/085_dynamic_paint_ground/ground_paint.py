"""085 Dynamic Paint on the Kurukshetra ground: wheel ruts and the sinking wheel (A16), the earth ring (A13).

From study 085 (blendereverything, "Everything Blender can do in one video", 9:28): Dynamic Paint lets other
objects act as brushes on a canvas mesh, for footprints, waves and collisions. Blender's own feature, no add-on.

--shot A16  Karna's left wheel rolls in leaving a rut, then sinks into cracked red earth; the canvas uses a
            DISPLACE surface (incremental, so the rut stays) and a PAINT surface written to a vertex colour
            layer "rut_wet" that darkens the disturbed earth in the material.
--shot A13  Krishna's foot press: the chariot floor brush touches the ground once and a WAVE surface sends
            rings outward along the ground. Displacement only; the white-gold light of the rings is the FX
            step (bible: glow only for energy), this gives the ground motion under it.

Blender 5.x:
  blender -b -P ground_paint.py -- --shot A16 --out renders/a16_ground [--render] [--frames 1-120]
Saves <out>/<shot>_ground.blend with the canvas baked (cache in <out>/cache_dp) and, with --render, an EEVEE
check still every 20 frames from a low 18mm camera like the shot.
"""
import argparse
import math
import os
import sys

import bpy

RED_EARTH = (0.32, 0.12, 0.07)      # dry Kurukshetra red earth
DARK_EARTH = (0.13, 0.06, 0.04)     # freshly turned


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--shot", default="A16", choices=["A16", "A13"])
    p.add_argument("--out", default="renders/ground_paint")
    p.add_argument("--frames", default="1-120")
    p.add_argument("--res", type=int, default=260, help="canvas grid cuts per side")
    p.add_argument("--render", action="store_true")
    return p.parse_args(argv)


def canvas(res):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=res, y_subdivisions=res, size=16, location=(0, 0, 0))
    g = bpy.context.object
    g.name = "GROUND_canvas"
    # gentle noise so the rut reads against an uneven field
    tex = bpy.data.textures.new("GROUND_noise", "CLOUDS")
    tex.noise_scale = 1.2
    d = g.modifiers.new("Uneven", "DISPLACE")
    d.texture = tex
    d.strength = 0.06
    g.data.color_attributes.new("rut_wet", "FLOAT_COLOR", "POINT")
    m = bpy.data.materials.new("GROUND_redEarth")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "rut_wet"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*RED_EARTH, 1)
    mix.inputs["B"].default_value = (*DARK_EARTH, 1)
    nt.links.new(attr.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    g.data.materials.append(m)
    return g


def make_canvas(g, f0, f1, kinds):
    bpy.context.view_layer.objects.active = g
    dp = g.modifiers.new("DynamicPaint", "DYNAMIC_PAINT")
    dp.ui_type = "CANVAS"
    bpy.ops.dpaint.type_toggle(type="CANVAS")
    cs = dp.canvas_settings
    surf = cs.canvas_surfaces[0]
    surf.frame_start, surf.frame_end = f0, f1
    surfaces = {}
    for i, kind in enumerate(kinds):
        if i > 0:
            bpy.ops.dpaint.surface_slot_add()
            surf = cs.canvas_surfaces[-1]
            surf.frame_start, surf.frame_end = f0, f1
        surf.surface_format = "VERTEX"
        surf.surface_type = kind
        surfaces[kind] = surf
    return dp, surfaces


def brush(obj, kind_settings):
    bpy.context.view_layer.objects.active = obj
    dp = obj.modifiers.new("DynamicPaint", "DYNAMIC_PAINT")
    dp.ui_type = "BRUSH"
    bpy.ops.dpaint.type_toggle(type="BRUSH")
    bs = dp.brush_settings
    for k, v in kind_settings.items():
        setattr(bs, k, v)
    return bs


def wheel():
    """Spoked chariot wheel stand-in: 1.6 m across, 12 cm rim, on its edge along +X."""
    bpy.ops.mesh.primitive_torus_add(major_radius=0.8, minor_radius=0.06, major_segments=48, minor_segments=8,
                                     rotation=(math.radians(90), 0, 0))
    w = bpy.context.object
    w.name = "WHEEL_karna_left"
    return w


def shot_a16(f0, f1):
    g = canvas(A.res)
    dp, s = make_canvas(g, f0, f1, ["DISPLACE", "PAINT"])
    s["DISPLACE"].use_incremental_displace = True      # the rut stays and deepens
    s["DISPLACE"].displace_factor = -1.0
    s["DISPLACE"].depth_clamp = 0.55                   # about half the wheel goes under
    s["PAINT"].use_dissolve = False
    s["PAINT"].output_name_a = "rut_wet"
    w = wheel()
    brush(w, {"paint_source": "VOLUME_DISTANCE", "paint_distance": 0.08, "paint_color": (1, 1, 1)})
    # roll in from -X, slow, stop, then sink while rocking (Karna heaving at 2-5 s of the shot)
    roll_end = f0 + int((f1 - f0) * 0.45)
    w.location = (-7, 0, 0.8)
    w.rotation_euler = (math.radians(90), 0, 0)
    w.keyframe_insert("location", frame=f0)
    w.keyframe_insert("rotation_euler", frame=f0)
    w.location = (-0.5, 0, 0.72)
    w.rotation_euler = (math.radians(90), 6.5 / 0.8, 0)           # rolled 6.5 m on a 0.8 m radius
    w.keyframe_insert("location", frame=roll_end)
    w.keyframe_insert("rotation_euler", frame=roll_end)
    for i, f in enumerate(range(roll_end + 6, f1 + 1, 10)):
        w.location = (-0.5 + 0.04 * (-1) ** i, 0, 0.72 - 0.38 * (f - roll_end) / (f1 - roll_end))
        w.rotation_euler = (math.radians(90 + 4 * (-1) ** i), w.rotation_euler[1], math.radians(2 * (-1) ** i))
        w.keyframe_insert("location", frame=f)
        w.keyframe_insert("rotation_euler", frame=f)
    return g, w, (-0.5, -6.0, 0.35), (-0.5, 0, 0.5)


def shot_a13(f0, f1):
    g = canvas(A.res)
    dp, s = make_canvas(g, f0, f1, ["WAVE"])
    wv = s["WAVE"]
    wv.wave_speed = 1.6
    wv.wave_damping = 0.04
    wv.wave_spring = 0.25
    wv.wave_timescale = 1.0
    # the chariot floor as one slab brush that presses once at about 1 s (frame f0+24) and lifts
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.6))
    slab = bpy.context.object
    slab.name = "CHARIOT_floor_press"
    slab.scale = (1.4, 1.0, 0.1)
    brush(slab, {"paint_source": "VOLUME_DISTANCE", "paint_distance": 0.25, "wave_type": "DEPTH",
                 "wave_factor": 1.6})
    for f, z in ((f0, 0.6), (f0 + 22, 0.6), (f0 + 26, 0.05), (f0 + 40, 0.05), (f0 + 60, 0.45)):
        slab.location.z = z
        slab.keyframe_insert("location", frame=f)
    return g, slab, (0, -5.5, 0.3), (0, 0, 0.2)


def camera(loc, target):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    cam.data.lens = 18
    tgt = bpy.data.objects.new("CAM_target", None)
    tgt.location = target
    bpy.context.scene.collection.objects.link(tgt)
    c = cam.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam


def light():
    bpy.ops.object.light_add(type="SUN", location=(0, 10, 6), rotation=(math.radians(70), 0, math.radians(180)))
    sun = bpy.context.object
    sun.data.color = (1.0, 0.76, 0.48)              # bible gold key #FFC27A, sun behind Karna
    sun.data.energy = 4
    w = bpy.data.worlds.new("GROUND_world")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.50, 0.58, 0.72, 1)   # ambient #7F93B8
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    bpy.context.scene.world = w


def bake(g, out):
    dp = g.modifiers["DynamicPaint"]
    cache = os.path.join(out, "cache_dp")
    os.makedirs(cache, exist_ok=True)
    for surf in dp.canvas_settings.canvas_surfaces:
        surf.point_cache.name = surf.name
    sc = bpy.context.scene
    for f in range(sc.frame_start, sc.frame_end + 1):   # vertex surfaces cache by stepping the timeline
        sc.frame_set(f)
    with bpy.context.temp_override(object=g, active_object=g):
        try:
            bpy.ops.ptcache.bake_all(bake=True)
        except RuntimeError as e:
            print("bake_all:", e)


def main():
    global A
    A = args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    f0, f1 = (int(x) for x in A.frames.split("-"))
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.fps = 24
    g, mover, cam_loc, target = shot_a16(f0, f1) if A.shot == "A16" else shot_a13(f0, f1)
    camera(cam_loc, target)
    light()
    out = os.path.abspath(A.out)
    os.makedirs(out, exist_ok=True)
    bake(g, out)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{A.shot}_ground.blend"))
    if A.render:
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in \
            {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
        sc.render.resolution_x, sc.render.resolution_y = 960, 540
        for f in range(f0, f1 + 1, 20):
            sc.frame_set(f)
            sc.render.filepath = os.path.join(out, f"{A.shot}_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    print("done:", out)


if __name__ == "__main__":
    main()
