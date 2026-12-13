#!/usr/bin/env python3
"""Concept sheet layout for the cast and props (v1).

build_character_sheet(tag) -> path of W/sheets/characters/<tag>.jpg (2400x1500)
build_prop_sheet(prop_id)   -> path of W/sheets/props/<id>.jpg      (2000x1200)

Every sheet is composed as one SVG (units = px) and rasterised with cairosvg, then saved as JPEG with Pillow.
Figures come from tools/figure.py and props from tools/props.py; if either module is missing or fails to import,
a plain silhouette stub is used so the layout can still be checked (the sheet then says "stub art").
"""
import copy, functools, importlib, io, json, math, os, pathlib, sys
from xml.sax.saxutils import escape

import cairosvg
from PIL import Image, ImageFont

W = pathlib.Path(__file__).resolve().parent.parent
TOOLS = W / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
_SPECS = pathlib.Path(os.environ.get("CASTPROPS_SPECS", str(W / "specs")))   # env override for testing only
SPEC_C = _SPECS / "characters"
SPEC_P = _SPECS / "props"
OUT_C = W / "sheets" / "characters"
OUT_P = W / "sheets" / "props"

# ---- shared scale for the whole cast -------------------------------------------------------------------------------
PX_PER_CM = 3.4           # character sheet turnaround: a 200 cm figure is 680 px tall
MAX_TRUE_CM = 230         # taller figures are scaled down and labelled "shown at 1:N"

# ---- palette of the sheet itself -----------------------------------------------------------------------------------
PAPER = "#F4ECDB"
PAPER_EDGE = "#C9B48A"
INK = "#2B2118"
INK_SOFT = "#5E4E3C"
INK_FAINT = "#8C7A62"
RULE = "#B59E78"
ACCENT = "#8A3B1E"

FONT_FILES = {
    ("serif", True): "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ("serif", False): "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    ("sans", True): "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ("sans", False): "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
}
FAMILY = {"serif": "DejaVu Serif", "sans": "DejaVu Sans"}


# =====================================================================================================================
# module loading (real modules or stubs)
# =====================================================================================================================
_MODS = {}


def _load(name):
    """Import tools/<name>.py fresh-ish; return module or None."""
    if name in _MODS:
        return _MODS[name]
    mod = None
    if (TOOLS / f"{name}.py").exists():
        try:
            mod = importlib.import_module(name)
        except Exception as e:  # another worker may be mid-edit
            print(f"[sheet] could not import {name}.py: {e!r}; using stub", file=sys.stderr)
            mod = None
    _MODS[name] = mod
    return mod


def module_status():
    return {"figure": "real" if _load("figure") else "stub", "props": "real" if _load("props") else "stub"}


# ---- stubs ----------------------------------------------------------------------------------------------------------
def _stub_anchors(spec, view):
    h = float(spec.get("height_cm", 172))
    sh = h * 0.13
    a = {"height": h, "head_r": h * 0.062, "head_center": (0, -h * 0.93), "neck": (0, -h * 0.85),
         "shoulder_l": (sh, -h * 0.82), "shoulder_r": (-sh, -h * 0.82), "hand_l": (sh * 1.15, -h * 0.47),
         "hand_r": (-sh * 1.15, -h * 0.47), "hip": (0, -h * 0.52), "hand_r_angle": 0, "hand_l_angle": 0}
    if view == "side":
        a["hand_l"] = (h * 0.03, -h * 0.47)
        a["hand_r"] = (-h * 0.02, -h * 0.47)
    return a


def _stub_figure(spec, view, uid):
    a = _stub_anchors(spec, view)
    h = a["height"]
    skin = spec.get("skin", "#9A6440")
    cloth = (spec.get("lower") or {}).get("color", "#D8CFC0")
    up = (spec.get("upper") or {}).get("color", skin)
    w = h * 0.13 if view != "side" else h * 0.07
    hx, hy = a["head_center"]
    s = [f'<ellipse cx="0" cy="0" rx="{w*1.6:.1f}" ry="{h*0.02:.1f}" fill="#000" opacity="0.12"/>',
         f'<rect x="{-w*0.8:.1f}" y="{-h*0.5:.1f}" width="{w*1.6:.1f}" height="{h*0.5:.1f}" rx="6" fill="{cloth}" stroke="{INK}" stroke-width="0.6"/>',
         f'<rect x="{-w:.1f}" y="{-h*0.84:.1f}" width="{w*2:.1f}" height="{h*0.36:.1f}" rx="10" fill="{up}" stroke="{INK}" stroke-width="0.6"/>',
         f'<circle cx="{hx}" cy="{hy:.1f}" r="{a["head_r"]:.1f}" fill="{skin}" stroke="{INK}" stroke-width="0.6"/>']
    if view != "side":
        for side in (-1, 1):
            s.append(f'<line x1="{side*w:.1f}" y1="{-h*0.8:.1f}" x2="{side*w*1.15:.1f}" y2="{-h*0.47:.1f}" '
                     f'stroke="{skin}" stroke-width="{h*0.035:.1f}" stroke-linecap="round"/>')
    s.append(f'<text x="0" y="{-h*0.66:.1f}" font-size="{h*0.05:.1f}" text-anchor="middle" fill="{INK}" '
             f'font-family="DejaVu Sans">stub</text>')
    return "<g>" + "".join(s) + "</g>"


