"""Blender 5.x compositor compatibility shim for the study demos.

Blender 5 moved many compositor node settings from node properties to input sockets (glare type, blur size,
colour-balance lift/gamma/gain ...). The demos were written against the property names. Run this first:
    blender -b scene.blend -P _common/b53_compat.py -P <demo>.py -- ...
It adds the old property names back as Python properties that read and write the matching sockets, so
`glare.glare_type = "FOG_GLOW"` or `blur.size_x = 6` keep working. Nothing changes on Blender 4.x.
"""
import bpy


def _norm(s):
    return "".join(ch for ch in str(s).upper() if ch.isalnum())


def _sock(node, key):
    for s in node.inputs:
        if s.identifier == key:
            return s
    return node.inputs.get(key)


def _set_sock(s, v):
    try:
        s.default_value = v
        return
    except (TypeError, ValueError) as e:
        msg = str(e)
    if "not found in (" in msg and isinstance(v, str):   # menu socket: "FOG_GLOW" -> "Fog Glow"
        import ast
        opts = ast.literal_eval(msg[msg.index("not found in (") + 13:].strip())
        want = _norm(v)
        for o in opts:
            if _norm(o) == want:
                s.default_value = o
                return
    try:                                        # int socket given a float, etc.
        s.default_value = type(s.default_value)(v)
        return
    except Exception:
        pass
    if hasattr(s.default_value, "__len__") and hasattr(v, "__len__") and len(v) != len(s.default_value):
        n = len(s.default_value); s.default_value = (list(v) + [1.0] * n)[:n]   # RGB given to an RGBA socket
        return
    if hasattr(s.default_value, "__len__") and not hasattr(v, "__len__"):
        s.default_value = [v] * len(s.default_value)
        return
    raise TypeError(f"cannot set {s.name} to {v!r}")


def alias(cls_name, attr, key, index=None, ignore=False):
    cls = getattr(bpy.types, cls_name, None)
    if cls is None or attr in cls.bl_rna.properties:
        return                                  # Blender 4.x, or the property still exists

    def get(self):
        s = _sock(self, key)
        if s is None:
            return None
        v = s.default_value
        return v[index] if index is not None else v

    def set_(self, v):
        s = _sock(self, key)
        if s is None:
            if ignore:
                return
            raise AttributeError(f"{cls_name}.{attr}: no socket {key}")
        if index is not None:
            cur = list(s.default_value)
            cur[index] = v
            s.default_value = cur
        else:
            _set_sock(s, v)

    setattr(cls, attr, property(get, set_))


def _noop(cls_name, attr):
    cls = getattr(bpy.types, cls_name, None)
    if cls is not None and attr not in cls.bl_rna.properties:
        setattr(cls, attr, property(lambda self: None, lambda self, v: None))


T = [
    ("CompositorNodeGlare", "glare_type", "Type"), ("CompositorNodeGlare", "quality", "Quality"),
    ("CompositorNodeGlare", "threshold", "Threshold"), ("CompositorNodeGlare", "size", "Size"),
    ("CompositorNodeGlare", "streaks", "Streaks"), ("CompositorNodeGlare", "angle_offset", "Streaks Angle"),
    ("CompositorNodeGlare", "fade", "Fade"), ("CompositorNodeGlare", "iterations", "Iterations"),
    ("CompositorNodeGlare", "color_modulation", "Color Modulation"),
    ("CompositorNodeBlur", "filter_type", "Type"), ("CompositorNodeBlur", "use_extended_bounds", "Extend Bounds"),
    ("CompositorNodeColorBalance", "correction_method", "Type"),
    ("CompositorNodeColorBalance", "lift", "Color Lift"), ("CompositorNodeColorBalance", "gamma", "Color Gamma"),
    ("CompositorNodeColorBalance", "gain", "Color Gain"), ("CompositorNodeColorBalance", "offset", "Color Offset"),
    ("CompositorNodeColorBalance", "power", "Color Power"), ("CompositorNodeColorBalance", "slope", "Color Slope"),
    ("CompositorNodeScale", "space", "Type"),
    ("CompositorNodeLensdist", "use_fit", "Fit"), ("CompositorNodeLensdist", "use_jitter", "Jitter"),
    ("CompositorNodeDefocus", "f_stop", "F-Stop"),
    ("CompositorNodeAlphaOver", "use_premultiply", "Straight Alpha"),
    ("CompositorNodeTranslate", "wrap_axis", "Wrapping"),
    ("CompositorNodeFilter", "filter_type", "Type"),
    ("CompositorNodeDenoise", "prefilter", "Prefilter"), ("CompositorNodeDenoise", "use_hdr", "HDR"),
    ("CompositorNodeKuwahara", "variation", "Type"),
]
for c, a, k in T:
    alias(c, a, k, ignore=True)
