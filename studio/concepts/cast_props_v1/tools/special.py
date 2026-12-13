"""Special iconographic layers ("extras") for the cast figure renderer.

API
---
special_layers(spec, view, a, uid) -> (behind_svg, front_svg)

    spec : character spec dict (SCHEMA.md). Reads spec["extras"] plus colours from
           skin, hair, beard, headgear, jewellery, mark, held, tag. An optional
           spec["extras_colors"] dict may override: blindfold, serpent, belly, water,
           wing, tail, flame, halo, rays, lotus, pot, beads, ash, tattoo.
    view : "front" | "side" (profile facing viewer's right) | "back"
    a    : anchors in cm, y down, origin at the feet midpoint:
           head_center (x,y), head_r, neck, shoulder_l, shoulder_r, hand_l, hand_r,
           hip (points are (x, y) tuples), height (cm). _l/_r are the character's own.
    uid  : prefix for gradient ids (unique per figure instance on a page).

behind_svg is drawn before the body, front_svg after it. Both are plain SVG
fragments (<g> groups with inline <defs>), no filters: softness is faked with
stacked translucent shapes so cairosvg renders it.
"""
from __future__ import annotations

import math

# ----------------------------------------------------------------------------- utils


def _f(v):
    return f"{v:.2f}"


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _rgb(t):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(x)))) for x in t)


def mix(c1, c2, t):
    a, b = _hex(c1), _hex(c2)
    return _rgb(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))


def dark(c, t=0.3):
    return mix(c, "#000000", t)


def light(c, t=0.3):
    return mix(c, "#FFFFFF", t)


def _get(d, *keys, default=None):
    for k in keys:
        if not isinstance(d, dict):
            return default
        d = d.get(k)
    return default if d is None else d


def P(*pts):
    return " ".join(f"{_f(x)},{_f(y)}" for x, y in pts)


def add(p, q, s=1.0):
    return (p[0] + q[0] * s, p[1] + q[1] * s)


def sub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def norm(v):
    L = math.hypot(v[0], v[1]) or 1.0
    return (v[0] / L, v[1] / L)


def perp(v):
    return (-v[1], v[0])


def ang(deg):
    r = math.radians(deg)
    return (math.cos(r), math.sin(r))


def crsample(pts, n=10):
    """Catmull-Rom spline through pts, n samples per segment."""
    if len(pts) < 3:
        return [lerp(pts[0], pts[-1], i / (n)) for i in range(n + 1)]
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in range(2)))
    out.append(pts[-1])
    return out


def tapered(pts, w0, w1, wfun=None):
    """Polygon path for a stroke along sampled pts with width tapering w0 -> w1."""
    n = len(pts)
    left, right = [], []
    for i, p in enumerate(pts):
        a_ = pts[max(i - 1, 0)]
        b_ = pts[min(i + 1, n - 1)]
        d = norm(sub(b_, a_))
        nn = perp(d)
        t = i / (n - 1)
        w = wfun(t) if wfun else w0 + (w1 - w0) * t
        left.append(add(p, nn, w / 2))
        right.append(add(p, nn, -w / 2))
    path = "M" + " L".join(P(q) for q in left) + " L" + " L".join(P(q) for q in reversed(right)) + " Z"
    return path, left, right


def polyline(pts):
    return "M" + " L".join(P(q) for q in pts)


def lingrad(gid, stops, x1, y1, x2, y2, user=False):
    u = ' gradientUnits="userSpaceOnUse"' if user else ""
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>' for o, c, op in _stops(stops))
    return f'<linearGradient id="{gid}" x1="{_f(x1)}" y1="{_f(y1)}" x2="{_f(x2)}" y2="{_f(y2)}"{u}>{s}</linearGradient>'


def radgrad(gid, stops, cx, cy, r, fx=None, fy=None, user=False):
    u = ' gradientUnits="userSpaceOnUse"' if user else ""
    fx = cx if fx is None else fx
    fy = cy if fy is None else fy
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>' for o, c, op in _stops(stops))
    return (f'<radialGradient id="{gid}" cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r)}" fx="{_f(fx)}" fy="{_f(fy)}"{u}>'
            f'{s}</radialGradient>')


def _stops(stops):
    for s in stops:
        if len(s) == 2:
            yield s[0], s[1], 1
        else:
            yield s


def g(body, cls="", extra=""):
    return f'<g class="{cls}"{extra}>{body}</g>'


INK = "#3A2418"  # warm painted outline


# ----------------------------------------------------------------------------- context


class Ctx:
    def __init__(self, spec, view, a, uid, extra):
        self.spec, self.view, self.a = spec, view, a
        self.uid = f"{uid}_{extra}"
        self.H = float(a.get("height", 172))
        self.k = self.H / 172.0
        self.hc = tuple(a["head_center"])
        self.r = float(a["head_r"])
        self.neck = tuple(a["neck"])
        self.sl = tuple(a["shoulder_l"])
        self.sr = tuple(a["shoulder_r"])
        self.hl = tuple(a["hand_l"])
        self.hr = tuple(a["hand_r"])
        self.hip = tuple(a["hip"])
        # screen direction of the character's own left
        if view == "front":
            self.sL = 1.0 if self.sl[0] >= self.sr[0] else -1.0
        elif view == "back":
            self.sL = -1.0 if self.sl[0] <= self.sr[0] else 1.0
        else:
            self.sL = 1.0
        self.skin = spec.get("skin") or "#B07850"
        self.metal = _get(spec, "jewellery", "metal", default="#D9A21B")
        self.accent = _get(spec, "headgear", "accent", default=None) or self.metal
        self.hair = _get(spec, "hair", "color", default="#2A1C14")
        self.xc = spec.get("extras_colors") or {}
        # real head geometry of figure.py, in head_r units (head_r = half the head height)
        kind = spec.get("kind")
        try:
            age = float(spec.get("age") or 30)
        except (TypeError, ValueError):
            age = 30.0
        self.child = kind == "child" or spec.get("build") == "child" or age < 15
        self.hrx = (0.80 if self.child else 0.72) * (1.06 if kind == "rakshasa" else 1.0)
        self.ey = self.hc[1] + (0.12 if self.child else 0.0) * self.r      # eye line
        self.my = self.hc[1] + (0.6 if self.child else 0.54) * self.r       # mouth line
        self.top = self.hc[1] - self.r                                      # crown of the skull
        self.chin = self.hc[1] + self.r
        # side view: face front at eye level and back of skull (x offsets from head_center)
        self.face_x = 0.71 * self.r
        self.back_x = -0.8 * self.r

    def hw(self, yrel):
        """Half width (cm) of the front-view head at yrel (head_r units from the centre, y down)."""
        rx = self.hrx
        jaw = 0.5 if self.spec.get("sex") == "female" else 0.6
        tab = [(-1.0, 0.0), (-0.86, 0.8 * rx), (-0.36, rx), (0.16, 0.97 * rx), (0.68, jaw), (0.94, 0.26), (1.0, 0.0)]
        yrel = max(-1.0, min(1.0, yrel))
        for (y0, w0), (y1, w1) in zip(tab, tab[1:]):
            if y0 <= yrel <= y1:
                t = (yrel - y0) / (y1 - y0)
                if y0 == -1.0:
                    return w1 * math.sqrt(t) * self.r
                return (w0 + (w1 - w0) * t) * self.r
        return 0.0

    def col(self, key, default):
        return self.xc.get(key) or default

    def gid(self, s):
        return f"{self.uid}_{s}"

    def shoulder_mid(self):
        return lerp(self.sl, self.sr, 0.5)

    def elbow(self, side):
        S = self.sl if side == "l" else self.sr
        o = self.out(side)
        return (S[0] + o * 0.035 * self.H, S[1] + 0.17 * self.H)

    def out(self, side):
        """Screen x sign pointing outward from the body on that side (front/back)."""
        if self.view == "side":
            return 1.0
        return self.sL if side == "l" else -self.sL


# ----------------------------------------------------------------------------- extras


def _halo(c):
    hx, hy = c.hc
    r = c.r
    if c.view == "side":
        hx -= 0.25 * r
    R = 2.35 * r
    gold = c.col("halo", "#F2C451")
    core = "#FFF4CF"
    d = radgrad(c.gid("g"), [(0, core, 0.95), (0.55, light(gold, 0.35), 0.7), (0.85, gold, 0.45), (1, gold, 0)],
                0.5, 0.5, 0.5)
    s = [f"<defs>{d}</defs>"]
    # soft outer bloom: stacked translucent discs
    for i in range(7):
        s.append(f'<circle cx="{_f(hx)}" cy="{_f(hy)}" r="{_f(R * (1.28 - i * 0.045))}" fill="{gold}" fill-opacity="0.06"/>')
    s.append(f'<circle cx="{_f(hx)}" cy="{_f(hy)}" r="{_f(R)}" fill="url(#{c.gid("g")})"/>')
    for rr, op, w in ((0.97, 0.75, 0.06), (0.80, 0.45, 0.03), (0.62, 0.3, 0.025)):
        s.append(f'<circle cx="{_f(hx)}" cy="{_f(hy)}" r="{_f(R * rr)}" fill="none" stroke="{dark(gold, 0.15)}" '
                 f'stroke-opacity="{op}" stroke-width="{_f(r * w)}"/>')
    # bead ring
    n = 36
    for i in range(n):
        p = add((hx, hy), ang(i * 360 / n), R * 0.885)
        s.append(f'<circle cx="{_f(p[0])}" cy="{_f(p[1])}" r="{_f(r * 0.045)}" fill="{light(gold, 0.5)}" fill-opacity="0.8"/>')
    return g("".join(s), "x-halo"), ""


def _sun_rays(c):
    hx, hy = c.hc
    r = c.r
    if c.view == "side":
        hx -= 0.3 * r
    core = c.col("rays_core", "#FFF8E1")
    rim = c.col("rays_rim", "#FFC23A")
    ray = c.col("rays", "#FFDFA0")
    defs = (radgrad(c.gid("disc"), [(0, core, 1), (0.6, light(rim, 0.55), 0.95), (0.9, rim, 0.85), (1, rim, 0.0)], 0.5, 0.5, 0.5)
            + radgrad(c.gid("ray"), [(0, light(ray, 0.4), 0.95), (0.45, ray, 0.7), (1, rim, 0.0)],
                      hx, hy, 6.4 * r, user=True))
    s = [f"<defs>{defs}</defs>"]
    n = 32
    for i in range(n):
        a0 = i * 360 / n + (0 if c.view != "back" else 5)
        long_ = i % 2 == 0
        R1 = (6.3 if long_ else 4.6) * r
        R0 = 2.3 * r
        hw = (5.2 if long_ else 3.6)
        p1 = add((hx, hy), ang(a0 - hw), R0)
        p2 = add((hx, hy), ang(a0 + hw), R0)
        tip = add((hx, hy), ang(a0), R1)
        s.append(f'<path d="M{P(p1)} L{P(tip)} L{P(p2)} Z" fill="url(#{c.gid("ray")})"/>')
    # wavy flame-rays between (thin)
    for i in range(n):
        a0 = (i + 0.5) * 360 / n
        p0 = add((hx, hy), ang(a0), 2.6 * r)
        p1 = add((hx, hy), ang(a0 + 2.5), 3.4 * r)
        p2 = add((hx, hy), ang(a0 - 2.5), 4.0 * r)
        s.append(f'<path d="M{P(p0)} Q{P(p1)} {P(p2)}" fill="none" stroke="{rim}" stroke-opacity="0.45" '
                 f'stroke-width="{_f(0.07 * r)}" stroke-linecap="round"/>')
    for i in range(6):
        s.append(f'<circle cx="{_f(hx)}" cy="{_f(hy)}" r="{_f(r * (3.6 - i * 0.12))}" fill="{rim}" fill-opacity="0.07"/>')
    s.append(f'<circle cx="{_f(hx)}" cy="{_f(hy)}" r="{_f(3.0 * r)}" fill="url(#{c.gid("disc")})"/>')
    s.append(f'<circle cx="{_f(hx)}" cy="{_f(hy)}" r="{_f(2.75 * r)}" fill="none" stroke="{rim}" stroke-width="{_f(0.08 * r)}" stroke-opacity="0.7"/>')
    return g("".join(s), "x-sun_rays"), ""


def _flame_tongue(base, n, w, h, sway, fill, op=1.0):
    t = perp(n)
    bl = add(base, t, -w / 2)
    br = add(base, t, w / 2)
    tip = add(add(base, n, h), t, sway * h)
    c1 = add(add(bl, n, h * 0.45), t, -w * 0.12)
    c2 = add(add(tip, n, -h * 0.4), t, -w * 0.35 + sway * h * 0.2)
    c3 = add(add(tip, n, -h * 0.5), t, w * 0.25)
    c4 = add(add(br, n, h * 0.4), t, w * 0.2)
    return (f'<path d="M{P(bl)} C{P(c1)} {P(c2)} {P(tip)} C{P(c3)} {P(c4)} {P(br)} Z" fill="{fill}" '
            f'fill-opacity="{op}"/>')


