"""Study 150 demo: bring AI hero meshes to passport height at object scale 1 (Blender 5.x, headless).

blender -b -P scale_audit.py -- --cast-root <repo>/studio/cast --files a.glb b.blend ... [--height 1.75] [--fix]
"""
import csv
import os
import re
import sys

import bpy
from mathutils import Matrix

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def many(flag):
    if flag not in a:
        return []
    out = []
    for x in a[a.index(flag) + 1:]:
        if x.startswith("--"):
            break
        out.append(x)
    return out


FILES = many("--files")
CAST = a[a.index("--cast-root") + 1] if "--cast-root" in a else ""
FORCED = float(a[a.index("--height") + 1]) if "--height" in a else None
IGNORE = (a[a.index("--ignore") + 1] if "--ignore" in a else "crown,horn,hair_up,halo,weapon,bow").split(",")
FIX = "--fix" in a
if len(FILES) == 1 and os.path.isdir(FILES[0]):
    d = FILES[0]
    FILES = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith((".glb", ".blend"))]


def passport_height(hero):
    p = os.path.join(CAST, hero, "passport.md")
    if not os.path.exists(p):
        return None
    m = re.search(r"Height\s+(\d{2,3})\s*cm", open(p, encoding="utf-8").read())
    return int(m.group(1)) / 100.0 if m else None


def load(path):
    if path.endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=path)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=path)


def body_extent():
    zs = []
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or any(k in o.name.lower() for k in IGNORE):
            continue
        mw = o.matrix_world
        zs += [(mw @ v.co).z for v in o.data.vertices]
    return (min(zs), max(zs)) if zs else (0.0, 0.0)


def armature_extent():
    arms = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
    if not arms:
        return None
    zs = []
    for r in arms:
        bones = [b for b in r.data.bones if b.name.startswith("DEF-")] or list(r.data.bones)  # Rigify: deform bones only
        for b in bones:
            zs += [(r.matrix_world @ b.head_local).z, (r.matrix_world @ b.tail_local).z]
    return (min(zs), max(zs)) if zs else None


rows = []
for path in FILES:
    hero = os.path.basename(path).split("_")[0].lower()
    load(path)
    lo, hi = body_extent()
    measured = hi - lo
    target = FORCED or passport_height(hero)
    if not measured or not target:
        rows.append([path, hero, f"{measured:.3f}", target or "", "", "no target or empty mesh", "CHECK"])
        continue
    k = target / measured
    # scale every root object about the world origin, then drop the feet to Z = 0
    S = Matrix.Scale(k, 4)
    for o in bpy.context.scene.objects:
        if o.parent is None:
            o.matrix_world = S @ o.matrix_world
    bpy.context.view_layer.update()
    lo2, _ = body_extent()
    for o in bpy.context.scene.objects:
        if o.parent is None:
            o.location.z -= lo2
    bpy.context.view_layer.update()
    # apply scale on everything (armatures too) so Unreal/Unity and Rigify see scale 1
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = next(iter(bpy.context.scene.objects), None)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    arm = armature_extent()
    if arm:
        ah = arm[1] - arm[0]
        # a skeleton stops at the head bone tail, usually 3-8 % under the crown of the head
        ok = 0.88 <= ah / target <= 1.02
        arm_note = f"armature {ah:.3f} m ({ah / target:.0%} of body) {'ok' if ok else 'MISMATCH'}"
    else:
        ok, arm_note = True, "no armature"
    flag = "OK" if abs(k - 1) <= 0.05 and ok else "FIX"
    rows.append([path, hero, f"{measured:.3f}", f"{target:.2f}", f"{k:.4f}", arm_note, flag])
    print(f"[d150] {hero}: {measured:.3f} m -> {target:.2f} m (x{k:.3f}); {arm_note}; {flag}")
    if FIX:
        out = os.path.splitext(path)[0] + "_scaled.blend"
        if os.path.exists(out):
            print("[d150] exists, not overwriting:", out)
        else:
            bpy.ops.wm.save_as_mainfile(filepath=out)

rep = os.path.join(os.path.dirname(os.path.abspath(FILES[0])) if FILES else ".", "scale_report.csv")
with open(rep, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "hero", "measured_m", "target_m", "factor", "armature", "flag"])
    w.writerows(rows)
print("[d150] report ->", rep)
