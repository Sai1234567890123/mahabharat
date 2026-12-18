"""Eyeline targets + simulation pre-roll for S1E01 sc01 (study 035, Weta FX on Avatar: The Way of Water).
Blender 5.x, headless or from the Text Editor:
  blender -b world/hermitage/hermitage_set.blend -P eyelines_and_preroll.py -- [--rig VYASA_rig] [--preroll 48] [--save copy.blend]
1 Eyelines. Weta hung a monitor on a cable cam so the actor looked at the right height and place. Our version: one
  empty per eyeline (who looks at what, per shot), plus a thin viewport-only line from the looker's eye height to the
  target, so layout and animation can check that Vyasa looks UP at Brahma (S03), across at Ganesha (S06, S07), and
  that Ganesha looks down at the leaf (S08-S10). With --rig, a Damped Track on the rig's head bone (influence 0.6)
  aims at the shot's target.
2 Pre-roll. "Think about what happens before the shot": every cloth, soft body, particle, fluid and Geometry Nodes
  simulation in the file is set to start `--preroll` frames before the scene start, so smoke, flame, cloth and hair
  are already settled on frame 1.
Not run in the study container (no Blender there)."""
import bpy, sys, math, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--rig", default="")
ap.add_argument("--preroll", type=int, default=48)
ap.add_argument("--save", default="")
a = ap.parse_args(argv)
sc = bpy.context.scene

# eye heights: seated figures on the mats (sc01/set_cameras.md); Brahma above the lotus seat
EYE = {"vyasa": Vector((-1.45, 0.08, 0.95)), "ganesha": Vector((1.45, 0.08, 1.05)),
       "brahma": Vector((0.0, 1.8, 2.15)), "leaf": Vector((0.98, -0.22, 0.06)), "fire": Vector((0.0, 0.35, 0.5))}
# shot -> list of (looker, target), from sc01/shots.md "The one action"
EYELINES = {
    "S01": [("vyasa", "fire")],
    "S02": [("vyasa", "fire")],
    "S03": [("vyasa", "brahma")],
    "S04": [("vyasa", "brahma"), ("brahma", "vyasa")],
    "S05": [("brahma", "vyasa"), ("vyasa", "brahma")],
    "S06": [("vyasa", "ganesha"), ("ganesha", "vyasa")],
    "S07": [("ganesha", "vyasa"), ("vyasa", "ganesha")],
    "S08": [("ganesha", "leaf")],
    "S09": [("ganesha", "leaf")],
    "S10": [("ganesha", "leaf"), ("vyasa", "ganesha")],
    "S11": [("ganesha", "leaf"), ("vyasa", "fire")],
}

coll = bpy.data.collections.get("EYELINES") or bpy.data.collections.new("EYELINES")
if coll.name not in sc.collection.children:
    sc.collection.children.link(coll)
for ob in list(coll.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
coll.hide_render = True

def line(name, p0, p1):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.004
    sp = cu.splines.new("POLY"); sp.points.add(1)
    sp.points[0].co = (*p0, 1); sp.points[1].co = (*p1, 1)
    ob = bpy.data.objects.new(name, cu); coll.objects.link(ob)
    ob.show_in_front = True
    return ob

made = 0
for shot, pairs in EYELINES.items():
    for who, tgt in pairs:
        e = bpy.data.objects.new(f"EYE_{shot}_{who}_to_{tgt}", None)
        e.empty_display_type = "SPHERE"; e.empty_display_size = 0.05
        e.location = EYE[tgt]; coll.objects.link(e)
        line(f"EYELINE_{shot}_{who}", EYE[who], EYE[tgt])
        # angle check: how far up/down the look is, useful for the animator's head and eye split
        d = EYE[tgt] - EYE[who]
        pitch = round(math.degrees(math.atan2(d.z, (d.x ** 2 + d.y ** 2) ** 0.5)), 1)
        e["pitch_deg"] = pitch
        print(f"[035] {shot}: {who} -> {tgt}  pitch {pitch:+.1f} deg")
        made += 1

if a.rig and a.rig in bpy.data.objects:
    rig = bpy.data.objects[a.rig]
    head = next((b for b in rig.pose.bones if b.name.lower() in {"head", "def-head", "org-head", "spine.006"}), None)
    who = next((k for k in EYE if k in rig.name.lower()), None)
    if head and who:
        for shot, pairs in EYELINES.items():
            for w, tgt in pairs:
                if w != who: continue
                c = head.constraints.new("DAMPED_TRACK"); c.name = f"eyeline_{shot}"
                c.target = bpy.data.objects[f"EYE_{shot}_{w}_to_{tgt}"]; c.track_axis = "TRACK_Y"
                c.influence = 0.0   # animator keys 0.6 on the shot's frames; constraint is a guide, not the performance
        print(f"[035] head guides added to {rig.name}.{head.name} (influence 0, key per shot)")

# ---- pre-roll every simulation ------------------------------------------------------------------------
start = sc.frame_start - a.preroll
n = 0
for ob in sc.objects:
    for m in ob.modifiers:
        pc = getattr(m, "point_cache", None)                       # cloth, soft body, dynamic paint
        if pc is not None:
            pc.frame_start = start; n += 1
        if m.type == "FLUID" and m.fluid_type == "DOMAIN":
            m.domain_settings.cache_frame_start = start; n += 1
        if m.type == "NODES" and hasattr(m, "bakes"):              # Geometry Nodes simulation zones
            for bk in m.bakes:
                if hasattr(bk, "use_custom_simulation_frame_range"):
                    bk.use_custom_simulation_frame_range = True
                    bk.frame_start = start; n += 1
    for ps in getattr(ob, "particle_systems", []):
        ps.settings.frame_start = min(ps.settings.frame_start, start)
        ps.point_cache.frame_start = start; n += 1
print(f"[035] {made} eyelines; {n} simulation caches now start at frame {start} ({a.preroll} frames pre-roll)")
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(a.save), copy=True)
