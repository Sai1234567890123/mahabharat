"""Audit a hero rig against the beginner rigging rules (study 018). Optional --fix writes a normalized copy.
Blender 5.x:  blender -b <rig.blend> -P rig_audit.py -- [--out dir/name] [--fix]
Not run in the study container (no Blender there)."""
import bpy, sys, os, math, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//audit/rig")
ap.add_argument("--fix", action="store_true")
ap.add_argument("--tol", type=float, default=0.02)
a = ap.parse_args(argv)
lines = []


def say(ok, text):
    lines.append(f"- {'OK  ' if ok else 'WARN'} {text}")


def other_side(name):
    for s, t in ((".L", ".R"), (".R", ".L")):
        if name.endswith(s):
            return name[:-2] + t
    return None


for rig in [o for o in bpy.data.objects if o.type == "ARMATURE"]:
    lines.append(f"\n## {rig.name}\n")
    bones = rig.data.bones
    deform = {b.name for b in bones if b.use_deform}
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(
        m.type == "ARMATURE" and m.object == rig for m in o.modifiers)]
    if not meshes:
        say(False, "no mesh with an Armature modifier pointing at this rig"); continue

    # 2a. Deform on bones that are not DEF- (mechanism bones should not deform)
    bad_def = sorted(n for n in deform if not n.startswith("DEF-"))
    say(not bad_def, f"deform on non-DEF bones: {', '.join(bad_def[:12]) or 'none'}"
        + (f" (+{len(bad_def) - 12})" if len(bad_def) > 12 else ""))

    # 3a. L/R partners among DEF bones
    missing = sorted(n for n in deform if other_side(n) and other_side(n) not in bones)
    say(not missing, f"DEF bones without a mirror partner: {', '.join(missing) or 'none'}")

    for me_ob in meshes:
        me = me_ob.data
        gi = {g.index: g.name for g in me_ob.vertex_groups}
        # 2b. groups with no deform bone
        orphans = sorted(n for n in gi.values() if n not in deform)
        say(not orphans, f"{me_ob.name}: vertex groups without a deform bone: {', '.join(orphans[:10]) or 'none'}")
        # 1. weight sums
        off, zero, worst = 0, 0, (0.0, -1, "")
        counts = {}
        for v in me.vertices:
            s, top, topw = 0.0, "", 0.0
            for g in v.groups:
                n = gi.get(g.group)
                if n in deform:
                    s += g.weight
                    if g.weight > 0.001:
                        counts[n] = counts.get(n, 0) + 1
                    if g.weight > topw:
                        top, topw = n, g.weight
            if s == 0.0:
                zero += 1
            elif abs(s - 1.0) > a.tol:
                off += 1
                if abs(s - 1.0) > abs(worst[0] - 1.0):
                    worst = (s, v.index, top)
        n = len(me.vertices)
        say(off == 0, f"{me_ob.name}: {off:,} of {n:,} verts with weight sum off by > {a.tol}"
            + (f" (worst {worst[0]:.2f} at vertex {worst[1]}, near {worst[2]})" if off else ""))
        say(zero == 0, f"{me_ob.name}: {zero:,} verts with no deform weight (they will not move)")
        # 3b. L/R weighted vertex counts
        for name, c in sorted(counts.items()):
            o = other_side(name)
            if o and name.endswith(".L") and o in counts:
                diff = abs(c - counts[o]) / max(c, counts[o])
                if diff > 0.05:
                    say(False, f"{me_ob.name}: {name} {c:,} verts vs {o} {counts[o]:,} ({diff:.0%})")

    # 4. IK constraints: chain length, pole, rest bend
    for pb in rig.pose.bones:
        for c in pb.constraints:
            if c.type != "IK":
                continue
            parent = pb.parent
            bend = None
            if parent is not None:
                v1 = (parent.bone.tail_local - parent.bone.head_local).normalized()
                v2 = (pb.bone.tail_local - pb.bone.head_local).normalized()
                bend = math.degrees(v1.angle(v2))
            ok = c.chain_count == 2 and c.pole_target is not None and (bend is None or bend >= 2.0)
            say(ok, f"IK on {pb.name}: chain {c.chain_count}, pole {'set' if c.pole_target else 'MISSING'}, "
                f"rest bend {bend:.1f} deg" if bend is not None else f"IK on {pb.name}: chain {c.chain_count}")

    # 5. root
    root = bones.get("root")
    tops = [b.name for b in bones if b.parent is None and b.name != "root"]
    say(root is not None and not [t for t in tops if not t.startswith(("MCH-", "ORG-", "DEF-"))],
        f"root bone {'present' if root else 'MISSING'}; unparented controls: {', '.join(t for t in tops if not t.startswith(('MCH-', 'ORG-', 'DEF-'))) or 'none'}")

    # --fix: Deform off on non-DEF bones, normalize weights over deform groups (Auto-Normalize after the fact)
    if a.fix:
        for nme in bad_def:
            bones[nme].use_deform = False
        for me_ob in meshes:
            bpy.context.view_layer.objects.active = me_ob
            for o in bpy.context.view_layer.objects:
                o.select_set(o == me_ob)
            bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
            bpy.ops.object.vertex_group_normalize_all(group_select_mode="BONE_DEFORM", lock_active=False)
            bpy.ops.object.mode_set(mode="OBJECT")

out = bpy.path.abspath(a.out)
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out + "_audit.md", "w") as f:
    f.write(f"# Rig audit: {os.path.basename(bpy.data.filepath)}\n" + "\n".join(lines) + "\n")
if a.fix:
    bpy.ops.wm.save_as_mainfile(filepath=out + "_fixed.blend", copy=True)
print("\n".join(lines))