def _flames(c):
    H, r = c.H, c.r
    core = c.col("flame_core", "#FFE6A0")
    rim = c.col("flame", "#FF7A1E")
    ember = c.col("ember", "#C8321A")
    cx = c.hip[0] if c.view != "side" else c.hip[0] - 0.15 * r
    cy = -0.5 * H
    rx, ry = 0.3 * H, 0.52 * H
    layers = [(ember, 0.85, 1.0), (rim, 0.85, 0.72), (core, 0.9, 0.42)]
    s = []
    # soft heat glow inside the arch (stacked translucent ellipses, no filters)
    for i in range(6):
        s.append(f'<ellipse cx="{_f(cx)}" cy="{_f(cy - 0.05 * H)}" rx="{_f(rx * (1.0 - i * 0.12))}" '
                 f'ry="{_f(ry * (1.0 - i * 0.1))}" fill="{core if i > 2 else rim}" fill-opacity="0.07"/>')
    # aura ring of tongues following an arch around the figure
    n = 34
    for li, (col, op, sc) in enumerate(layers):
        for i in range(n):
            th = math.radians(142 + (i / (n - 1)) * 256)  # from lower-left over the top to lower-right
            p = (cx + rx * math.cos(th), cy + ry * math.sin(th) * 0.98)
            nrm = norm((math.cos(th) / rx, math.sin(th) / ry))
            nrm = norm(add(nrm, (0, -1), 0.55))
            jitter = math.sin(i * 2.3) * 0.25
            h = (0.11 + 0.04 * math.sin(i * 1.7)) * H * sc
            w = 0.075 * H * (0.6 + 0.4 * sc)
            s.append(_flame_tongue(p, nrm, w, h, 0.18 + jitter * 0.4, col, op))
    # seven great tongues fanning from behind the shoulders (Agni's seven flames)
    sm = c.shoulder_mid()
    base = (sm[0] - (0.25 * r if c.view == "side" else 0), sm[1] + 0.4 * r)
    for li, (col, op, sc) in enumerate(layers):
        for i in range(7):
            a0 = -90 + (i - 3) * 22
            nrm = ang(a0)
            b = add(base, nrm, 0.9 * r)
            h = (0.36 - abs(i - 3) * 0.035) * H * sc
            s.append(_flame_tongue(b, nrm, 0.11 * H * (0.55 + 0.45 * sc), h, 0.12 * (1 if i % 2 else -1), col, op))
    # embers
    for i in range(14):
        th = i * 2.4
        p = (cx + math.cos(th) * rx * 1.15, cy + math.sin(th) * ry * 0.9)
        s.append(f'<circle cx="{_f(p[0])}" cy="{_f(p[1])}" r="{_f(0.12 * r)}" fill="{rim}" fill-opacity="0.7"/>')
    return g("".join(s), "x-flames"), ""


def _quiver(c):
    r, H = c.r, c.H
    leather = c.col("quiver", "#7A4424")
    band = c.metal
    if c.view == "side":
        sm = c.shoulder_mid()
        top = (sm[0] - 1.05 * r, sm[1] - 1.25 * r)
        bot = (c.hip[0] - 1.35 * r, c.hip[1] - 0.05 * H)
    else:
        o = c.out("r")
        top = (c.sr[0] + o * 0.25 * r, c.sr[1] - 1.3 * r)
        bot = (c.hip[0] - o * 1.05 * r, c.hip[1] + 0.15 * r)
    ax = norm(sub(bot, top))
    pp = perp(ax)
    w = 0.62 * r
    L = math.hypot(*sub(bot, top))
    d = lingrad(c.gid("lea"), [(0, dark(leather, 0.35)), (0.35, light(leather, 0.18)), (0.6, leather), (1, dark(leather, 0.45))],
                *add(top, pp, w * 0.55), *add(top, pp, -w * 0.55), user=True)
    d += lingrad(c.gid("band"), [(0, dark(band, 0.35)), (0.4, light(band, 0.45)), (1, dark(band, 0.3))],
                 *add(top, pp, w * 0.6), *add(top, pp, -w * 0.6), user=True)
    s = [f"<defs>{d}</defs>"]
    # arrows (drawn first so the quiver mouth overlaps the shafts)
    arrows = []
    fl_cols = ["#F2EDE2", c.accent if c.accent != c.metal else "#A8322A", "#F2EDE2", "#5A3A2A", "#F2EDE2", "#A8322A"]
    for i in range(6):
        off = (i - 2.5) / 2.5
        dirn = norm(add((-ax[0], -ax[1]), pp, off * 0.18))
        base = add(add(top, pp, off * w * 0.38), ax, 0.25 * r)
        tip = add(base, dirn, (1.75 + 0.15 * math.sin(i * 1.9)) * r)
        arrows.append(f'<line x1="{_f(base[0])}" y1="{_f(base[1])}" x2="{_f(tip[0])}" y2="{_f(tip[1])}" '
                      f'stroke="#8A6A3C" stroke-width="{_f(0.06 * r)}"/>')
        pv = perp(dirn)
        fb = add(tip, dirn, -0.75 * r)
        col = fl_cols[i % len(fl_cols)]
        for sgn in (1, -1):
            q1 = add(add(fb, pv, sgn * 0.02 * r), dirn, 0.0)
            q2 = add(add(fb, pv, sgn * 0.26 * r), dirn, 0.14 * r)
            q3 = add(add(tip, pv, sgn * 0.2 * r), dirn, -0.05 * r)
            q4 = add(tip, pv, sgn * 0.02 * r)
            arrows.append(f'<path d="M{P(q1)} Q{P(q2)} {P(q3)} L{P(q4)} Z" fill="{col}" stroke="{INK}" '
                          f'stroke-width="{_f(0.025 * r)}" stroke-opacity="0.6"/>')
            # vane barbs
            for j in range(3):
                bb = add(fb, dirn, (0.15 + 0.15 * j) * r)
                arrows.append(f'<line x1="{_f(bb[0])}" y1="{_f(bb[1])}" x2="{_f(add(bb, pv, sgn * 0.13 * r)[0])}" '
                              f'y2="{_f(add(bb, pv, sgn * 0.13 * r)[1])}" stroke="{dark(col, 0.3)}" '
                              f'stroke-width="{_f(0.015 * r)}" stroke-opacity="0.6"/>')
        nock = add(tip, dirn, 0.06 * r)
        arrows.append(f'<circle cx="{_f(nock[0])}" cy="{_f(nock[1])}" r="{_f(0.04 * r)}" fill="#3A2418"/>')
    s.extend(arrows)
    # body: slightly widening tube with rounded foot
    t0l, t0r = add(top, pp, w / 2), add(top, pp, -w / 2)
    b0l, b0r = add(bot, pp, w * 0.47), add(bot, pp, -w * 0.47)
    foot = add(bot, ax, w * 0.45)
    s.append(f'<path d="M{P(t0l)} L{P(b0l)} Q{P(add(foot, pp, w * 0.45))} {P(foot)} Q{P(add(foot, pp, -w * 0.45))} '
             f'{P(b0r)} L{P(t0r)} Z" fill="url(#{c.gid("lea")})" stroke="{INK}" stroke-width="{_f(0.05 * r)}"/>')
    # tooling: lotus stamps down the axis
    for j in range(3):
        m = add(top, ax, L * (0.3 + 0.2 * j))
        s.append(f'<circle cx="{_f(m[0])}" cy="{_f(m[1])}" r="{_f(0.12 * r)}" fill="none" stroke="{light(band, 0.2)}" '
                 f'stroke-width="{_f(0.03 * r)}" stroke-opacity="0.7"/>')
    # bands
    for tpos, bw in ((0.0, 0.2), (0.45, 0.09), (0.9, 0.12)):
        m = add(top, ax, L * tpos)
        a1, a2 = add(m, pp, w * 0.53), add(m, pp, -w * 0.53)
        a3, a4 = add(a2, ax, bw * r), add(a1, ax, bw * r)
        s.append(f'<path d="M{P(a1)} L{P(a2)} L{P(a3)} L{P(a4)} Z" fill="url(#{c.gid("band")})" stroke="{INK}" '
                 f'stroke-width="{_f(0.03 * r)}"/>')
    # mouth ellipse
    angd = math.degrees(math.atan2(pp[1], pp[0]))
    s.append(f'<ellipse cx="{_f(top[0])}" cy="{_f(top[1])}" rx="{_f(w * 0.5)}" ry="{_f(w * 0.16)}" '
             f'transform="rotate({_f(angd)} {_f(top[0])} {_f(top[1])})" fill="#2A160E" stroke="{dark(band, 0.2)}" '
             f'stroke-width="{_f(0.04 * r)}"/>')
    quiver = "".join(s)
    if c.view == "back":
        return "", g(quiver, "x-quiver")
    front = ""
    if c.view == "front":
        # baldric strap across the chest from right shoulder to left hip
        o = c.out("r")
        p0 = (c.sr[0] - o * 0.25 * r, c.sr[1] - 0.15 * r)
        p1 = (c.hip[0] - o * 0.95 * r, c.hip[1] - 0.06 * H)
        path, _, _ = tapered([p0, lerp(p0, p1, 0.5), p1], 0.24 * r, 0.22 * r)
        buckle = lerp(p0, p1, 0.42)
        front = (f'<path d="{path}" fill="{dark(leather, 0.1)}" stroke="{INK}" stroke-width="{_f(0.03 * r)}"/>'
                 f'<circle cx="{_f(buckle[0])}" cy="{_f(buckle[1])}" r="{_f(0.16 * r)}" fill="{band}" stroke="{INK}" '
                 f'stroke-width="{_f(0.03 * r)}"/>'
                 f'<circle cx="{_f(buckle[0])}" cy="{_f(buckle[1])}" r="{_f(0.07 * r)}" fill="{light(band, 0.5)}"/>')
    elif c.view == "side":
        sm = c.shoulder_mid()
        p0 = (sm[0] - 0.2 * r, sm[1] - 0.1 * r)
        p1 = (c.hip[0] + 0.3 * r, c.hip[1] - 0.07 * H)
        path, _, _ = tapered([p0, p1], 0.22 * r, 0.2 * r)
        front = f'<path d="{path}" fill="{dark(leather, 0.1)}" stroke="{INK}" stroke-width="{_f(0.03 * r)}"/>'
    return g(quiver, "x-quiver"), g(front, "x-quiver-strap")


def _shield(c):
    r, H = c.r, c.H
    R = 0.16 * H
    E = c.elbow("l")
    hand = c.hl
    if c.view == "side":
        C = lerp(E, hand, 0.45)
        C = (C[0] + 0.2 * r, C[1])
        sx = 1.0
    else:
        o = c.out("l")
        C = lerp(E, hand, 0.5)
        C = (C[0] + o * 0.75 * r, C[1])
        sx = 0.5
    field = c.col("shield", mix(c.metal, "#6E3A22", 0.62))
    rim = c.metal
    acc = c.accent if c.accent != c.metal else "#A8322A"
    cx, cy = C
    d = (radgrad(c.gid("f"), [(0, light(field, 0.25)), (0.7, field), (1, dark(field, 0.35))], 0.4, 0.35, 0.7)
         + radgrad(c.gid("m"), [(0, light(rim, 0.55)), (0.6, rim), (1, dark(rim, 0.35))], 0.35, 0.3, 0.75))
    s = [f"<defs>{d}</defs>"]
    tr = f' transform="translate({_f(cx)} {_f(cy)}) scale({_f(sx)} 1)"'
    inner = []
    if c.view == "back":
        # inner face: leather lining, arm strap and grip
        inner.append(f'<circle r="{_f(R)}" fill="url(#{c.gid("m")})" stroke="{INK}" stroke-width="{_f(0.08 * r)}"/>')
        inner.append(f'<circle r="{_f(R * 0.9)}" fill="{dark(field, 0.2)}"/>')
        inner.append(f'<rect x="{_f(-R * 0.55)}" y="{_f(-R * 0.12)}" width="{_f(R * 1.1)}" height="{_f(R * 0.24)}" '
                     f'rx="{_f(R * 0.06)}" fill="#5A341E" stroke="{INK}" stroke-width="{_f(0.04 * r)}"/>')
        for x in (-R * 0.45, R * 0.45):
            inner.append(f'<circle cx="{_f(x)}" cy="0" r="{_f(R * 0.05)}" fill="{rim}"/>')
    else:
        inner.append(f'<circle r="{_f(R)}" fill="url(#{c.gid("m")})" stroke="{INK}" stroke-width="{_f(0.08 * r)}"/>')
        inner.append(f'<circle r="{_f(R * 0.88)}" fill="url(#{c.gid("f")})" stroke="{dark(rim, 0.3)}" stroke-width="{_f(0.04 * r)}"/>')
        inner.append(f'<circle r="{_f(R * 0.66)}" fill="none" stroke="{acc}" stroke-width="{_f(R * 0.05)}"/>')
        inner.append(f'<circle r="{_f(R * 0.6)}" fill="none" stroke="{rim}" stroke-width="{_f(R * 0.018)}" stroke-dasharray="{_f(R * 0.04)} {_f(R * 0.04)}"/>')
        for i in range(8):
            p = ang(i * 45 + 22.5)
            bx, by = p[0] * R * 0.77, p[1] * R * 0.77
            inner.append(f'<circle cx="{_f(bx)}" cy="{_f(by)}" r="{_f(R * 0.055)}" fill="url(#{c.gid("m")})" '
                         f'stroke="{INK}" stroke-width="{_f(0.025 * r)}"/>')
        # lotus boss
        for i in range(8):
            a0 = i * 45
            tip = ang(a0)
            pv = perp(tip)
            t = (tip[0] * R * 0.38, tip[1] * R * 0.38)
            l_ = (pv[0] * R * 0.09 + tip[0] * R * 0.12, pv[1] * R * 0.09 + tip[1] * R * 0.12)
            rr = (-pv[0] * R * 0.09 + tip[0] * R * 0.12, -pv[1] * R * 0.09 + tip[1] * R * 0.12)
            inner.append(f'<path d="M0,0 Q{P(l_)} {P(t)} Q{P(rr)} 0,0 Z" fill="{light(rim, 0.15)}" stroke="{dark(rim, 0.35)}" '
                         f'stroke-width="{_f(0.025 * r)}"/>')
        inner.append(f'<circle r="{_f(R * 0.15)}" fill="url(#{c.gid("m")})" stroke="{INK}" stroke-width="{_f(0.03 * r)}"/>')
        inner.append(f'<circle r="{_f(R * 0.06)}" fill="{acc}"/>')
        inner.append(f'<ellipse cx="{_f(-R * 0.35)}" cy="{_f(-R * 0.42)}" rx="{_f(R * 0.32)}" ry="{_f(R * 0.14)}" '
                     f'transform="rotate(-35 {_f(-R * 0.35)} {_f(-R * 0.42)})" fill="#FFFFFF" fill-opacity="0.18"/>')
    s.append(f'<g{tr}>{"".join(inner)}</g>')
    return "", g("".join(s), "x-shield")