def _stub_prop(spec, view, uid):
    L = float(spec.get("length_m", 1.0)) * 100
    body = (spec.get("params") or {}).get("body", "#B08A5A")
    if view == "held":
        svg = f'<rect x="-2" y="{-L*0.7:.1f}" width="4" height="{L:.1f}" fill="{body}" stroke="{INK}" stroke-width="0.4"/>'
        return svg, (-2, -L * 0.7, 2, L * 0.3)
    w = max(L * 0.12, 3)
    svg = (f'<rect x="{-L/2:.1f}" y="{-w/2:.1f}" width="{L:.1f}" height="{w:.1f}" rx="{w/3:.1f}" fill="{body}" '
           f'stroke="{INK}" stroke-width="{max(L/300,0.3):.2f}"/>')
    if view == "alt":
        svg = f'<circle cx="0" cy="0" r="{w:.1f}" fill="{body}" stroke="{INK}" stroke-width="0.4"/>'
        return svg, (-w, -w, w, w)
    return svg, (-L / 2, -w / 2, L / 2, w / 2)


def render_figure(spec, view, uid):
    m = _load("figure")
    if m:
        return m.render_figure(spec, view, uid)
    return _stub_figure(spec, view, uid)


def anchors(spec, view):
    m = _load("figure")
    if m:
        return m.anchors(spec, view)
    return _stub_anchors(spec, view)


def _norm_bbox(bb):
    """props.render_prop returns bbox; accept (x0,y0,x1,y1) or (x,y,w,h)."""
    if bb is None:
        return None
    x0, y0, a, b = [float(v) for v in bb]
    if a < x0 or b < y0:          # looks like width/height
        return (x0, y0, x0 + a, y0 + b)
    return (x0, y0, a, b)


def render_prop(spec, view, uid):
    m = _load("props")
    if m:
        svg, bb = m.render_prop(spec, view, uid)
    else:
        svg, bb = _stub_prop(spec, view, uid)
    return svg, _norm_bbox(bb)


# =====================================================================================================================
# helpers
# =====================================================================================================================
@functools.lru_cache(maxsize=256)
def _font(kind, bold, size):
    return ImageFont.truetype(FONT_FILES[(kind, bool(bold))], int(round(size)))


def text_w(s, size, kind="sans", bold=False):
    return _font(kind, bold, size).getlength(s)


def wrap(s, width, size, kind="sans", bold=False):
    """Greedy word wrap measured with the real font; long words are hard-split."""
    out = []
    for para in str(s).split("\n"):
        line = ""
        for word in para.split():
            cand = (line + " " + word).strip()
            if text_w(cand, size, kind, bold) <= width:
                line = cand
                continue
            if line:
                out.append(line)
            while text_w(word, size, kind, bold) > width:   # hard split very long tokens
                cut = len(word)
                while cut > 1 and text_w(word[:cut], size, kind, bold) > width:
                    cut -= 1
                out.append(word[:cut])
                word = word[cut:]
            line = word
        out.append(line)
    return out


def fit_line(s, width, size, kind="sans", bold=False):
    """Single line, truncated with an ellipsis if needed."""
    s = str(s)
    if text_w(s, size, kind, bold) <= width:
        return s
    while s and text_w(s + "…", size, kind, bold) > width:
        s = s[:-1]
    return s.rstrip() + "…"


def T(x, y, s, size, kind="sans", bold=False, fill=INK, anchor="start", italic=False, extra=""):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FAMILY[kind]}" font-size="{size}" '
            f'font-weight="{"bold" if bold else "normal"}"{st} fill="{fill}" text-anchor="{anchor}" {extra}>'
            f'{escape(str(s))}</text>')


def para(x, y, s, width, size, kind="sans", bold=False, fill=INK, lh=1.3, max_lines=None, italic=False):
    """Wrapped paragraph; returns (svg, new_y). y is the top of the block."""
    lines = wrap(s, width, size, kind, bold)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = fit_line(lines[-1] + " …", width, size, kind, bold)
    out = []
    yy = y
    for ln in lines:
        yy += size * lh
        out.append(T(x, yy - size * (lh - 1) * 0.5 - size * 0.18, ln, size, kind, bold, fill, italic=italic))
    return "".join(out), yy


def paper(wpx, hpx, uid):
    return (f'<defs><radialGradient id="vig{uid}" cx="50%" cy="48%" r="75%">'
            f'<stop offset="0" stop-color="#FFFDF6" stop-opacity="0.55"/>'
            f'<stop offset="0.6" stop-color="{PAPER}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{PAPER_EDGE}" stop-opacity="0.55"/></radialGradient></defs>'
            f'<rect width="{wpx}" height="{hpx}" fill="{PAPER}"/>'
            f'<rect width="{wpx}" height="{hpx}" fill="url(#vig{uid})"/>'
            f'<rect x="14" y="14" width="{wpx-28}" height="{hpx-28}" fill="none" stroke="{RULE}" stroke-width="2"/>'
            f'<rect x="20" y="20" width="{wpx-40}" height="{hpx-40}" fill="none" stroke="{RULE}" stroke-width="0.8"/>')


def section_title(x, y, s, w):
    return (T(x, y, s.upper(), 17, "sans", True, ACCENT, extra='letter-spacing="2"') +
            f'<line x1="{x}" y1="{y+7}" x2="{x+w}" y2="{y+7}" stroke="{RULE}" stroke-width="1"/>')


# ---------------------------------------------------------------------------------------------------------------
# Painted lighting pass. Every figure (with its held props) is wrapped in <!--FIG--> markers by figure_group. The
# sheet is rendered twice, with and without figures; the difference is the figures' silhouette mask. From that mask
# we paint a warm gold rim light on the key side (left and top edges), a cool blue shadow on the far side, soft
# form shading toward every silhouette edge (reads as roundness) and a faint brush grain, matching the passports'
# "warm gold key light and cool blue shadow, soft brush texture". Set CASTPROPS_LIGHTING=0 to switch it off.
LIGHTING = os.environ.get("CASTPROPS_LIGHTING", "1") != "0"
KEY_WARM = (255, 224, 150)
SHADOW_COOL = (62, 84, 150)


