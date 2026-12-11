"""Export a baked move for Unreal Engine 5.8 (FBX and GLB) and check the files by reading them back.

  python3 export_validator.py move.glb [--fps 24] [--height 1.85]        pure python: parse the GLB and check it
  (in Blender) export_and_validate(rig, action_name, out_dir, fps=24)      export FBX + GLB, re-import, check both

FBX settings chosen for UE 5.8 (Blender 5.3 exporter), and why:
  object_types {ARMATURE, MESH}, use_selection     the hero rig (and its skinned body if selected), nothing else
  use_armature_deform_only = True                  only DEF- bones (+ root, made deforming for the export) reach UE;
                                                   the 400-bone Rigify control set would be useless there
  add_leaf_bones = False                           no _end bones (UE adds none and they break retarget chains)
  global_scale 1.0, apply_unit_scale True,
  apply_scale_options FBX_SCALE_ALL                metres in Blender become UE centimetres with scale 1 on the root,
                                                   so a 1.85 m hero imports 185 cm tall (no 100x root scale)
  axis_forward -Z, axis_up Y (Blender defaults)    with UE's "Convert Scene" on, a hero facing -Y in Blender faces
                                                   +Y in UE, like the UE5 mannequin
  primary_bone_axis Y, secondary X                 Blender's own bone axes, unchanged
  armature_nodetype NULL                           the armature object becomes UE's root; it is renamed "Armature"
                                                   during export so UE does not add an extra root bone
  bake_anim True, all bones, force start/end keys, simplify 0, step 1
                                                   every frame is written as baked (DEF bones follow the controls)
  bake_anim_use_nla_strips False, use_all_actions False
                                                   only the active action: one move per file, named after the action
GLB (glTF 2.0) is written alongside (export_def_bones, single action, sampled every frame) for UE's Interchange
glTF importer and for quick checks in a browser.

In UE 5.8 import the FBX with: Skeletal Mesh on (or an existing hero skeleton), Import Animations on, Convert Scene
on, Import Uniform Scale 1.0, Animation Length "Exported Time", Frame rate: use the file's (24) or set the project's.
Check once by eye that the hero stands 185 cm tall and faces +Y; the checks below cover the rest.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import struct
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

FBX_SETTINGS = dict(use_selection=True, object_types={"ARMATURE", "MESH"}, use_armature_deform_only=True,
                    add_leaf_bones=False, global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                    axis_forward="-Z", axis_up="Y", primary_bone_axis="Y", secondary_bone_axis="X",
                    armature_nodetype="NULL", bake_anim=True, bake_anim_use_all_bones=True,
                    bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False,
                    bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0,
                    use_mesh_modifiers=False, mesh_smooth_type="FACE", embed_textures=False)
GLB_SETTINGS = dict(export_format="GLB", use_selection=True, export_animations=True, export_def_bones=True,
                    export_force_sampling=True, export_anim_single_armature=True, export_animation_mode="ACTIVE_ACTIONS",
                    export_yup=True, export_apply=False, export_skins=True, export_frame_step=1,
                    export_anim_slide_to_zero=False, export_optimize_animation_size=False)

# ============================================================================================================================
# pure python: GLB reader and checks
# ============================================================================================================================
COMP = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}


def read_glb(path):
    """(json dict, bin bytes) of a .glb file (glTF 2.0 binary container)"""
    data = pathlib.Path(path).read_bytes()
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF":
        raise ValueError(f"{path}: not a GLB file")
    if version != 2:
        raise ValueError(f"{path}: glTF version {version}, want 2")
    off, js, bin_ = 12, None, b""
    while off < min(length, len(data)):
        clen, ctype = struct.unpack_from("<II", data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:        # JSON
            js = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:      # BIN
            bin_ = chunk
        off += 8 + clen
    if js is None:
        raise ValueError(f"{path}: no JSON chunk")
    return js, bin_


def accessor(js, bin_, i):
    """numpy array (count, ncomp) for accessor i (float or normalised ints read as stored)"""
    a = js["accessors"][i]
    fmt, size = COMP[a["componentType"]]
    n = NCOMP[a["type"]]
    count = a["count"]
    if "bufferView" not in a:
        return np.zeros((count, n))
    bv = js["bufferViews"][a["bufferView"]]
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", size * n)
    dt = np.dtype("<" + fmt)
    if stride == size * n:
        arr = np.frombuffer(bin_, dtype=dt, count=count * n, offset=start).reshape(count, n)
    else:
        arr = np.stack([np.frombuffer(bin_, dtype=dt, count=n, offset=start + k * stride) for k in range(count)])
    return arr.astype(float)


def _trs(node):
    if "matrix" in node:
        return np.array(node["matrix"], float).reshape(4, 4).T
    t = np.array(node.get("translation", [0, 0, 0]), float)
    x, y, z, w = node.get("rotation", [0, 0, 0, 1])
    s = np.array(node.get("scale", [1, 1, 1]), float)
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    M = np.eye(4); M[:3, :3] = R * s[None]; M[:3, 3] = t
    return M


def node_world(js):
    """world matrices of every node at rest (glTF: Y up, metres)"""
    nodes = js.get("nodes", [])
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get("children", []):
            parent[c] = i
    out = {}

    def w(i):
        if i not in out:
            out[i] = (w(parent[i]) @ _trs(nodes[i])) if i in parent else _trs(nodes[i])
        return out[i]
    for i in range(len(nodes)):
        w(i)
    return out


def inspect_glb(path):
    """facts about a GLB: joints, animations (duration, keys, fps estimate), NaNs, rest height, root travel"""
    js, bin_ = read_glb(path)
    nodes = js.get("nodes", [])
    names = [n.get("name", f"node{i}") for i, n in enumerate(nodes)]
    skins = js.get("skins", [])
    joints = [names[j] for j in skins[0]["joints"]] if skins else []
    W = node_world(js)
    jidx = skins[0]["joints"] if skins else list(range(len(nodes)))
    ys = [W[j][1, 3] for j in jidx]
    joint_span = float(max(ys) - min(ys)) if ys else 0.0
    mesh_h = None                                   # rest-pose mesh bounds (accessor min/max), glTF Y up
    for i, n in enumerate(nodes):
        if "mesh" in n:
            for prim in js["meshes"][n["mesh"]]["primitives"]:
                acc = js["accessors"][prim["attributes"]["POSITION"]]
                if "min" in acc and "max" in acc:
                    M = W[i]
                    lo, hi = np.array(acc["min"]), np.array(acc["max"])
                    corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
                    yw = (corners @ M[:3, :3].T + M[:3, 3])[:, 1]
                    mesh_h = max(mesh_h or 0.0, float(yw.max() - min(yw.min(), 0.0)))
    height = mesh_h if mesh_h is not None else joint_span
    anims = []
    for a in js.get("animations", []):
        times, nan_keys, travel = [], 0, {}
        for ch in a["channels"]:
            smp = a["samplers"][ch["sampler"]]
            t = accessor(js, bin_, smp["input"])[:, 0]
            v = accessor(js, bin_, smp["output"])
            times.append(t)
            nan_keys += int((~np.isfinite(v)).sum())
            tgt = ch["target"]
            if tgt.get("path") == "translation" and "node" in tgt:
                vv = v[np.isfinite(v).all(1)]
                if len(vv):
                    horiz = vv[:, [0, 2]]                                  # glTF Y up: X and Z are the ground plane
                    travel[names[tgt["node"]]] = float(np.linalg.norm(horiz.max(0) - horiz.min(0)))
        allt = np.concatenate(times) if times else np.zeros(1)
        n_keys = max((len(t) for t in times), default=0)
        dur = float(allt.max() - allt.min()) if len(allt) else 0.0
        anims.append({"name": a.get("name", ""), "channels": len(a["channels"]), "duration_s": round(dur, 5),
                      "keys": n_keys, "fps_estimate": round((n_keys - 1) / dur, 3) if dur > 0 else None,
                      "nan_values": nan_keys, "translation_travel_m": travel,
                      "targets": sorted({names[c["target"]["node"]] for c in a["channels"] if "node" in c["target"]})})
    return {"file": str(path), "nodes": len(nodes), "joints": joints, "joint_count": len(joints), "height_m": round(height, 4),
            "height_from": "mesh" if mesh_h is not None else "joint heads", "joint_span_m": round(joint_span, 4),
            "animations": anims, "generator": js.get("asset", {}).get("generator", "")}


def check_glb(path, fps=24, height=1.85, height_tol=0.15, expect_joints=None, frames=None, root=None, root_travel=None,
              joint_span=None, forbid_prefixes=()):
    """pass/fail checks on a GLB export. Height is measured on the skinned mesh when the file has one; an armature-only
    file has no top of the head, so then the span of the joint heads is compared with joint_span (from Blender) when
    given. Returns (ok, list of check dicts, facts)."""
    f = inspect_glb(path)
    if f["height_from"] != "mesh" and joint_span is not None:
        height = joint_span
    checks = []
    def add(id_, ok, value, want):
        checks.append({"id": id_, "passed": bool(ok), "value": value, "want": want})
    add("has_skin_joints", f["joint_count"] > 0, f["joint_count"], "> 0")
    if expect_joints is not None:
        missing = sorted(set(expect_joints) - set(f["joints"]))
        add("joint_names", not missing, missing[:10], "all expected joints present")
    if forbid_prefixes:
        bad = [j for j in f["joints"] if j.startswith(tuple(forbid_prefixes))]
        add("deform_only", not bad, bad[:8], f"no {'/'.join(forbid_prefixes)} joints")
    add("height", abs(f["height_m"] - height) <= height_tol, f["height_m"], f"{height} +- {height_tol} m")
    add("one_animation", len(f["animations"]) >= 1, len(f["animations"]), ">= 1")
    if f["animations"]:
        a = f["animations"][0]
        add("no_nan_keys", a["nan_values"] == 0, a["nan_values"], 0)
        if a["fps_estimate"]:
            add("fps", abs(a["fps_estimate"] - fps) < 0.5, a["fps_estimate"], fps)
        if frames is not None:
            add("frame_count", a["keys"] == frames, a["keys"], frames)
        if root is not None and root_travel is not None:
            tr = a["translation_travel_m"].get(root, 0.0)
            add("root_motion", tr >= root_travel * 0.8 - 0.01, round(tr, 4), f">= {root_travel * 0.8:.3f} m")
    return all(c["passed"] for c in checks), checks, f


# ============================================================================================================================
# Blender: export, re-import, check
# ============================================================================================================================
def _filter_props(op, kw):
    """keep only the keyword arguments this Blender's exporter knows (option names move between versions)"""
    known = set(op.get_rna_type().properties.keys())
    return {k: v for k, v in kw.items() if k in known}, sorted(set(kw) - known)


