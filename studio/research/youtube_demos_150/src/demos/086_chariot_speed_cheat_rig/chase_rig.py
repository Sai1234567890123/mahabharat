"""086 chariot speed-cheat camera rig for S6E19 E19-05-04 (wide 24mm tracking alongside, then a speed ramp).

From study 086 (The VFX Process interview on the Blender short "Heritage"):
  * the city is "a super long strip of road with a giant curve and nothing makes sense": the world is built
    for the camera, much longer than real, so the subject can pass faster than real (29:15, 23:12);
  * the camera rides a path curve that moves with the car; the camera only slides along it, ending in an
    orbit round the car (31:25);
  * sense of speed comes from motion blur and the world rushing by, not from the subject's real velocity.

Our version for Abhimanyu's chariot launch: the chariot stays near the origin and the ground strip, banners and
the far army scroll backwards ("treadmill"), so speed is one animated number we can ramp; the camera rides a
curve parented to the chariot rig: alongside on the left at 24mm, then it slides back and round behind as the
ramp kicks in. Stand-in chariot, ground and army if no --chariot-blend is given.

Blender 5.x:
  blender -b -P chase_rig.py -- --out renders/e19_05_04_rig [--chariot-blend path.blend --chariot-object NAME]
      [--speed 9 --ramp 2.6 --ramp-at 0.55 --seconds 16] [--render]
"""
import argparse
import math
import os
import random
import sys

import bpy


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="renders/e19_05_04_rig")
    p.add_argument("--chariot-blend", default="")
    p.add_argument("--chariot-object", default="")
    p.add_argument("--speed", type=float, default=9.0, help="ground speed before the ramp, m/s (a fast chariot)")
    p.add_argument("--ramp", type=float, default=2.6, help="speed multiplier after the ramp (the cheat)")
    p.add_argument("--ramp-at", type=float, default=0.55, help="fraction of the shot where the ramp starts")
    p.add_argument("--seconds", type=float, default=16.0)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--render", action="store_true")
    return p.parse_args(argv)


def box(name, size, loc, color):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    m = bpy.data.materials.get(name + "_m") or bpy.data.materials.new(name + "_m")
    m.diffuse_color = (*color, 1)
    o.data.materials.append(m)
    return o


def stand_in_chariot():
    body = box("CHARIOT_body", (2.2, 1.6, 0.9), (0, 0, 1.4), (0.55, 0.40, 0.18))
    for y in (-1.0, 1.0):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.8, minor_radius=0.06, location=(0, y, 0.8),
                                         rotation=(math.radians(90), 0, 0))
        bpy.context.object.parent = body
        bpy.context.object.matrix_parent_inverse = body.matrix_world.inverted()
    for i in range(4):
        h = box(f"HORSE_{i}", (1.8, 0.5, 1.2), (3.6, -1.2 + 0.8 * i, 1.4), (0.85, 0.83, 0.78))
        h.parent = body
        h.matrix_parent_inverse = body.matrix_world.inverted()
    return body


def load_chariot(a):
    if a.chariot_blend and os.path.exists(a.chariot_blend):
        with bpy.data.libraries.load(a.chariot_blend, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n == a.chariot_object or n.startswith(a.chariot_object + ".")]
        for o in dst.objects:
            if o:
                bpy.context.scene.collection.objects.link(o)
        root = bpy.data.objects.get(a.chariot_object)
        if root:
            return root
        print("chariot object not found, using the stand-in")
    return stand_in_chariot()


def treadmill(length, seed):
    """A long ground strip and roadside dressing in one empty that scrolls along -X."""
    rng = random.Random(seed)
    world = bpy.data.objects.new("TREADMILL", None)
    bpy.context.scene.collection.objects.link(world)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(length / 2 - 60, 0, 0))
    g = bpy.context.object
    g.name = "GROUND_strip"
    g.scale = (length + 120, 160, 1)
    m = bpy.data.materials.new("GROUND_strip_m")
    m.diffuse_color = (0.32, 0.14, 0.08, 1)        # Kurukshetra red earth
    g.data.materials.append(m)
    g.parent = world
    # banners, dead chariots, rocks: close ones sell speed, so most dressing sits 4-20 m from the path
    x = -40.0
    while x < length:
        side = rng.choice((-1, 1))
        d = rng.uniform(4, 20)
        kind = rng.random()
        if kind < 0.4:
            o = box("DRESS_banner", (0.1, 0.1, rng.uniform(3, 6)), (x, side * d, 2.5), (0.6, 0.12, 0.08))
        elif kind < 0.7:
            o = box("DRESS_wreck", (rng.uniform(1.5, 3), 1.5, 0.8), (x, side * d, 0.4), (0.25, 0.2, 0.15))
        else:
            o = box("DRESS_rock", (rng.uniform(0.6, 1.5),) * 3, (x, side * d, 0.3), (0.3, 0.22, 0.18))
        o.parent = world
        x += rng.uniform(3, 9)
    # Drona's army as a far band ahead, scrolling slower (parallax): its own empty
    army = bpy.data.objects.new("ARMY_far", None)
    bpy.context.scene.collection.objects.link(army)
    for i in range(60):
        b = box("ARMY_block", (2, 3, rng.uniform(2, 4)), (420 + rng.uniform(-30, 30), -150 + i * 5, 1.5),
                (0.24, 0.26, 0.32))
        b.parent = army
    return world, army