def _blur(a, r):
    from PIL import ImageFilter
    import numpy as np
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype("uint8"), "L").filter(ImageFilter.GaussianBlur(max(0.5, r)))
    return np.asarray(im, dtype="float32") / 255.0


def _shift(a, dx, dy):
    import numpy as np
    out = np.zeros_like(a)
    h, w = a.shape
    xs0, xs1 = max(0, -dx), min(w, w - dx)
    ys0, ys1 = max(0, -dy), min(h, h - dy)
    out[ys0 + dy:ys1 + dy, xs0 + dx:xs1 + dx] = a[ys0:ys1, xs0:xs1]
    return out


def paint_light(im, im_bg, k=1.0):
    """im: sheet with figures, im_bg: same sheet without figures (both RGB, same size). k scales kernel sizes."""
    import numpy as np
    a = np.asarray(im, dtype="float32")
    b = np.asarray(im_bg, dtype="float32")
    A = (np.abs(a - b).max(axis=2) > 5).astype("float32")
    if A.sum() < 50:
        return im
    A = _blur(A, .6 * k)
    px = lambda v: max(1, int(round(v * k)))
    # warm rim: pixels whose left / upper neighbour is empty
    rim = np.clip(A - _shift(A, px(5), 0), 0, 1) + .55 * np.clip(A - _shift(A, 0, px(5)), 0, 1)
    rim = np.clip(_blur(rim, 1.8 * k) * 1.5, 0, 1) * A
    # cool shadow: a band along the right edge (light comes from the left)
    sh = np.clip(A - _shift(A, -px(24), 0), 0, 1)
    sh = _blur(sh, 9 * k) * A
    # form shading: darker toward any silhouette edge, so limbs and cloth read round
    occ = np.clip((1 - _blur(A, 11 * k)) * 1.7, 0, 1) * A
    shade = np.clip(np.maximum(sh * .85, occ * .45), 0, 1)[..., None]
    cool = np.array(SHADOW_COOL, dtype="float32") / 255.0
    a = a * (1 - shade * .42) + a * cool * (shade * .42)
    warm = np.array(KEY_WARM, dtype="float32")
    r = (rim * .5)[..., None]
    a = 255 - (255 - a) * (1 - r * warm / 255.0)
    # brush grain: soft, low-amplitude noise inside the figures only
    rng = np.random.default_rng(7)
    n = rng.normal(0, 1, A.shape).astype("float32")
    n = (_blur((n * .12 + .5), 1.1 * k) - .5) * 26
    a = a + (n * A)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGB")


def rasterise(svg, wpx, hpx, path, quality=86, max_kb=400, light=1.0):
    png = cairosvg.svg2png(bytestring=svg.encode("utf-8"), output_width=wpx, output_height=hpx)
    im = Image.open(io.BytesIO(png)).convert("RGB")
    if LIGHTING and light and "<!--FIG-->" in svg:
        import re as _re
        try:
            bg = _re.sub(r"<!--FIG-->.*?<!--/FIG-->", "", svg, flags=_re.S)
            png_bg = cairosvg.svg2png(bytestring=bg.encode("utf-8"), output_width=wpx, output_height=hpx)
            im = paint_light(im, Image.open(io.BytesIO(png_bg)).convert("RGB"), light)
        except Exception as e:
            print(f"[sheet] lighting pass skipped: {e!r}", file=sys.stderr)
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    q = quality
    while True:
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
        if buf.tell() <= max_kb * 1024 or q <= 60:
            break
        q -= 6
    path.write_bytes(buf.getvalue())
    return str(path)


def load_char(tag):
    return json.loads((SPEC_C / f"{tag}.json").read_text())


def load_prop(pid):
    p = SPEC_P / f"{pid}.json"
    return json.loads(p.read_text()) if p.exists() else None


def deep_merge(base, over):
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def cast_scale(height_cm, base=PX_PER_CM, max_cm=MAX_TRUE_CM):
    """(px_per_cm, N or None). Figures over max_cm are scaled to fit max_cm and get a 1:N label."""
    if height_cm <= max_cm:
        return base, None
    k = max_cm / height_cm
    return base * k, 1.0 / k


def ratio_label(n):
    return f"shown at 1:{n:.1f}".replace(".0", "") if n else ""


def held_layer(spec, view, uid, which=("right", "left")):
    """Held props for a view, in figure cm space. Returns (behind_svg, front_svg)."""
    held = spec.get("held") or {}
    try:
        a = anchors(spec, view)
    except Exception:
        a = _stub_anchors(spec, view)
    front, behind = [], []
    for side in which:
        pid = held.get(side)
        if not pid:
            continue
        ps = load_prop(pid)
        if not ps:
            continue
        try:
            svg, _ = render_prop(ps, "held", f"{uid}{side[0]}")
        except Exception as e:
            print(f"[sheet] held prop {pid} failed: {e!r}", file=sys.stderr)
            continue
        if not svg:
            continue
        key = "hand_r" if side == "right" else "hand_l"
        hx, hy = a.get(key, (0, 0))
        ang = float(a.get(key + "_angle", 0) or 0)
        g = f'<g transform="translate({hx:.2f},{hy:.2f}) rotate({ang:.1f})">{svg}</g>'
        (front if a.get(key + "_front", True) else behind).append(g)
    pid = held.get("back")
    if pid and "back" not in which:
        ps = load_prop(pid)
        if ps:
            try:
                svg, _ = render_prop(ps, "held", f"{uid}k")
            except Exception:
                svg = None
            if svg:
                sl = a.get("shoulder_l", (15, -150))
                sr = a.get("shoulder_r", (-15, -150))
                hip = a.get("hip", (0, -95))
                cx = (sl[0] + sr[0]) / 2 + (sl[0] - sr[0]) * 0.25
                cy = (sl[1] + hip[1]) / 2
                g = f'<g transform="translate({cx:.2f},{cy:.2f}) rotate(-20)">{svg}</g>'
                (front if view == "back" else behind).append(g)
    return "".join(behind), "".join(front)