def export_fbx_glb(rig, action_name, out_dir, stem=None, fps=24, extra_objects=()):
    """export the rig with one action to <stem>.fbx and <stem>.glb (UE 5.8 settings above). Returns paths + notes."""
    import bpy
    out = pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    stem = stem or action_name
    sc = bpy.context.scene
    sc.render.fps = int(fps); sc.render.fps_base = 1.0
    act = bpy.data.actions[action_name]
    rig.animation_data_create(); rig.animation_data.action = act
    fr = [int(round(x)) for x in act.frame_range]
    sc.frame_start, sc.frame_end = fr
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    rig.select_set(True)
    for o in extra_objects:
        o.select_set(True)
    for o in rig.children:
        if o.type == "MESH":
            o.select_set(True)
    bpy.context.view_layer.objects.active = rig
    # the root bone carries root motion in UE: it must be exported, so it deforms during the export
    restore = []
    if "root" in rig.data.bones and not rig.data.bones["root"].use_deform:
        rig.data.bones["root"].use_deform = True; restore.append("root")
    old_name, old_scene = rig.name, sc.name
    rig.name = "Armature"
    sc.name = stem                            # the FBX take (UE's animation name) is "Armature|<scene name>"
    # deform bones plus the non-deform parents the FBX exporter keeps to hold the hierarchy together (on a Rigify rig
    # a few MCH-/ORG- bones: harmless in UE, but a clean game skeleton would re-parent DEF bones to each other)
    keep = set()
    for b in rig.data.bones:
        if b.use_deform:
            p = b
            while p is not None:
                keep.add(p.name); p = p.parent
    exported_bones = sorted(keep)
    zs = [(rig.matrix_world @ rig.data.bones[n].head_local).z for n in keep]
    joint_span = float(max(zs) - min(zs)) if zs else 0.0
    connected = sorted(n for n in keep if rig.data.bones[n].use_connect and rig.data.bones[n].parent is not None
                       and rig.data.bones[n].parent.name in keep)
    seg_sum = _segment_sum({n: rig.matrix_world @ rig.data.bones[n].head_local for n in keep},
                           {n: rig.data.bones[n].parent.name for n in keep if rig.data.bones[n].parent}, only=set(connected))
    notes = {}
    try:
        kw, dropped = _filter_props(bpy.ops.export_scene.fbx, FBX_SETTINGS)
        notes["fbx_options_unknown"] = dropped
        fbx = out / f"{stem}.fbx"
        bpy.ops.export_scene.fbx(filepath=str(fbx), **kw)
        kw, dropped = _filter_props(bpy.ops.export_scene.gltf, GLB_SETTINGS)
        notes["glb_options_unknown"] = dropped
        glb = out / f"{stem}.glb"
        bpy.ops.export_scene.gltf(filepath=str(glb), **kw)
    finally:
        rig.name = old_name
        sc.name = old_scene
        for n in restore:
            rig.data.bones[n].use_deform = False
    notes["non_deform_parents"] = sorted(n for n in keep if not rig.data.bones[n].use_deform and n not in restore)
    return {"fbx": str(fbx), "glb": str(glb), "frame_range": fr, "bones": exported_bones, "notes": notes,
            "connected_bones": connected,
            "joint_span_m": round(joint_span, 4), "segment_sum_m": round(seg_sum, 5),
            "deform_bones": sorted(b.name for b in rig.data.bones if b.use_deform or b.name in restore)}