def _hand_open(W, up, scale, skin, metal, palm=True):
    """Open hand, fingers along `up`, at wrist W."""
    u = norm(up)
    p = perp(u)
    s = []
    ol = dark(skin, 0.4)
    sw = _f(0.035 * scale)
    pc = add(W, u, 0.42 * scale)
    angd = math.degrees(math.atan2(u[1], u[0])) + 90
    fingers = [(-0.21, 0.43), (-0.07, 0.52), (0.07, 0.5), (0.2, 0.4)]
    for fx, fl in fingers:
        b = add(add(pc, u, 0.25 * scale), p, fx * scale)
        t = add(b, add(u, p, fx * 0.25), fl * scale)
        path, _, _ = tapered(crsample([b, lerp(b, t, 0.5), t], 4), 0.15 * scale, 0.11 * scale)
        s.append(f'<path d="{path}" fill="{skin}" stroke="{ol}" stroke-width="{sw}"/>')
        s.append(f'<circle cx="{_f(t[0])}" cy="{_f(t[1])}" r="{_f(0.055 * scale)}" fill="{skin}"/>')
    # thumb
    tb = add(add(pc, p, 0.26 * scale), u, -0.05 * scale)
    tt = add(tb, norm(add(p, u, 1.1)), 0.36 * scale)
    path, _, _ = tapered(crsample([tb, lerp(tb, tt, 0.5), tt], 4), 0.17 * scale, 0.12 * scale)
    s.append(f'<path d="{path}" fill="{skin}" stroke="{ol}" stroke-width="{sw}"/>')
    s.append(f'<ellipse cx="{_f(pc[0])}" cy="{_f(pc[1])}" rx="{_f(0.3 * scale)}" ry="{_f(0.36 * scale)}" '
             f'transform="rotate({_f(angd)} {_f(pc[0])} {_f(pc[1])})" fill="{skin}" stroke="{ol}" stroke-width="{sw}"/>')
    if palm:
        s.append(f'<circle cx="{_f(pc[0])}" cy="{_f(pc[1])}" r="{_f(0.09 * scale)}" fill="#B8322A" fill-opacity="0.75"/>')
        s.append(f'<path d="M{P(add(pc, p, -0.2 * scale))} Q{P(add(pc, u, -0.12 * scale))} {P(add(pc, p, 0.2 * scale))}" '
                 f'fill="none" stroke="{ol}" stroke-width="{_f(0.02 * scale)}" stroke-opacity="0.5"/>')
    # bracelet
    a1, a2 = add(W, p, 0.24 * scale), add(W, p, -0.24 * scale)
    s.append(f'<line x1="{_f(a1[0])}" y1="{_f(a1[1])}" x2="{_f(a2[0])}" y2="{_f(a2[1])}" stroke="{metal}" '
             f'stroke-width="{_f(0.12 * scale)}" stroke-linecap="round"/>')
    return "".join(s)


def _arm(pts, w0, w1, skin, metal, r, gid):
    sm = crsample(pts, 8)
    path, left, right = tapered(sm, w0, w1)
    s = [f'<path d="{path}" fill="{skin}" stroke="{dark(skin, 0.42)}" stroke-width="{_f(0.04 * r)}"/>']
    # shade along one side, light along the other
    n = len(sm)
    shade = [lerp(left[i], sm[i], 0.35) for i in range(n)]
    hi = [lerp(right[i], sm[i], 0.45) for i in range(n)]
    s.append(f'<path d="{polyline(shade)}" fill="none" stroke="{dark(skin, 0.3)}" stroke-opacity="0.35" '
             f'stroke-width="{_f(0.14 * r)}" stroke-linecap="round"/>')
    s.append(f'<path d="{polyline(hi)}" fill="none" stroke="{light(skin, 0.35)}" stroke-opacity="0.35" '
             f'stroke-width="{_f(0.08 * r)}" stroke-linecap="round"/>')
    # armlet a third of the way down the upper arm
    i = n // 6
    a1, a2 = left[i], right[i]
    s.append(f'<line x1="{_f(a1[0])}" y1="{_f(a1[1])}" x2="{_f(a2[0])}" y2="{_f(a2[1])}" stroke="{metal}" '
             f'stroke-width="{_f(0.14 * r)}" stroke-linecap="round"/>')
    mid = lerp(a1, a2, 0.5)
    s.append(f'<circle cx="{_f(mid[0])}" cy="{_f(mid[1])}" r="{_f(0.09 * r)}" fill="{light(metal, 0.3)}" stroke="{dark(metal, 0.3)}" '
             f'stroke-width="{_f(0.02 * r)}"/>')
    return "".join(s), sm


def _extra_arms_4(c):
    r = c.r
    s = []
    if c.view == "side":
        sm = c.shoulder_mid()
        for fwd, lift in ((-1, 1.0), (1, 0.9)):
            S = (sm[0] + fwd * 0.1 * r, sm[1] + 0.1 * r)
            E = (S[0] + fwd * 1.0 * r, S[1] - 0.5 * r)
            Wr = (E[0] + fwd * 0.55 * r, E[1] - 1.65 * r * lift)
            arm, pts = _arm([S, lerp(S, E, 0.5), E, Wr], 0.6 * r, 0.36 * r, c.skin if fwd < 0 else c.skin,
                            c.metal, r, c.gid("a"))
            s.append(arm)
            s.append(_hand_open(Wr, sub(Wr, E), r, c.skin, c.metal, palm=(fwd > 0)))
        # far arm first: shade it
        return g("".join(s), "x-extra_arms"), ""
    for side in ("r", "l"):
        S0 = c.sr if side == "r" else c.sl
        o = c.out(side)
        S = (S0[0] - o * 0.1 * r, S0[1] + 0.15 * r)
        E = (S0[0] + o * 1.95 * r, S0[1] - 0.45 * r)
        Wr = (E[0] + o * 0.35 * r, E[1] - 1.7 * r)
        arm, pts = _arm([S, lerp(S, E, 0.55), E, lerp(E, Wr, 0.5), Wr], 0.62 * r, 0.36 * r, c.skin, c.metal, r, c.gid("a"))
        s.append(arm)
        s.append(_hand_open(Wr, sub(Wr, E), r, c.skin, c.metal, palm=(c.view == "front")))
    return g("".join(s), "x-extra_arms"), ""


def _third_eye(c):
    hx, hy = c.hc
    r = c.r
    if c.view == "back":
        return "", ""
    closed = c.spec.get("tag") in ("shiva", "kirata_shiva") or c.xc.get("third_eye") == "closed"
    red = "#A8322A"
    if c.view == "side":
        x, y = hx + 0.93 * r, hy - 0.42 * r
        body = (f'<path d="M{P((x, y - 0.13 * r))} Q{P((x + 0.05 * r, y))} {P((x, y + 0.13 * r))}" fill="none" '
                f'stroke="{red}" stroke-width="{_f(0.04 * r)}" stroke-linecap="round"/>')
        return "", g(body, "x-third_eye")
    x, y = hx, hy - 0.43 * r
    h, w = 0.15 * r, 0.065 * r
    eye = f"M{P((x, y - h))} Q{P((x + w * 2, y))} {P((x, y + h))} Q{P((x - w * 2, y))} {P((x, y - h))} Z"
    s = [f'<path d="M{P((x, y - h * 1.6))} Q{P((x + w * 3.2, y))} {P((x, y + h * 1.6))} Q{P((x - w * 3.2, y))} {P((x, y - h * 1.6))} Z" '
         f'fill="#FFF3D6" fill-opacity="0.35"/>']
    if closed:
        s.append(f'<path d="{eye}" fill="{dark(c.skin, 0.08)}" stroke="{red}" stroke-width="{_f(0.03 * r)}"/>')
        s.append(f'<path d="M{P((x, y - h * 0.9))} Q{P((x + w * 0.6, y))} {P((x, y + h * 0.9))}" fill="none" '
                 f'stroke="#2A1810" stroke-width="{_f(0.03 * r)}"/>')
    else:
        s.append(f'<path d="{eye}" fill="#F6F0E4" stroke="#2A1810" stroke-width="{_f(0.03 * r)}"/>')
        s.append(f'<ellipse cx="{_f(x)}" cy="{_f(y)}" rx="{_f(w * 0.75)}" ry="{_f(h * 0.55)}" fill="#3A2214"/>')
        s.append(f'<circle cx="{_f(x - w * 0.2)}" cy="{_f(y - h * 0.25)}" r="{_f(w * 0.2)}" fill="#FFFFFF"/>')
        s.append(f'<path d="{eye}" fill="none" stroke="{red}" stroke-width="{_f(0.018 * r)}" transform="translate(0 0)"/>')
    return "", g("".join(s), "x-third_eye")


def _tooth(base, dirn, L, W, fill="#F4EEDD"):
    pv = perp(dirn)
    a1, a2 = add(base, pv, W / 2), add(base, pv, -W / 2)
    tip = add(base, dirn, L)
    return (f'<path d="M{P(a1)} Q{P(add(add(base, dirn, L * 0.6), pv, W * 0.45))} {P(tip)} '
            f'Q{P(add(add(base, dirn, L * 0.5), pv, -W * 0.3))} {P(a2)} Z" fill="{fill}" stroke="{INK}" '
            f'stroke-width="{_f(W * 0.12)}"/>')


def _fangs(c):
    hx, hy = c.hc
    r = c.r
    if c.view == "back":
        return "", ""
    if c.view == "side":
        b = (hx + 0.78 * r, hy + 0.5 * r)
        return "", g(_tooth(b, (0.15, 1), 0.28 * r, 0.11 * r), "x-fangs")
    s = "".join(_tooth((hx + sx * 0.17 * r, hy + 0.53 * r), (sx * 0.12, 1), 0.28 * r, 0.1 * r) for sx in (-1, 1))
    return "", g(s, "x-fangs")