def held_extent(spec, views=("front", "side")):
    """Highest point (cm above ground, positive) and widest x reach of held props over the given views."""
    held = spec.get("held") or {}
    top = 0.0
    for view in views:
        try:
            a = anchors(spec, view)
        except Exception:
            continue
        for side in ("right", "left"):
            pid = held.get(side)
            ps = load_prop(pid) if pid else None
            if not ps:
                continue
            try:
                _, bb = render_prop(ps, "held", "probe")
            except Exception:
                bb = None
            if not bb:
                continue
            key = "hand_r" if side == "right" else "hand_l"
            hx, hy = a.get(key, (0, 0))
            ang = math.radians(float(a.get(key + "_angle", 0) or 0))
            ca, sa = math.cos(ang), math.sin(ang)
            for x, y in ((bb[0], bb[1]), (bb[2], bb[1]), (bb[0], bb[3]), (bb[2], bb[3])):
                ry = hy + x * sa + y * ca
                top = max(top, -ry)
    return top


def figure_group(spec, view, uid, x, ground_y, ppc, with_held=True):
    """Figure placed with feet midpoint at (x, ground_y), scaled ppc px per cm."""
    try:
        body = render_figure(spec, view, uid)
    except Exception as e:
        print(f"[sheet] figure {spec.get('tag')} {view} failed: {e!r}; stub used", file=sys.stderr)
        body = _stub_figure(spec, view, uid)
    behind = front = ""
    if with_held and view in ("front", "side", "back"):
        behind, front = held_layer(spec, view, uid, which=("right", "left") if view != "back" else ())
    return (f'<!--FIG--><g transform="translate({x:.1f},{ground_y:.1f}) scale({ppc:.4f})">'
            f'{behind}{body}{front}</g><!--/FIG-->')


def swatches(x, y, w, palette, sw_h=56, size=15, max_n=6):
    pal = (palette or [])[:max_n]
    if not pal:
        return "", y
    n = len(pal)
    gap = 12
    cw = (w - gap * (n - 1)) / n
    out = []
    names = []
    for p in pal:
        ln = wrap(p.get("name", ""), cw - 4, size, "sans", True)
        if len(ln) > 2:
            ln = [ln[0], fit_line(" ".join(ln[1:]), cw - 4, size, "sans", True)]
        names.append(ln)
    nl = max(len(n) for n in names)
    for i, p in enumerate(pal):
        xx = x + i * (cw + gap)
        out.append(f'<rect x="{xx:.1f}" y="{y}" width="{cw:.1f}" height="{sw_h}" rx="6" fill="{p.get("hex","#888888")}" '
                   f'stroke="{INK_SOFT}" stroke-width="1"/>')
        for j, ln in enumerate(names[i]):
            out.append(T(xx + 2, y + sw_h + size + 6 + j * size * 1.2, ln, size, "sans", True, INK))
        out.append(T(xx + 2, y + sw_h + size + 10 + nl * size * 1.2, p.get("hex", ""), size - 1, "sans", False, INK_SOFT))
    return "".join(out), y + sw_h + size + 18 + nl * size * 1.2


def prop_thumb(ps, x, y, w, h, uid, label=True, size=15):
    """Prop main view fitted into a box (own scale). Returns svg."""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#FFFFFF" fill-opacity="0.35" '
           f'stroke="{RULE}" stroke-width="1"/>']
    nm_lines = []
    if label and ps is not None:
        nm_lines = wrap(ps.get("name", ps.get("id", "")), w - 12, size, "sans", True)
        if len(nm_lines) > 2:
            nm_lines = nm_lines[:2]
            nm_lines[1] = fit_line(nm_lines[1] + " …", w - 12, size, "sans", True)
    lab_h = (size * (len(nm_lines) or 1) * 1.25 + size + 14) if label else 0
    bx, by, bw, bh = x + 10, y + 8, w - 20, h - 16 - lab_h
    if ps is None:
        out.append(T(x + w / 2, y + h / 2, "spec missing", size, "sans", False, INK_FAINT, "middle"))
        return "".join(out)
    try:
        svg, bb = render_prop(ps, "main", uid)
    except Exception as e:
        svg, bb = None, None
        out.append(T(x + w / 2, by + bh / 2, "render error", size, "sans", False, ACCENT, "middle"))
    if svg and bb:
        x0, y0, x1, y1 = bb
        pw, ph = max(x1 - x0, 1e-3), max(y1 - y0, 1e-3)
        s = min(bw / pw, bh / ph)
        cx, cy = bx + bw / 2, by + bh / 2
        out.append(f'<g transform="translate({cx - (x0 + pw/2)*s:.2f},{cy - (y0 + ph/2)*s:.2f}) scale({s:.4f})">{svg}</g>')
    if label:
        for j, ln in enumerate(nm_lines):
            yy = y + h - size - 10 - (len(nm_lines) - 1 - j) * size * 1.25
            out.append(T(x + w / 2, yy, ln, size, "sans", True, INK, "middle"))
        lm = ps.get("length_m")
        sub = f'{ps.get("type","")}' + (f' · {lm:g} m' if isinstance(lm, (int, float)) else "")
        out.append(T(x + w / 2, y + h - 6, fit_line(sub, w - 12, size - 2), size - 2, "sans", False, INK_SOFT, "middle"))
    return "".join(out)


