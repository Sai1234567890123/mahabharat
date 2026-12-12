"""Checklist scoring for concept rebuilds.

coverage(): renders a tiny object-ID pass (1 sample, flat emission override, no filter) and measures, for every
kit TAG, the fraction of the frame it covers (occlusion included) and where its pixels sit (centroid, bounds).
score(): turns a spec CHECKLIST into pass / fail / visual rows.

Checklist item keys:
  item   what the concept text asks for (plain words)
  src    which research field it comes from (description, camera, lighting, vfx, animation, assets, style)
  tags   kit tags that must be visible ...   min: ... covering at least this fraction of the frame (default 0.002)
  where  optional region the tag centroid must fall in: left/right/top/bottom/center/lower_third/upper_half/foreground
  cam    optional camera facts: {"lens_max": 20, "lens_min": 85, "z_max": 1.0, "pitch_min": 5 (deg up), "pitch_max": -20}
  visual True = judged by eye against the original frame and text; verdict goes in the spec's VISUAL dict
"""
from __future__ import annotations

import math
import os
import tempfile

import bpy
from mathutils import Vector

ID_W, ID_H = 320, 180
LEVELS = (0.0, 0.2, 1.0)          # per channel; 3^3 - 1 = 26 tag colours, decoded by nearest level
PALETTE = [(r, g, b) for r in LEVELS for g in LEVELS for b in LEVELS if (r, g, b) != (0, 0, 0)]


def _id_material():
    m = bpy.data.materials.get("__id_override")
    if m:
        return m
    m = bpy.data.materials.new("__id_override")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(oi.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def is_volume(o):
    for ms in getattr(o, "material_slots", []):
        m = ms.material
        if m and m.node_tree:
            out = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), None)
            if out and out.inputs["Volume"].is_linked and not out.inputs["Surface"].is_linked:
                return True
    return False


def is_see_through(o):
    """soft glows (glow_falloff, alpha cards): a Transparent BSDF anywhere in the surface tree. They render see-through,
    so like volumes they are scored in the second pass and never hide a hero standing inside or behind them."""
    for ms in getattr(o, "material_slots", []):
        m = ms.material
        if m and m.node_tree and any(n.type == "BSDF_TRANSPARENT" for n in m.node_tree.nodes):
            return True
    return False


def coverage():
    """surface tags in one ID pass; volume and see-through glow tags (dust, cloud, fog, halos) in a second pass so
    they don't hide what is behind"""
    sc = bpy.context.scene
    vols = {o for o in sc.objects if "tag" in o.keys() and (is_volume(o) or is_see_through(o))}
    by_index, (w, h) = _id_pass(lambda o: o not in vols)
    if vols:
        vb, _ = _id_pass(lambda o: o in vols)
        vol_idx = {o.pass_index for o in vols}
        for k_, v in vb.items():
            # a tag can hold solids and see-through glows: keep whichever pass covers more (never drop the solids)
            if k_ in vol_idx and v[0] > by_index.get(k_, [0])[0]:
                by_index[k_] = v
    return _summarise(by_index, w, h)


