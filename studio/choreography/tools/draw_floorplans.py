#!/usr/bin/env python3
"""Top-down floor plans / spacing diagrams for the two choreography sequences.

  A. The Mace Duel (S6E22 sc10)      -> studio/choreography/battle_mace_duel/floorplan/
  B. Brihannala's Lesson (S4E15 sc03) -> studio/choreography/dance_brihannala/floorplan/

Pure Python 3 + Pillow (+ stdlib). No Blender needed.
World units are metres, seen from above, +X right, +Y up the page, origin at the
duel-ground / formation centre (same axes as the Blender scenes, Z ignored).

Cameras: if `coverage.json` exists in a sequence folder, every entry that has
cam_pos + cam_target (+ lens_mm, id, beat) is drawn as a small wedge on its
beat's diagram. Otherwise the legend says that cameras were not available.

Usage:  python3 draw_floorplans.py            (draws everything)
        python3 draw_floorplans.py --check    (prints sizes only)

The positions below are BLOCKING for the diagrams (rounded to 0.05 m). The
beat times are the fixed skeleton from the shared brief; if the animation keys
differ, the keys win and these tables should be updated to match.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CHOREO = os.path.dirname(HERE)
BATTLE_DIR = os.path.join(CHOREO, "battle_mace_duel")
DANCE_DIR = os.path.join(CHOREO, "dance_brihannala")

W, H = 1200, 900
SS = 2  # supersampling factor for the PNG renderer
PLOT = (24, 84, 864, 876)  # x0, y0, x1, y1 in px (left panel)
LEG_X = 884                 # legend panel starts here

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu/"]
FONT_REG = "DejaVuSans.ttf"
FONT_BOLD = "DejaVuSans-Bold.ttf"

# ---------------------------------------------------------------- colours
C = {
    "bhima": "#B5523B",
    "duryodhana": "#5E2A4A",
    "dur_accent": "#C8962E",   # red-gold
    "brihannala": "#B22222",
    "uttara": "#9A7FC0",
    "m1": "#5F7590", "m2": "#6B7F99", "m3": "#7A8FA8", "m4": "#8C9DB4",
    "watcher": "#7A7A7A",
    "krishna": "#3A5E9C",
    "balarama": "#8A8A6A",
    "ink": "#222222",
    "grid": "#ECECEC",
    "ring": "#9C8B6E",
    "camera": "#2E2E2E",
    "impact": "#E0A100",
    "note": "#555555",
    "pillar": "#8B7B66",
    "lamp": "#E5A23A",
    "wood": "#8A5A2B",
    "flower": "#E88AA8",
}


def lighten(hexc, f):
    hexc = hexc.lstrip("#")
    r, g, b = (int(hexc[i:i + 2], 16) for i in (0, 2, 4))
    r, g, b = (int(v + (255 - v) * f) for v in (r, g, b))
    return "#%02X%02X%02X" % (r, g, b)


# ---------------------------------------------------------------- recorder
class Canvas:
    """Records drawing ops in 1200x900 pixel space, renders to PNG and SVG."""

    def __init__(self):
        self.ops = []

    def line(self, pts, color, width=2, dash=None):
        self.ops.append(("line", [tuple(p) for p in pts], color, width, dash))

    def poly(self, pts, fill=None, outline=None, width=1):
        self.ops.append(("poly", [tuple(p) for p in pts], fill, outline, width))

    def circle(self, c, r, fill=None, outline=None, width=1, dash=None):
        self.ops.append(("circle", tuple(c), r, fill, outline, width, dash))

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=1):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, outline, width)

    def text(self, pos, s, size=13, color="#222222", anchor="lm", bold=False):
        self.ops.append(("text", tuple(pos), s, size, color, anchor, bold))

    # ---- PNG
    def to_png(self, path, max_kb=150):
        img = Image.new("RGB", (W * SS, H * SS), "white")
        d = ImageDraw.Draw(img)
        fonts = {}

        def font(size, bold):
            key = (size, bold)
            if key not in fonts:
                name = FONT_BOLD if bold else FONT_REG
                f = None
                for fd in FONT_DIRS:
                    p = os.path.join(fd, name)
                    if os.path.exists(p):
                        f = ImageFont.truetype(p, size * SS)
                        break
                fonts[key] = f or ImageFont.load_default()
            return fonts[key]

        def S(p):
            return (p[0] * SS, p[1] * SS)

        for op in self.ops:
            kind = op[0]
            if kind == "line":
                _, pts, color, width, dash = op
                pts = [S(p) for p in pts]
                if dash:
                    for seg in dash_segments(pts, dash[0] * SS, dash[1] * SS):
                        d.line(seg, fill=color, width=max(1, int(width * SS)))
                else:
                    d.line(pts, fill=color, width=max(1, int(width * SS)), joint="curve")
            elif kind == "poly":
                _, pts, fill, outline, width = op
                pts = [S(p) for p in pts]
                d.polygon(pts, fill=fill, outline=None)
                if outline:
                    d.line(pts + [pts[0]], fill=outline, width=max(1, int(width * SS)), joint="curve")
            elif kind == "circle":
                _, c, r, fill, outline, width, dash = op
                cx, cy = S(c)
                rr = r * SS
                if dash and outline:
                    n = max(24, int(2 * math.pi * r / 6))
                    pts = [(cx + rr * math.cos(2 * math.pi * i / n), cy + rr * math.sin(2 * math.pi * i / n))
                           for i in range(n + 1)]
                    if fill:
                        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=fill)
                    for seg in dash_segments(pts, dash[0] * SS, dash[1] * SS):
                        d.line(seg, fill=outline, width=max(1, int(width * SS)))
                else:
                    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=fill, outline=outline,
                              width=max(1, int(width * SS)) if outline else 0)
            elif kind == "text":
                _, pos, s, size, color, anchor, bold = op
                d.text(S(pos), s, fill=color, font=font(size, bold), anchor=anchor)
        img = img.resize((W, H), Image.LANCZOS)
        # palette-quantise to keep the file small; step down colours if needed
        for ncol in (256, 192, 128, 96, 64):
            q = img.quantize(colors=ncol, method=Image.FASTOCTREE, dither=Image.NONE)
            q.save(path, optimize=True)
            if os.path.getsize(path) <= max_kb * 1024:
                break
        return os.path.getsize(path)

    # ---- SVG
    def to_svg(self, path):
        out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
               'font-family="DejaVu Sans, Arial, sans-serif">' % (W, H, W, H),
               '<rect width="100%" height="100%" fill="white"/>']

        def esc(s):
            return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

        def pts_s(pts):
            return " ".join("%.1f,%.1f" % p for p in pts)

        anchors = {"l": "start", "m": "middle", "r": "end"}
        for op in self.ops:
            kind = op[0]
            if kind == "line":
                _, pts, color, width, dash = op
                da = ' stroke-dasharray="%g %g"' % dash if dash else ""
                out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%g" '
                           'stroke-linecap="round" stroke-linejoin="round"%s/>' % (pts_s(pts), color, width, da))
            elif kind == "poly":
                _, pts, fill, outline, width = op
                out.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%g"/>'
                           % (pts_s(pts), fill or "none", outline or "none", width if outline else 0))
            elif kind == "circle":
                _, c, r, fill, outline, width, dash = op
                da = ' stroke-dasharray="%g %g"' % dash if dash else ""
                out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="%g"%s/>'
                           % (c[0], c[1], r, fill or "none", outline or "none", width if outline else 0, da))
            elif kind == "text":
                _, pos, s, size, color, anchor, bold = op
                ta = anchors.get(anchor[0], "start")
                dy = {"m": 0.35, "t": 0.8, "b": 0.0, "s": 0.0}.get(anchor[1], 0.35) * size
                out.append('<text x="%.1f" y="%.1f" font-size="%d" fill="%s" text-anchor="%s"%s>%s</text>'
                           % (pos[0], pos[1] + dy, size, color, ta,
                              ' font-weight="bold"' if bold else "", esc(s)))
        out.append("</svg>")
        with open(path, "w") as f:
            f.write("\n".join(out))
        return os.path.getsize(path)


def dash_segments(pts, on, off):
    segs, cur, draw, left = [], [pts[0]], True, on
    for a, b in zip(pts, pts[1:]):
        seg_len = math.dist(a, b)
        pos = 0.0
        while seg_len - pos > 1e-6:
            step = min(left, seg_len - pos)
            pos += step
            t = pos / seg_len
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            if draw:
                cur.append(p)
            left -= step
            if left <= 1e-6:
                if draw and len(cur) > 1:
                    segs.append(cur)
                draw = not draw
                left = on if draw else off
                cur = [p]
    if draw and len(cur) > 1:
        segs.append(cur)
    return segs


def clipped_circle(cv, c, r, color, width, dash=None, n=180):
    """Circle outline drawn only inside PLOT (big rings must not cross the title or legend)."""
    runs, cur = [], []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        p = (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
        if PLOT[0] + 1 <= p[0] <= PLOT[2] - 1 and PLOT[1] + 1 <= p[1] <= PLOT[3] - 1:
            cur.append(p)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    if len(runs) > 1 and runs[0][0] == (c[0] + r, c[1]) and runs[-1][-1] == runs[0][0]:
        runs[0] = runs[-1] + runs[0]
        runs.pop()
    for run in runs:
        if len(run) > 1:
            cv.line(run, color, width, dash)


# ---------------------------------------------------------------- world view
class View:
    """Maps world metres (x right, y up) to pixels inside PLOT."""

    def __init__(self, cx, cy, wm, hm):
        px0, py0, px1, py1 = PLOT
        self.s = min((px1 - px0) / wm, (py1 - py0) / hm)
        self.cx, self.cy = cx, cy
        self.ox = (px0 + px1) / 2
        self.oy = (py0 + py1) / 2

    def P(self, x, y):
        return (self.ox + (x - self.cx) * self.s, self.oy - (y - self.cy) * self.s)

    def inside(self, x, y, pad=0):
        px, py = self.P(x, y)
        return PLOT[0] + pad <= px <= PLOT[2] - pad and PLOT[1] + pad <= py <= PLOT[3] - pad

    def clamp(self, x, y, pad=16):
        px, py = self.P(x, y)
        return (min(max(px, PLOT[0] + pad), PLOT[2] - pad), min(max(py, PLOT[1] + pad), PLOT[3] - pad))


def fit_view(points, margin=1.6, min_w=8.0):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    x0, x1 = min(xs) - margin, max(xs) + margin
    y0, y1 = min(ys) - margin, max(ys) + margin
    wm, hm = max(x1 - x0, min_w), max(y1 - y0, min_w * 0.75)
    aspect = (PLOT[2] - PLOT[0]) / (PLOT[3] - PLOT[1])
    if wm / hm < aspect:
        wm = hm * aspect
    else:
        hm = wm / aspect
    return View((x0 + x1) / 2, (y0 + y1) / 2, wm, hm)


# ---------------------------------------------------------------- helpers
def catmull(pts, n=10):
    if len(pts) < 3:
        return pts
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def arrow_head(cv, tip, frm, color, size=11):
    ang = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
    a1, a2 = ang + math.radians(152), ang - math.radians(152)
    cv.poly([tip, (tip[0] + size * math.cos(a1), tip[1] + size * math.sin(a1)),
             (tip[0] + size * math.cos(a2), tip[1] + size * math.sin(a2))], fill=color)


def path_with_arrow(cv, pix, color, width=3, dash=None, mids=True):
    if len(pix) < 2:
        return
    cv.line(pix, color, width, dash)
    # mid-path arrows
    if mids and len(pix) > 12:
        for frac in (0.33, 0.66):
            i = int(len(pix) * frac)
            arrow_head(cv, pix[i], pix[i - 2], color, 9)
    # end arrow (step back a few px from the final point)
    j = len(pix) - 1
    while j > 0 and math.dist(pix[j], pix[-1]) < 6:
        j -= 1
    arrow_head(cv, pix[-1], pix[j], color, 12)


def star(cv, c, r, fill, outline="#7A4F00"):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    cv.poly(pts, fill=fill, outline=outline, width=1.2)


def actor_marker(cv, v, x, y, face_deg, color, letter, solid=True, accent=None, r_m=0.32):
    c = v.P(x, y)
    r = max(9, r_m * v.s)
    if solid:
        cv.circle(c, r, fill=color, outline=accent or "#FFFFFF", width=2.5 if accent else 1.5)
        tc = "#FFFFFF"
    else:
        cv.circle(c, r, fill="#FFFFFF", outline=color, width=2.2, dash=(4, 3))
        tc = color
    # facing tick (a small triangle on the rim)
    a = math.radians(face_deg)
    tip = (c[0] + (r + 9) * math.cos(a), c[1] - (r + 9) * math.sin(a))
    b1 = (c[0] + r * math.cos(a + 0.45), c[1] - r * math.sin(a + 0.45))
    b2 = (c[0] + r * math.cos(a - 0.45), c[1] - r * math.sin(a - 0.45))
    cv.poly([tip, b1, b2], fill=color if solid else lighten(color, 0.35))
    cv.text(c, letter, size=max(10, int(r * 0.95)), color=tc, anchor="mm", bold=True)


def title_bar(cv, title, sub):
    cv.rect(0, 0, W, 66, fill="#F6F2EA")
    cv.line([(0, 66), (W, 66)], "#D8CFBF", 1.5)
    cv.text((24, 24), title, size=22, color=C["ink"], anchor="lm", bold=True)
    cv.text((24, 50), sub, size=13, color=C["note"], anchor="lm")


def frame_plot(cv):
    cv.rect(*PLOT, fill=None, outline="#CFCFCF", width=1)


def grid(cv, v, step=1.0):
    # metre grid clipped to PLOT
    x0 = v.cx - (PLOT[2] - PLOT[0]) / 2 / v.s
    x1 = v.cx + (PLOT[2] - PLOT[0]) / 2 / v.s
    y0 = v.cy - (PLOT[3] - PLOT[1]) / 2 / v.s
    y1 = v.cy + (PLOT[3] - PLOT[1]) / 2 / v.s
    x = math.ceil(x0 / step) * step
    while x <= x1:
        cv.line([(v.P(x, 0)[0], PLOT[1]), (v.P(x, 0)[0], PLOT[3])], C["grid"], 1)
        x += step
    y = math.ceil(y0 / step) * step
    while y <= y1:
        cv.line([(PLOT[0], v.P(0, y)[1]), (PLOT[2], v.P(0, y)[1])], C["grid"], 1)
        y += step
    # axes through origin if visible
    if v.inside(0, v.cy):
        cv.line([(v.P(0, 0)[0], PLOT[1]), (v.P(0, 0)[0], PLOT[3])], "#DADADA", 1.2, dash=(6, 5))
    if v.inside(v.cx, 0):
        cv.line([(PLOT[0], v.P(0, 0)[1]), (PLOT[2], v.P(0, 0)[1])], "#DADADA", 1.2, dash=(6, 5))


def scale_bar(cv, v, metres=None, top=False):
    if metres is None:
        metres = 1
        for m in (1, 2, 5):
            if m * v.s <= 220:
                metres = m
    x0, y0 = PLOT[0] + 18, (PLOT[1] + 40) if top else (PLOT[3] - 22)
    L = metres * v.s
    cv.rect(x0 - 6, y0 - 22, x0 + L + 60, y0 + 10, fill="#FFFFFF")
    n = metres if metres <= 5 else 5
    for i in range(n):
        cv.rect(x0 + L * i / n, y0 - 4, x0 + L * (i + 1) / n, y0 + 4,
                fill=C["ink"] if i % 2 == 0 else "#FFFFFF", outline=C["ink"], width=1)
    cv.text((x0, y0 - 13), "0", size=11, color=C["ink"], anchor="mm")
    cv.text((x0 + L, y0 - 13), "%d m" % metres, size=11, color=C["ink"], anchor="mm")
    # north / axis arrow
    ax, ay = PLOT[2] - 34, PLOT[3] - 30
    cv.line([(ax, ay + 12), (ax, ay - 14)], C["ink"], 2)
    arrow_head(cv, (ax, ay - 18), (ax, ay), C["ink"], 9)
    cv.text((ax, ay - 30), "+Y", size=11, color=C["ink"], anchor="mm", bold=True)
    cv.line([(ax - 12, ay + 12), (ax + 14, ay + 12)], C["ink"], 2)
    arrow_head(cv, (ax + 18, ay + 12), (ax, ay + 12), C["ink"], 9)
    cv.text((ax + 18, ay + 26), "+X", size=11, color=C["ink"], anchor="mm", bold=True)


class Legend:
    def __init__(self, cv, title="Legend"):
        self.cv = cv
        self.y = 92
        cv.rect(LEG_X - 6, 78, W - 12, H - 20, fill="#FBFAF7", outline="#E2DCCF")
        cv.text((LEG_X + 6, self.y), title, size=15, color=C["ink"], bold=True)
        self.y += 26

    def swatch(self, color, label, kind="dot", accent=None):
        cv, y = self.cv, self.y
        x = LEG_X + 16
        if kind == "dot":
            cv.circle((x, y), 8, fill=color, outline=accent or "#FFFFFF", width=2 if accent else 1)
        elif kind == "hollow":
            cv.circle((x, y), 8, fill="#FFFFFF", outline=color, width=2, dash=(3, 2))
        elif kind == "line":
            cv.line([(x - 12, y), (x + 10, y)], color, 3)
            arrow_head(cv, (x + 14, y), (x, y), color, 8)
        elif kind == "dash":
            cv.line([(x - 12, y), (x + 12, y)], color, 3, dash=(5, 4))
        elif kind == "arc":
            pts = [(x - 12 + 24 * t, y + 6 - 12 * math.sin(math.pi * t)) for t in [i / 10 for i in range(11)]]
            cv.line(pts, color, 6)
        elif kind == "star":
            star(cv, (x, y), 9, C["impact"])
        elif kind == "cam":
            cv.poly([(x - 10, y), (x + 12, y - 9), (x + 12, y + 9)], fill=lighten(C["camera"], 0.75),
                     outline=C["camera"], width=1.5)
        elif kind == "square":
            cv.rect(x - 8, y - 8, x + 8, y + 8, fill=color, outline="#555555")
        cv.text((x + 22, y), label, size=12, color=C["ink"])
        self.y += 22

    def note(self, s, size=11, color=None, bold=False, gap=16):
        # simple word wrap to the legend width
        maxch = 44 if size <= 11 else 38
        words, line = s.split(), ""
        for w_ in words:
            if len(line) + len(w_) + 1 > maxch:
                self.cv.text((LEG_X + 6, self.y), line, size=size, color=color or C["note"], bold=bold)
                self.y += gap
                line = w_
            else:
                line = (line + " " + w_).strip()
        if line:
            self.cv.text((LEG_X + 6, self.y), line, size=size, color=color or C["note"], bold=bold)
            self.y += gap

    def gap(self, n=8):
        self.y += n


# ---------------------------------------------------------------- cameras
def load_cameras(folder, beat_ranges, shot_to_beat):
    path = os.path.join(folder, "coverage.json")
    if not os.path.exists(path):
        return None
    try:
        with open(path) as f:
            data = json.load(f)
    except Exception as e:  # malformed while another worker writes it
        print("  coverage.json unreadable (%s)" % e)
        return None
    found = []

    def walk(o, inherited):
        if isinstance(o, dict):
            ctx = dict(inherited)
            for k in ("beat", "shot", "shot_id", "id", "t0", "start", "start_s", "t_start", "time"):
                if k in o and not isinstance(o[k], (dict, list)):
                    ctx[k] = o[k]
            if "cam_pos" in o and "cam_target" in o:
                found.append((o, ctx))
            for val in o.values():
                walk(val, ctx)
        elif isinstance(o, list):
            for val in o:
                walk(val, inherited)

    walk(data, {})
    cams = []
    for o, ctx in found:
        beat = o.get("beat", ctx.get("beat"))
        if isinstance(beat, str):
            beat = beat.strip().upper()
            if beat not in beat_ranges:
                beat = shot_to_beat.get(beat, None)
        if beat is None:
            for k in ("shot", "shot_id"):
                sid = str(o.get(k, ctx.get(k, ""))).upper()
                if sid in shot_to_beat:
                    beat = shot_to_beat[sid]
        if beat is None:
            for k in ("t0", "start", "start_s", "t_start", "time"):
                t = o.get(k, ctx.get(k))
                if isinstance(t, (int, float)):
                    for b, (a, z) in beat_ranges.items():
                        if a <= t < z:
                            beat = b
        try:
            pos = [float(v) for v in o["cam_pos"]][:2]
            tgt = [float(v) for v in o["cam_target"]][:2]
        except Exception:
            continue
        cams.append({"id": str(o.get("id", "?")), "beat": beat, "pos": pos, "tgt": tgt,
                     "lens": float(o.get("lens_mm", 35) or 35)})
    return cams


def short_id(cid):
    """'E22-10-04b' -> '04b' (the sub-shot suffix shown on the plan)."""
    parts = cid.split("-")
    return parts[-1] if len(parts) > 1 else cid


def beat_cams(cams, beat):
    return [c for c in (cams or []) if beat is None or c["beat"] == beat]


def draw_cameras(cv, v, cams, beat):
    drawn = []
    placed = []
    for cam in beat_cams(cams, beat):
        x, y = cam["pos"]
        tx, ty = cam["tgt"]
        ang = math.atan2(ty - y, tx - x) if math.hypot(tx - x, ty - y) > 1e-6 else math.pi / 2
        half = math.atan(18.0 / max(cam["lens"], 8.0))  # 36 mm sensor width
        inside = v.inside(x, y, pad=14)
        c = v.P(x, y) if inside else v.clamp(x, y, pad=22)
        overhead = math.hypot(tx - x, ty - y) < 1e-6
        L = 40
        if overhead:
            cv.circle(c, 13, fill=lighten(C["camera"], 0.8), outline=C["camera"], width=1.4)
            cv.circle(c, 4, fill=C["camera"])
        else:
            p1 = (c[0] + L * math.cos(ang + half), c[1] - L * math.sin(ang + half))
            p2 = (c[0] + L * math.cos(ang - half), c[1] - L * math.sin(ang - half))
            cv.poly([c, p1, p2], fill=lighten(C["camera"], 0.8), outline=C["camera"], width=1.4)
            cv.circle(c, 4, fill=C["camera"])
            if inside and v.inside(tx, ty):
                cv.line([c, v.P(tx, ty)], lighten(C["camera"], 0.6), 1, dash=(3, 4))
        lab = short_id(cam["id"]) + ("" if inside else "*")
        # label behind the camera, nudged until it does not sit on another label
        back = (c[0] - 16 * math.cos(ang), c[1] + 16 * math.sin(ang))
        if overhead:
            back = (c[0] + 22, c[1] - 14)
        for _ in range(6):
            if all(math.dist(back, q) > 22 for q in placed):
                break
            back = (back[0] + 14, back[1] - 12)
        back = (min(max(back[0], PLOT[0] + 14), PLOT[2] - 14), min(max(back[1], PLOT[1] + 10), PLOT[3] - 10))
        placed.append(back)
        cv.rect(back[0] - 15, back[1] - 8, back[0] + 15, back[1] + 8, fill="#FFFFFF", outline=C["camera"], width=1)
        cv.text(back, lab, size=10, color=C["camera"], anchor="mm", bold=True)
        drawn.append((cam, inside))
    return drawn


def camera_legend(lg, cams, drawn, beat_label):
    lg.swatch(C["camera"], "camera wedge = lens field of view", "cam")
    if cams is None:
        lg.note("Cameras: coverage.json was not available when this was drawn, "
                "so no cameras are plotted. Re-run tools/draw_floorplans.py.", color="#9A3B00")
        return
    lg.note("%d camera(s) for %s from coverage.json (36 mm sensor). * = off the plan, pinned to the edge." % (
        len(drawn), beat_label))
    for cam, inside in drawn:
        x, y = cam["pos"]
        lg.note("%s  %d mm  at (%.1f, %.1f)%s" % (cam["id"], round(cam["lens"]), x, y,
                                                    "" if inside else " *"), gap=14)


# ======================================================================
#  A. BATTLE: THE MACE DUEL
# ======================================================================
RING_R = 9.0
MANDALA = {"bhima": (-3.0, 0.0, 1.4), "duryodhana": (3.0, 0.0, 1.4)}  # as keyed in moves.json
WATCHERS = [  # name, x, y, colour, letter
    ("Balarama", 0.0, 9.0, C["balarama"], "Ba"),
    ("Krishna", -6.2, 6.5, C["krishna"], "K"),
    ("Yudhishthira", -7.6, 5.0, C["watcher"], "Y"),
    ("Arjuna", -8.4, 3.2, C["watcher"], "A"),
    ("Nakula", -8.9, 1.4, C["watcher"], "N"),
    ("Sahadeva", -8.9, -0.4, C["watcher"], "S"),
]
ACT_A = {"bhima": ("Bhima", C["bhima"], "Bh", None),
         "duryodhana": ("Duryodhana", C["duryodhana"], "D", C["dur_accent"])}

# Beat skeleton (fixed by the brief) + plain-English notes for the legend.
BEATS_A = [
    dict(id="B1", t=(0, 15), shot="E22-10-01", title="Approach, bull-like charge, first clash",
         notes=["0-4 s: enter at x = -8 / +8; roars; first stalking steps.",
                "4-8 s: bull-like charge to the centre (speed ramp 6-8 s).",
                "9.0 s: maces meet at (0, 0, 1.9 m): thunderclap + sparks.",
                "9-15 s: recoil, guard, then out onto the two mandalas."]),
    dict(id="B2", t=(15, 30), shot="E22-10-02", title="Mandalas: circling, advancing, receding, feints",
         notes=["Bhima: LEFT mandala, centre (-3, 0), r 1.4 m, counter-clockwise.",
                "Duryodhana: RIGHT mandala, centre (+3, 0), r 1.4 m, clockwise, faster (2 loops to 1.6).",
                "21.4 s: Duryodhana's feint (F); Bhima blocks, then whirls his mace (23.2 s).",
                "No contact in this beat."]),
    dict(id="B3", t=(30, 45), shot="E22-10-03",
         title="Duryodhana's blow to Bhima's head; Bhima does not move an inch",
         notes=["31.5 s: Duryodhana pivots and reverses direction (show of skill).",
                "36.0 s: Bhima plants on his mark (-1.75, 0) and does not move until 50 s.",
                "38.0 s: the round mace glances off Bhima's crown in sparks.",
                "45.0 s (frame 1080): BOTH in GUARD at (-1.75, 0) / (+1.75, 0)."]),
    dict(id="B4", t=(45, 60), shot="E22-10-04",
         title="Bhima hurls his mace; the Kausika jump; blow to Bhima's chest",
         notes=["50.0 s: Bhima hurls the mace flat along +X.",
                "50.3-52.8 s: Duryodhana jumps aside to +Y (Kausika move, apex 51.0 s), then hops back in.",
                "53.5 s: driving blow to Bhima's chest plate; Bhima stands stupefied.",
                "57-60 s: Bhima rushes to his mace (picked up 59.2 s); Duryodhana waits: no blow at an unarmed man."]),
    dict(id="B5", t=(60, 75), shot="E22-10-05",
         title="Flank blow, forehead blow, the fall of the sala tree",
         notes=["63.0 s: Bhima's side swing to the flank plate; Duryodhana to his knees (64.3 s).",
                "66.0 s: he rises; 68.0 s: blow to Bhima's forehead band; Bhima holds.",
                "70.9 s: Bhima's diagonal blow to the shoulder plate; 71.5 s Duryodhana lands full length (fall pad).",
                "74.0 s: rises like an elephant from a lake."]),
    dict(id="B6", t=(75, 90), shot="E22-10-06",
         title="Bhima knocked down, the coat of mail breaks, flowers fall, Bhima rises",
         notes=["75.8-77.3 s: Duryodhana's quick clockwise arc, then in on the diagonal.",
                "78.0 s: blow to the chest mail; it splits (armour only, no wound, no blood).",
                "79-81 s: roar; from 81 s flowers fall, Apsaras cry out.",
                "85 s: Bhima wipes his face (hand comes away clean); 88 s: rises on the mace."]),
]
BEAT_RANGE_A = {b["id"]: b["t"] for b in BEATS_A}
SHOT_TO_BEAT_A = {b["shot"]: b["id"] for b in BEATS_A}

# Fallback blocking (used only if moves.json is missing): (t, x, y)
FALLBACK_KEYS = {
    "bhima": [(0, -8, 0), (8, -2.1, 0), (9, -1.55, 0), (15, -3.7, 1.2), (30, -4.3, 0.5), (36, -1.75, 0),
              (50, -1.55, 0), (56, -2.0, -0.1), (59.2, 0.85, -0.1), (63, 0.8, 0.15), (75, 1.0, 0.1), (78.9, 0, 0), (90, 0.2, 0)],
    "duryodhana": [(0, 8, 0), (8, 2.2, 0), (9, 1.55, 0), (15, 3.7, 1.2), (30, 2.3, -1.2), (38, 1.05, -0.15), (45, 1.75, 0),
                   (51, 2.0, 1.4), (53.5, 0.9, 0.85), (59.2, 2.9, 1.4), (63, 3.2, 0.4), (71.5, 3.9, 0.3), (78, 3.15, 0.3), (90, 2.8, 0.1)],
}
HOLD_POSES = {"STUPEFIED": "stupefied", "KNEEL_MACE_PLANTED": "on his knees", "ROAR_RAISED": "roar",
              "ABSORB_PLANTED": "does not move", "WIPE_FACE": "wipes face", "AMAZED_GUARD": "amazed",
              "STAND_OVER": "waits", "WHIRL_OVERHEAD": "whirls mace", "REVERSE_PIVOT": "reverses",
              "RISE_ELEPHANT": "rises", "RISE_STEADY": "rises"}


def load_moves():
    """Root keys per fighter from battle_mace_duel/moves.json (the animation's keys win)."""
    path = os.path.join(BATTLE_DIR, "moves.json")
    keys, props = {}, {}
    try:
        with open(path) as f:
            d = json.load(f)
        for who in ("bhima", "duryodhana"):
            ks = []
            for k in d["keys"][who]:
                p = k.get("pos", [0, 0, 0]) + [0, 0, 0]
                ks.append(dict(t=float(k["t"]), x=float(p[0]), y=float(p[1]), z=float(p[2]),
                               pose=str(k.get("pose", "")), face=float(k.get("facing_deg", 0 if who == "bhima" else 180)),
                               note=str(k.get("note", ""))))
            keys[who] = sorted(ks, key=lambda r: r["t"])
        props = d.get("props", {})
        src = "moves.json"
    except Exception as e:
        print("  moves.json not usable (%s); using fallback blocking" % e)
        for who, ks in FALLBACK_KEYS.items():
            keys[who] = [dict(t=t, x=x, y=y, z=0.0, pose="", face=0 if who == "bhima" else 180, note="") for t, x, y in ks]
        src = "fallback table"
    return keys, props, src


def interp_key(ks, t):
    if t <= ks[0]["t"]:
        return dict(ks[0], t=t)
    for a, b in zip(ks, ks[1:]):
        if a["t"] <= t <= b["t"]:
            f = 0 if b["t"] == a["t"] else (t - a["t"]) / (b["t"] - a["t"])
            return dict(a, t=t, x=a["x"] + (b["x"] - a["x"]) * f, y=a["y"] + (b["y"] - a["y"]) * f,
                        z=a["z"] + (b["z"] - a["z"]) * f, note="", pose=a["pose"] if f < 1 else b["pose"],
                        face=a["face"] if f < 0.5 else b["face"])
    return dict(ks[-1], t=t)


def beat_keys(ks, t0, t1):
    inside = [k for k in ks if t0 < k["t"] < t1]
    return [interp_key(ks, t0)] + inside + [interp_key(ks, t1)]


def contacts(keys, t0, t1):
    out, seen = [], set()
    for who in ("bhima", "duryodhana"):
        other = "duryodhana" if who == "bhima" else "bhima"
        for k in keys[who]:
            if not (t0 <= k["t"] < t1) or not k["note"].startswith("CONTACT"):
                continue
            striker = k["pose"].startswith(("STRIKE", "CLASH"))
            if not striker:
                continue
            tk = round(k["t"], 2)
            o = interp_key(keys[other], k["t"])
            if k["pose"].startswith("CLASH"):
                if tk in seen:
                    continue
                pt = ((k["x"] + o["x"]) / 2, (k["y"] + o["y"]) / 2)
                lab = "maces meet: thunderclap + sparks"
            else:
                dx, dy = k["x"] - o["x"], k["y"] - o["y"]
                dd = math.hypot(dx, dy) or 1
                pt = (o["x"] + 0.35 * dx / dd, o["y"] + 0.35 * dy / dd)
                txt = k["note"].split(":", 1)[-1] if ":" in k["note"] else k["note"]
                txt = txt.split(" ", 1)[1] if txt.strip().startswith("f") is False and False else txt
                txt = " ".join(w for w in txt.split() if not (w.startswith("f") and w[1:].isdigit()))
                txt = txt.replace("CONTACT", "").strip()
                lab = "%s: %s" % (ACT_A[who][0], txt.rstrip(".")[:60])
            seen.add(tk)
            out.append(dict(t=k["t"], x=pt[0], y=pt[1], who=who, sx=k["x"], sy=k["y"], tx=o["x"], ty=o["y"],
                            pose=k["pose"], label=lab))
    return sorted(out, key=lambda c: c["t"])


def face_between(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def draw_ring(cv, v, full=True):
    cv.circle(v.P(0, 0), RING_R * v.s, fill="#FBF7EE", outline=C["ring"], width=3)
    if full:
        cv.circle(v.P(0, 0), (RING_R - 0.6) * v.s, outline=lighten(C["ring"], 0.5), width=1, dash=(6, 6))


def draw_mandalas(cv, v, strong=False):
    for k, (cx, cy, r) in MANDALA.items():
        col = ACT_A[k][1]
        clipped_circle(cv, v.P(cx, cy), r * v.s, lighten(col, 0.3 if strong else 0.6), 2.5 if strong else 1.5,
                       dash=(8, 5))
        ccw = k == "bhima"
        for base in (45, 225):
            a1 = base + (30 if ccw else -30)
            pts = [v.P(cx + r * math.cos(math.radians(base + (a1 - base) * i / 8)),
                       cy + r * math.sin(math.radians(base + (a1 - base) * i / 8))) for i in range(9)]
            arrow_head(cv, pts[-1], pts[-3], lighten(col, 0.2 if strong else 0.45), 11)


def draw_battle_overview(cams, keys, src):
    cv = Canvas()
    v = View(0, 0, 20.2, 20.2)
    title_bar(cv, "The Mace Duel - floor plan overview (S6E22 sc10, 0-90 s)",
              "Samantapanchaka duel ground, seen from above. Ring radius 9 m, centre at origin. "
              "Bhima always frame-LEFT (cameras on the -Y side).")
    frame_plot(cv)
    grid(cv, v)
    draw_ring(cv, v)
    # 180-degree line
    cv.line([v.P(-8.6, 0), v.P(8.6, 0)], "#C9B9A0", 1.5, dash=(12, 6))
    cv.text(v.P(5.8, -0.45), "180-degree line (X axis)", size=10, color="#8A7A60", anchor="mm")
    draw_mandalas(cv, v, strong=True)
    for k, (cx, cy, r) in MANDALA.items():
        cv.text(v.P(cx, cy - r - 0.5), "%s mandala" % ACT_A[k][0], size=13, color=ACT_A[k][1], anchor="mm", bold=True)
        cv.text(v.P(cx, cy - r - 0.95), "counter-clockwise" if k == "bhima" else "clockwise", size=11,
                color=ACT_A[k][1], anchor="mm")
    # faint full-length paths
    for who, ks in keys.items():
        cv.line([v.P(k["x"], k["y"]) for k in ks], lighten(ACT_A[who][1], 0.6), 1.5)
    actor_marker(cv, v, -1.75, 0, 0, C["bhima"], "Bh")
    actor_marker(cv, v, 1.75, 0, 180, C["duryodhana"], "D", accent=C["dur_accent"])
    cv.text(v.P(0, 0.75), "GUARD at 45.0 s", size=11, color=C["note"], anchor="mm")
    s_b, s_d = keys["bhima"][0], keys["duryodhana"][0]
    actor_marker(cv, v, s_b["x"], s_b["y"], s_b["face"], C["bhima"], "Bh", solid=False)
    actor_marker(cv, v, s_d["x"], s_d["y"], s_d["face"], C["duryodhana"], "D", solid=False)
    cv.text(v.P(s_b["x"], s_b["y"] - 0.8), "start 0 s", size=11, color=C["bhima"], anchor="mm")
    cv.text(v.P(s_d["x"], s_d["y"] - 0.8), "start 0 s", size=11, color=C["duryodhana"], anchor="mm")
    for c in contacts(keys, 0, 90.01):
        star(cv, v.P(c["x"], c["y"]), 8, C["impact"])
    for name, x, y, col, letter in WATCHERS:
        actor_marker(cv, v, x, y, face_between((x, y), (0, 0)), col, letter, r_m=0.34)
        if abs(x) < 0.5:
            cv.text(v.P(x, y - 0.75), name, size=12, color=col, anchor="mm", bold=True)
        else:
            px, py = v.P(x, y)
            cv.text((px + 20, py), name, size=12, color=col, anchor="lm", bold=True)
    cv.text(v.P(-6.5, -2.2), "Pandavas + Krishna on Bhima's side", size=11, color=C["note"], anchor="mm")
    cv.text(v.P(-6.5, -2.65), "(at the ring edge, wides only)", size=11, color=C["note"], anchor="mm")
    cv.text(v.P(0, 7.9), "Balarama back centre; kings seated round the ring", size=11, color=C["note"], anchor="mm")
    scale_bar(cv, v, 2)

    lg = Legend(cv)
    lg.swatch(C["bhima"], "Bhima (198 cm, octagonal mace)")
    lg.swatch(C["duryodhana"], "Duryodhana (186 cm, round mace)", accent=C["dur_accent"])
    lg.swatch(C["bhima"], "start position (hollow)", "hollow")
    lg.swatch(lighten(C["bhima"], 0.3), "mandala, arrows = direction", "dash")
    lg.swatch(C["impact"], "impact point (all beats)", "star")
    lg.swatch(C["krishna"], "Krishna")
    lg.swatch(C["balarama"], "Balarama")
    lg.swatch(C["watcher"], "Pandavas: Y, A, N, S")
    if cams is None:
        lg.note("Cameras: coverage.json not available at draw time; none plotted.", color="#9A3B00")
    else:
        lg.note("Cameras: %d sub-shots in coverage.json, drawn on the per-beat plans." % len(cams))
    lg.gap(6)
    lg.note("Beats (fixed times):", size=12, color=C["ink"], bold=True)
    for b in BEATS_A:
        lg.note("%s %d-%d s  %s" % (b["id"], b["t"][0], b["t"][1], b["title"]), gap=15)
    lg.gap(4)
    lg.note("Footpaths from %s (root keys). Grid = 1 m. +X right, +Y up the page, Z up." % src)
    lg.note("Canon: Ganguli, Shalya Parva (B09) 7564-7721.")
    return cv


def draw_battle_beat(b, cams, keys, props, src):
    cv = Canvas()
    t0, t1 = b["t"]
    bk = {who: beat_keys(ks, t0, t1) for who, ks in keys.items()}
    cts = contacts(keys, t0, t1 if t1 < 90 else 90.01)
    pts = [(k["x"], k["y"]) for who in bk for k in bk[who]] + [(c["x"], c["y"]) for c in cts]
    throw = None
    g = props.get("gada_bhima", {}) if isinstance(props, dict) else {}
    if g.get("thrown_at") is not None and t0 <= float(g["thrown_at"]) < t1 and g.get("lands"):
        tb = interp_key(keys["bhima"], float(g["thrown_at"]))
        lp = g["lands"].get("pos", [0, 0])
        throw = ((tb["x"], tb["y"]), (float(lp[0]), float(lp[1])), float(g["thrown_at"]), float(g["lands"].get("t", 0)),
                 g.get("picked_up"))
        pts.append(throw[1])
    pts += [tuple(c["pos"]) for c in beat_cams(cams, b["id"]) if math.hypot(*c["pos"]) <= 4.5]
    v = fit_view(pts, margin=1.6, min_w=9.0)
    title_bar(cv, "%s  %d-%d s  (%s)  %s" % (b["id"], t0, t1, b["shot"], b["title"]),
              "The Mace Duel, S6E22 sc10. Frames %d-%d at 24 fps. Top view, metres. Footpaths from %s." % (
                  t0 * 24, t1 * 24 - 1, src))
    frame_plot(cv)
    grid(cv, v, 0.5 if v.s > 60 else 1.0)
    clipped_circle(cv, v.P(0, 0), RING_R * v.s, C["ring"], 2.5, dash=(10, 6))
    x0w = v.cx - (PLOT[2] - PLOT[0]) / 2 / v.s
    x1w = v.cx + (PLOT[2] - PLOT[0]) / 2 / v.s
    cv.line([v.P(max(-RING_R, x0w), 0), v.P(min(RING_R, x1w), 0)], "#E3D8C6", 1.2, dash=(12, 6))
    draw_mandalas(cv, v, strong=(b["id"] in ("B2", "B3")))

    # weapon arcs (under the paths): forehand from the striker's right side through the target line
    for c in cts:
        pairs = [(c["who"], c["sx"], c["sy"], c["tx"], c["ty"])]
        if c["pose"].startswith("CLASH"):
            pairs.append(("duryodhana" if c["who"] == "bhima" else "bhima", c["tx"], c["ty"], c["sx"], c["sy"]))
        for who, sx, sy, tx, ty in pairs:
            d = math.degrees(math.atan2(ty - sy, tx - sx))
            a0, a1 = d - 115, d + 20
            r = 1.35
            arc = [v.P(sx + r * math.cos(math.radians(a0 + (a1 - a0) * i / 24)),
                       sy + r * math.sin(math.radians(a0 + (a1 - a0) * i / 24))) for i in range(25)]
            cv.line(arc, lighten(ACT_A[who][1], 0.5), 9)
            arrow_head(cv, arc[-1], arc[-3], lighten(ACT_A[who][1], 0.2), 16)

    # footpaths
    for who, ks in bk.items():
        name, col, letter, acc = ACT_A[who]
        pix = []
        for k in ks:
            p = v.P(k["x"], k["y"])
            if not pix or math.dist(pix[-1], p) > 0.5:
                pix.append(p)
        if len(pix) >= 2:
            path_with_arrow(cv, pix, col, 3.2, mids=False)
            # mid arrows on the longer segments
            for a, z in zip(pix, pix[1:]):
                if math.dist(a, z) > 70:
                    m = ((a[0] + z[0]) / 2, (a[1] + z[1]) / 2)
                    arrow_head(cv, m, a, col, 9)
        seen = []
        for k in ks:
            p = v.P(k["x"], k["y"])
            if k["z"] > 0.05:
                cv.circle(p, 7, fill="#FFFFFF", outline=C["dur_accent"] if who == "duryodhana" else col, width=2)
            else:
                cv.circle(p, 3, fill=col)
            if any(math.dist(p, q) < 24 for q in seen):
                continue
            seen.append(p)
            off = 15 if who == "bhima" else -15
            cv.text((p[0], p[1] + off), "%gs" % round(k["t"], 1), size=10, color=col, anchor="mm", bold=True)

    # pose tags (holds, feints, jumps, falls)
    tagged = []
    for who, ks in bk.items():
        col = ACT_A[who][1]
        for i, k in enumerate(ks):
            p = v.P(k["x"], k["y"])
            if k["pose"] == "FEINT_IN":
                cv.circle(p, 11, fill="#FFFFFF", outline=col, width=2)
                cv.text(p, "F", size=11, color=col, anchor="mm", bold=True)
                cv.text((p[0] + 14, p[1] + 22), "feint %gs" % k["t"], size=10, color=col, anchor="lm", bold=True)
            if k["pose"] == "KAUSIKA_HOP" and abs(k["t"] - 51.0) < 0.05:
                cv.text((p[0] + 10, p[1] - 34), "Kausika jump, apex %gs (airborne = ring)" % k["t"], size=11,
                        color=C["duryodhana"], anchor="lm", bold=True)
            if k["pose"] in HOLD_POSES and k["note"]:
                tagged.append("%gs %s: %s" % (k["t"], ACT_A[who][0], HOLD_POSES[k["pose"]]))
                cv.poly([(p[0], p[1] - 7), (p[0] + 7, p[1]), (p[0], p[1] + 7), (p[0] - 7, p[1])],
                        fill="#FFFFFF", outline=col, width=1.6)
        # lying on the ground
        lie = [k for k in ks if k["pose"].startswith("LIE")]
        if lie:
            k = lie[0]
            f = math.radians(k["face"])
            hx, hy = k["x"] - 0.85 * math.cos(f), k["y"] - 0.85 * math.sin(f)
            fx, fy = k["x"] + 0.85 * math.cos(f), k["y"] + 0.85 * math.sin(f)
            cv.line([v.P(fx, fy), v.P(hx, hy)], lighten(col, 0.55), max(10, 0.38 * v.s))
            cv.circle(v.P(hx, hy), max(6, 0.14 * v.s), fill=lighten(col, 0.3))
            later = [kk for kk in keys[who] if kk["t"] > lie[-1]["t"]]
            up = later[0]["t"] if later else lie[-1]["t"]
            q = v.P(k["x"], k["y"])
            cv.text((q[0], q[1] + (-0.6 * v.s if who == "duryodhana" else 0.6 * v.s) - (12 if who == "duryodhana" else -12)),
                    "on the ground %g-%gs" % (k["t"], up), size=11, color=col, anchor="mm", bold=True)

    if throw:
        (x0, y0), (x1, y1), tt, tl, tp = throw
        pix = [v.P(x0 + (x1 - x0) * i / 20, y0 + (y1 - y0) * i / 20) for i in range(21)]
        cv.line(pix, "#444444", 2.5, dash=(9, 5))
        arrow_head(cv, pix[-1], pix[-3], "#444444", 13)
        mid = v.P((x0 + x1) / 2, (y0 + y1) / 2 - 0.6)
        cv.text(mid, "Bhima's mace thrown %gs" % tt, size=11, color="#444444", anchor="mm", bold=True)
        lp = v.P(x1, y1)
        cv.rect(lp[0] - 0.75 * v.s, lp[1] - 4, lp[0] + 0.75 * v.s, lp[1] + 4, fill=C["bhima"], outline="#333333")
        cv.text((lp[0], lp[1] + 0.95 * v.s), "mace lands %gs, picked up %ss" % (tl, tp), size=10, color="#444444", anchor="mm")

    if b["id"] == "B6":
        import random
        rnd = random.Random(81)
        for _ in range(70):
            x = rnd.uniform(-1.5, 4.5)
            y = rnd.uniform(-2.4, 2.6)
            if v.inside(x, y, 20):
                cv.circle(v.P(x, y), 3.2, fill=C["flower"])
        cv.text(v.P(1.4, 2.4), "flowers fall from 81 s (soft, slow drift)", size=11, color="#B0527A", anchor="mm",
                bold=True)

    # start (hollow) and end (solid) markers
    for who, ks in bk.items():
        name, col, letter, acc = ACT_A[who]
        s, e = ks[0], ks[-1]
        if math.hypot(s["x"] - e["x"], s["y"] - e["y"]) > 0.05:
            actor_marker(cv, v, s["x"], s["y"], s["face"], col, letter, solid=False)
        actor_marker(cv, v, e["x"], e["y"], e["face"], col, letter, solid=True, accent=acc)

    for c in cts:
        p = v.P(c["x"], c["y"])
        star(cv, p, 15, C["impact"])
        lab = "%gs" % c["t"]
        cv.rect(p[0] + 14, p[1] - 32, p[0] + 14 + 8 * len(lab) + 8, p[1] - 14, fill="#FFF6D6", outline="#E0C060")
        cv.text((p[0] + 18, p[1] - 23), lab, size=12, color="#7A4F00", anchor="lm", bold=True)

    drawn = draw_cameras(cv, v, cams, b["id"])
    scale_bar(cv, v, top=True)

    lg = Legend(cv)
    lg.swatch(C["bhima"], "Bhima")
    lg.swatch(C["duryodhana"], "Duryodhana", accent=C["dur_accent"])
    lg.swatch(C["ink"], "start of beat (hollow)", "hollow")
    lg.swatch(C["ink"], "footpath (dots = keys, times)", "line")
    lg.swatch(lighten(C["bhima"], 0.45), "mace swing arc", "arc")
    lg.swatch(C["impact"], "impact point + time", "star")
    camera_legend(lg, cams, drawn, b["id"])
    lg.gap(6)
    lg.note("Action:", size=12, color=C["ink"], bold=True)
    for n in b["notes"]:
        lg.note("- " + n, gap=15)
        lg.gap(2)
    lg.gap(4)
    lg.note("Impacts:", size=12, color=C["ink"], bold=True)
    for c in cts or [dict(t="-", label="none (no contact in this beat)")]:
        lg.note("%s s  %s" % (c["t"], c["label"]), gap=15)
    if tagged:
        lg.gap(4)
        lg.note("Holds and moments (diamonds):", size=12, color=C["ink"], bold=True)
        lg.note("; ".join(sorted(tagged, key=lambda s_: float(s_.split("s")[0]))), gap=14)
    lg.gap(4)
    lg.note("Safety: contact lands on armour, crown, mace or ground only; no blood, no wounds, no bone sounds.")
    return cv


# ======================================================================
#  B. DANCE: BRIHANNALA'S LESSON
# ======================================================================
HALL = (-7.0, -5.0, 7.0, 5.0)
PILLARS = [(x, y) for x in (-4.5, -1.5, 1.5, 4.5) for y in (-4.2, 4.2)]
LAMPS = [(x, y) for x in (-3.0, 0.0, 3.0) for y in (-4.7, 4.7)] + [(-6.7, 0.0), (6.7, 0.0)]
BED = (5.2, 3.2, 6.8, 4.4)  # x0, y0, x1, y1: centred (6.0, 3.8) as in shot_list.md, +X +Y corner

D_ACT = {
    "bri": ("Brihannala", C["brihannala"], "Br"),
    "utt": ("Uttara", C["uttara"], "U"),
    "m1": ("Maiden 1", C["m1"], "1"),
    "m2": ("Maiden 2", C["m2"], "2"),
    "m3": ("Maiden 3", C["m3"], "3"),
    "m4": ("Maiden 4", C["m4"], "4"),
}
LINE = {"m1": (-2, -1), "m2": (-1, -1), "utt": (0, -1), "m3": (1, -1), "m4": (2, -1)}
VFORM = {"utt": (0.0, -0.2), "m2": (-1.0, -1.0), "m3": (1.0, -1.0), "m1": (-2.0, -1.8), "m4": (2.0, -1.8)}


def circ_pos(i, n=5, r=1.8, cx=0.0, cy=-1.0, rot=90.0):
    a = math.radians(rot + 360.0 * i / n)
    return (cx + r * math.cos(a), cy + r * math.sin(a))


CIRCLE_ORDER = ["utt", "m2", "m1", "m4", "m3"]  # counter-clockwise from the top
CIRC = {k: circ_pos(i) for i, k in enumerate(CIRCLE_ORDER)}
FINAL = {"utt": (0.0, 0.0), "m2": (-1.1, -0.8), "m3": (1.1, -0.8), "m1": (-2.1, -1.5), "m4": (2.1, -1.5)}

BEATS_B = [
    dict(id="D1", t=(0, 10), cycles="1-2", title="Hall establishing; invocation in a line",
         paths={"bri": [(0, 0, 3.0), (10, 0, 3.0)], **{k: [(0, *p), (10, *p)] for k, p in LINE.items()}},
         facing={"bri": -90, "default": 90},
         sams=[0, 5],
         notes=["Brihannala keeps time: palm claps and recited syllables.",
                "Girls in a line at y = -1 facing the teacher (+Y).",
                "Invocation: stillness, then eyes, neck, hands (hastas).",
                "No travel; spacing 1 m between dancers."]),
    dict(id="D2", t=(10, 30), cycles="3-6", title="Teaching: demonstrate, mirror, slip, correction, clean repeat",
         paths={"bri": [(10, 0, 3.0), (11.5, 0, 2.2), (15, 0, 2.2), (17, 0, 3.0), (21.25, 0, 3.0), (22.5, 0, 1.2), (24.5, 0, 1.2), (26, 0, 3.0), (30, 0, 3.0)],
                "utt": [(10, 0, -1.0), (15, 0, -1.0), (16, 0, 0.3), (20, 0, 0.3), (30, 0, 0.3)],
                **{k: [(10, *p), (30, *p)] for k, p in LINE.items() if k != "utt"}},
         facing={"bri": -90, "default": 90},
         marks=[("utt", 0.0, 0.3, "slip 21.25 s; arm line corrected 22.5 s"), ("bri", 0.0, 2.2, "demo 10-15 s"), ("bri", 0.0, 1.2, "correction 22.5-24.5 s")],
         sams=[10, 15, 20, 25],
         notes=["Cycle 3 (10-15 s): Brihannala steps in and demonstrates the phrase.",
                "Cycle 4 (15-20 s): Uttara steps out of the line and mirrors.",
                "Cycle 5 (20-25 s): the slip on 21.25 s; Brihannala walks to (0, 1.2), lifts her own arm to show the line; light guiding touch at the forearm only.",
                "Cycle 6 (25-30 s): clean repeat; maidens mark the phrase in place."]),
    dict(id="D3", t=(30, 55), cycles="7-11", title="Ensemble: line -> V -> circle; double speed from 40 s",
         paths={"bri": [(30, 0, 3.0), (55, 0, 3.0)],
                **{k: [(30, *(LINE[k] if k != "utt" else (0, 0.3))), (31.5, *LINE[k]), (35, *VFORM[k]), (40, *CIRC[k]), (55, *CIRC[k])]
                   for k in ["utt", "m1", "m2", "m3", "m4"]}},
         facing={"bri": -90, "default": 90},
         ghosts=[("line", 31.5, LINE), ("V", 35, VFORM)],
         sams=[30, 35, 40, 45, 50],
         notes=["30-31.5 s: Uttara rejoins the line at y = -1.",
                "Cycle 7 (30-35 s): line re-forms into the V: Uttara apex (0, -0.2), maidens (+/-1, -1.0), (+/-2, -1.8).",
                "Cycle 8 (35-40 s): the V opens into a circle, r = 1.8 m, centre (0, -1).",
                "40 s: the phrase at double speed; 40-55 s the circle dances in place, faces in turn to the teacher.",
                "Brihannala stays on her spot (0, 3) and keeps the double-time count."]),
    dict(id="D4", t=(55, 70), cycles="12-14", title="Climax: rapid footwork, turns, final pose on the sam at 70.0 s",
         paths={"bri": [(55, 0, 3.0), (70, 0, 3.0)],
                **{k: [(55, *CIRC[k])] + [(55 + 8 * f / 12, *circ_pos(CIRCLE_ORDER.index(k), rot=90 + 360 * f / 12))
                                           for f in range(1, 13)] + [(70, *FINAL[k])]
                   for k in ["utt", "m1", "m2", "m3", "m4"]}},
         facing={"bri": -90, "default": 90},
         spins=[(k, *FINAL[k]) for k in ["utt", "m1", "m2", "m3", "m4"]],
         sams=[55, 60, 65, 70],
         notes=["55-63 s: the circle travels one full turn counter-clockwise with rapid footwork.",
                "63-68 s: dancers peel off to their final marks with turns (spin marks).",
                "70.0 s: final pose lands exactly on the sam.",
                "Final arc: Uttara centre front, maidens stepped back in a shallow V."]),
    dict(id="D5", t=(70, 75), cycles="15", title="Held tableau; Brihannala's quiet pride; drift to the bedstead",
         paths={"bri": [(70, 0, 3.0), (75, 0, 2.8)], **{k: [(70, *FINAL[k]), (75, *FINAL[k])] for k in FINAL}},
         facing={"bri": -90, "default": 90},
         drift=True,
         sams=[70],
         notes=["Dancers hold the final pose (stillness, breath only).",
                "Brihannala, still on her spot, half a step toward the pupils: quiet pride (she regards her pupil as a daughter).",
                "72.5-75 s: camera (01p) drifts past her to the wooden bedstead at (6.0, 3.8) (pays off in sc07).",
                "Teacher and pupil only; modest staging, no body-focused framing."]),
]
BEAT_RANGE_B = {b["id"]: b["t"] for b in BEATS_B}
SHOT_TO_BEAT_B = {}


def draw_hall(cv, v):
    x0, y0, x1, y1 = HALL
    a, b = v.P(x0, y1), v.P(x1, y0)
    cv.rect(a[0], a[1], b[0], b[1], fill="#FBF7EE", outline="#7A6A55", width=4)
    # doorway (south wall centre)
    d0, d1 = v.P(-1.0, y0), v.P(1.0, y0)
    cv.line([d0, d1], "#FBF7EE", 6)
    cv.text((v.P(0, y0)[0], v.P(0, y0)[1] + 14), "doorway", size=10, color=C["note"], anchor="mm")
    # bedstead
    bx0, by0, bx1, by1 = BED
    p, q = v.P(bx0, by1), v.P(bx1, by0)
    cv.rect(p[0], p[1], q[0], q[1], fill=lighten(C["wood"], 0.35), outline=C["wood"], width=2.5)
    for xx in (bx0 + 0.15, bx1 - 0.15):
        for yy in (by0 + 0.15, by1 - 0.15):
            cv.circle(v.P(xx, yy), 4, fill=C["wood"])
    cv.text(v.P((bx0 + bx1) / 2, (by0 + by1) / 2), "bedstead", size=11, color="#FFFFFF", anchor="mm", bold=True)
    for (x, y) in PILLARS:
        c = v.P(x, y)
        r = 0.3 * v.s
        cv.circle(c, r, fill=C["pillar"], outline="#5A4C3B", width=1.5)
    for (x, y) in LAMPS:
        c = v.P(x, y)
        cv.circle(c, 0.42 * v.s, fill=lighten(C["lamp"], 0.8))
        cv.circle(c, 5, fill=C["lamp"], outline="#9A5A00", width=1)


def draw_dance_overview(cams):
    cv = Canvas()
    v = View(0, 0, 15.0, 11.4)
    title_bar(cv, "Brihannala's Lesson - floor plan overview (S4E15 sc03, 0-75 s)",
              "Virata's dancing hall, 14 x 10 m, seen from above. Formation centre at origin. "
              "96 BPM, 8-beat cycle = 5.0 s.")
    frame_plot(cv)
    grid(cv, v)
    draw_hall(cv, v)
    # formation footprints
    for k, (x, y) in LINE.items():
        cv.circle(v.P(x, y), 6, fill=lighten(D_ACT[k][1], 0.5))
    for k, (x, y) in CIRC.items():
        cv.circle(v.P(x, y), 6, fill=lighten(D_ACT[k][1], 0.5))
    cv.circle(v.P(0, -1.0), 1.8 * v.s, outline="#BBBBBB", width=1, dash=(4, 4))
    cv.text(v.P(0, -3.15), "circle footprint r 1.8 m (D3-D4)", size=10, color=C["note"], anchor="mm")
    # dancers at start
    actor_marker(cv, v, 0, 3.0, -90, C["brihannala"], "Br")
    cv.text(v.P(0, 3.6), "Brihannala's spot (0, 3) facing -Y", size=12, color=C["brihannala"], anchor="mm", bold=True)
    for k, (x, y) in LINE.items():
        actor_marker(cv, v, x, y, 90, D_ACT[k][1], D_ACT[k][2])
    cv.text(v.P(0, -1.75), "pupils' line y = -1 facing +Y (Uttara at x = 0)", size=12, color=C["uttara"], anchor="mm",
            bold=True)
    cv.text(v.P(-4.5, 3.55), "pillar", size=10, color=C["note"], anchor="mm")
    cv.text(v.P(-3.0, 4.15), "lamp", size=10, color="#9A5A00", anchor="mm")
    scale_bar(cv, v, 2)

    lg = Legend(cv)
    for k in ("bri", "utt", "m1", "m2", "m3", "m4"):
        lg.swatch(D_ACT[k][1], D_ACT[k][0])
    lg.swatch(C["pillar"], "pillar (8)")
    lg.swatch(C["lamp"], "lamp (8)")
    lg.swatch(lighten(C["wood"], 0.35), "wooden bedstead (NE corner)", "square")
    if cams is None:
        lg.note("Cameras: coverage.json not available at draw time; none plotted.", color="#9A3B00")
    else:
        lg.note("Cameras: %d sub-shots in coverage.json, drawn on the per-beat plans." % len(cams))
    lg.gap(6)
    lg.note("Beats (sam at t = 0, 5, 10 ... 70 s):", size=12, color=C["ink"], bold=True)
    for b in BEATS_B:
        lg.note("%s %d-%d s (cycles %s) %s" % (b["id"], b["t"][0], b["t"][1], b["cycles"], b["title"]), gap=15)
    lg.gap(4)
    lg.note("Formation: line (0-31.5 s) -> V (35 s) -> circle (40-63 s) -> final arc on the sam at 70.0 s. Positions match dance_brihannala/shot_list.md.")
    lg.note("Teacher LEFT/upstage, pupils facing her. Teacher and pupil only; modest staging.")
    lg.note("Canon: Ganguli, Virata Parva (B04) 917-967, 1963-1967.")
    return cv


def draw_dance_beat(b, cams):
    cv = Canvas()
    v = View(0, 0, 15.0, 11.4)
    title_bar(cv, "%s  %d-%d s  (cycles %s)  %s" % (b["id"], b["t"][0], b["t"][1], b["cycles"], b["title"]),
              "Brihannala's Lesson, S4E15 sc03 (shot E15-03-01). Frames %d-%d at 24 fps. Top view, metres." % (
                  b["t"][0] * 24, b["t"][1] * 24 - 1))
    frame_plot(cv)
    grid(cv, v)
    draw_hall(cv, v)
    # ghosts of earlier formations
    for (name, t, form) in b.get("ghosts", []):
        for k, (x, y) in form.items():
            cv.circle(v.P(x, y), 0.26 * v.s, fill="#FFFFFF", outline=lighten(D_ACT[k][1], 0.4), width=1.5, dash=(3, 3))
        xs = [p[0] for p in form.values()]
        ys = [p[1] for p in form.values()]
        lab_y = min(ys) - 0.55 if name == "line" else max(ys) + 0.5
        cv.text(v.P(max(xs) + 0.55, lab_y), "%s @ %gs" % (name, t), size=11, color=C["note"], anchor="lm", bold=True)
    if b["id"] in ("D3", "D4"):
        cv.circle(v.P(0, -1.0), 1.8 * v.s, outline="#BBBBBB", width=1, dash=(4, 4))
    # paths
    for k, wp in b["paths"].items():
        name, col, letter = D_ACT[k]
        xy = []
        for (_, x, y) in wp:
            if not xy or math.dist(xy[-1], (x, y)) > 1e-3:
                xy.append((x, y))
        if len(xy) < 2:
            continue
        smooth = catmull(xy, 8) if len(xy) < 12 else catmull(xy, 3)
        pix = [v.P(*p) for p in smooth]
        path_with_arrow(cv, pix, col, 2.6, mids=len(xy) > 3)
        shown = []
        for (t, x, y) in wp:
            p = v.P(x, y)
            if any(math.dist(p, q) < 30 for q in shown):
                continue
            if len(wp) > 8 and t not in (wp[0][0], wp[-1][0], 63):
                continue
            shown.append(p)
            cv.text((p[0] + 13, p[1] + 14), "%gs" % t, size=10, color=col, anchor="lm", bold=True)
    # spin marks
    for (k, x, y) in b.get("spins", []):
        c = v.P(x, y)
        r = 0.42 * v.s
        arc = [(c[0] + r * math.cos(math.radians(a)), c[1] - r * math.sin(math.radians(a))) for a in range(20, 330, 15)]
        cv.line(arc, lighten(D_ACT[k][1], 0.2), 1.8)
        arrow_head(cv, arc[-1], arc[-2], lighten(D_ACT[k][1], 0.2), 8)
    # marks
    for (k, x, y, lab) in b.get("marks", []):
        p = v.P(x, y)
        cv.text((p[0] - 26, p[1] + (26 if k == "utt" else -24)), lab, size=11, color=D_ACT[k][1],
                anchor="rm", bold=True)
    if b.get("drift"):
        pix = [v.P(*p) for p in catmull([(-2.6, 2.1), (1.5, 1.9), (4.9, 3.4)], 10)]
        cv.line(pix, C["camera"], 2.5, dash=(10, 6))
        arrow_head(cv, pix[-1], pix[-3], C["camera"], 13)
        cv.text(v.P(2.4, 1.45), "camera drift to the bedstead (70-75 s)", size=11, color=C["camera"], anchor="mm",
                bold=True)
    # end markers (and hollow start markers where they moved)
    face = b["facing"]
    for k, wp in b["paths"].items():
        name, col, letter = D_ACT[k]
        s, e = wp[0], wp[-1]
        fdeg = face.get(k, face["default"])
        if math.dist(s[1:], e[1:]) > 0.05:
            actor_marker(cv, v, s[1], s[2], fdeg, col, letter, solid=False, r_m=0.26)
        actor_marker(cv, v, e[1], e[2], fdeg, col, letter, solid=True, r_m=0.28)
    # sam strip (timeline) along the top of the plot
    t0, t1 = b["t"]
    x0p, x1p, yp = PLOT[0] + 20, PLOT[2] - 20, PLOT[1] + 18
    cv.rect(x0p - 10, yp - 13, x1p + 10, yp + 15, fill="#FFFFFF", outline="#DDDDDD")
    cv.line([(x0p, yp), (x1p, yp)], "#999999", 2)
    span = max(t1 - t0, 1)
    tt = t0
    while tt <= t1 + 1e-6:
        px = x0p + (x1p - x0p) * (tt - t0) / span
        is_sam = abs((tt / 5.0) - round(tt / 5.0)) < 1e-6
        cv.line([(px, yp - (7 if is_sam else 3)), (px, yp + (7 if is_sam else 3))], C["ink"] if is_sam else "#999999",
                2 if is_sam else 1)
        if is_sam:
            cv.text((px, yp + 10), "sam %gs" % tt, size=9, color=C["ink"], anchor="mt")
        tt += 5.0 / 8.0
    if b["id"] == "D3":
        px = x0p + (x1p - x0p) * (40 - t0) / span
        cv.text((px + 4, yp - 8), "x2 speed", size=9, color="#9A3B00", anchor="lb", bold=True)

    drawn = draw_cameras(cv, v, cams, b["id"])
    scale_bar(cv, v, 2)

    lg = Legend(cv)
    for k in ("bri", "utt", "m1", "m2", "m3", "m4"):
        lg.swatch(D_ACT[k][1], D_ACT[k][0])
    lg.swatch(C["ink"], "start of beat (hollow)", "hollow")
    lg.swatch(C["ink"], "travel path", "line")
    camera_legend(lg, cams, drawn, b["id"])
    lg.gap(6)
    lg.note("Action:", size=12, color=C["ink"], bold=True)
    for n in b["notes"]:
        lg.note("- " + n, gap=15)
        lg.gap(2)
    lg.gap(4)
    lg.note("Timeline strip: ticks = beats (0.625 s at 96 BPM), long ticks = sam (count 1).")
    lg.note("Facing tick on each disc: pupils face +Y (the teacher) unless turning.")
    return cv


# ======================================================================
def main():
    check = "--check" in sys.argv
    outA = os.path.join(BATTLE_DIR, "floorplan")
    outB = os.path.join(DANCE_DIR, "floorplan")
    os.makedirs(outA, exist_ok=True)
    os.makedirs(outB, exist_ok=True)
    camsA = load_cameras(BATTLE_DIR, BEAT_RANGE_A, SHOT_TO_BEAT_A)
    keysA, propsA, srcA = load_moves()
    camsB = load_cameras(DANCE_DIR, BEAT_RANGE_B, SHOT_TO_BEAT_B)
    print("cameras: battle=%s dance=%s" % ("none" if camsA is None else len(camsA),
                                           "none" if camsB is None else len(camsB)))
    jobs = [(draw_battle_overview(camsA, keysA, srcA), os.path.join(outA, "overview"), True)]
    jobs += [(draw_battle_beat(b, camsA, keysA, propsA, srcA), os.path.join(outA, "%s_floorplan" % b["id"]), False) for b in BEATS_A]
    jobs += [(draw_dance_overview(camsB), os.path.join(outB, "overview"), True)]
    jobs += [(draw_dance_beat(b, camsB), os.path.join(outB, "%s_floorplan" % b["id"]), False) for b in BEATS_B]
    for cv, base, svg in jobs:
        if check:
            continue
        size = cv.to_png(base + ".png")
        msg = "%s.png %d KB" % (os.path.relpath(base, CHOREO), size // 1024)
        if svg:
            msg += ", svg %d KB" % (cv.to_svg(base + ".svg") // 1024)
        print(msg)


if __name__ == "__main__":
    main()