def ruler(x, ground_y, ppc, height_cm, top_cm=None, label=True, max_px=None):
    """Vertical height ruler with 50 cm ticks (100 cm when ticks would crowd); height_cm marked."""
    top_cm = top_cm or max(250, int(math.ceil((height_cm + 20) / 50.0) * 50))
    if max_px:
        top_cm = min(top_cm, int(max_px / ppc // 50 * 50))
    out = [f'<line x1="{x}" y1="{ground_y}" x2="{x}" y2="{ground_y - top_cm*ppc:.1f}" stroke="{INK_SOFT}" stroke-width="1.6"/>']
    step = 50 if 50 * ppc >= 40 else 100
    for c in range(0, top_cm + 1, 10):
        yy = ground_y - c * ppc
        if c % step == 0:
            out.append(f'<line x1="{x-12}" y1="{yy:.1f}" x2="{x+6}" y2="{yy:.1f}" stroke="{INK_SOFT}" stroke-width="1.6"/>')
            out.append(T(x - 16, yy + 5, f"{c}", 14, "sans", False, INK_SOFT, "end"))
        elif ppc * 10 >= 6 and c % 10 == 0:
            out.append(f'<line x1="{x-5}" y1="{yy:.1f}" x2="{x}" y2="{yy:.1f}" stroke="{INK_FAINT}" stroke-width="0.8"/>')
    hy = ground_y - height_cm * ppc
    if label:
        out.append(f'<line x1="{x}" y1="{hy:.1f}" x2="{x+60}" y2="{hy:.1f}" stroke="{ACCENT}" stroke-width="1.4" stroke-dasharray="5,4"/>')
        out.append(T(x + 8, hy - 8, f"{height_cm:g} cm", 17, "sans", True, ACCENT))
    out.append(T(x - 16, ground_y + 24, "cm", 13, "sans", False, INK_FAINT, "end"))
    return "".join(out)


# =====================================================================================================================
# character sheet 2400 x 1500
# =====================================================================================================================
CW, CH = 2400, 1500


def _uid(*parts):
    return "_".join(str(p) for p in parts).replace("-", "_")


def build_character_sheet(tag, out_dir=None):
    spec = load_char(tag)
    uid0 = _uid("c", tag)
    S = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}">',
         paper(CW, CH, uid0)]

    # ---- title band --------------------------------------------------------------------------------------------------
    name = spec.get("name", tag)
    S.append(T(60, 92, fit_line(name, 1150, 58, "serif", True), 58, "serif", True, INK))
    nx = 60 + min(text_w(name, 58, "serif", True), 1150) + 28
    S.append(T(nx, 70, fit_line(spec.get("title", ""), max(1500 - nx, 200), 28, "serif", False), 28, "serif", False, INK_SOFT, italic=True))
    S.append(T(nx, 104, fit_line(spec.get("stage", ""), max(1500 - nx, 200), 20, "sans"), 20, "sans", False, INK_SOFT))
    S.append(T(CW - 60, 66, "Concept sheet v1 · code-drawn · not final", 20, "sans", True, ACCENT, "end"))
    meta = " · ".join(str(v) for v in [spec.get("kind"), spec.get("sex"),
                                        f'age {spec["age"]}' if spec.get("age") is not None else None,
                                        spec.get("build"), f'@{tag}'] if v)
    S.append(T(CW - 60, 98, fit_line(meta, 800, 18), 18, "sans", False, INK_SOFT, "end"))
    S.append(f'<line x1="40" y1="128" x2="{CW-40}" y2="128" stroke="{RULE}" stroke-width="2"/>')

    # ---- turnaround ----------------------------------------------------------------------------------------------------
    h = float(spec.get("height_cm", 172))
    ppc, n = cast_scale(h)
    TA_X0, TA_X1, TA_TOP, GROUND = 40, 1460, 140, 1000
    if n:   # already off cast scale: shrink further so held props fit the panel too
        avail = (GROUND - TA_TOP - 20)
        top = max(h, held_extent(spec))
        if top * ppc > avail:
            ppc = avail / top
            n = PX_PER_CM / ppc
    S.append(f'<rect x="{TA_X0}" y="{TA_TOP}" width="{TA_X1-TA_X0}" height="{GROUND-TA_TOP+70}" rx="10" '
             f'fill="#FFFFFF" fill-opacity="0.22" stroke="{RULE}" stroke-width="1"/>')
    S.append(f'<clipPath id="ta{uid0}"><rect x="{TA_X0}" y="{TA_TOP}" width="{TA_X1-TA_X0}" height="{GROUND-TA_TOP+32}"/></clipPath>')
    # faint 50 cm guide lines
    guides = []
    for c in range(50, 301, 50):
        yy = GROUND - c * ppc
        if yy < TA_TOP + 10:
            break
        guides.append(f'<line x1="{TA_X0+130}" y1="{yy:.1f}" x2="{TA_X1-10}" y2="{yy:.1f}" stroke="{RULE}" '
                      f'stroke-width="0.7" stroke-dasharray="2,8" opacity="0.8"/>')
    S.append("".join(guides))
    S.append(f'<line x1="{TA_X0+20}" y1="{GROUND}" x2="{TA_X1-20}" y2="{GROUND}" stroke="{INK_SOFT}" stroke-width="2"/>')
    S.append(ruler(TA_X0 + 90, GROUND, ppc, h, max_px=GROUND - TA_TOP - 14))
    centres = [("front", 420), ("side", 820), ("back", 1200)]
    figs = []
    for view, cx in centres:
        figs.append(figure_group(spec, view, _uid(uid0, view), cx, GROUND, ppc))
    S.append(f'<g clip-path="url(#ta{uid0})">{"".join(figs)}</g>')
    for view, cx in centres:
        S.append(T(cx, GROUND + 58, view.upper(), 22, "sans", True, INK, "middle", extra='letter-spacing="4"'))
    scale_note = f"1 m = {ppc*100:.0f} px · cast scale" + (f" · {ratio_label(n)} of cast scale" if n else "")
    S.append(T(TA_X1 - 16, TA_TOP + 28, scale_note, 15, "sans", n is not None, ACCENT if n else INK_FAINT, "end"))

    # ---- props strip (under turnaround) -----------------------------------------------------------------------------------
    PY0, PY1 = 1092, 1318
    S.append(section_title(TA_X0, PY0, "Props", TA_X1 - TA_X0))
    pids = list(dict.fromkeys(spec.get("props") or []))
    if pids:
        k = min(len(pids), 7)
        gap = 14
        tw = (TA_X1 - TA_X0 - gap * (k - 1)) / k
        tw = min(tw, 260)
        shown = pids[:7]
        for i, pid in enumerate(shown):
            S.append(prop_thumb(load_prop(pid), TA_X0 + i * (tw + gap), PY0 + 20, tw, PY1 - PY0 - 22, _uid(uid0, "p", i), size=15))
        if len(pids) > 7:
            S.append(T(TA_X1, PY0 - 4, f"+{len(pids)-7} more on prop sheets", 14, "sans", False, INK_SOFT, "end"))
    else:
        S.append(T(TA_X0 + 4, PY0 + 50, "No props listed.", 16, "sans", False, INK_FAINT))

    # ---- right column -------------------------------------------------------------------------------------------------
    RX0, RX1 = 1500, CW - 50
    RW = RX1 - RX0
    y = 156
    variants = (spec.get("variants") or [])[:2]
    S.append(section_title(RX0, y, "Variants" if variants else "Variants (none)", RW))
    VY0, VY1 = y + 18, 560
    if variants:
        vground = VY1 - 40
        vh_max = max(float(deep_merge(spec, v.get("override")).get("height_cm", h)) for v in variants)
        vppc = min(1.55, (vground - VY0 - 10) / max(vh_max, 1))
        slot = RW / len(variants)
        S.append(f'<line x1="{RX0}" y1="{vground}" x2="{RX1}" y2="{vground}" stroke="{RULE}" stroke-width="1.2"/>')
        for i, v in enumerate(variants):
            vs = deep_merge(spec, v.get("override"))
            vs["tag"] = spec.get("tag")
            cx = RX0 + slot * (i + 0.5)
            S.append(f'<clipPath id="vc{uid0}{i}"><rect x="{RX0 + slot*i:.1f}" y="{VY0}" width="{slot:.1f}" height="{vground-VY0+6}"/></clipPath>')
            S.append(f'<g clip-path="url(#vc{uid0}{i})">{figure_group(vs, "front", _uid(uid0, "v", i), cx, vground, vppc)}</g>')
            S.append(T(cx, vground + 26, fit_line(v.get("label", f"Variant {i+1}"), slot - 16, 17, "sans", True), 17, "sans", True, INK, "middle"))
    else:
        S.append(T(RX0 + 4, VY0 + 30, "Single look across the series (no variants in spec).", 17, "sans", False, INK_FAINT))

    y = 590 if variants else 230
    S.append(section_title(RX0, y, "Palette", RW))
    sw, y = swatches(RX0, y + 20, RW, spec.get("palette"))
    S.append(sw)

    # callouts + drift/tell: flow with font shrink to fit
    y += 30
    callouts = (spec.get("callouts") or [])[:8]
    drift = spec.get("drift_check", "")
    tell = spec.get("tell", "")
    bottom = 1318
    for fs in (19, 18, 17, 16, 15, 14, 13):
        parts = []
        yy = y
        parts.append(section_title(RX0, yy, "Callouts", RW))
        yy += 16
        for i, c in enumerate(callouts, 1):
            num = f"{i}."
            lines = wrap(c, RW - 44, fs)
            for j, ln in enumerate(lines):
                yy += fs * 1.32
                if j == 0:
                    parts.append(f'<circle cx="{RX0+13}" cy="{yy - fs*0.38:.1f}" r="{fs*0.62:.1f}" fill="{ACCENT}"/>')
                    parts.append(T(RX0 + 13, yy - fs * 0.38 + fs * 0.36, str(i), int(fs * 0.8), "sans", True, "#FFF8EC", "middle"))
                parts.append(T(RX0 + 36, yy, ln, fs, "sans", False, INK))
            yy += 4
        yy += 30
        parts.append(section_title(RX0, yy, "Drift check", RW))
        yy += 12
        t, yy = para(RX0, yy, drift, RW, fs, "sans", False, INK)
        parts.append(t)
        yy += 30
        parts.append(section_title(RX0, yy, "Tell", RW))
        yy += 12
        t, yy = para(RX0, yy, tell, RW, fs, "serif", False, INK, italic=True)
        parts.append(t)
        if yy <= bottom or fs == 13:
            break
    S.append("".join(parts))

    # ---- footer: canon notes and sources -----------------------------------------------------------------------------
    FY = 1336
    S.append(f'<line x1="40" y1="{FY}" x2="{CW-40}" y2="{FY}" stroke="{RULE}" stroke-width="1.2"/>')
    cn = " | ".join(spec.get("canon_notes") or []) or "-"
    src = " | ".join(spec.get("sources") or []) or "-"
    half = (CW - 120) / 2
    for fs in (15, 14, 13, 12, 11):
        a_lines = wrap("Canon notes: " + cn, half - 20, fs)
        b_lines = wrap("Sources: " + src, half - 20, fs)
        if max(len(a_lines), len(b_lines)) * fs * 1.3 <= CH - FY - 40 or fs == 11:
            break
    maxl = int((CH - FY - 40) // (fs * 1.3))
    t1, _ = para(60, FY + 6, "Canon notes: " + cn, half - 20, fs, fill=INK_SOFT, max_lines=maxl)
    t2, _ = para(60 + half + 20, FY + 6, "Sources: " + src, half - 20, fs, fill=INK_SOFT, max_lines=maxl)
    S.append(t1 + t2)
    stat = module_status()
    if "stub" in stat.values():
        S.append(T(CW - 50, CH - 26, "stub art: " + ", ".join(k for k, v in stat.items() if v == "stub"), 13, "sans", False, ACCENT, "end"))
    S.append(T(60, CH - 26, f"Passport: {spec.get('passport', f'studio/cast/{tag}/passport.md')}", 13, "sans", False, INK_FAINT))
    S.append("</svg>")
    out = pathlib.Path(out_dir or OUT_C) / f"{tag}.jpg"
    return rasterise("".join(S), CW, CH, out)


# =====================================================================================================================
# prop sheet 2000 x 1200
# =====================================================================================================================
PW, PH = 2000, 1200


def build_prop_sheet(pid, out_dir=None):
    ps = load_prop(pid)
    if ps is None:
        raise FileNotFoundError(f"no spec for prop {pid}")
    uid0 = _uid("p", pid)
    S = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}" height="{PH}" viewBox="0 0 {PW} {PH}">', paper(PW, PH, uid0)]
    name = ps.get("name", pid)
    S.append(T(60, 90, fit_line(name, 1250, 52, "serif", True), 52, "serif", True, INK))
    owners = ", ".join(ps.get("owners") or []) or "-"
    S.append(T(62, 124, fit_line(f'{ps.get("type","")} · owners: {owners} · {pid}', 1300, 20), 20, "sans", False, INK_SOFT))
    S.append(T(PW - 60, 66, "Prop sheet v1 · code-drawn · not final", 20, "sans", True, ACCENT, "end"))
    lm = ps.get("length_m")
    if isinstance(lm, (int, float)):
        S.append(T(PW - 60, 106, f"{lm:g} m", 34, "serif", True, INK, "end"))
    S.append(f'<line x1="40" y1="146" x2="{PW-40}" y2="146" stroke="{RULE}" stroke-width="2"/>')

    # main view
    MX0, MY0, MX1, MY1 = 50, 168, 1300, 900
    S.append(f'<rect x="{MX0}" y="{MY0}" width="{MX1-MX0}" height="{MY1-MY0}" rx="10" fill="#FFFFFF" fill-opacity="0.25" stroke="{RULE}"/>')
    S.append(T(MX0 + 16, MY0 + 30, "MAIN VIEW", 17, "sans", True, ACCENT, extra='letter-spacing="2"'))
    try:
        svg, bb = render_prop(ps, "main", _uid(uid0, "m"))
    except Exception as e:
        svg, bb = None, None
        S.append(T((MX0 + MX1) / 2, (MY0 + MY1) / 2, f"render error: {e!r}"[:90], 18, "sans", False, ACCENT, "middle"))
    if svg and bb:
        x0, y0, x1, y1 = bb
        pw, ph = max(x1 - x0, 1e-3), max(y1 - y0, 1e-3)
        bx0, by0, bx1, by1 = MX0 + 90, MY0 + 70, MX1 - 170, MY1 - 110
        s = min((bx1 - bx0) / pw, (by1 - by0) / ph)
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        tx, ty = cx - (x0 + pw / 2) * s, cy - (y0 + ph / 2) * s
        S.append(f'<g transform="translate({tx:.2f},{ty:.2f}) scale({s:.4f})">{svg}</g>')
        # dimension line along the longer axis of the drawing
        if isinstance(lm, (int, float)):
            lab = f"{lm:g} m"
        else:
            lab = f"{max(pw, ph)/100:.2f} m (drawn)"
        Lcm = lm * 100 if isinstance(lm, (int, float)) and lm > 0 else None
        horiz = (abs(pw - Lcm) <= abs(ph - Lcm)) if Lcm else pw >= ph
        if horiz:
            span = min(Lcm, pw * 1.25) if Lcm else pw
            dy = ty + y1 * s + 40
            dx0 = tx + (x0 + (pw - span) / 2) * s
            dx1 = dx0 + span * s
            S.append(f'<line x1="{dx0:.1f}" y1="{dy:.1f}" x2="{dx1:.1f}" y2="{dy:.1f}" stroke="{ACCENT}" stroke-width="2"/>')
            for xx in (dx0, dx1):
                S.append(f'<line x1="{xx:.1f}" y1="{dy-12:.1f}" x2="{xx:.1f}" y2="{dy+12:.1f}" stroke="{ACCENT}" stroke-width="2"/>')
            S.append(f'<rect x="{(dx0+dx1)/2 - text_w(lab, 22, "sans", True)/2 - 10:.1f}" y="{dy-16:.1f}" '
                     f'width="{text_w(lab, 22, "sans", True)+20:.1f}" height="30" fill="{PAPER}"/>')
            S.append(T((dx0 + dx1) / 2, dy + 8, lab, 22, "sans", True, ACCENT, "middle"))
        else:
            span = min(Lcm, ph * 1.25) if Lcm else ph
            dx = tx + x1 * s + 50
            dy0 = ty + (y0 + (ph - span) / 2) * s
            dy1 = dy0 + span * s
            S.append(f'<line x1="{dx:.1f}" y1="{dy0:.1f}" x2="{dx:.1f}" y2="{dy1:.1f}" stroke="{ACCENT}" stroke-width="2"/>')
            for yy in (dy0, dy1):
                S.append(f'<line x1="{dx-12:.1f}" y1="{yy:.1f}" x2="{dx+12:.1f}" y2="{yy:.1f}" stroke="{ACCENT}" stroke-width="2"/>')
            S.append(f'<rect x="{dx+8:.1f}" y="{(dy0+dy1)/2-18:.1f}" width="{text_w(lab, 22, "sans", True)+12:.1f}" height="30" fill="{PAPER}"/>')
            S.append(T(dx + 14, (dy0 + dy1) / 2 + 6, lab, 22, "sans", True, ACCENT))
        S.append(T(MX1 - 16, MY1 - 14, f"drawing scale 1 m = {s*100:.0f} px", 14, "sans", False, INK_FAINT, "end"))

    # alt view
    AX0, AY0, AX1, AY1 = 1330, 168, PW - 50, 560
    S.append(f'<rect x="{AX0}" y="{AY0}" width="{AX1-AX0}" height="{AY1-AY0}" rx="10" fill="#FFFFFF" fill-opacity="0.25" stroke="{RULE}"/>')
    S.append(T(AX0 + 16, AY0 + 30, "ALT VIEW", 17, "sans", True, ACCENT, extra='letter-spacing="2"'))
    try:
        svg, bb = render_prop(ps, "alt", _uid(uid0, "a"))
    except Exception:
        svg, bb = None, None
    if svg and bb:
        x0, y0, x1, y1 = bb
        pw, ph = max(x1 - x0, 1e-3), max(y1 - y0, 1e-3)
        bx0, by0, bx1, by1 = AX0 + 30, AY0 + 50, AX1 - 30, AY1 - 24
        s = min((bx1 - bx0) / pw, (by1 - by0) / ph)
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        S.append(f'<g transform="translate({cx-(x0+pw/2)*s:.2f},{cy-(y0+ph/2)*s:.2f}) scale({s:.4f})">{svg}</g>')
    else:
        S.append(T((AX0 + AX1) / 2, (AY0 + AY1) / 2, "no alt view", 18, "sans", False, INK_FAINT, "middle"))

    # palette
    y = 592
    S.append(section_title(AX0, y, "Palette", AX1 - AX0))
    sw, y = swatches(AX0, y + 20, AX1 - AX0, ps.get("palette"), sw_h=50, size=14)
    S.append(sw)

    # callouts
    y += 28
    RW = AX1 - AX0
    for fs in (18, 17, 16, 15, 14, 13):
        parts = [section_title(AX0, y, "Callouts", RW)]
        yy = y + 16
        for i, c in enumerate((ps.get("callouts") or [])[:8], 1):
            for j, ln in enumerate(wrap(c, RW - 44, fs)):
                yy += fs * 1.32
                if j == 0:
                    parts.append(f'<circle cx="{AX0+13}" cy="{yy - fs*0.38:.1f}" r="{fs*0.62:.1f}" fill="{ACCENT}"/>')
                    parts.append(T(AX0 + 13, yy - fs * 0.38 + fs * 0.36, str(i), int(fs * 0.8), "sans", True, "#FFF8EC", "middle"))
                parts.append(T(AX0 + 36, yy, ln, fs))
            yy += 4
        if yy <= 900 or fs == 13:
            break
    S.append("".join(parts))

    # footer: canon + sources
    FY = 924
    S.append(f'<line x1="40" y1="{FY}" x2="{PW-40}" y2="{FY}" stroke="{RULE}" stroke-width="1.2"/>')
    S.append(section_title(60, FY + 36, "Canon", PW - 120))
    t, yy = para(60, FY + 46, ps.get("canon", "-"), PW - 120, 19, "serif", False, INK, max_lines=4)
    S.append(t)
    src = " | ".join(ps.get("sources") or []) or "-"
    t, _ = para(60, yy + 12, "Sources: " + src, PW - 120, 15, fill=INK_SOFT, max_lines=max(1, int((PH - 40 - yy - 12) // (15 * 1.3))))
    S.append(t)
    stat = module_status()
    if stat["props"] == "stub":
        S.append(T(PW - 50, PH - 26, "stub art: props", 13, "sans", False, ACCENT, "end"))
    S.append("</svg>")
    out = pathlib.Path(out_dir or OUT_P) / f"{pid}.jpg"
    return rasterise("".join(S), PW, PH, out, max_kb=350)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--char", action="append", default=[])
    ap.add_argument("--prop", action="append", default=[])
    a = ap.parse_args()
    for t in a.char:
        print(build_character_sheet(t))
    for p in a.prop:
        print(build_prop_sheet(p))