def _tusk_shape(pts, w0, gid, r, broken=False):
    sm = crsample(pts, 8)
    if broken:
        sm = sm[: len(sm) // 2 + 1]
    path, left, right = tapered(sm, w0, w0 * (0.55 if broken else 0.06))
    s = [f'<path d="{path}" fill="url(#{gid})" stroke="{INK}" stroke-width="{_f(0.03 * r)}"/>']
    if broken:
        a, b = left[-1], right[-1]
        m1 = lerp(a, b, 0.33)
        m2 = lerp(a, b, 0.66)
        d = norm(sub(sm[-1], sm[-2]))
        s.append(f'<path d="M{P(a)} L{P(add(m1, d, 0.05 * r))} L{P(add(m2, d, -0.03 * r))} L{P(add(b, d, 0.04 * r))}" '
                 f'fill="none" stroke="{INK}" stroke-width="{_f(0.03 * r)}"/>')
        s.append(f'<path d="M{P(a)} L{P(add(m1, d, 0.05 * r))} L{P(add(m2, d, -0.03 * r))} L{P(add(b, d, 0.04 * r))} Z" fill="#EDE2C6"/>')
    # growth rings
    for t in (0.2, 0.35):
        i = int(t * (len(sm) - 1))
        s.append(f'<line x1="{_f(left[i][0])}" y1="{_f(left[i][1])}" x2="{_f(right[i][0])}" y2="{_f(right[i][1])}" '
                 f'stroke="#B8A47E" stroke-width="{_f(0.02 * r)}" stroke-opacity="0.7"/>')
    return "".join(s)


def _ivory(c, name):
    return lingrad(c.gid(name), [(0, "#FFFBEF"), (0.5, "#EFE3C4"), (1, "#C9B48A")], 0, 0, 1, 1)


def _tusks(c):
    hx, hy = c.hc
    r = c.r
    if c.view == "back":
        return "", ""
    s = [f"<defs>{_ivory(c, 'iv')}</defs>"]
    if c.view == "side":
        s.append(_tusk_shape([(hx + 0.72 * r, hy + 0.5 * r), (hx + 0.98 * r, hy + 0.42 * r), (hx + 1.12 * r, hy + 0.12 * r),
                              (hx + 1.08 * r, hy - 0.12 * r)], 0.13 * r, c.gid("iv"), r))
    else:
        for sx in (-1, 1):
            s.append(_tusk_shape([(hx + sx * 0.24 * r, hy + 0.55 * r), (hx + sx * 0.62 * r, hy + 0.6 * r),
                                  (hx + sx * 0.92 * r, hy + 0.32 * r), (hx + sx * 0.95 * r, hy - 0.05 * r)],
                                 0.16 * r, c.gid("iv"), r))
    return "", g("".join(s), "x-tusks")


def _tail(c):
    r, H = c.r, c.H
    fur = c.col("tail", c.skin)
    tip = c.col("tail_tip", mix(fur, c.hair, 0.4))
    hy = c.hc[1]
    if c.view == "side":
        b = (c.hip[0] - 0.75 * r, c.hip[1] - 0.04 * H)
        pts = [b, (b[0] - 1.6 * r, b[1] + 0.5 * r), (b[0] - 3.2 * r, b[1] - 1.5 * r), (b[0] - 3.4 * r, hy + 1.5 * r),
               (b[0] - 3.0 * r, hy - 1.6 * r), (b[0] - 2.3 * r, hy - 2.3 * r), (b[0] - 1.9 * r, hy - 2.0 * r)]
    else:
        o = c.sL  # sweep out to the character's left
        b = (c.hip[0] + o * 0.3 * r, c.hip[1] + 0.02 * H)
        pts = [b, (b[0] + o * 1.6 * r, b[1] + 0.3 * r), (b[0] + o * 3.0 * r, b[1] - 1.2 * r), (b[0] + o * 3.4 * r, hy + 2.0 * r),
               (b[0] + o * 3.2 * r, hy - 1.4 * r), (b[0] + o * 2.6 * r, hy - 2.2 * r), (b[0] + o * 2.15 * r, hy - 1.95 * r)]
    sm = crsample(pts, 10)
    path, left, right = tapered(sm, 0.5 * r, 0.2 * r, lambda t: (0.5 - 0.22 * t) * r)
    d = lingrad(c.gid("t"), [(0, dark(fur, 0.15)), (0.6, fur), (1, tip)], 0, 1, 0, 0)
    s = [f"<defs>{d}</defs>", f'<path d="{path}" fill="url(#{c.gid("t")})" stroke="{dark(fur, 0.45)}" stroke-width="{_f(0.04 * r)}"/>']
    # fur flicks along both edges
    n = len(sm)
    for i in range(2, n - 1, 2):
        dd = norm(sub(sm[min(i + 1, n - 1)], sm[i - 1]))
        for edge, sg in ((left, 1), (right, -1)):
            p0 = edge[i]
            p1 = add(add(p0, perp(dd), sg * 0.12 * r), dd, 0.18 * r)
            s.append(f'<path d="M{P(p0)} L{P(p1)}" stroke="{dark(fur, 0.35)}" stroke-width="{_f(0.03 * r)}" stroke-opacity="0.55"/>')
    # long-haired tip tuft, slightly bent (canon: "a little bent at the end")
    t_end = sm[-1]
    dd = norm(sub(sm[-1], sm[-4]))
    tb = add(t_end, dd, -0.5 * r)
    s.append(_flame_tongue(tb, dd, 0.62 * r, 1.25 * r, -0.12, dark(tip, 0.2)))
    s.append(_flame_tongue(add(tb, dd, 0.1 * r), dd, 0.42 * r, 1.0 * r, -0.08, tip))
    for k in range(3):
        q0 = add(add(tb, dd, 0.3 * r), perp(dd), (k - 1) * 0.1 * r)
        s.append(f'<path d="M{P(q0)} L{P(add(q0, dd, 0.5 * r))}" stroke="{dark(tip, 0.35)}" stroke-width="{_f(0.025 * r)}" '
                 f'stroke-opacity="0.6"/>')
    body = g("".join(s), "x-tail")
    return ("", body) if c.view == "back" else (body, "")


def _feather(base, dirn, L, W, fill, stroke, sw, rachis=True):
    d = norm(dirn)
    p = perp(d)
    tip = add(base, d, L)
    s = (f'<path d="M{P(base)} C{P(add(base, p, W * 0.7))} {P(add(add(base, d, L * 0.82), p, W * 0.72))} {P(tip)} '
         f'C{P(add(add(base, d, L * 0.82), p, -W * 0.6))} {P(add(base, p, -W * 0.6))} {P(base)} Z" fill="{fill}" '
         f'stroke="{stroke}" stroke-width="{_f(sw)}"/>')
    if rachis:
        s += (f'<path d="M{P(base)} L{P(add(base, d, L * 0.92))}" stroke="{light(fill, 0.45)}" stroke-width="{_f(sw * 0.8)}" '
              f'stroke-opacity="0.7"/>')
    return s


def _wing(root, o, r, c, alpha=1.0, squash=1.0, lift=-18.0):
    """One spread wing raised behind the shoulder; o = +1 extends to screen right."""
    base = c.col("wing", c.accent if c.accent != c.metal else "#B8432A")
    tipc = c.col("wing_tip", dark(base, 0.4))
    cov = c.metal
    sw = 0.03 * r
    ca, sa = math.cos(math.radians(lift)), math.sin(math.radians(lift))

    def R(v):  # rotate a local vector by `lift`, then mirror/squash to screen
        x, y = v[0] * ca - v[1] * sa, v[0] * sa + v[1] * ca
        return (o * x * squash, y)

    def X(p):
        q = R(p)
        return (root[0] + q[0] * r, root[1] + q[1] * r)
    bone = crsample([(0, 0), (1.0, -1.0), (2.2, -1.65), (3.4, -2.0), (4.3, -2.1)], 6)
    s = []
    rows = [  # (length factor, colour fn, rachis)
        (1.0, lambda t: mix(base, tipc, 0.25 + 0.6 * t), True),
        (0.58, lambda t: mix(light(base, 0.12), base, t), True),
        (0.34, lambda t: mix(light(cov, 0.15), cov, t), False),
    ]
    nb = len(bone)
    for li, (lf, colf, rach) in enumerate(rows):
        feats = []
        n = 15
        for i in range(n):
            t = i / (n - 1)
            bp = bone[min(int(t * (nb - 1)), nb - 1)]
            a0 = math.radians(102 - 108 * t)
            L = (2.1 + 1.5 * t) * lf
            W = (0.62 + 0.1 * t) * (1 if li == 0 else 0.95)
            feats.append(_feather(X(bp), R((math.cos(a0), math.sin(a0))), L * r, W * r, colf(t), INK, sw, rach))
        if li == 0:  # primaries fanning up and out from the wrist
            for j, (dg, L) in enumerate(((-18, 3.5), (-32, 3.25), (-46, 2.9), (-60, 2.45))):
                a0 = math.radians(dg)
                feats.append(_feather(X(bone[-2]), R((math.cos(a0), math.sin(a0))), L * r, 0.6 * r, mix(tipc, base, 0.15 * j), INK, sw))
            feats.reverse()
        s.extend(feats)
    # leading edge (marginal coverts) in metal with jewel studs
    lead = [X(p) for p in bone]
    path, _, _ = tapered(lead, 0.55 * r, 0.22 * r)
    s.append(f'<path d="{path}" fill="{cov}" stroke="{INK}" stroke-width="{_f(sw)}"/>')
    for i in range(2, nb - 2, 4):
        q = lead[i]
        s.append(f'<circle cx="{_f(q[0])}" cy="{_f(q[1])}" r="{_f(0.09 * r)}" fill="{c.accent if c.accent != cov else "#A8322A"}" '
                 f'stroke="{dark(cov, 0.4)}" stroke-width="{_f(0.02 * r)}"/>')
    op = f' opacity="{alpha}"' if alpha < 1 else ""
    return f'<g{op}>{"".join(s)}</g>'


def _wings(c):
    r = c.r
    if c.view == "side":
        sm = c.shoulder_mid()
        root = (sm[0] - 0.7 * r, sm[1] + 0.5 * r)
        far = _wing((root[0] + 0.5 * r, root[1] - 0.2 * r), -1, r, c, alpha=0.85, squash=0.5, lift=-40)
        near = _wing(root, -1, r, c, squash=0.75, lift=-28)
        return g(far + near, "x-wings"), ""
    s = []
    for side in ("l", "r"):
        S = c.sl if side == "l" else c.sr
        o = c.out(side)
        root = (S[0] - o * 0.45 * r, S[1] + 0.55 * r)
        s.append(_wing(root, o, r, c))
    body = g("".join(s), "x-wings")
    return ("", body) if c.view == "back" else (body, "")


def _horn(pts, w0, c, r):
    sm = crsample(pts, 8)
    path, left, right = tapered(sm, w0, w0 * 0.05)
    s = [f'<path d="{path}" fill="url(#{c.gid("h")})" stroke="{INK}" stroke-width="{_f(0.035 * r)}"/>']
    for i in range(2, len(sm) // 2, 3):
        s.append(f'<line x1="{_f(left[i][0])}" y1="{_f(left[i][1])}" x2="{_f(right[i][0])}" y2="{_f(right[i][1])}" '
                 f'stroke="#4A3826" stroke-width="{_f(0.03 * r)}" stroke-opacity="0.55"/>')
    return "".join(s)


def _horns(c):
    hx, hy = c.hc
    r = c.r
    hc = c.col("horn", "#D8C8A4")
    d = lingrad(c.gid("h"), [(0, dark(hc, 0.45)), (0.5, hc), (1, light(hc, 0.4))], 0, 1, 1, 0)
    s = [f"<defs>{d}</defs>"]
    if c.view == "side":
        s.append(_horn([(hx - 0.15 * r, hy - 0.8 * r), (hx + 0.1 * r, hy - 1.3 * r), (hx + 0.55 * r, hy - 1.55 * r),
                        (hx + 0.75 * r, hy - 1.35 * r)], 0.3 * r, c, r))
    else:
        for sx in (-1, 1):
            s.append(_horn([(hx + sx * 0.55 * r, hy - 0.72 * r), (hx + sx * 1.0 * r, hy - 1.0 * r),
                            (hx + sx * 1.25 * r, hy - 1.5 * r), (hx + sx * 1.05 * r, hy - 1.85 * r)], 0.3 * r, c, r))
    return "", g("".join(s), "x-horns")


def _blindfold(c):
    """Broad cloth band several folds deep over the eyes, knotted at the back, two tails to the waist."""
    hx, hy = c.hc
    r, H = c.r, c.H
    col = c.col("blindfold", "#2A1418")
    edge = "#120809"
    ey = c.ey
    y0, y1 = ey - 0.25 * r, ey + 0.15 * r          # top just over the brows, bottom under the eyes
    sw = _f(0.022 * r)
    hi = light(col, 0.28)
    lo = dark(col, 0.35)
    gv, gh = c.gid("bv"), c.gid("bh")
    d = (lingrad(gv, [(0, light(col, 0.2)), (0.4, col), (1, dark(col, 0.3))], 0, 0, 0, 1)
         + lingrad(gh, [(0, lo), (0.2, col), (0.55, light(col, 0.12)), (0.8, col), (1, lo)], 0, 0, 1, 0))
    s = [f"<defs>{d}</defs>"]
    waist_y = c.hip[1] - 0.04 * H

    def tail(p0, p1, p2, w0, w1, fill):
        pts = crsample([p0, p1, p2], 10)
        path, L, R = tapered(pts, w0, w1)
        o = [f'<path d="{path}" fill="{fill}" stroke="{edge}" stroke-width="{sw}" stroke-linejoin="round"/>']
        # a fold crease down the tail and a frayed square end
        mid = [lerp(L[k], R[k], 0.38) for k in range(len(pts))]
        o.append(f'<path d="{polyline(mid[2:])}" fill="none" stroke="{hi}" stroke-opacity="0.35" stroke-width="{_f(0.03 * r)}"/>')
        o.append(f'<path d="M{P(L[-1])} L{P(lerp(L[-1], R[-1], 0.5))} L{P(R[-1])}" fill="none" stroke="{lo}" stroke-width="{_f(0.03 * r)}"/>')
        return "".join(o)

    def knot(kx, ky, sc=1.0, loops=True):
        o = []
        if loops:
            for sx in (-1, 1):
                lp = (f"M{P((kx, ky - 0.08 * r * sc))} C{P((kx + sx * 0.25 * r * sc, ky - 0.3 * r * sc))} "
                      f"{P((kx + sx * 0.42 * r * sc, ky - 0.05 * r * sc))} {P((kx + sx * 0.3 * r * sc, ky + 0.1 * r * sc))} "
                      f"C{P((kx + sx * 0.2 * r * sc, ky + 0.16 * r * sc))} {P((kx + sx * 0.08 * r * sc, ky + 0.08 * r * sc))} {P((kx, ky + 0.08 * r * sc))} Z")
                o.append(f'<path d="{lp}" fill="url(#{gv})" stroke="{edge}" stroke-width="{sw}"/>')
                o.append(f'<path d="M{P((kx + sx * 0.08 * r * sc, ky - 0.04 * r * sc))} Q{P((kx + sx * 0.25 * r * sc, ky - 0.12 * r * sc))} '
                         f'{P((kx + sx * 0.3 * r * sc, ky + 0.02 * r * sc))}" fill="none" stroke="{hi}" stroke-opacity="0.4" stroke-width="{_f(0.025 * r)}"/>')
        o.append(f'<ellipse cx="{_f(kx)}" cy="{_f(ky)}" rx="{_f(0.12 * r * sc)}" ry="{_f(0.14 * r * sc)}" fill="{light(col, 0.08)}" '
                 f'stroke="{edge}" stroke-width="{sw}"/>')
        o.append(f'<path d="M{P((kx - 0.07 * r * sc, ky - 0.05 * r * sc))} Q{P((kx, ky + 0.02 * r * sc))} {P((kx + 0.07 * r * sc, ky - 0.06 * r * sc))}" '
                 f'fill="none" stroke="{lo}" stroke-width="{_f(0.02 * r)}"/>')
        return "".join(o)

    behind = []
    if c.view in ("front", "back"):
        # band wraps the head: ends sit just outside the skull (hair adds a little), slight sag = seen from above
        wt = c.hw((y0 - hy) / r) + 0.07 * r
        wb = c.hw((y1 - hy) / r) + 0.07 * r
        sag = 0.06 * r if c.view == "front" else -0.04 * r
        band = (f"M{P((hx - wt, y0 + 0.02 * r))} Q{P((hx, y0 + sag))} {P((hx + wt, y0 + 0.02 * r))} "
                f"C{P((hx + wt + 0.06 * r, y0 + 0.12 * r))} {P((hx + wb + 0.06 * r, y1 - 0.1 * r))} {P((hx + wb, y1))} "
                f"Q{P((hx, y1 + sag + 0.02 * r))} {P((hx - wb, y1))} "
                f"C{P((hx - wb - 0.06 * r, y1 - 0.1 * r))} {P((hx - wt - 0.06 * r, y0 + 0.12 * r))} {P((hx - wt, y0 + 0.02 * r))} Z")
        clip = c.gid("clip")
        s.append(f'<clipPath id="{clip}"><path d="{band}"/></clipPath>')
        s.append(f'<path d="{band}" fill="url(#{gv})"/>')
        s.append(f'<path d="{band}" fill="url(#{gh})" fill-opacity="0.55"/>')
        # folds: the cloth is wound several times; each turn leaves an edge and a soft shadow
        folds = []
        for k, f_ in enumerate((0.3, 0.56, 0.8)):
            yy = y0 + (y1 - y0) * f_
            tilt = (0.03 if k % 2 else -0.025) * r
            folds.append(f'<path d="M{P((hx - wt - 0.1 * r, yy + tilt))} Q{P((hx, yy + sag * 0.9 - tilt))} {P((hx + wt + 0.1 * r, yy - tilt))}" '
                         f'fill="none" stroke="{lo}" stroke-width="{_f(0.035 * r)}" stroke-opacity="0.7"/>')
            folds.append(f'<path d="M{P((hx - wt - 0.1 * r, yy + tilt + 0.03 * r))} Q{P((hx, yy + sag * 0.9 - tilt + 0.03 * r))} '
                         f'{P((hx + wt + 0.1 * r, yy - tilt + 0.03 * r))}" fill="none" stroke="{hi}" stroke-width="{_f(0.018 * r)}" stroke-opacity="0.45"/>')
        # a highlight where the band rounds over the brow ridge
        folds.append(f'<ellipse cx="{_f(hx - 0.18 * r)}" cy="{_f(y0 + 0.1 * r)}" rx="{_f(0.28 * r)}" ry="{_f(0.04 * r)}" fill="{hi}" fill-opacity="0.25"/>')
        s.append(f'<g clip-path="url(#{clip})">{"".join(folds)}</g>')
        s.append(f'<path d="{band}" fill="none" stroke="{edge}" stroke-width="{sw}"/>')
        if c.view == "back":
            ky = (y0 + y1) / 2
            for sx, k in ((-1, 0), (1, 1)):
                s.append(tail((hx + sx * 0.05 * r, ky), (hx + sx * 0.24 * r, hy + 1.6 * r), (hx + sx * (0.14 + 0.06 * k) * r, waist_y - k * 0.05 * H),
                              0.26 * r, 0.22 * r, dark(col, 0.04 * k)))
            s.append(knot(hx, ky))
    else:  # side, facing +x
        xf = hx + c.face_x + 0.06 * r                  # wraps just past the brow
        xb = hx + c.back_x - 0.08 * r
        tb = 0.03 * r                                   # slight tilt: lower at the back knot
        band = (f"M{P((xb, y0 + tb))} L{P((xf - 0.08 * r, y0))} Q{P((xf + 0.04 * r, y0 + 0.02 * r))} {P((xf + 0.02 * r, y0 + 0.14 * r))} "
                f"Q{P((xf, y1 - 0.02 * r))} {P((xf - 0.1 * r, y1))} L{P((xb + 0.02 * r, y1 + tb))} "
                f"Q{P((xb - 0.06 * r, (y0 + y1) / 2 + tb))} {P((xb, y0 + tb))} Z")
        clip = c.gid("clip")
        s.append(f'<clipPath id="{clip}"><path d="{band}"/></clipPath>')
        s.append(f'<path d="{band}" fill="url(#{gv})"/>')
        folds = []
        for k, f_ in enumerate((0.3, 0.56, 0.8)):
            yy = y0 + (y1 - y0) * f_
            folds.append(f'<path d="M{P((xb, yy + tb))} Q{P(((xb + xf) / 2, yy + (0.02 if k % 2 else -0.02) * r))} {P((xf + 0.1 * r, yy))}" '
                         f'fill="none" stroke="{lo}" stroke-width="{_f(0.035 * r)}" stroke-opacity="0.7"/>')
            folds.append(f'<path d="M{P((xb, yy + tb + 0.03 * r))} Q{P(((xb + xf) / 2, yy + 0.03 * r))} {P((xf + 0.1 * r, yy + 0.03 * r))}" '
                         f'fill="none" stroke="{hi}" stroke-width="{_f(0.018 * r)}" stroke-opacity="0.45"/>')
        # rounding toward the face: darker at the front edge
        folds.append(f'<rect x="{_f(xf - 0.22 * r)}" y="{_f(y0 - 0.1 * r)}" width="{_f(0.4 * r)}" height="{_f(0.6 * r)}" fill="{lo}" fill-opacity="0.35"/>')
        s.append(f'<g clip-path="url(#{clip})">{"".join(folds)}</g>')
        s.append(f'<path d="{band}" fill="none" stroke="{edge}" stroke-width="{sw}"/>')
        kx, ky = xb - 0.02 * r, (y0 + y1) / 2 + tb
        back_x = c.neck[0] - 0.55 * r
        s.append(tail((kx - 0.02 * r, ky), (kx - 0.12 * r, hy + 1.5 * r), (min(back_x, kx - 0.1 * r), waist_y), 0.24 * r, 0.2 * r, dark(col, 0.1)))
        s.append(tail((kx, ky), (kx - 0.02 * r, hy + 1.4 * r), (min(back_x, kx) + 0.08 * r, waist_y - 0.06 * H), 0.24 * r, 0.2 * r, col))
        s.append(knot(kx, ky, 0.85, loops=True))
    return g("".join(behind), "x-blindfold-b") if behind else "", g("".join(s), "x-blindfold")


def _cobra_hood(base, dirn, L, W, body, belly, r, show_face=True, jewel=None):
    d = norm(dirn)
    p = perp(d)
    top = add(base, d, L)
    sw = _f(0.035 * r)
    s = []
    # hood flare
    hood = (f"M{P(add(base, p, W * 0.18))} C{P(add(add(base, d, L * 0.25), p, W * 0.6))} "
            f"{P(add(add(base, d, L * 0.72), p, W * 0.62))} {P(add(add(top, d, -L * 0.12), p, W * 0.22))} "
            f"L{P(add(add(top, d, -L * 0.12), p, -W * 0.22))} C{P(add(add(base, d, L * 0.72), p, -W * 0.62))} "
            f"{P(add(add(base, d, L * 0.25), p, -W * 0.6))} {P(add(base, p, -W * 0.18))} Z")
    s.append(f'<path d="{hood}" fill="{body}" stroke="{INK}" stroke-width="{sw}"/>')
    if show_face:
        inner = (f"M{P(add(base, p, W * 0.08))} C{P(add(add(base, d, L * 0.3), p, W * 0.38))} "
                 f"{P(add(add(base, d, L * 0.7), p, W * 0.36))} {P(add(add(top, d, -L * 0.2), p, W * 0.1))} "
                 f"L{P(add(add(top, d, -L * 0.2), p, -W * 0.1))} C{P(add(add(base, d, L * 0.7), p, -W * 0.36))} "
                 f"{P(add(add(base, d, L * 0.3), p, -W * 0.38))} {P(add(base, p, -W * 0.08))} Z")
        s.append(f'<path d="{inner}" fill="{belly}" stroke="{dark(belly, 0.35)}" stroke-width="{_f(0.02 * r)}"/>')
        for i in range(1, 7):
            q = add(base, d, L * (0.12 + i * 0.1))
            wd = W * (0.18 + 0.2 * math.sin(math.pi * min(1, (i + 1) / 7)))
            s.append(f'<path d="M{P(add(q, p, wd))} Q{P(add(q, d, -0.04 * r))} {P(add(q, p, -wd))}" fill="none" '
                     f'stroke="{dark(belly, 0.3)}" stroke-width="{_f(0.018 * r)}" stroke-opacity="0.7"/>')
    else:
        # dorsal spectacle mark
        m = add(base, d, L * 0.55)
        for sg in (1, -1):
            q = add(m, p, sg * W * 0.16)
            s.append(f'<circle cx="{_f(q[0])}" cy="{_f(q[1])}" r="{_f(W * 0.1)}" fill="none" stroke="{belly}" '
                     f'stroke-width="{_f(0.04 * r)}"/>')
        s.append(f'<path d="M{P(add(m, p, W * 0.06))} Q{P(add(m, d, W * 0.12))} {P(add(m, p, -W * 0.06))}" fill="none" '
                 f'stroke="{belly}" stroke-width="{_f(0.03 * r)}"/>')
    # head
    hcn = add(top, d, -L * 0.06)
    angd = math.degrees(math.atan2(d[1], d[0])) + 90
    s.append(f'<ellipse cx="{_f(hcn[0])}" cy="{_f(hcn[1])}" rx="{_f(W * 0.24)}" ry="{_f(L * 0.17)}" '
             f'transform="rotate({_f(angd)} {_f(hcn[0])} {_f(hcn[1])})" fill="{body}" stroke="{INK}" stroke-width="{sw}"/>')
    if show_face:
        for sg in (1, -1):
            e = add(add(hcn, p, sg * W * 0.11), d, L * 0.03)
            s.append(f'<circle cx="{_f(e[0])}" cy="{_f(e[1])}" r="{_f(0.045 * r)}" fill="#E8C24A"/>')
            s.append(f'<circle cx="{_f(e[0])}" cy="{_f(e[1])}" r="{_f(0.02 * r)}" fill="#1A120A"/>')
        if jewel:
            jp = add(hcn, d, L * 0.2)
            s.append(f'<circle cx="{_f(jp[0])}" cy="{_f(jp[1])}" r="{_f(0.07 * r)}" fill="{jewel}" stroke="{INK}" '
                     f'stroke-width="{_f(0.02 * r)}"/>')
    return "".join(s)


def _cobra_hoods(c, n):
    hx, hy = c.hc
    r = c.r
    hg = c.spec.get("headgear") or {}
    body = c.col("serpent", hg.get("color") if hg.get("type") == "cobra_hood" else "#3E5C4C")
    belly = c.col("belly", "#E2D3A6")
    if mix(body, "#000000", 0) and sum(_hex(body)) > 600:  # pale serpent (e.g. Shesha): keep the belly readable
        belly = c.col("belly", "#F3E7C0")
        body = mix(body, "#BFC8C2", 0.25)
    jewel = c.accent if c.accent != c.metal else "#C0392B"
    centre = (hx, hy + (0.3 if c.view != "back" else -0.1) * r)
    show = c.view != "back"
    spread = 160 if n == 7 else 128
    L, W = 1.5 * r, 1.12 * r
    reach = 1.45 * r
    s = []
    order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))  # outer first, centre on top
    # necks converging
    for i in order:
        a0 = -90 - spread / 2 + spread * i / (n - 1)
        d = ang(a0)
        b = add(centre, d, reach + 0.1 * r)
        path, _, _ = tapered(crsample([centre, lerp(centre, b, 0.5), b], 4), 0.5 * r, 0.36 * r)
        s.append(f'<path d="{path}" fill="{dark(body, 0.15) if show else body}" stroke="{INK}" stroke-width="{_f(0.03 * r)}"/>')
    for i in order:
        a0 = -90 - spread / 2 + spread * i / (n - 1)
        d = ang(a0)
        b = add(centre, d, reach)
        s.append(_cobra_hood(b, d, L, W, body, belly, r, show, jewel if i == (n - 1) // 2 else None))
    body_svg = "".join(s)
    if c.view == "side":
        body_svg = (f'<g transform="translate({_f(hx - 0.45 * r)} 0) scale(0.55 1) translate({_f(-hx)} 0)">{body_svg}</g>')
        return g(body_svg, f"x-cobra_hoods_{n}"), ""
    if c.view == "back":
        return "", g(body_svg, f"x-cobra_hoods_{n}")
    return g(body_svg, f"x-cobra_hoods_{n}"), ""


def _curl(cx, cy, r0, turns, direction, start=0.0, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        th = start + direction * t * turns * 2 * math.pi
        rr = r0 * (1 - 0.85 * t)
        pts.append((cx + rr * math.cos(th), cy + rr * math.sin(th)))
    return polyline(pts)


def _wave_band(x0, x1, ybase, amp, ncrest, depth, phase, fill, foam, r, curls=True):
    s = []
    pts = []
    step = (x1 - x0) / ncrest
    d = f"M{P((x0, ybase + depth))} L{P((x0, ybase))}"
    curl_pos = []
    for i in range(ncrest):
        xa = x0 + i * step
        xb = xa + step
        top = (xa + step * (0.55 + 0.1 * math.sin(i + phase)), ybase - amp * (0.85 + 0.25 * math.sin(i * 1.7 + phase)))
        d += f" C{P((xa + step * 0.25, ybase - amp * 0.2))} {P((top[0] - step * 0.35, top[1]))} {P(top)}"
        d += f" C{P((top[0] + step * 0.2, top[1]))} {P((top[0] + step * 0.25, top[1] + amp * 0.45))} {P((xb, ybase))}"
        curl_pos.append(top)
    d += f" L{P((x1, ybase + depth))} Z"
    s.append(f'<path d="{d}" fill="{fill}" stroke="{dark(fill, 0.35)}" stroke-width="{_f(0.03 * r)}"/>')
    if curls:
        for (tx, ty) in curl_pos:
            s.append(f'<path d="{_curl(tx + 0.05 * r, ty + amp * 0.35, amp * 0.33, 1.1, 1, -math.pi / 2)}" fill="none" '
                     f'stroke="{foam}" stroke-width="{_f(0.07 * r)}" stroke-linecap="round" stroke-opacity="0.9"/>')
    # inner flow lines
    for j in range(2):
        yy = ybase + depth * (0.3 + 0.3 * j)
        s.append(f'<path d="M{P((x0 + step * 0.3, yy))} Q{P(((x0 + x1) / 2, yy - amp * 0.3))} {P((x1 - step * 0.3, yy))}" '
                 f'fill="none" stroke="{light(fill, 0.35)}" stroke-width="{_f(0.03 * r)}" stroke-opacity="0.55"/>')
    return "".join(s)


def _river_waves(c):
    H, r = c.H, c.r
    water = c.col("water", "#7FC4C2")
    deep = c.col("water_deep", "#3F8C95")
    foam = c.col("foam", "#F4F1EA")
    W = 0.32 * H
    x0, x1 = c.hip[0] - W, c.hip[0] + W
    behind = _wave_band(x0, x1, -0.1 * H, 0.06 * H, 6, 0.14 * H, 0.4, deep, foam, r)
    behind += _wave_band(x0 + 0.04 * H, x1 - 0.04 * H, -0.06 * H, 0.05 * H, 7, 0.12 * H, 1.3, mix(deep, water, 0.5), foam, r)
    front = _wave_band(x0 - 0.03 * H, x1 + 0.03 * H, 0.005 * H, 0.045 * H, 8, 0.07 * H, 2.1, water, foam, r)
    # trailing water drapery sweeping from behind the figure (the scarf-current)
    # spray: soft translucent mist above the crests
    for i in range(5):
        behind = (f'<ellipse cx="{_f(c.hip[0])}" cy="{_f(-0.1 * H)}" rx="{_f(W * (1.05 - i * 0.08))}" '
                  f'ry="{_f(0.09 * H * (1 - i * 0.12))}" fill="{water}" fill-opacity="0.07"/>') + behind
    # droplets
    for i in range(9):
        x = x0 + (i + 0.5) * (2 * W / 9)
        y = -0.03 * H - 0.025 * H * (i % 3)
        front += f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(0.05 * r)}" fill="{foam}" fill-opacity="0.85"/>'
    return g(behind, "x-river_waves-back"), g(front, "x-river_waves")


def _petal(base, dirn, L, W, gid, stroke, sw):
    d = norm(dirn)
    p = perp(d)
    tip = add(base, d, L)
    return (f'<path d="M{P(add(base, p, W * 0.3))} C{P(add(add(base, d, L * 0.35), p, W * 0.62))} '
            f'{P(add(add(base, d, L * 0.8), p, W * 0.42))} {P(tip)} C{P(add(add(base, d, L * 0.8), p, -W * 0.42))} '
            f'{P(add(add(base, d, L * 0.35), p, -W * 0.62))} {P(add(base, p, -W * 0.3))} Z" fill="url(#{gid})" '
            f'stroke="{stroke}" stroke-width="{_f(sw)}"/>'
            f'<path d="M{P(add(base, d, L * 0.15))} L{P(add(base, d, L * 0.8))}" stroke="{stroke}" stroke-opacity="0.35" '
            f'stroke-width="{_f(sw * 0.8)}"/>')


def _lotus_seat(c):
    H, r = c.H, c.r
    pink = c.col("lotus", "#F2A7B8")
    deep = c.col("lotus_deep", "#D45C7A")
    stroke = "#9C3552"
    cx = c.hip[0] if c.view != "side" else c.hip[0]
    rx, ry = 0.19 * H, 0.04 * H
    sw = 0.03 * r
    d = (lingrad(c.gid("p"), [(0, light(pink, 0.5)), (0.55, pink), (1, deep)], 0, 1, 0, 0)
         + lingrad(c.gid("pd"), [(0, light(pink, 0.4)), (0.6, pink), (1, deep)], 0, 0, 0, 1)
         + radgrad(c.gid("pod"), [(0, "#F4D46A"), (1, "#B98A2A")], 0.5, 0.4, 0.6))
    back = [f"<defs>{d}</defs>"]
    # back petals: upward, around the rear half
    for i in range(9):
        th = math.radians(185 + i * 170 / 8)
        b = (cx + rx * 0.92 * math.cos(th), 0.0 + ry * 0.9 * math.sin(th))
        dirn = norm((math.cos(th) * 0.45, -1))
        back.append(_petal(b, dirn, 0.075 * H, 0.06 * H, c.gid("p"), stroke, sw))
    # seed-pod top
    back.append(f'<ellipse cx="{_f(cx)}" cy="0" rx="{_f(rx)}" ry="{_f(ry)}" fill="url(#{c.gid("pod")})" stroke="{dark("#B98A2A", 0.3)}" '
                f'stroke-width="{_f(sw)}"/>')
    for i in range(7):
        th = i * 2 * math.pi / 7
        back.append(f'<circle cx="{_f(cx + rx * 0.55 * math.cos(th))}" cy="{_f(ry * 0.5 * math.sin(th))}" r="{_f(0.05 * r)}" '
                    f'fill="#8A6420" fill-opacity="0.6"/>')
    front = []
    # lower drooping petal row (adho-padma)
    for i in range(11):
        th = math.radians(-5 + i * 190 / 10)
        b = (cx + rx * 0.98 * math.cos(th), 0.035 * H + ry * 0.9 * math.sin(th))
        dirn = norm((math.cos(th) * 0.5, 1))
        front.append(_petal(b, dirn, 0.055 * H, 0.06 * H, c.gid("pd"), stroke, sw))
    # cushion band
    front.append(f'<path d="M{P((cx - rx * 1.02, 0.02 * H))} A{_f(rx * 1.02)} {_f(ry * 1.1)} 0 0 0 {P((cx + rx * 1.02, 0.02 * H))} '
                 f'L{P((cx + rx * 1.02, 0.045 * H))} A{_f(rx * 1.02)} {_f(ry * 1.1)} 0 0 1 {P((cx - rx * 1.02, 0.045 * H))} Z" '
                 f'fill="{c.metal}" stroke="{INK}" stroke-width="{_f(sw)}"/>')
    # front upward petals around the near half, tips just over the soles
    for i in range(9):
        th = math.radians(8 + i * 164 / 8)
        b = (cx + rx * 0.95 * math.cos(th), 0.02 * H + ry * 0.8 * math.sin(th))
        dirn = norm((math.cos(th) * 0.55, -1))
        front.append(_petal(b, dirn, 0.06 * H, 0.055 * H, c.gid("p"), stroke, sw))
    return g("".join(back), "x-lotus_seat-back"), g("".join(front), "x-lotus_seat")


def _free_hand(c, prefer):
    held = c.spec.get("held") or {}
    order = [prefer, "r" if prefer == "l" else "l"]
    for s in order:
        if not held.get("left" if s == "l" else "right"):
            return s
    return prefer


def _water_pot(c):
    r = c.r
    ex = c.spec.get("extras") or []
    side = _free_hand(c, "l")
    if "rosary" in ex and side == "r":
        side = "l"
    hand = c.hl if side == "l" else c.hr
    o = c.out(side) if c.view != "side" else 1.0
    metal = c.col("pot", "#B4823C")
    R = 0.62 * r
    body = (hand[0], hand[1] + 1.45 * r)
    d = radgrad(c.gid("k"), [(0, light(metal, 0.55)), (0.45, metal), (1, dark(metal, 0.45))], 0.35, 0.3, 0.75)
    s = [f"<defs>{d}</defs>"]
    # handle arch from the neck rim up through the hand
    s.append(f'<path d="M{P((body[0] - 0.42 * R, body[1] - 0.9 * R))} C{P((body[0] - 0.6 * R, hand[1] - 0.2 * r))} '
             f'{P((body[0] + 0.6 * R, hand[1] - 0.2 * r))} {P((body[0] + 0.42 * R, body[1] - 0.9 * R))}" fill="none" '
             f'stroke="{dark(metal, 0.4)}" stroke-width="{_f(0.12 * r)}" stroke-linecap="round"/>')
    s.append(f'<path d="M{P((body[0] - 0.42 * R, body[1] - 0.9 * R))} C{P((body[0] - 0.6 * R, hand[1] - 0.2 * r))} '
             f'{P((body[0] + 0.6 * R, hand[1] - 0.2 * r))} {P((body[0] + 0.42 * R, body[1] - 0.9 * R))}" fill="none" '
             f'stroke="{light(metal, 0.2)}" stroke-width="{_f(0.05 * r)}" stroke-linecap="round"/>')
    # spout
    sp0 = (body[0] + o * 0.6 * R, body[1] - 0.25 * R)
    sp1 = (body[0] + o * 1.35 * R, body[1] - 0.95 * R)
    path, _, _ = tapered([sp0, lerp(sp0, sp1, 0.5), sp1], 0.28 * R, 0.12 * R)
    s.append(f'<path d="{path}" fill="url(#{c.gid("k")})" stroke="{INK}" stroke-width="{_f(0.03 * r)}"/>')
    # neck and body
    s.append(f'<rect x="{_f(body[0] - 0.3 * R)}" y="{_f(body[1] - 1.05 * R)}" width="{_f(0.6 * R)}" height="{_f(0.35 * R)}" '
             f'fill="url(#{c.gid("k")})" stroke="{INK}" stroke-width="{_f(0.03 * r)}"/>')
    s.append(f'<ellipse cx="{_f(body[0])}" cy="{_f(body[1] - 1.05 * R)}" rx="{_f(0.36 * R)}" ry="{_f(0.09 * R)}" '
             f'fill="{dark(metal, 0.3)}" stroke="{INK}" stroke-width="{_f(0.03 * r)}"/>')
    s.append(f'<ellipse cx="{_f(body[0])}" cy="{_f(body[1])}" rx="{_f(R)}" ry="{_f(0.85 * R)}" fill="url(#{c.gid("k")})" '
             f'stroke="{INK}" stroke-width="{_f(0.04 * r)}"/>')
    s.append(f'<path d="M{P((body[0] - 0.95 * R, body[1] - 0.15 * R))} Q{P((body[0], body[1] + 0.12 * R))} '
             f'{P((body[0] + 0.95 * R, body[1] - 0.15 * R))}" fill="none" stroke="{dark(metal, 0.35)}" stroke-width="{_f(0.025 * r)}"/>')
    s.append(f'<ellipse cx="{_f(body[0] - 0.35 * R)}" cy="{_f(body[1] - 0.35 * R)}" rx="{_f(0.22 * R)}" ry="{_f(0.12 * R)}" '
             f'fill="#FFFFFF" fill-opacity="0.35"/>')
    return "", g("".join(s), "x-water_pot")


def _rosary(c):
    r = c.r
    ex = c.spec.get("extras") or []
    side = _free_hand(c, "r")
    if "water_pot" in ex and side == "l":
        other = "r"
        side = other
    hand = c.hl if side == "l" else c.hr
    bead = c.col("beads", "#6B3A24")
    s = []
    n = 30
    Lh = 1.55 * r
    pts = []
    for i in range(n):
        t = i / n * 2 * math.pi
        # teardrop loop hanging below the hand
        x = hand[0] + 0.42 * r * math.sin(t) * (0.6 + 0.4 * math.sin(t / 2))
        y = hand[1] + 0.12 * r + Lh * (1 - math.cos(t)) / 2
        pts.append((x, y))
    s.append(f'<path d="{polyline(pts + [pts[0]])}" fill="none" stroke="#C9A060" stroke-width="{_f(0.02 * r)}"/>')
    for (x, y) in pts:
        s.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(0.075 * r)}" fill="{bead}" stroke="{dark(bead, 0.4)}" '
                 f'stroke-width="{_f(0.015 * r)}"/>')
        s.append(f'<circle cx="{_f(x - 0.025 * r)}" cy="{_f(y - 0.025 * r)}" r="{_f(0.022 * r)}" fill="#FFFFFF" fill-opacity="0.4"/>')
    bot = (hand[0], hand[1] + 0.12 * r + Lh)
    s.append(f'<circle cx="{_f(bot[0])}" cy="{_f(bot[1] + 0.12 * r)}" r="{_f(0.11 * r)}" fill="{c.metal}" stroke="{INK}" '
             f'stroke-width="{_f(0.02 * r)}"/>')
    for k in range(5):
        x = bot[0] + (k - 2) * 0.04 * r
        s.append(f'<line x1="{_f(bot[0])}" y1="{_f(bot[1] + 0.2 * r)}" x2="{_f(x)}" y2="{_f(bot[1] + 0.55 * r)}" '
                 f'stroke="#B8322A" stroke-width="{_f(0.04 * r)}" stroke-linecap="round"/>')
    return "", g("".join(s), "x-rosary")