def scroll(world, army, a, frames):
    """Key the treadmill position on every frame from an eased speed curve (with the ramp), so no interpolation."""
    f_ramp = int(frames * a.ramp_at)
    x = 0.0
    for f in range(1, frames + 1):
        t = (f - f_ramp) / max(1, a.fps * 0.8)          # ramp over 0.8 s
        k = 1.0 + (a.ramp - 1.0) * (0.5 + 0.5 * math.tanh(3 * t))
        x -= a.speed * k / a.fps
        world.location.x = x
        world.keyframe_insert("location", index=0, frame=f)
        army.location.x = x * 0.25                          # far band: a quarter of the scroll, no closer than it
        army.keyframe_insert("location", index=0, frame=f)
    return f_ramp


def camera_path(chariot, frames, f_ramp):
    """Curve parented to the chariot: alongside left -> slides back and round behind (the Heritage move)."""
    cu = bpy.data.curves.new("CAM_path", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER")
    pts = [(1.0, -9.0, 2.0), (-3.0, -9.5, 1.8), (-9.0, -6.0, 1.6), (-12.0, 0.0, 2.2)]
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    path = bpy.data.objects.new("CAM_path", cu)
    bpy.context.scene.collection.objects.link(path)
    path.parent = chariot
    cu.path_duration = frames
    cu.use_path = True
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.name = "CAM_E19_05_04"
    cam.data.lens = 24
    fp = cam.constraints.new("FOLLOW_PATH")
    fp.target = path
    fp.use_fixed_location = True
    # hold alongside until the ramp, then slide to the end of the path over the rest of the shot
    for f, v in ((1, 0.0), (f_ramp - 6, 0.08), (f_ramp + int((frames - f_ramp) * 0.7), 1.0)):
        fp.offset_factor = v
        fp.keyframe_insert("offset_factor", frame=f)
    look = bpy.data.objects.new("CAM_look", None)
    look.location = (1.5, 0, 1.6)                        # between the chariot and the lead horses
    bpy.context.scene.collection.objects.link(look)
    look.parent = chariot
    tt = cam.constraints.new("TRACK_TO")
    tt.target = look
    tt.track_axis = "TRACK_NEGATIVE_Z"
    tt.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam


def main():
    a = args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    frames = int(a.seconds * a.fps)
    sc.frame_start, sc.frame_end = 1, frames
    sc.render.fps = a.fps
    chariot = load_chariot(a)
    total = a.speed * a.seconds * a.ramp + 200
    world, army = treadmill(total, seed=19)
    f_ramp = scroll(world, army, a, frames)
    cam = camera_path(chariot, frames, f_ramp)
    # small chariot bounce so it is not glued to the ground
    for f in range(1, frames + 1, 3):
        chariot.location.z = 0.04 * math.sin(f * 1.7) + 0.02 * math.sin(f * 4.1)
        chariot.keyframe_insert("location", index=2, frame=f)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), 0, math.radians(-35)))
    bpy.context.object.data.color = (1.0, 0.76, 0.48)   # bible gold key
    bpy.context.object.data.energy = 4
    sc.render.use_motion_blur = True
    if hasattr(sc.render, "motion_blur_shutter"):
        sc.render.motion_blur_shutter = 0.5
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "E19_05_04_rig.blend"))
    print(f"ramp at frame {f_ramp}; ground speed {a.speed} -> {a.speed * a.ramp:.1f} m/s; treadmill {total:.0f} m")
    if a.render:
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in \
            {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
        sc.render.resolution_x, sc.render.resolution_y = 960, 540
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = os.path.join(out, "frame_")
        sc.frame_step = 4
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