def _id_pass(keep):
    sc = bpy.context.scene
    vl = sc.view_layers[0]
    r = sc.render
    saved = dict(x=r.resolution_x, y=r.resolution_y, pct=r.resolution_percentage, fs=r.use_freestyle,
                 comp=r.use_compositing, vt=sc.view_settings.view_transform, look=sc.view_settings.look,
                 exp=sc.view_settings.exposure, samples=sc.cycles.samples, den=sc.cycles.use_denoising,
                 filt=r.filter_size, world=sc.world, fmt=r.image_settings.file_format, path=r.filepath,
                 adapt=sc.cycles.use_adaptive_sampling, dof=sc.camera.data.dof.use_dof)
    hidden = []
    saved_col = {}
    for o in sc.objects:
        if "tag" in o.keys() and 0 < o.pass_index <= len(PALETTE):
            saved_col[o] = tuple(o.color)
            o.color = (*PALETTE[o.pass_index - 1], 1)
    for o in sc.objects:
        if o.type in ("MESH", "CURVE") and ("tag" not in o.keys() or not keep(o)) and not o.hide_render:
            o.hide_render = True
            hidden.append(o)
    vl.material_override = _id_material()
    # follow the frame's aspect: 9:16 reels get a 180x320 pass (a fixed 320x180 pass only saw their middle band)
    portrait = saved["y"] > saved["x"]
    r.resolution_x, r.resolution_y = (ID_H, ID_W) if portrait else (ID_W, ID_H)
    r.resolution_percentage = 100
    r.use_freestyle = False
    r.use_compositing = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0
    sc.cycles.samples = 1
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    r.filter_size = 0.01
    sc.camera.data.dof.use_dof = False
    sc.world = None
    tmp = os.path.join(tempfile.gettempdir(), f"concept_id_pass_{os.getpid()}.png")   # per build: agents share /tmp
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.filepath = tmp
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        vl.material_override = None
        for o in hidden:
            o.hide_render = False
        for o, c in saved_col.items():
            o.color = c
        r.resolution_x, r.resolution_y, r.resolution_percentage = saved["x"], saved["y"], saved["pct"]
        r.use_freestyle, r.use_compositing = saved["fs"], saved["comp"]
        sc.view_settings.view_transform = saved["vt"]
        sc.view_settings.look = saved["look"]
        sc.view_settings.exposure = saved["exp"]
        sc.cycles.samples, sc.cycles.use_denoising = saved["samples"], saved["den"]
        sc.cycles.use_adaptive_sampling = saved["adapt"]
        r.filter_size = saved["filt"]
        sc.world = saved["world"]
        sc.camera.data.dof.use_dof = saved["dof"]
        r.image_settings.file_format, r.filepath = saved["fmt"], saved["path"]
        r.image_settings.color_mode = "RGB"
        r.image_settings.color_depth = "8"
    import numpy as np
    from PIL import Image
    arr = np.asarray(Image.open(tmp).convert("RGB")).astype(np.int32)
    h, w = arr.shape[:2]
    q = np.zeros(arr.shape, dtype=np.int32)          # nearest of 0 / ~124 (0.2 linear in sRGB) / 255
    q[arr > 62] = 1
    q[arr > 190] = 2
    code = q[..., 0] * 9 + q[..., 1] * 3 + q[..., 2]
    lut = {}
    for i, (r_, g_, b_) in enumerate(PALETTE):
        lut[LEVELS.index(r_) * 9 + LEVELS.index(g_) * 3 + LEVELS.index(b_)] = i + 1
    idx_img = np.vectorize(lambda c: lut.get(int(c), 0))(code)
    by_index = {}
    for j in range(h):
        for i in range(w):
            idx = int(idx_img[j, i])
            if idx <= 0:
                continue
            s = by_index.setdefault(idx, [0, 0.0, 0.0, 1.0, 0.0, 1.0, 0.0])
            x, y = i / (w - 1), j / (h - 1)       # y = 0 top of frame
            s[0] += 1; s[1] += x; s[2] += y
            s[3] = min(s[3], x); s[4] = max(s[4], x); s[5] = min(s[5], y); s[6] = max(s[6], y)
    return by_index, (w, h)


def _summarise(by_index, w, h):
    sc = bpy.context.scene
    import kit
    names = {v: k for k, v in kit.TAGS.items()}
    cov = {}
    for idx, s in by_index.items():
        n = names.get(idx, f"#{idx}")
        cov[n] = dict(frac=round(s[0] / (w * h), 4), cx=round(s[1] / s[0], 3), cy=round(s[2] / s[0], 3),
                      x0=round(s[3], 3), x1=round(s[4], 3), y0=round(s[5], 3), y1=round(s[6], 3))
    for n in kit.TAGS:
        cov.setdefault(n, dict(frac=0.0))
    cam = sc.camera
    fwd = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    cov["_camera"] = dict(lens=round(cam.data.lens, 1), z=round(cam.location.z, 2),
                          pitch=round(math.degrees(math.asin(max(-1, min(1, fwd.z)))), 1),
                          dof=bool(cam.data.dof.use_dof))
    return cov