def _tripundra(center, length, gap, width, col, r, bend=0.0, dot=True):
    x, y = center
    s = []
    for j in (-1, 0, 1):
        yy = y + j * gap
        s.append(f'<path d="M{P((x - length / 2, yy))} Q{P((x, yy + bend))} {P((x + length / 2, yy))}" fill="none" '
                 f'stroke="{col}" stroke-width="{_f(width)}" stroke-linecap="round" stroke-opacity="0.85"/>')
    if dot:
        s.append(f'<circle cx="{_f(x)}" cy="{_f(y + bend * 0.5)}" r="{_f(width * 0.75)}" fill="#B8322A"/>')
    return "".join(s)


def _ash_body(c):
    r, H = c.r, c.H
    ash = c.col("ash", "#EEEBE3")
    s = []
    gap, wd = 0.11 * r, 0.065 * r
    sm = c.shoulder_mid()
    if c.view == "front":
        sw = abs(c.sl[0] - c.sr[0])
        s.append(_tripundra((sm[0], sm[1] + 0.075 * H), sw * 0.55, gap * 1.2, wd * 1.2, ash, r, bend=0.12 * r))
    elif c.view == "back":
        sw = abs(c.sl[0] - c.sr[0])
        s.append(_tripundra((sm[0], sm[1] + 0.07 * H), sw * 0.5, gap * 1.2, wd * 1.2, ash, r, bend=-0.08 * r, dot=False))
    else:
        s.append(_tripundra((sm[0] + 0.45 * r, sm[1] + 0.075 * H), 0.9 * r, gap * 1.2, wd * 1.2, ash, r, bend=0.05 * r))
    sides = ("l", "r") if c.view != "side" else ("l",)
    for side in sides:
        S = c.sl if side == "l" else c.sr
        E = c.elbow(side)
        m = lerp(S, E, 0.5)
        o = c.out(side) if c.view != "side" else 0
        m = (m[0] + o * 0.2 * r, m[1])
        s.append(_tripundra(m, 0.5 * r, gap, wd, ash, r, bend=0.03 * r, dot=c.view != "back"))
        # dust streak
        s.append(f'<path d="M{P(lerp(S, E, 0.2))} L{P(lerp(S, E, 0.85))}" stroke="{ash}" stroke-opacity="0.18" '
                 f'stroke-width="{_f(0.45 * r)}" stroke-linecap="round"/>')
    return "", g("".join(s), "x-ash_body")


