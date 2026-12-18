"""Study 069 demo: "wiggle bones instead of a muscle sim", baked as keyframes in plain Blender (no add-on).

FilmCore replaced a full muscle system with wiggle (jiggle) bones: the same follow-through at a fraction of the
cost. Our use: secondary motion on Ganesha's trunk and ear tips (S1E01 S07 "Om", S09 tusk snap) and Vyasa's
uttariya end / beard, without cloth or soft-body sims.

How it works: pass 1 samples the existing animation of a bone chain every frame. Pass 2 runs a damped spring per
bone on its tail point in world space; where the spring lags the animated tail, the difference becomes an extra
rotation on top of the original key. Tips get softer springs, so motion ripples down the chain. Keys are written
on every frame (our step 8 rule: blocked on twos, so use --step 2 to keep the twos feel).

  blender -b shot.blend -P wiggle_bake.py -- --armature RIG_ganesha --chain trunk_01,trunk_02,trunk_03,trunk_04 ^
      --start 1 --end 144 --stiff 0.25 --damp 0.75 --step 2 --save shot_wiggle.blend
  blender -b -P wiggle_bake.py -- --demo --save wiggle_demo.blend     (builds a 6-bone test trunk with a head turn)
"""
import argparse
import math
import sys

import bpy
from mathutils import Quaternion, Vector

ap = argparse.ArgumentParser()
ap.add_argument("--armature")
ap.add_argument("--chain", default="")
ap.add_argument("--start", type=int, default=1)
ap.add_argument("--end", type=int, default=72)
ap.add_argument("--stiff", type=float, default=0.25, help="spring pull per frame at the root (0-1)")
ap.add_argument("--damp", type=float, default=0.75, help="velocity kept per frame (0-1)")
ap.add_argument("--falloff", type=float, default=0.7, help="stiffness multiplier per bone toward the tip")
ap.add_argument("--max-deg", type=float, default=25.0, help="clamp on the added rotation")
ap.add_argument("--step", type=int, default=1, help="2 = hold the wiggle on twos")
ap.add_argument("--demo", action="store_true")
ap.add_argument("--save")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
scene = bpy.context.scene


def build_demo():
    """A 6-bone 'trunk' hanging from a head bone that turns 40 degrees in 10 frames and stops dead."""
    arm = bpy.data.armatures.new("WIGGLE_demo")
    ob = bpy.data.objects.new("WIGGLE_demo", arm)
    scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    head = arm.edit_bones.new("head"); head.head = (0, 0, 1.6); head.tail = (0, -0.3, 1.6)
    prev = head
    for i in range(6):
        b = arm.edit_bones.new(f"trunk_{i + 1:02d}")
        b.head = prev.tail; b.tail = Vector(prev.tail) + Vector((0, -0.04, -0.12)); b.parent = prev; b.use_connect = True
        prev = b
    bpy.ops.object.mode_set(mode="OBJECT")
    pb = ob.pose.bones["head"]; pb.rotation_mode = "QUATERNION"
    for f, deg in ((1, 0), (10, 40), (40, 40), (48, -10), (72, -10)):  # sudden stops = visible follow-through
        pb.rotation_quaternion = Quaternion((0, 0, 1), math.radians(deg))
        pb.keyframe_insert("rotation_quaternion", frame=f)
    a.armature, a.chain, a.start, a.end = ob.name, ",".join(f"trunk_{i + 1:02d}" for i in range(6)), 1, 72


if a.demo:
    build_demo()

ob = bpy.data.objects[a.armature]
chain = [ob.pose.bones[n] for n in a.chain.split(",") if n]
for pb in chain:
    pb.rotation_mode = "QUATERNION"

# Pass 1: sample the original animation (local rotation, world head/tail, world bone rotation).
orig = {}
for f in range(a.start, a.end + 1):
    scene.frame_set(f)
    for pb in chain:
        m = ob.matrix_world @ pb.matrix
        orig[f, pb.name] = (pb.rotation_quaternion.copy(), m.translation.copy(),
                            (ob.matrix_world @ pb.tail), m.to_quaternion())

# Pass 2: spring per bone tail; extra rotation = rotation from animated tail direction to lagging tail direction.
state = {pb.name: [orig[a.start, pb.name][2].copy(), Vector()] for pb in chain}
held = {}
for f in range(a.start, a.end + 1):
    for i, pb in enumerate(chain):
        rot, head, tail, wrot = orig[f, pb.name]
        p, v = state[pb.name]
        k = a.stiff * (a.falloff ** i)
        v = v * a.damp + (tail - p) * k
        p = p + v
        length = (tail - head).length
        p = head + (p - head).normalized() * length  # keep bone length
        state[pb.name] = [p, v]
        q_world = (tail - head).rotation_difference(p - head)
        ang = min(q_world.angle, math.radians(a.max_deg))
        q_world = Quaternion(q_world.axis, ang) if q_world.angle > 1e-5 else Quaternion()
        q_local = wrot.inverted() @ q_world @ wrot
        if a.step > 1 and (f - a.start) % a.step:
            q_local = held.get(pb.name, Quaternion())  # hold previous offset: wiggle on twos
        held[pb.name] = q_local
        pb.rotation_quaternion = rot @ q_local
        pb.keyframe_insert("rotation_quaternion", frame=f, group="WIGGLE")

scene.frame_set(a.start)
print(f"wiggle baked on {len(chain)} bones, frames {a.start}-{a.end}")
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(a.save), copy=True)