REGIONS = {
    "left": lambda c: c["cx"] < 0.45, "right": lambda c: c["cx"] > 0.55, "center": lambda c: 0.3 < c["cx"] < 0.7,
    "top": lambda c: c["cy"] < 0.4, "bottom": lambda c: c["cy"] > 0.6, "lower_third": lambda c: c["cy"] > 0.62,
    "upper_half": lambda c: c["cy"] < 0.5, "foreground": lambda c: c["frac"] > 0.06,
    "edges": lambda c: c["x0"] < 0.05 or c["x1"] > 0.95,
}


def score(checklist, cov):
    rows = []
    cam = cov.get("_camera", {})
    for it in checklist:
        row = dict(item=it["item"], src=it.get("src", ""), auto="visual" if it.get("visual") else "pass", why=[])
        for t in it.get("tags", []):
            c = cov.get(t, {"frac": 0.0})
            need = it.get("min", 0.002)
            if c["frac"] < need:
                row["auto"] = "fail"; row["why"].append(f"{t} covers {c['frac']:.3f} < {need}")
            else:
                row["why"].append(f"{t} {c['frac']:.3f}")
                w = it.get("where")
                if w and not REGIONS[w](c):
                    row["auto"] = "fail"; row["why"].append(f"{t} not {w} (cx {c['cx']}, cy {c['cy']})")
        for k, v in it.get("cam", {}).items():
            ok = {"lens_max": cam.get("lens", 0) <= v, "lens_min": cam.get("lens", 0) >= v, "z_max": cam.get("z", 0) <= v,
                  "z_min": cam.get("z", 0) >= v, "pitch_min": cam.get("pitch", 0) >= v, "pitch_max": cam.get("pitch", 0) <= v,
                  "dof": cam.get("dof") == v}[k]
            row["why"].append(f"camera {k}={v} (is {cam})" if not ok else f"camera {k} ok")
            if not ok:
                row["auto"] = "fail"
        row["why"] = "; ".join(row["why"])
        rows.append(row)
    return rows


# ------------------------------------------------------------------------------------------- frame sanity (wave 2 gate)
BACKGROUND_WORDS = ("ground", "sky", "fog", "mist", "dust", "cloud", "haze", "smoke", "floor", "backdrop", "rays",
                    "motes", "stars", "water", "sea", "ocean", "river", "terrain", "mountain", "hills", "grass", "glow")


def frame_sanity(png, cov):
    """reject empty / abstract frames automatically (wave 1 review: empty orange frames, white void floors,
    subjects too small to read). Returns {"ok": bool, "flags": [...], stats}."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(png).convert("RGB")).astype(np.float32) / 255.0
    h = a.shape[0]
    lum = a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722
    mx, mn = a.max(-1), a.min(-1)
    sat = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0)
    flags = []
    if lum.mean() < 0.025:
        flags.append("black frame")
    if lum.mean() > 0.9:
        flags.append("blown-out white frame")
    if lum.std() < 0.045:
        flags.append(f"flat frame: luminance spread {lum.std():.3f} < 0.045")
    low = lum[int(h * 0.62):]
    lowsat = sat[int(h * 0.62):]
    if ((low > 0.85) & (lowsat < 0.12)).mean() > 0.45:
        flags.append("white void floor in the lower third")
    tags = {k: v for k, v in cov.items() if not k.startswith("_")}
    subject = sum(v.get("frac", 0) for k, v in tags.items() if not any(w in k.lower() for w in BACKGROUND_WORDS))
    tagged = sum(v.get("frac", 0) for v in tags.values())
    if subject < 0.02:
        flags.append(f"subject too small: named subjects cover {subject:.3f} of the frame (< 0.02)")
    if tagged < 0.06:
        flags.append(f"mostly untagged/empty frame: tags cover {tagged:.3f}")
    # one flat hue everywhere with little structure = 'abstract orange frame'
    gy, gx = np.gradient(lum)
    edges = float((np.hypot(gx, gy) > 0.04).mean())
    if edges < 0.015 and lum.std() < 0.12:
        flags.append(f"abstract frame: almost no edges ({edges:.3f})")
    return dict(ok=not flags, flags=flags, lum_mean=round(float(lum.mean()), 3), lum_std=round(float(lum.std()), 3),
                edges=round(edges, 3), subject_cover=round(subject, 3), tagged_cover=round(tagged, 3))