def _tattoos(c):
    r = c.r
    ink = c.col("tattoo", "#2E3A55")
    s = []
    sides = ("l", "r") if c.view != "side" else ("l",)
    for side in sides:
        S = c.sl if side == "l" else c.sr
        E = c.elbow(side)
        Hd = c.hl if side == "l" else c.hr
        o = c.out(side) if c.view != "side" else 0
        off = (o * 0.18 * r, 0)
        # dotted line + chevrons on the upper arm
        for k in range(9):
            p = add(lerp(S, E, 0.22 + 0.07 * k), off)
            s.append(f'<circle cx="{_f(p[0])}" cy="{_f(p[1])}" r="{_f(0.04 * r)}" fill="{ink}" fill-opacity="0.85"/>')
            if k % 3 == 1:
                d = norm(sub(E, S))
                pv = perp(d)
                a1 = add(add(p, pv, 0.14 * r), d, -0.08 * r)
                a2 = add(add(p, pv, -0.14 * r), d, -0.08 * r)
                s.append(f'<path d="M{P(a1)} L{P(p)} L{P(a2)}" fill="none" stroke="{ink}" stroke-width="{_f(0.03 * r)}" '
                         f'stroke-opacity="0.8"/>')
        # ring of dots around the arm above the elbow, and on the forearm near the wrist
        for (A, B, t) in ((S, E, 0.86), (E, Hd, 0.55)):
            p = lerp(A, B, t)
            d = norm(sub(B, A))
            pv = perp(d)
            for j in range(-2, 3):
                q = add(add(p, pv, j * 0.09 * r), off, 0.6)
                s.append(f'<circle cx="{_f(q[0])}" cy="{_f(q[1])}" r="{_f(0.035 * r)}" fill="{ink}" fill-opacity="0.85"/>')
            q0 = add(add(p, d, 0.12 * r), off, 0.6)
            s.append(f'<path d="M{P(add(q0, pv, -0.2 * r))} L{P(add(q0, pv, 0.2 * r))}" stroke="{ink}" '
                     f'stroke-width="{_f(0.025 * r)}" stroke-dasharray="{_f(0.04 * r)} {_f(0.04 * r)}" stroke-opacity="0.8"/>')
    return "", g("".join(s), "x-tattoos")