alias("CompositorNodeBlur", "size_x", "Size", 0, ignore=True)
alias("CompositorNodeBlur", "size_y", "Size", 1, ignore=True)
for c, a in (("CompositorNodeGlare", "mix"), ("CompositorNodeBlur", "use_relative"), ("CompositorNodeBlur", "factor"),
             ("CompositorNodeBlur", "use_gamma_correction"), ("CompositorNodeCrop", "relative"), ("CompositorNodeCrop", "use_crop_size")):
    _noop(c, a)
# Crop: rel_min_x etc. are gone (Crop now takes X/Y/Width/Height in pixels); map the relative box onto them
_crop = getattr(bpy.types, "CompositorNodeCrop", None)
if _crop is not None and "rel_min_x" not in _crop.bl_rna.properties:
    def _crop_prop(which):
        def set_(self, v):
            box = self.get("_relbox", [0.0, 1.0, 0.0, 1.0])
            box = list(box); box["min_x max_x min_y max_y".split().index(which)] = float(v); self["_relbox"] = box
            sc = bpy.context.scene; W = sc.render.resolution_x * sc.render.resolution_percentage // 100
            H = sc.render.resolution_y * sc.render.resolution_percentage // 100
            vals = {"X": int(box[0] * W), "Y": int(box[2] * H), "Width": int((box[1] - box[0]) * W), "Height": int((box[3] - box[2]) * H)}
            for k, val in vals.items():
                s = self.inputs.get(k)
                if s is not None:
                    s.default_value = val
        return property(lambda self: self.get("_relbox", [0.0, 1.0, 0.0, 1.0])["min_x max_x min_y max_y".split().index(which)], set_)
    for w in ("min_x", "max_x", "min_y", "max_y"):
        setattr(_crop, "rel_" + w, _crop_prop(w))
print("[b53_compat] compositor property aliases installed")
# File Output node: base_path became directory (+ file_name) in Blender 5
_fo = getattr(bpy.types, "CompositorNodeOutputFile", None)
if _fo is not None and "base_path" not in _fo.bl_rna.properties and "directory" in _fo.bl_rna.properties:
    _fo.base_path = property(lambda self: self.directory, lambda self, v: setattr(self, "directory", v))
# Layered actions (Blender 4.4+/5): action.fcurves is gone; give back the first slot's channelbag F-curves
if "fcurves" not in bpy.types.Action.bl_rna.properties:
    def _action_fcurves(self):
        from bpy_extras import anim_utils
        slot = self.slots[0] if len(self.slots) else self.slots.new("OBJECT", "Legacy")
        return anim_utils.action_ensure_channelbag_for_slot(self, slot).fcurves
    bpy.types.Action.fcurves = property(_action_fcurves)
# Sequencer: sequences / sequences_all became strips / strips_all
_se = getattr(bpy.types, "SequenceEditor", None)
if _se is not None and "sequences" not in _se.bl_rna.properties and "strips" in _se.bl_rna.properties:
    _se.sequences = property(lambda self: self.strips)
    _se.sequences_all = property(lambda self: self.strips_all)