def _segment_sum(heads, parent, only=None):
    """sum of parent-to-child joint distances: the skeleton's size, the same in any pose (FBX re-imports take the
    exported frame's pose as their rest pose, so spans of joint positions cannot be compared). `only`: the children
    to count, the bones connected to their parent in the source rig; an unconnected child (the hips under the root
    with root motion, Rigify's MCH/ORG helpers) can move against its parent, so its distance is no size."""
    return float(sum((heads[c] - heads[p]).length for c, p in parent.items()
                     if p in heads and (only is None or c in only)))


def _action_fcurves(act):
    try:
        from bpy_extras import anim_utils
        out = []
        for slot in act.slots:
            cb = anim_utils.action_get_channelbag_for_slot(act, slot)
            if cb is not None:
                out += list(cb.fcurves)
        if out:
            return out
    except Exception:
        pass
    return list(getattr(act, "fcurves", []))


def check_fbx_in_blender(path, fps=24, height=1.85, height_tol=0.15, expect_bones=None, frame_range=None,
                         root_bone="root", root_travel=None, segment_sum=None, connected=None, forbid_prefixes=()):
    """import the FBX into an empty scene (fps set first) and check bones, frames, scale, NaNs and root motion.
    Leaves the current file untouched: the check runs in a temporary scene that is deleted afterwards."""
    import bpy
    keep = bpy.context.window.scene if bpy.context.window else bpy.context.scene
    tmp = bpy.data.scenes.new("fbx_check")
    tmp.render.fps = int(fps); tmp.render.fps_base = 1.0
    if bpy.context.window:
        bpy.context.window.scene = tmp
    before_objs = set(bpy.data.objects); before_acts = set(bpy.data.actions)
    checks = []
    def add(id_, ok, value, want):
        checks.append({"id": id_, "passed": bool(ok), "value": value, "want": want})
    facts = {}
    try:
        with bpy.context.temp_override(scene=tmp) if not bpy.context.window else _null():
            bpy.ops.import_scene.fbx(filepath=str(path), use_anim=True, ignore_leaf_bones=False,
                                     automatic_bone_orientation=False)
        new = [o for o in bpy.data.objects if o not in before_objs]
        arms = [o for o in new if o.type == "ARMATURE"]
        add("one_armature", len(arms) == 1, len(arms), 1)
        if arms:
            arm = arms[0]
            names = sorted(b.name for b in arm.data.bones)
            facts["bone_count"] = len(names)
            add("no_leaf_bones", not any(n.endswith("_end") for n in names), [n for n in names if n.endswith("_end")][:5], "none")
            if expect_bones is not None:
                add("bone_names", set(names) == set(expect_bones),
                    {"missing": sorted(set(expect_bones) - set(names))[:8], "extra": sorted(set(names) - set(expect_bones))[:8]},
                    "same as exported")
            # FBX keeps joint positions, not bone tails: compare the span of the bone heads with the exported one
            # (a unit mistake shows up as 100x), and the hero's height on the skinned mesh when one came along
            seg = _segment_sum({b.name: arm.matrix_world @ b.head_local for b in arm.data.bones},
                               {b.name: b.parent.name for b in arm.data.bones if b.parent},
                               only=set(connected) if connected is not None else None)
            if forbid_prefixes:
                bad_names = [n for n in names if n.startswith(tuple(forbid_prefixes))]
                add("deform_only", not bad_names, bad_names[:8], f"no {'/'.join(forbid_prefixes)} bones")
            facts["segment_sum_m"] = round(seg, 5)
            if segment_sum:
                add("scale", abs(seg / segment_sum - 1) < 0.01, round(seg, 4), f"{segment_sum:.4f} m +- 1 %")
            meshes = [o for o in new if o.type == "MESH"]
            if meshes:
                zz = [(o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices]
                h = max(zz) - min(0.0, min(zz))
                facts["height_m"] = round(h, 4)
                add("height", abs(h - height) <= height_tol, round(h, 4), f"{height} +- {height_tol} m")
            add("object_scale", all(abs(s - 1) < 1e-3 for s in arm.matrix_world.to_scale()),
                [round(s, 4) for s in arm.matrix_world.to_scale()], "1,1,1")
            act = arm.animation_data.action if arm.animation_data else None
            add("has_action", act is not None, act.name if act else None, "an action")
            if act is not None:
                fr = [int(round(x)) for x in act.frame_range]
                facts["frame_range"] = fr
                if frame_range is not None:
                    # Blender's FBX round trip can land one frame late; the length is what UE uses
                    n_in, n_out = fr[1] - fr[0], frame_range[1] - frame_range[0]
                    facts["frame_offset"] = fr[0] - frame_range[0]
                    add("frame_count", n_in == n_out and abs(fr[0] - frame_range[0]) <= 1, fr, list(frame_range))
                bad = 0
                for fc in _action_fcurves(act):
                    co = np.empty(len(fc.keyframe_points) * 2); fc.keyframe_points.foreach_get("co", co)
                    bad += int((~np.isfinite(co)).sum())
                add("no_nan_keys", bad == 0, bad, 0)
                if root_travel is not None and root_bone in arm.pose.bones:
                    pts = []
                    for f in range(fr[0], fr[1] + 1, max(1, (fr[1] - fr[0]) // 40)):
                        tmp.frame_set(f)
                        pts.append(list((arm.matrix_world @ arm.pose.bones[root_bone].head)[:2]))
                    pts = np.array(pts)
                    tr = float(np.linalg.norm(pts.max(0) - pts.min(0))) if len(pts) else 0.0
                    facts["root_travel_m"] = round(tr, 4)
                    add("root_motion", tr >= root_travel * 0.8 - 0.01, round(tr, 4), f">= {root_travel * 0.8:.3f} m")
        add("file_fps", tmp.render.fps == int(fps), tmp.render.fps, int(fps))   # the importer sets the file's fps
    finally:
        for o in [o for o in bpy.data.objects if o not in before_objs]:
            bpy.data.objects.remove(o, do_unlink=True)
        for a in [a for a in bpy.data.actions if a not in before_acts]:
            bpy.data.actions.remove(a)
        if bpy.context.window:
            bpy.context.window.scene = keep
        bpy.data.scenes.remove(tmp)
    return all(c["passed"] for c in checks), checks, facts


class _null:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


# ============================================================================================================================
# deform-only skeleton: DEF- bones (and the root) re-parented to each other, baked from the Rigify rig
# ============================================================================================================================
DEFORM_FORBID = ("MCH-", "ORG-")


def make_deform_copy(rig, name=None, root_bone="root"):
    """a new armature object with only the deform bones of `rig` (+ the root, for root motion), each parented to its
    nearest kept ancestor, same rest matrices, no constraints, every bone deforming. Skinned child meshes of `rig` are
    duplicated (same mesh data) and bound to the copy. Returns the copy; remove it with remove_deform_copy()."""
    import bpy
    keep = [b for b in rig.data.bones if b.use_deform or b.name == root_bone]
    names = {b.name for b in keep}
    arm = bpy.data.armatures.new((name or rig.name) + "_DEF")
    cp = bpy.data.objects.new(name or (rig.name + "_DEF"), arm)
    bpy.context.scene.collection.objects.link(cp)
    cp.matrix_world = rig.matrix_world.copy()
    prev_active = bpy.context.view_layer.objects.active
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = cp
    cp.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for b in keep:
        eb = arm.edit_bones.new(b.name)
        eb.head = (0.0, 0.0, 0.0); eb.tail = (0.0, max(b.length, 1e-3), 0.0)
        eb.matrix = b.matrix_local.copy()
    for b in keep:
        p = b.parent
        while p is not None and p.name not in names:
            p = p.parent
        if p is not None:
            arm.edit_bones[b.name].parent = arm.edit_bones[p.name]
            # connected where the rig's bone is connected to this same parent (its head sits on the parent's tail)
            arm.edit_bones[b.name].use_connect = bool(b.use_connect and b.parent is not None and b.parent.name == p.name)
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in arm.bones:
        b.use_deform = True
    for pb in cp.pose.bones:
        pb.rotation_mode = "QUATERNION"
    for o in list(rig.children):
        if o.type == "MESH":
            m = o.copy()
            bpy.context.scene.collection.objects.link(m)
            m.parent = cp; m.matrix_parent_inverse = o.matrix_parent_inverse.copy()
            for md in m.modifiers:
                if md.type == "ARMATURE":
                    md.object = cp
    bpy.context.view_layer.objects.active = prev_active
    bpy.context.view_layer.update()
    return cp


def remove_deform_copy(cp):
    import bpy
    for o in list(cp.children):
        bpy.data.objects.remove(o, do_unlink=True)
    arm = cp.data
    act = cp.animation_data.action if cp.animation_data else None
    bpy.data.objects.remove(cp, do_unlink=True)
    if arm.users == 0:
        bpy.data.armatures.remove(arm)
    if act is not None and act.users == 0:
        bpy.data.actions.remove(act)


def bake_deform_copy(rig, cp, action_name, out_action=None):
    """bake rig's action (all constraints and Rigify drivers evaluated, frame by frame) onto the deform copy: each
    copy bone gets the armature-space matrix its namesake has in the evaluated rig. Local matrices are solved
    directly (basis = (rest_p^-1 rest_b)^-1 pose_p^-1 pose_b), so no scene update is needed per bone. Returns the new
    action and the worst position error of the copy's bone heads against the rig's (m), checked on every frame."""
    import bpy
    from mathutils import Quaternion
    sc = bpy.context.scene
    act = bpy.data.actions[action_name]
    rig.animation_data_create(); rig.animation_data.action = act
    f0, f1 = [int(round(x)) for x in act.frame_range]
    bones = list(cp.data.bones)
    order = sorted(bones, key=lambda b: len(b.parent_recursive))
    rest = {b.name: b.matrix_local.copy() for b in bones}
    rel_inv = {b.name: (rest[b.parent.name].inverted() @ rest[b.name]).inverted() if b.parent else rest[b.name].inverted()
               for b in bones}
    name = out_action or (action_name + ".deform")
    if name in bpy.data.actions:
        bpy.data.actions.remove(bpy.data.actions[name])
    out = bpy.data.actions.new(name)
    cp.animation_data_create(); cp.animation_data.action = out
    prev_q = {}
    frames = list(range(f0, f1 + 1))
    for f in frames:
        sc.frame_set(f)
        P = {b.name: rig.pose.bones[b.name].matrix.copy() for b in bones}
        for b in order:
            basis = rel_inv[b.name] @ (P[b.parent.name].inverted() @ P[b.name] if b.parent else P[b.name])
            pb = cp.pose.bones[b.name]
            loc, q, scl = basis.decompose()
            if b.name in prev_q and prev_q[b.name].dot(q) < 0:
                q = Quaternion((-q.w, -q.x, -q.y, -q.z))
            prev_q[b.name] = q
            pb.location = loc; pb.rotation_quaternion = q; pb.scale = scl
            pb.keyframe_insert("location", frame=f); pb.keyframe_insert("rotation_quaternion", frame=f)
            pb.keyframe_insert("scale", frame=f)
    worst = 0.0
    for f in frames[:: max(1, len(frames) // 12)] + [frames[-1]]:
        sc.frame_set(f)
        for b in bones:
            worst = max(worst, ((cp.matrix_world @ cp.pose.bones[b.name].head) -
                                (rig.matrix_world @ rig.pose.bones[b.name].head)).length)
    return out, round(worst, 6)


def export_and_validate(rig, action_name, out_dir, fps=24, height=1.85, height_tol=0.15, root_travel=None,
                        root_bone="root", deform_only=False):
    """export FBX + GLB and check both. Returns a report dict (also written to <out>/<action>.export_check.json).
    deform_only: export a copy of the rig with only its DEF- bones (and the root) re-parented to each other and baked
    from the rig (make_deform_copy / bake_deform_copy): the clean game skeleton for UE, checked for no MCH-/ORG-."""
    forbid_prefixes = DEFORM_FORBID if deform_only else ()
    if deform_only:
        cp = make_deform_copy(rig, root_bone=root_bone)
        try:
            dact, err = bake_deform_copy(rig, cp, action_name)
            rep = _export_and_check(cp, dact.name, out_dir, fps, height, height_tol, root_travel, root_bone,
                                    forbid_prefixes, stem=action_name)
            rep["deform_only"] = {"bones": len(cp.data.bones), "head_error_m_max": err,
                                  "source_bones": len(rig.data.bones)}
        finally:
            if rig.animation_data:
                rig.animation_data.action = bpy_action(action_name)
            remove_deform_copy(cp)
        pathlib.Path(out_dir, f"{action_name}.export_check.json").write_text(json.dumps(rep, indent=1, default=str))
        return rep
    return _export_and_check(rig, action_name, out_dir, fps, height, height_tol, root_travel, root_bone, (),
                             stem=action_name)


def bpy_action(name):
    import bpy
    return bpy.data.actions.get(name)


def _export_and_check(rig, action_name, out_dir, fps, height, height_tol, root_travel, root_bone, forbid_prefixes,
                      stem=None):
    ex = export_fbx_glb(rig, action_name, out_dir, fps=fps, stem=stem)
    n = ex["frame_range"][1] - ex["frame_range"][0] + 1
    ok_f, ch_f, facts_f = check_fbx_in_blender(ex["fbx"], fps=fps, height=height, height_tol=height_tol,
                                               expect_bones=ex["bones"], frame_range=ex["frame_range"],
                                               root_bone=root_bone, root_travel=root_travel,
                                               segment_sum=ex["segment_sum_m"], connected=ex["connected_bones"],
                                               forbid_prefixes=forbid_prefixes)
    ok_g, ch_g, facts_g = check_glb(ex["glb"], fps=fps, height=height, height_tol=height_tol,
                                    expect_joints=ex["deform_bones"], frames=n,
                                    root=root_bone, root_travel=root_travel, joint_span=ex["joint_span_m"],
                                    forbid_prefixes=forbid_prefixes)
    rep = {"action": stem or action_name, "export": ex, "fbx": {"passed": ok_f, "checks": ch_f, "facts": facts_f},
           "glb": {"passed": ok_g, "checks": ch_g, "facts": {k: v for k, v in facts_g.items() if k != "joints"}},
           "passed": ok_f and ok_g}
    pathlib.Path(out_dir, f"{stem or action_name}.export_check.json").write_text(json.dumps(rep, indent=1, default=str))
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description="check a GLB export of a captured move (pure python)")
    ap.add_argument("glb")
    ap.add_argument("--fps", type=float, default=24)
    ap.add_argument("--height", type=float, default=1.85)
    ap.add_argument("--tol", type=float, default=0.15)
    a = ap.parse_args(argv)
    ok, checks, facts = check_glb(a.glb, fps=a.fps, height=a.height, height_tol=a.tol)
    print(json.dumps({"passed": ok, "checks": checks, "facts": {k: v for k, v in facts.items() if k != "joints"}}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