def _crescent_moon(c):
    hx, hy = c.hc
    r = c.r
    silver = c.col("moon", "#E6E8EC")
    if c.view == "side":
        cx, cy = hx - 0.05 * r, hy - 1.05 * r
    else:
        cx, cy = hx + c.sL * 0.55 * r, hy - 1.0 * r
    R = 0.4 * r
    d = lingrad(c.gid("m"), [(0, "#FFFFFF"), (0.6, silver), (1, dark(silver, 0.25))], 0, 0, 1, 1)
    tilt = -25 * (c.sL if c.view != "side" else 1)
    # crescent: outer arc and inner offset arc, horns up
    p1 = (cx - R * 0.95, cy - R * 0.3)
    p2 = (cx + R * 0.95, cy - R * 0.3)
    path = (f"M{P(p1)} A{_f(R)} {_f(R)} 0 1 0 {P(p2)} A{_f(R * 1.05)} {_f(R * 0.8)} 0 1 1 {P(p1)} Z")
    s = [f"<defs>{d}</defs>",
         f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(R * 1.4)}" fill="#F6F7FA" fill-opacity="0.18"/>',
         f'<path d="{path}" fill="url(#{c.gid("m")})" stroke="#7E8794" stroke-width="{_f(0.03 * r)}" '
         f'transform="rotate({_f(tilt)} {_f(cx)} {_f(cy)})"/>']
    return "", g("".join(s), "x-crescent_moon")


def _crown_on(cx, top_y, half_w, height, gold, jewel, r, profile=False):
    s = []
    tiers = 3
    y = top_y
    for i in range(tiers):
        w0 = half_w * (1 - i * 0.22)
        w1 = half_w * (1 - (i + 1) * 0.22)
        th = height / (tiers + 0.6)
        if profile:
            w0, w1 = w0 * 0.8, w1 * 0.8
        s.append(f'<path d="M{P((cx - w0, y))} L{P((cx - w1, y - th))} L{P((cx + w1, y - th))} L{P((cx + w0, y))} Z" '
                 f'fill="url(#{gold})" stroke="{INK}" stroke-width="{_f(0.03 * r)}"/>')
        s.append(f'<circle cx="{_f(cx)}" cy="{_f(y - th / 2)}" r="{_f(th * 0.22)}" fill="{jewel}" stroke="{INK}" stroke-width="{_f(0.02 * r)}"/>')
        for sx in (-1, 1):
            s.append(f'<circle cx="{_f(cx + sx * (w0 + w1) * 0.33)}" cy="{_f(y - th / 2)}" r="{_f(th * 0.1)}" fill="#FFF0C0"/>')
        y -= th
    fin_h = height - (y - top_y) * -1
    s.append(f'<path d="M{P((cx - half_w * 0.2, y))} Q{P((cx - half_w * 0.15, y - height * 0.3))} {P((cx, y - height * 0.42))} '
             f'Q{P((cx + half_w * 0.15, y - height * 0.3))} {P((cx + half_w * 0.2, y))} Z" fill="url(#{gold})" stroke="{INK}" '
             f'stroke-width="{_f(0.03 * r)}"/>')
    # base band
    s.append(f'<rect x="{_f(cx - half_w * 1.05)}" y="{_f(top_y - 0.02 * r)}" width="{_f(half_w * 2.1)}" height="{_f(0.2 * r)}" '
             f'rx="{_f(0.05 * r)}" fill="url(#{gold})" stroke="{INK}" stroke-width="{_f(0.03 * r)}"/>')
    return "".join(s)


def _mark_on(c, x, y, e):
    m = c.spec.get("mark") or {}
    t, col = m.get("type", "none"), m.get("color", "#F2E6CC")
    if t == "tilak_u":
        return (f'<path d="M{P((x - 0.16 * e, y - 0.3 * e))} Q{P((x, y + 0.12 * e))} {P((x + 0.16 * e, y - 0.3 * e))}" fill="none" '
                f'stroke="{col}" stroke-width="{_f(0.07 * e)}" stroke-linecap="round"/>'
                f'<path d="M{P((x, y - 0.25 * e))} L{P((x, y - 0.02 * e))}" stroke="#B8322A" stroke-width="{_f(0.05 * e)}" stroke-linecap="round"/>')
    if t in ("tripundra", "ash"):
        return _tripundra((x, y - 0.12 * e), 0.5 * e, 0.08 * e, 0.045 * e, col, e, bend=0.03 * e)
    if t == "vertical_line":
        return f'<path d="M{P((x, y - 0.32 * e))} L{P((x, y - 0.02 * e))}" stroke="{col}" stroke-width="{_f(0.06 * e)}" stroke-linecap="round"/>'
    if t == "bindi":
        return f'<circle cx="{_f(x)}" cy="{_f(y - 0.08 * e)}" r="{_f(0.06 * e)}" fill="{col}"/>'
    return ""


def _elephant_head(c):
    hx, hy = c.hc
    r = c.r
    e = 1.3 * r
    skin = c.skin
    ol = dark(skin, 0.45)
    sw = _f(0.035 * r)
    pinkin = mix(skin, "#E89A8C", 0.55)
    hg = c.spec.get("headgear") or {}
    gold = hg.get("color") if hg.get("type", "none") not in ("none", "turban", "veil", "hood_cloth", "flower_wreath") else None
    gold = gold or c.metal
    jewel = hg.get("accent") or "#B8322A"
    broken = not c.xc.get("tusks_intact", False)
    d = (radgrad(c.gid("sk"), [(0, light(skin, 0.22)), (0.65, skin), (1, dark(skin, 0.25))], 0.42, 0.32, 0.75)
         + radgrad(c.gid("ear"), [(0, pinkin), (0.7, mix(skin, pinkin, 0.5)), (1, dark(skin, 0.15))], 0.5, 0.5, 0.6)
         + lingrad(c.gid("tr"), [(0, dark(skin, 0.18)), (0.4, light(skin, 0.12)), (1, dark(skin, 0.28))], 0, 0, 1, 0)
         + _ivory(c, "iv")
         + lingrad(c.gid("gold"), [(0, light(gold, 0.45)), (0.5, gold), (1, dark(gold, 0.35))], 0, 0, 1, 1))
    s = [f"<defs>{d}</defs>"]
    has_crown = hg.get("type", "none") in ("crown_tall", "crown_low", "crown_flame", "diadem")

    def X(px, py):
        return (hx + px * e, hy + py * e)
    if c.view == "side":
        # ear fan
        ear = (f"M{P(X(0.05, -0.75))} C{P(X(-0.6, -1.0))} {P(X(-1.25, -0.5))} {P(X(-1.2, 0.15))} "
               f"C{P(X(-1.15, 0.75))} {P(X(-0.7, 1.05))} {P(X(-0.3, 0.85))} C{P(X(-0.1, 0.6))} {P(X(0.05, 0.3))} {P(X(0.05, -0.75))} Z")
        s.append(f'<path d="{ear}" fill="url(#{c.gid("sk")})" stroke="{ol}" stroke-width="{sw}"/>')
        head = (f"M{P(X(-0.65, 0.55))} C{P(X(-0.85, 0.0))} {P(X(-0.6, -1.05))} {P(X(0.05, -1.1))} "
                f"C{P(X(0.55, -1.1))} {P(X(0.9, -0.75))} {P(X(0.88, -0.3))} C{P(X(0.9, 0.0))} {P(X(0.85, 0.2))} {P(X(0.8, 0.35))} "
                f"C{P(X(0.6, 0.75))} {P(X(0.1, 0.8))} {P(X(-0.65, 0.55))} Z")
        s.append(f'<path d="{head}" fill="url(#{c.gid("sk")})" stroke="{ol}" stroke-width="{sw}"/>')
        s.append(f'<path d="{ear}" fill="url(#{c.gid("ear")})" fill-opacity="0.55" transform="translate({_f(-0.05 * e)} 0)"/>')
        # tusk (left, intact; the left side faces the viewer)
        s.append(_tusk_shape([X(0.55, 0.42), X(0.9, 0.72), X(1.22, 0.8), X(1.4, 0.58)], 0.22 * e, c.gid("iv"), r))
        trunk = crsample([X(0.72, 0.05), X(0.9, 0.65), X(0.85, 1.35), X(0.62, 1.85), X(0.35, 1.82), X(0.36, 1.6), X(0.5, 1.58)], 8)
        path, left, right = tapered(trunk, 0.5 * e, 0.12 * e)
        s.append(f'<path d="{path}" fill="url(#{c.gid("tr")})" stroke="{ol}" stroke-width="{sw}"/>')
        for i in range(3, len(trunk) - 8, 3):
            s.append(f'<path d="M{P(lerp(left[i], trunk[i], 0.1))} Q{P(add(trunk[i], norm(sub(trunk[i + 1], trunk[i])), 0.06 * e))} '
                     f'{P(lerp(right[i], trunk[i], 0.1))}" fill="none" stroke="{ol}" stroke-opacity="0.45" stroke-width="{_f(0.02 * r)}"/>')
        s.append(f'<ellipse cx="{_f(X(0.45, -0.12)[0])}" cy="{_f(X(0.45, -0.12)[1])}" rx="{_f(0.09 * e)}" ry="{_f(0.06 * e)}" '
                 f'fill="#1E120A"/>')
        s.append(f'<path d="M{P(X(0.3, -0.25))} Q{P(X(0.45, -0.32))} {P(X(0.6, -0.24))}" fill="none" stroke="{ol}" stroke-width="{sw}"/>')
        s.append(_mark_on(c, *X(0.78, -0.45), e * 0.7))
        if has_crown:
            s.append(_crown_on(X(0.0, -0.88)[0], X(0, -0.88)[1], 0.72 * e, 1.2 * e, c.gid("gold"), jewel, r, profile=True))
        return "", g("".join(s), "x-elephant_head")

    # front / back: ears either side
    for sx in (-1, 1):
        ear = (f"M{P(X(sx * 0.7, -0.72))} C{P(X(sx * 1.35, -1.05))} {P(X(sx * 1.9, -0.6))} {P(X(sx * 1.85, 0.05))} "
               f"C{P(X(sx * 1.82, 0.65))} {P(X(sx * 1.45, 0.98))} {P(X(sx * 1.05, 0.86))} "
               f"C{P(X(sx * 0.85, 0.8))} {P(X(sx * 0.78, 0.5))} {P(X(sx * 0.72, 0.3))} Z")
        s.append(f'<path d="{ear}" fill="url(#{c.gid("sk")})" stroke="{ol}" stroke-width="{sw}"/>')
        if c.view == "front":
            inner = (f"M{P(X(sx * 0.82, -0.55))} C{P(X(sx * 1.3, -0.8))} {P(X(sx * 1.72, -0.45))} {P(X(sx * 1.68, 0.05))} "
                     f"C{P(X(sx * 1.65, 0.55))} {P(X(sx * 1.35, 0.78))} {P(X(sx * 1.05, 0.7))} C{P(X(sx * 0.9, 0.5))} "
                     f"{P(X(sx * 0.85, 0.2))} {P(X(sx * 0.82, -0.55))} Z")
            s.append(f'<path d="{inner}" fill="url(#{c.gid("ear")})"/>')
            for k in range(3):
                s.append(f'<path d="M{P(X(sx * (1.0 + 0.2 * k), -0.3 + 0.1 * k))} Q{P(X(sx * (1.3 + 0.15 * k), 0.1))} '
                         f'{P(X(sx * (1.1 + 0.2 * k), 0.5))}" fill="none" stroke="{dark(pinkin, 0.3)}" stroke-opacity="0.5" '
                         f'stroke-width="{_f(0.02 * r)}"/>')
    head = (f"M{P(X(-0.5, 0.72))} C{P(X(-0.92, 0.55))} {P(X(-1.05, 0.1))} {P(X(-1.0, -0.35))} "
            f"C{P(X(-0.95, -0.95))} {P(X(-0.45, -1.15))} {P(X(0, -1.12))} "
            f"C{P(X(0.45, -1.15))} {P(X(0.95, -0.95))} {P(X(1.0, -0.35))} "
            f"C{P(X(1.05, 0.1))} {P(X(0.92, 0.55))} {P(X(0.5, 0.72))} Z")
    s.append(f'<path d="{head}" fill="url(#{c.gid("sk")})" stroke="{ol}" stroke-width="{sw}"/>')
    if c.view == "back":
        s.append(f'<path d="M{P(X(0, -1.0))} Q{P(X(0.05, -0.2))} {P(X(0, 0.6))}" fill="none" stroke="{ol}" stroke-opacity="0.3" '
                 f'stroke-width="{_f(0.03 * r)}"/>')
        if has_crown:
            s.append(_crown_on(hx, X(0, -0.86)[1], 0.8 * e, 1.25 * e, c.gid("gold"), dark(gold, 0.2), r))
        return "", g("".join(s), "x-elephant_head")
    # forehead lobes
    for sx in (-1, 1):
        q = X(sx * 0.38, -0.55)
        s.append(f'<ellipse cx="{_f(q[0])}" cy="{_f(q[1])}" rx="{_f(0.3 * e)}" ry="{_f(0.22 * e)}" fill="#FFFFFF" fill-opacity="0.12"/>')
    s.append(f'<path d="M{P(X(0, -0.95))} Q{P(X(0.03, -0.5))} {P(X(0, -0.15))}" fill="none" stroke="{ol}" stroke-opacity="0.3" '
             f'stroke-width="{_f(0.03 * r)}"/>')
    # tusks: character's left intact, right broken at half length (Ekadanta)
    sl = c.sL
    s.append(_tusk_shape([X(sl * 0.3, 0.42), X(sl * 0.62, 0.7), X(sl * 0.74, 1.05), X(sl * 0.6, 1.38)], 0.22 * e, c.gid("iv"), r))
    s.append(_tusk_shape([X(-sl * 0.3, 0.42), X(-sl * 0.62, 0.7), X(-sl * 0.74, 1.05), X(-sl * 0.6, 1.38)], 0.22 * e,
                         c.gid("iv"), r, broken=broken))
    # trunk curling to the character's left
    trunk = crsample([X(0, -0.05), X(-sl * 0.05, 0.7), X(0, 1.4), X(sl * 0.25, 1.88), X(sl * 0.6, 1.95),
                      X(sl * 0.78, 1.72), X(sl * 0.66, 1.5), X(sl * 0.52, 1.58)], 8)
    path, left, right = tapered(trunk, 0.56 * e, 0.12 * e, lambda t: (0.56 - 0.44 * t ** 0.8) * e)
    s.append(f'<path d="{path}" fill="url(#{c.gid("tr")})" stroke="{ol}" stroke-width="{sw}"/>')
    for i in range(6, len(trunk) - 14, 3):
        dd = norm(sub(trunk[i + 1], trunk[i - 1]))
        s.append(f'<path d="M{P(lerp(left[i], trunk[i], 0.15))} Q{P(add(trunk[i], dd, 0.05 * e))} {P(lerp(right[i], trunk[i], 0.15))}" '
                 f'fill="none" stroke="{ol}" stroke-opacity="0.45" stroke-width="{_f(0.02 * r)}"/>')
    # eyes and brows
    for sx in (-1, 1):
        q = X(sx * 0.4, -0.08)
        s.append(f'<path d="M{P((q[0] - 0.13 * e, q[1]))} Q{P((q[0], q[1] - 0.1 * e))} {P((q[0] + 0.13 * e, q[1]))} '
                 f'Q{P((q[0], q[1] + 0.07 * e))} {P((q[0] - 0.13 * e, q[1]))} Z" fill="#F4ECDC" stroke="#2A1810" stroke-width="{_f(0.025 * r)}"/>')
        s.append(f'<circle cx="{_f(q[0])}" cy="{_f(q[1] - 0.01 * e)}" r="{_f(0.055 * e)}" fill="#2A1810"/>')
        s.append(f'<circle cx="{_f(q[0] - 0.02 * e)}" cy="{_f(q[1] - 0.03 * e)}" r="{_f(0.015 * e)}" fill="#FFFFFF"/>')
        s.append(f'<path d="M{P(X(sx * 0.24, -0.25))} Q{P(X(sx * 0.4, -0.33))} {P(X(sx * 0.58, -0.24))}" fill="none" stroke="{ol}" '
                 f'stroke-width="{_f(0.035 * r)}" stroke-linecap="round"/>')
    s.append(_mark_on(c, *X(0, -0.42), e * 0.8))
    if has_crown:
        s.append(_crown_on(hx, X(0, -0.86)[1], 0.8 * e, 1.25 * e, c.gid("gold"), jewel, r))
    return "", g("".join(s), "x-elephant_head")


def _monkey_face(c):
    hx, hy = c.hc
    r = c.r
    face = c.col("face", mix(c.skin, "#B4462E", 0.6))
    muzzle = light(face, 0.12)
    mane = c.col("mane", c.hair)
    ol = dark(face, 0.5)
    sw = _f(0.03 * r)
    d = radgrad(c.gid("mz"), [(0, light(muzzle, 0.25)), (0.7, muzzle), (1, dark(muzzle, 0.2))], 0.45, 0.35, 0.7)
    s = [f"<defs>{d}</defs>"]
    if c.view == "back":
        for sx in (-1, 1):
            q = (hx + sx * 1.0 * r, hy - 0.05 * r)
            s.append(f'<ellipse cx="{_f(q[0])}" cy="{_f(q[1])}" rx="{_f(0.2 * r)}" ry="{_f(0.28 * r)}" fill="{face}" stroke="{ol}" stroke-width="{sw}"/>')
        return "", g("".join(s), "x-monkey_face")
    if c.view == "side":
        ear = (hx - 0.1 * r, hy - 0.05 * r)
        s.append(f'<ellipse cx="{_f(ear[0])}" cy="{_f(ear[1])}" rx="{_f(0.22 * r)}" ry="{_f(0.3 * r)}" fill="{face}" stroke="{ol}" stroke-width="{sw}"/>')
        s.append(f'<ellipse cx="{_f(ear[0])}" cy="{_f(ear[1])}" rx="{_f(0.1 * r)}" ry="{_f(0.17 * r)}" fill="{dark(face, 0.25)}"/>')
        mz = (f"M{P((hx + 0.55 * r, hy + 0.05 * r))} C{P((hx + 1.05 * r, hy + 0.0 * r))} {P((hx + 1.35 * r, hy + 0.25 * r))} "
              f"{P((hx + 1.3 * r, hy + 0.5 * r))} C{P((hx + 1.25 * r, hy + 0.8 * r))} {P((hx + 0.85 * r, hy + 0.9 * r))} "
              f"{P((hx + 0.45 * r, hy + 0.75 * r))} Z")
        s.append(f'<path d="{mz}" fill="url(#{c.gid("mz")})" stroke="{ol}" stroke-width="{sw}"/>')
        s.append(f'<ellipse cx="{_f(hx + 1.22 * r)}" cy="{_f(hy + 0.32 * r)}" rx="{_f(0.05 * r)}" ry="{_f(0.035 * r)}" fill="#2A1008"/>')
        s.append(f'<path d="M{P((hx + 1.28 * r, hy + 0.58 * r))} Q{P((hx + 1.0 * r, hy + 0.68 * r))} {P((hx + 0.8 * r, hy + 0.58 * r))}" '
                 f'fill="none" stroke="#3A140C" stroke-width="{sw}" stroke-linecap="round"/>')
        s.append(f'<path d="M{P((hx + 0.55 * r, hy - 0.28 * r))} Q{P((hx + 0.85 * r, hy - 0.4 * r))} {P((hx + 1.0 * r, hy - 0.22 * r))}" '
                 f'fill="none" stroke="{dark(face, 0.3)}" stroke-width="{_f(0.09 * r)}" stroke-linecap="round"/>')
        return "", g("".join(s), "x-monkey_face")
    # front: ears, cheek fur ruff, brow ridge, muzzle
    for sx in (-1, 1):
        q = (hx + sx * 1.02 * r, hy - 0.05 * r)
        s.append(f'<ellipse cx="{_f(q[0])}" cy="{_f(q[1])}" rx="{_f(0.22 * r)}" ry="{_f(0.3 * r)}" fill="{face}" stroke="{ol}" stroke-width="{sw}"/>')
        s.append(f'<ellipse cx="{_f(q[0] + sx * 0.03 * r)}" cy="{_f(q[1])}" rx="{_f(0.1 * r)}" ry="{_f(0.17 * r)}" fill="{dark(face, 0.25)}"/>')
        # cheek ruff: a few pointed fur tufts
        for k in range(4):
            b = (hx + sx * 0.82 * r, hy + (0.15 + 0.17 * k) * r)
            t = (hx + sx * (1.18 - 0.06 * k) * r, hy + (0.3 + 0.2 * k) * r)
            s.append(f'<path d="M{P((b[0], b[1] - 0.12 * r))} Q{P((t[0] - sx * 0.1 * r, t[1] - 0.15 * r))} {P(t)} '
                     f'Q{P((b[0] + sx * 0.05 * r, b[1] + 0.12 * r))} {P((b[0] - sx * 0.1 * r, b[1] + 0.1 * r))} Z" '
                     f'fill="{mane}" stroke="{dark(mane, 0.35)}" stroke-width="{_f(0.02 * r)}"/>')
    # brow ridge
    s.append(f'<path d="M{P((hx - 0.55 * r, hy - 0.22 * r))} Q{P((hx - 0.25 * r, hy - 0.38 * r))} {P((hx, hy - 0.26 * r))} '
             f'Q{P((hx + 0.25 * r, hy - 0.38 * r))} {P((hx + 0.55 * r, hy - 0.22 * r))}" fill="none" stroke="{dark(face, 0.25)}" '
             f'stroke-width="{_f(0.1 * r)}" stroke-linecap="round" stroke-opacity="0.85"/>')
    # muzzle
    mz = (f"M{P((hx - 0.5 * r, hy + 0.22 * r))} C{P((hx - 0.55 * r, hy + 0.0 * r))} {P((hx - 0.2 * r, hy + 0.02 * r))} "
          f"{P((hx, hy + 0.08 * r))} C{P((hx + 0.2 * r, hy + 0.02 * r))} {P((hx + 0.55 * r, hy + 0.0 * r))} {P((hx + 0.5 * r, hy + 0.22 * r))} "
          f"C{P((hx + 0.62 * r, hy + 0.62 * r))} {P((hx + 0.3 * r, hy + 0.92 * r))} {P((hx, hy + 0.92 * r))} "
          f"C{P((hx - 0.3 * r, hy + 0.92 * r))} {P((hx - 0.62 * r, hy + 0.62 * r))} {P((hx - 0.5 * r, hy + 0.22 * r))} Z")
    s.append(f'<path d="{mz}" fill="url(#{c.gid("mz")})" stroke="{ol}" stroke-width="{sw}"/>')
    for sx in (-1, 1):
        s.append(f'<ellipse cx="{_f(hx + sx * 0.09 * r)}" cy="{_f(hy + 0.3 * r)}" rx="{_f(0.055 * r)}" ry="{_f(0.035 * r)}" fill="#2A1008"/>')
    s.append(f'<path d="M{P((hx - 0.3 * r, hy + 0.58 * r))} Q{P((hx, hy + 0.72 * r))} {P((hx + 0.3 * r, hy + 0.58 * r))}" '
             f'fill="none" stroke="#3A140C" stroke-width="{sw}" stroke-linecap="round"/>')
    s.append(f'<path d="M{P((hx - 0.08 * r, hy + 0.12 * r))} Q{P((hx, hy + 0.22 * r))} {P((hx + 0.08 * r, hy + 0.12 * r))}" '
             f'fill="none" stroke="{ol}" stroke-opacity="0.5" stroke-width="{_f(0.02 * r)}"/>')
    beard = _get(c.spec, "beard", "style", default="none")
    if beard and beard != "none":
        bc = _get(c.spec, "beard", "color", default="#E8E6E0")
        s.append(f'<path d="M{P((hx - 0.22 * r, hy + 0.85 * r))} Q{P((hx, hy + 1.25 * r))} {P((hx + 0.22 * r, hy + 0.85 * r))} Z" '
                 f'fill="{bc}" stroke="{dark(bc, 0.3)}" stroke-width="{_f(0.02 * r)}"/>')
    return "", g("".join(s), "x-monkey_face")


# ----------------------------------------------------------------------------- registry

# name -> (fn, z) ; z orders the layers inside behind/front (low first)
EXTRAS = {
    "sun_rays": (_sun_rays, 0),
    "flames": (_flames, 1),
    "halo": (_halo, 2),
    "wings": (_wings, 3),
    "cobra_hoods_5": (lambda c: _cobra_hoods(c, 5), 4),
    "cobra_hoods_7": (lambda c: _cobra_hoods(c, 7), 4),
    "river_waves": (_river_waves, 5),
    "tail": (_tail, 6),
    "quiver": (_quiver, 7),
    "extra_arms_4": (_extra_arms_4, 8),
    "lotus_seat": (_lotus_seat, 9),
    "ash_body": (_ash_body, 10),
    "tattoos": (_tattoos, 11),
    "elephant_head": (_elephant_head, 12),
    "monkey_face": (_monkey_face, 13),
    "fangs": (_fangs, 14),
    "tusks": (_tusks, 15),
    "third_eye": (_third_eye, 16),
    "blindfold": (_blindfold, 17),
    "horns": (_horns, 18),
    "crescent_moon": (_crescent_moon, 19),
    "shield": (_shield, 20),
    "water_pot": (_water_pot, 21),
    "rosary": (_rosary, 22),
}

KNOWN_EXTRAS = sorted(EXTRAS)


def special_layers(spec: dict, view: str, a: dict, uid: str):
    """Return (behind_svg, front_svg) for every value in spec["extras"]."""
    view = view if view in ("front", "side", "back") else "front"
    extras = [x for x in (spec.get("extras") or []) if x in EXTRAS]
    extras = list(dict.fromkeys(extras))
    extras.sort(key=lambda x: EXTRAS[x][1])
    behind, front = [], []
    # lotus seat and river waves sit at the very back of the front layer (under hands/props)
    for x in extras:
        fn, _ = EXTRAS[x]
        try:
            b, f = fn(Ctx(spec, view, a, uid, x))
        except Exception as exc:  # never break a sheet because of one extra
            b, f = "", f"<!-- extra {x} failed: {exc!r} -->"
        if b:
            behind.append(b)
        if f:
            front.append(f)
    return "".join(behind), "".join(front)
