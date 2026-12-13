"""Prop renderer for the cast and props concept sheets (v1).

API
    render_prop(spec: dict, view: str, uid: str = "p") -> (svg_fragment, (minx, miny, maxx, maxy))

    view "main": hero view (side profile for weapons, side for chariots, face for discus/shield/crown/garland).
    view "alt":  second view (top view, edge/3-4 view, or a true-scale circular detail crop of grip/head/emblem).
    view "held": the prop as gripped in a hand, grip point at (0,0), main axis pointing up (negative y).
                 Returns (None, None) for props that are not hand-held (chariot, banner standard, quiver, crown, garland).

Units are centimetres at true scale (spec["length_m"], else a typical length per type). Gradient and clip ids are
prefixed with uid; <defs> are included inline in the fragment. All art is original and code-drawn: painted concept-art
finish, warm gold key light from upper left, cool shadow side.
"""
import math
import re

HEXRE = re.compile(r"^#[0-9A-Fa-f]{6}$")
OUT = "#2A1D15"          # warm dark outline
SHADOW = "#46557A"       # cool shadow tint
LIGHT = "#FFF4D6"        # warm key light
SPEC = "#FFFDF3"         # specular

TYPES = ("bow longbow arrow quiver mace sword spear trident axe discus conch chariot banner umbrella flute crown vessel "
         "kamandalu garland shield plough noose staff vajra lotus dice rosary pot lamp fan jewel book chain club").split()
ORN = set("none band rings filigree gems lotus serpent sun palm ape peacock elephant flag".split())
EMB = set("ape palm elephant serpent peacock bull lion boar sun garuda star plough flag".split())

DEF_LEN = {  # metres
    "bow": 1.55, "longbow": 1.9, "arrow": 0.9, "quiver": 0.75, "mace": 1.1, "sword": 0.95, "spear": 2.2, "trident": 1.9,
    "axe": 1.05, "discus": 0.32, "conch": 0.3, "chariot": 6.8, "banner": 4.5, "umbrella": 2.0, "flute": 0.5,
    "crown": 0.3, "vessel": 0.3, "kamandalu": 0.32, "garland": 1.0, "shield": 0.8, "plough": 1.8, "noose": 1.5,
    "staff": 1.7, "vajra": 0.45, "lotus": 0.5, "dice": 0.07, "rosary": 0.6, "pot": 0.4, "lamp": 0.25, "fan": 0.6,
    "jewel": 0.06, "book": 0.4, "chain": 1.0, "club": 1.0,
}
DEF_COL = {"body": "#8A5A33", "metal": "#D9A21B", "accent": "#B8322A", "wood": "#7A4A28", "cloth": "#C8452F",
           "horses": "#F2EFE6"}
TYPE_BODY = {
    "conch": "#F1ECE0", "vessel": "#B8643A", "kamandalu": "#6A4426", "lotus": "#E995AA", "rosary": "#6E3B22",
    "pot": "#A9592F", "fan": "#F3EFE6", "flute": "#C9A25B", "noose": "#B99A62", "jewel": "#C42D3A", "book": "#E3D2A6",
    "garland": "#F0A21E", "discus": "#D9A21B", "crown": "#D9A21B", "vajra": "#D9A21B", "sword": "#C9CDD2",
    "spear": "#7A4A28", "trident": "#8C8F96", "axe": "#7A4A28", "chain": "#8E9096", "mace": "#C9A23A",
    "shield": "#7A3B22", "dice": "#EDE3CC", "lamp": "#C9962F", "umbrella": "#F2EEE4", "banner": "#C8452F",
    "quiver": "#7A4A2A", "arrow": "#B79968", "plough": "#8B5A2E", "staff": "#8B5A2E", "club": "#6B4226",
    "bow": "#5E3A22", "longbow": "#7B5530", "chariot": "#8B5A2E",
}


# ===================================================================================================================
# colour + svg helpers
# ===================================================================================================================
def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(c):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(v)))) for v in c)


def mix(a, b, t):
    ra, rb = _rgb(a), _rgb(b)
    return _hex([ra[i] + (rb[i] - ra[i]) * t for i in range(3)])


def lt(c, t):
    return mix(c, LIGHT, t)


def dk(c, t):
    return mix(c, "#1C1620", t)


def cl(c, t):
    return mix(c, SHADOW, t)


def shade(c, t=0.35):
    return cl(dk(c, t), t * 0.8)


def lum(c):
    r, g, b = _rgb(c)
    return (0.3 * r + 0.59 * g + 0.11 * b) / 255


def n2(v):
    return ("%.2f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def pth(pts, close=True):
    d = "M" + " L".join("%.2f,%.2f" % (x, y) for x, y in pts)
    return d + ("Z" if close else "")


def smooth(pts, closed=False):
    n = len(pts)
    if n < 3:
        return pth(pts, closed)
    d = "M%.2f,%.2f" % pts[0]
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if (closed or i > 0) else pts[0]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (closed or i + 2 < n) else pts[-1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += " C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (c1 + c2 + p2)
    return d + ("Z" if closed else "")


def el(tag, **a):
    s = " ".join('%s="%s"' % (k.rstrip("_").replace("_", "-"), n2(v)) for k, v in a.items() if v is not None)
    return "<%s %s/>" % (tag, s)


def P_(d, fill="none", stroke=None, sw=None, op=None, extra=""):
    s = '<path d="%s" fill="%s"' % (d, fill)
    if stroke:
        s += ' stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round"' % (stroke, n2(float(sw)))
    if op is not None:
        s += ' opacity="%s"' % n2(float(op))
    return s + extra + "/>"


def circ(cx, cy, r, fill="none", stroke=None, sw=None, op=None, extra=""):
    s = '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"' % (cx, cy, max(r, 0.01), fill)
    if stroke:
        s += ' stroke="%s" stroke-width="%s"' % (stroke, n2(float(sw)))
    if op is not None:
        s += ' opacity="%s"' % n2(float(op))
    return s + extra + "/>"


def ell(cx, cy, rx, ry, fill="none", stroke=None, sw=None, op=None, rot=0, extra=""):
    s = '<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f" fill="%s"' % (cx, cy, max(rx, .01), max(ry, .01), fill)
    if stroke:
        s += ' stroke="%s" stroke-width="%s"' % (stroke, n2(float(sw)))
    if op is not None:
        s += ' opacity="%s"' % n2(float(op))
    if rot:
        s += ' transform="rotate(%.1f %.2f %.2f)"' % (rot, cx, cy)
    return s + extra + "/>"


def line(x1, y1, x2, y2, stroke, sw, op=None, cap="round"):
    s = '<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%s" stroke-linecap="%s"' % (
        x1, y1, x2, y2, stroke, n2(float(sw)), cap)
    if op is not None:
        s += ' opacity="%s"' % n2(float(op))
    return s + "/>"


class BB:
    def __init__(self):
        self.b = [1e9, 1e9, -1e9, -1e9]

    def add(self, x, y, r=0.0):
        b = self.b
        b[0] = min(b[0], x - r); b[1] = min(b[1], y - r); b[2] = max(b[2], x + r); b[3] = max(b[3], y + r)
        return self

    def pts(self, pts, r=0.0):
        for x, y in pts:
            self.add(x, y, r)
        return self

    def box(self, x0, y0, x1, y1):
        self.add(x0, y0); self.add(x1, y1)
        return self

    def get(self, pad=0.0):
        b = self.b
        if b[0] > b[2]:
            return (-1.0, -1.0, 1.0, 1.0)
        return (b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad)


class Ctx:
    def __init__(self, uid, L):
        self.uid = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid or "p")) or "p"
        if not re.match(r"[A-Za-z_]", self.uid):
            self.uid = "p" + self.uid
        self.n = 0
        self.defs = []
        self.cache = {}
        self.L = L
        self.lw = max(0.08, L * 0.0042)

    def _id(self, k="g"):
        self.n += 1
        return "%s_%s%d" % (self.uid, k, self.n)

    def lin(self, stops, x1=0, y1=0, x2=1, y2=0, user=False, key=None):
        if key and key in self.cache:
            return self.cache[key]
        i = self._id()
        u = ' gradientUnits="userSpaceOnUse"' if user else ""
        st = "".join('<stop offset="%s" stop-color="%s"%s/>' % (n2(float(o)), c, (' stop-opacity="%s"' % n2(float(s[0]))) if s else "")
                     for o, c, *s in stops)
        self.defs.append('<linearGradient id="%s" x1="%s" y1="%s" x2="%s" y2="%s"%s>%s</linearGradient>' % (
            i, n2(float(x1)), n2(float(y1)), n2(float(x2)), n2(float(y2)), u, st))
        r = "url(#%s)" % i
        if key:
            self.cache[key] = r
        return r

    def rad(self, stops, cx=.38, cy=.32, r=.75, fx=None, fy=None, user=False, key=None):
        if key and key in self.cache:
            return self.cache[key]
        i = self._id()
        u = ' gradientUnits="userSpaceOnUse"' if user else ""
        st = "".join('<stop offset="%s" stop-color="%s"%s/>' % (n2(float(o)), c, (' stop-opacity="%s"' % n2(float(s[0]))) if s else "")
                     for o, c, *s in stops)
        f = ' fx="%s" fy="%s"' % (n2(float(fx)), n2(float(fy))) if fx is not None else ""
        self.defs.append('<radialGradient id="%s" cx="%s" cy="%s" r="%s"%s%s>%s</radialGradient>' % (
            i, n2(float(cx)), n2(float(cy)), n2(float(r)), f, u, st))
        res = "url(#%s)" % i
        if key:
            self.cache[key] = res
        return res

    def clip(self, inner):
        i = self._id("c")
        self.defs.append('<clipPath id="%s">%s</clipPath>' % (i, inner))
        return "url(#%s)" % i

    # material gradients ---------------------------------------------------------------------------------------
    def _ax(self, axis):
        return {"x": (0, 0, 1, 0), "y": (0, 0, 0, 1), "d": (0, 0, 1, 1), "-x": (1, 0, 0, 0)}.get(axis, (0, 0, 1, 0))

    def metal(self, c, axis="x"):
        st = [(0, cl(dk(c, .12), .25)), (.1, lt(c, .3)), (.2, lt(c, .72)), (.25, SPEC), (.3, lt(c, .42)),
              (.52, c), (.78, cl(dk(c, .42), .35)), (.92, cl(dk(c, .5), .3)), (1, cl(dk(c, .22), .2))]
        return self.lin(st, *self._ax(axis), key=("metal", c, axis))

    def ball(self, c):
        st = [(0, SPEC), (.1, lt(c, .65)), (.32, lt(c, .15)), (.62, c), (.88, cl(dk(c, .45), .35)), (1, cl(dk(c, .2), .25))]
        return self.rad(st, .42, .38, .7, .3, .25, key=("ball", c))

    def soft(self, c, axis="x"):
        st = [(0, lt(c, .32)), (.3, lt(c, .14)), (.65, c), (1, cl(dk(c, .3), .32))]
        return self.lin(st, *self._ax(axis), key=("soft", c, axis))

    def wood(self, c, axis="x"):
        st = [(0, lt(c, .12)), (.22, lt(c, .3)), (.5, c), (.85, cl(dk(c, .32), .25)), (1, dk(c, .22))]
        return self.lin(st, *self._ax(axis), key=("wood", c, axis))

    def softball(self, c):
        st = [(0, lt(c, .55)), (.35, lt(c, .18)), (.75, c), (1, cl(dk(c, .32), .32))]
        return self.rad(st, .4, .35, .75, .32, .28, key=("softball", c))

    def wrap(self, body):
        d = "".join(self.defs)
        return ("<g><defs>%s</defs>%s</g>" % (d, body)) if d else "<g>%s</g>" % body


# ===================================================================================================================
# primitives: figure (two-pass outlined silhouettes), emblems, gems, filigree, bands, medallions
# ===================================================================================================================
def figure(prims, fill, ow, dark, light, outline=OUT):
    o, b, post = [], [], []

    def cc(c):
        return fill if c is None else (dark if c == "D" else (light if c == "L" else c))

    for p in prims:
        k = p[0]
        if k == "e":
            cx, cy, rx, ry, rot = p[1:6]
            c = p[6] if len(p) > 6 else None
            o.append(ell(cx, cy, rx, ry, outline, outline, 2 * ow, rot=rot))
            b.append(ell(cx, cy, rx, ry, cc(c), rot=rot))
        elif k == "l":
            pts, w = p[1], p[2]
            c = p[3] if len(p) > 3 else None
            d = smooth(pts)
            o.append(P_(d, "none", outline, w + 2 * ow))
            b.append(P_(d, "none", cc(c), w))
        elif k in ("p", "s"):
            pts = p[1]
            c = p[2] if len(p) > 2 else None
            d = pth(pts) if k == "p" else smooth(pts, True)
            o.append(P_(d, outline, outline, 2 * ow))
            b.append(P_(d, cc(c)))
        elif k == "raw":
            post.append(p[1])
    return "".join(o) + "".join(b) + "".join(post)


def _limb(a, b, w, c=None):
    return ("l", [a, b], w) + ((c,) if c else ())


def _legs(xs, top, bot, w, c=None, bend=0):
    return [("l", [(x, top), (x + bend, (top + bot) / 2), (x, bot)], w) + ((c,) if c else ()) for x in xs]


def emblem_prims(kind):
    """Primitives in a -50..50 box, facing right. None for kinds that are drawn specially."""
    if kind == "ape":
        return [
            ("l", [(-12, 16), (-32, 20), (-44, 6), (-42, -12), (-32, -22), (-24, -16)], 5),
            ("l", [(-6, 20), (-20, 30), (-30, 40)], 8, "D"), ("l", [(-30, 40), (-22, 44)], 5, "D"),
            ("l", [(2, 22), (12, 33), (6, 45)], 8), ("l", [(6, 45), (15, 46)], 5),
            ("e", 0, 6, 13, 20, -25),
            ("l", [(4, -4), (17, 6), (27, 3)], 6, "D"),
            ("e", 12, -20, 10, 10, 0),
            ("e", 20, -15, 7, 5.5, 15, "L"),
            ("e", 5, -21, 3, 4, 0, "D"),
            ("l", [(8, -6), (22, -20), (30, -32)], 6),
            ("l", [(29, -31), (39, -46)], 3, "D"), ("e", 42, -50, 7, 8, 35), ("e", 45, -58, 2, 2, 0),
            ("p", [(6, -28), (8, -36), (11, -30), (14, -37), (17, -30), (19, -36), (20, -28)]),
            ("e", 15, -22, 1.5, 1.5, 0, OUT),
        ]
    if kind == "palm":
        pr = [("l", [(2, 50), (1, 20), (-1, -10)], 8)]
        crown = (-1, -12)
        for a in (-172, -142, -114, -90, -66, -38, -8):
            r = math.radians(a)
            pe = (crown[0] + 13 * math.cos(r), crown[1] + 13 * math.sin(r))
            pr.append(("l", [crown, pe], 2.5))
            fan = [pe]
            for j, da in enumerate(range(-36, 37, 8)):
                rr = 22 if j % 2 == 0 else 17
                fan.append((pe[0] + rr * math.cos(r + math.radians(da)), pe[1] + rr * math.sin(r + math.radians(da))))
            pr.append(("p", fan))
        pr += [("e", -6, -8, 4, 4, 0, "D"), ("e", 4, -7, 4, 4, 0, "D"), ("e", -1, -3, 4, 4, 0, "D")]
        rings = "".join(line(-3, y, 5, y + 1, OUT, 0.8, .55) for y in range(0, 48, 7))
        pr.append(("raw", rings))
        return pr
    if kind == "elephant":
        return [
            ("p", [(-28, 8), (-17, 8), (-18, 44), (-28, 44)], "D"), ("p", [(14, 8), (25, 8), (24, 44), (14, 44)], "D"),
            ("l", [(-34, -4), (-40, 10), (-39, 18)], 2),
            ("e", -6, 0, 30, 20, 0),
            ("p", [(-16, 10), (-5, 10), (-6, 46), (-16, 46)]), ("p", [(2, 10), (13, 10), (12, 46), (2, 46)]),
            ("e", 24, -10, 15, 16, 0),
            ("l", [(34, -2), (41, 12), (38, 28), (45, 36)], 8),
            ("e", 17, -6, 9, 13, -10, "D"),
            ("l", [(32, 6), (40, 11), (47, 7)], 3, "#F5F0E0"),
            ("p", [(-24, -18), (8, -19), (10, 6), (-22, 8)], "L"),
            ("e", 28, -14, 1.6, 1.6, 0, OUT),
        ]
    if kind == "serpent":
        return [
            ("l", [(-34, 42), (-42, 30), (-28, 24), (2, 30), (22, 22), (16, 8), (0, 2), (-5, -10), (4, -20)], 7),
            ("e", 6, -28, 12, 15, 0),
            ("e", 6, -41, 5.5, 6, 0, "L"),
            ("raw", circ(2, -28, 2.2, OUT) + circ(10, -28, 2.2, OUT) + P_("M1,-22 Q6,-17 11,-22", "none", OUT, 1)),
            ("raw", P_("M6,-47 L6,-51 M6,-51 L4,-54 M6,-51 L8,-54", "none", "#B23A2A", 1)),
        ]
    if kind == "peacock":
        fan = [(-2, 8)]
        for a in range(120, 241, 10):
            r = math.radians(a)
            fan.append((-2 + 46 * math.cos(r), 8 + 40 * math.sin(r)))
        eyes = "".join(ell(-2 + 40 * math.cos(math.radians(a)), 8 + 34 * math.sin(math.radians(a)), 3.4, 2.8, "#1F5E5C")
                       + circ(-2 + 40 * math.cos(math.radians(a)), 8 + 34 * math.sin(math.radians(a)), 1.4, "#2C3E8F")
                       for a in range(130, 236, 15))
        return [
            ("p", fan, "D"), ("raw", eyes),
            ("l", [(2, 18), (0, 34)], 2.5), ("l", [(8, 18), (10, 34)], 2.5),
            ("e", 4, 10, 14, 10, -15),
            ("l", [(12, 4), (18, -10), (16, -22)], 6),
            ("e", 18, -26, 5, 4.5, 0),
            ("p", [(22, -27), (30, -25), (22, -23)], "D"),
            ("l", [(16, -30), (13, -40)], 1.2), ("l", [(18, -30), (18, -41)], 1.2), ("l", [(20, -30), (23, -40)], 1.2),
            ("e", 13, -41, 1.6, 1.6, 0), ("e", 18, -42, 1.6, 1.6, 0), ("e", 23, -41, 1.6, 1.6, 0),
            ("e", 19, -27, 1.1, 1.1, 0, OUT),
        ]
    if kind == "bull":
        return [
            ("p", [(-28, 10), (-19, 10), (-20, 42), (-28, 42)], "D"), ("p", [(14, 10), (23, 10), (22, 42), (14, 42)], "D"),
            ("l", [(-33, -2), (-37, 18), (-34, 30)], 2),
            ("e", -4, 2, 30, 16, 0),
            ("e", 12, -12, 10, 8, 0),
            ("p", [(-16, 10), (-7, 10), (-8, 44), (-16, 44)]), ("p", [(4, 10), (13, 10), (12, 44), (4, 44)]),
            ("e", 22, 10, 6, 9, 0, "D"),
            ("e", 31, -4, 8, 12, 25),
            ("l", [(27, -13), (24, -24), (30, -30)], 3, "L"), ("l", [(31, -12), (33, -22), (39, -26)], 3, "L"),
            ("e", 25, -8, 3, 2, 0, "D"),
            ("e", 32, -6, 1.5, 1.5, 0, OUT),
        ]
    if kind == "lion":
        spikes = []
        for i in range(14):
            a = math.radians(-180 + i * 360 / 14)
            spikes += [(22 + 19 * math.cos(a), -10 + 20 * math.sin(a)),
                       (22 + 14 * math.cos(a + .22), -10 + 15 * math.sin(a + .22))]
        return [
            ("p", [(-30, 8), (-21, 8), (-22, 42), (-30, 42)], "D"), ("p", [(12, 8), (21, 8), (20, 42), (12, 42)], "D"),
            ("l", [(-34, 2), (-46, -8), (-42, -22)], 3), ("e", -42, -25, 4, 5, 0, "D"),
            ("e", -6, 6, 28, 14, 0),
            ("p", [(-20, 8), (-11, 8), (-12, 44), (-20, 44)]), ("p", [(2, 8), (11, 8), (10, 44), (2, 44)]),
            ("p", spikes, "D"),
            ("e", 27, -9, 10, 10, 0),
            ("e", 35, -5, 5, 4, 0, "L"),
            ("e", 29, -13, 1.6, 1.6, 0, OUT),
        ]
    if kind == "boar":
        return [
            ("p", [(-26, 14), (-18, 14), (-19, 40), (-26, 40)], "D"), ("p", [(10, 14), (18, 14), (17, 40), (10, 40)], "D"),
            ("l", [(-32, 4), (-38, 12)], 2),
            ("e", -2, 8, 30, 17, 0),
            ("p", [(-14, 18), (-6, 18), (-7, 42), (-14, 42)]), ("p", [(2, 18), (9, 18), (8, 42), (2, 42)]),
            ("p", [(18, -6), (44, 6), (46, 14), (22, 22)]),
            ("e", 44, 10, 3, 5, 0, "D"),
            ("l", [(32, 14), (38, 8), (36, 2)], 2.5, "#F5F0E0"),
            ("p", [(20, -8), (24, -18), (28, -6)], "D"),
            ("l", [(-26, -8), (-4, -11), (16, -6)], 3, "D"),
            ("e", 28, 2, 1.5, 1.5, 0, OUT),
        ]
    if kind == "sun":
        pr = []
        for i in range(16):
            a = math.radians(i * 22.5)
            R = 46 if i % 2 == 0 else 35
            pr.append(("p", [(22 * math.cos(a - .14), 22 * math.sin(a - .14)), (R * math.cos(a), R * math.sin(a)),
                             (22 * math.cos(a + .14), 22 * math.sin(a + .14))], None if i % 2 == 0 else "D"))
        pr += [("e", 0, 0, 23, 23, 0), ("e", 0, 0, 15, 15, 0, "L")]
        return pr
    if kind == "star":
        pts = []
        for i in range(16):
            a = math.radians(-90 + i * 22.5)
            R = 46 if i % 2 == 0 else 19
            pts.append((R * math.cos(a), R * math.sin(a)))
        return [("p", pts), ("e", 0, 0, 10, 10, 0, "L")]
    if kind == "garuda":
        rw = [(6, -4), (30, -22), (48, -36), (45, -24), (50, -16), (42, -12), (46, -4), (36, -2), (40, 6), (24, 6), (8, 12)]
        lw = [(-x, y) for x, y in rw]
        return [
            ("p", rw, "D"), ("p", lw, "D"),
            ("p", [(-7, 20), (0, 44), (7, 20)]),
            ("l", [(-4, 22), (-9, 34)], 3), ("l", [(4, 22), (9, 34)], 3),
            ("e", 0, 6, 9, 17, 0),
            ("e", 0, -16, 7, 8, 0),
            ("p", [(3, -17), (11, -12), (3, -10)], "L"),
            ("p", [(-6, -22), (-4, -31), (-1, -25), (2, -32), (5, -25), (7, -22)]),
            ("e", 2, -18, 1.4, 1.4, 0, OUT),
        ]
    if kind == "plough":
        return [
            ("l", [(-40, -30), (-10, 0), (32, 20)], 5),
            ("l", [(-40, -30), (-47, -42)], 4),
            ("l", [(-6, -4), (8, 26)], 4),
            ("p", [(4, 22), (30, 34), (8, 32)], "L"),
            ("l", [(22, 14), (40, 4)], 3, "D"),
        ]
    if kind == "flag":
        return [
            ("l", [(-22, 47), (-22, -44)], 4, "D"),
            ("s", [(-22, -42), (6, -47), (34, -38), (22, -26), (36, -12), (8, -9), (-22, -12)]),
            ("e", -22, -46, 3, 3, 0),
        ]
    if kind == "lotus":
        pr = []
        for ang, c in ((-150, "D"), (-30, "D"), (-125, None), (-55, None), (-105, "L"), (-75, "L"), (-90, None)):
            r = math.radians(ang)
            pr.append(("e", 22 * math.cos(r), 22 + 22 * math.sin(r), 8, 21, ang + 90, c))
        pr.append(("e", 0, 20, 14, 5, 0, "D"))
        return pr
    return None


def emblem(ctx, kind, cx, cy, size, col, ow=1.7):
    """Emblem silhouette centred at (cx, cy), `size` = box size in cm."""
    if not kind or kind in ("none", "band", "rings"):
        return ""
    s = size / 100.0
    if kind == "gems":
        return '<g transform="translate(%.2f %.2f) scale(%.4f)">%s%s</g>' % (
            cx, cy, s, gem(ctx, 0, 0, 24, "#C42D3A"),
            "".join(gem(ctx, 36 * math.cos(math.radians(a)), 36 * math.sin(math.radians(a)), 9,
                        "#2E8A5E" if i % 2 else "#2E5FA8") for i, a in enumerate(range(0, 360, 45))))
    if kind == "filigree":
        body = "".join(curl(28 * math.cos(math.radians(a)), 28 * math.sin(math.radians(a)), 14, a + 90, col, 3.2)
                       for a in range(0, 360, 45))
        body += circ(0, 0, 10, ctx.ball(col), OUT, 2)
        return '<g transform="translate(%.2f %.2f) scale(%.4f)">%s</g>' % (cx, cy, s, body)
    pr = emblem_prims(kind)
    if pr is None:
        return ""
    g = ctx.lin([(0, lt(col, .55)), (.45, col), (1, dk(col, .3))], -40, -48, 40, 48, user=True, key=("emb", col))
    body = figure(pr, g, ow, dk(col, .28), lt(col, .5))
    return '<g transform="translate(%.2f %.2f) scale(%.4f)">%s</g>' % (cx, cy, s, body)


def gem(ctx, cx, cy, r, col, lw=None):
    lw = lw if lw is not None else r * 0.08
    outer = [(cx + r * math.cos(math.radians(22.5 + 45 * i)), cy + r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    inner = [(cx + r * .55 * math.cos(math.radians(22.5 + 45 * i)), cy + r * .55 * math.sin(math.radians(22.5 + 45 * i)))
             for i in range(8)]
    s = [P_(pth(outer), dk(col, .3), OUT, lw)]
    for i in range(8):
        j = (i + 1) % 8
        a = math.radians(22.5 + 45 * i + 22.5)
        b = -(math.cos(a) * -0.707 + math.sin(a) * -0.707)
        b = -b
        c = lt(col, .55 * b) if b > 0 else cl(dk(col, -.5 * b), -.25 * b)
        s.append(P_(pth([outer[i], outer[j], inner[j], inner[i]]), c))
    s.append(P_(pth(inner), lt(col, .22)))
    s.append(P_(pth([inner[4], inner[5], (cx, cy), inner[3]]), SPEC, op=.55))
    s.append(P_(pth(outer), "none", OUT, lw))
    s.append(circ(cx - r * .32, cy - r * .36, r * .12, "#FFFFFF", op=.95))
    return "".join(s)


def curl(x, y, s, rot, col, w):
    """Small filigree spiral scroll."""
    pts = []
    for i in range(22):
        th = i / 21 * 2.1 * math.pi
        r = s * (1 - th / (2.5 * math.pi)) * 0.5
        pts.append((r * math.cos(th), r * math.sin(th)))
    pts = [(-s * .5, s * .45)] + [(px, py) for px, py in reversed(pts)]
    d = smooth(pts)
    return ('<g transform="translate(%.2f %.2f) rotate(%.1f)">' % (x, y, rot) +
            P_(d, "none", dk(col, .55), w * 1.9, .55) + P_(d, "none", lt(col, .35), w) + "</g>")


def curls_along(pts, size, col, w, every=None):
    """Alternating filigree curls along a polyline."""
    every = every or size * 1.4
    out = []
    acc = 0
    k = 0
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg == 0:
            continue
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        t = every - acc
        while t <= seg:
            f = t / seg
            out.append(curl(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, size, ang + (0 if k % 2 else 180), col, w))
            k += 1
            t += every
        acc = (acc + seg) % every
    return "".join(out)


def band(ctx, x, y, hw, t, ang, metal):
    return ('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%.2f" fill="%s" stroke="%s" stroke-width="%s" '
            'transform="translate(%.2f %.2f) rotate(%.1f)"/>' % (-hw, -t / 2, 2 * hw, t, t * .3, ctx.metal(metal), OUT,
                                                                  n2(ctx.lw * .6), x, y, ang))


def medallion(ctx, x, y, r, kind, P):
    m = P["metal"]
    s = circ(x, y, r, ctx.ball(m), OUT, ctx.lw * .7)
    s += circ(x, y, r * .78, dk(P["accent"], .25), dk(m, .4), r * .06)
    if kind == "gems":
        s += gem(ctx, x, y, r * .62, P["accent"] if P["accent"] != "#B8322A" else "#C42D3A")
    else:
        s += emblem(ctx, kind, x, y, r * 1.45, lt(m, .15), ow=2.2)
    s += circ(x - r * .45, y - r * .5, r * .12, SPEC, op=.8)
    return s


def ornament(ctx, P, primary=None, bands=(), paths=(), scale=1.0, always_bands=False):
    """Apply P['ornament'] to anchor points.
    primary: (x, y, r) medallion spot; bands: [(x, y, hw, ang)]; paths: polylines for filigree/rings."""
    kind = P["ornament"]
    m = P["metal"]
    out = []
    if kind == "none" and not always_bands:
        return ""
    if kind in ("band", "none") or always_bands:
        for (x, y, hw, ang) in bands:
            out.append(band(ctx, x, y, hw, hw * .55, ang, m))
    if kind == "rings":
        for (x, y, hw, ang) in bands:
            for k in (-1, 0, 1):
                dx = -math.sin(math.radians(ang)) * hw * .45 * k
                dy = math.cos(math.radians(ang)) * hw * .45 * k
                out.append(band(ctx, x + dx, y + dy, hw * 1.02, hw * .2, ang, m))
    elif kind == "filigree":
        for (x, y, hw, ang) in bands:
            out.append(band(ctx, x, y, hw, hw * .35, ang, m))
        for p in paths:
            out.append(curls_along(p, ctx.L * .012 * scale, m, ctx.L * .0016 * scale))
        if primary:
            x, y, r = primary
            out.append(emblem(ctx, "filigree", x, y, r * 2, m, 3))
    elif kind == "gems":
        for (x, y, hw, ang) in bands:
            out.append(band(ctx, x, y, hw, hw * .45, ang, m))
            out.append(gem(ctx, x, y, hw * .32, "#2E8A5E"))
        if primary:
            x, y, r = primary
            out.append(circ(x, y, r * 1.05, ctx.ball(m), OUT, ctx.lw * .6))
            out.append(gem(ctx, x, y, r * .85, P["accent"] if P["accent"] != "#B8322A" else "#C42D3A"))
    elif kind not in ("band", "none"):
        for (x, y, hw, ang) in bands:
            out.append(band(ctx, x, y, hw, hw * .4, ang, m))
        if primary:
            x, y, r = primary
            out.append(medallion(ctx, x, y, r, kind, P))
    return "".join(out)


def crop(ctx, svg, cx, cy, r):
    cid = ctx.clip(circ(cx, cy, r, "#000"))
    s = circ(cx, cy, r, "#E6D9BE", op=.5)
    s += '<g clip-path="%s">%s</g>' % (cid, svg)
    s += circ(cx, cy, r, "none", OUT, r * .012, .55)
    return s, (cx - r, cy - r, cx + r, cy + r)


def soft_glow(cx, cy, r, col, layers=6, op=.12):
    return "".join(circ(cx, cy, r * (1 - i / layers * .8), col, op=op) for i in range(layers))


def ribbon(C, widths):
    left, right = [], []
    n = len(C)
    norms = []
    for i in range(n):
        p0 = C[max(i - 1, 0)]
        p1 = C[min(i + 1, n - 1)]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        h = math.hypot(dx, dy) or 1
        nx, ny = -dy / h, dx / h
        norms.append((nx, ny))
        w = widths[i] / 2
        left.append((C[i][0] + nx * w, C[i][1] + ny * w))
        right.append((C[i][0] - nx * w, C[i][1] - ny * w))
    return left, right, norms


def grain(x0, y0, x1, y1, col, n, lw, seed=1, vertical=True):
    """Subtle wood-grain strokes inside a box."""
    out = []
    rnd = seed
    for i in range(n):
        rnd = (rnd * 1103515245 + 12345) % 2147483648
        f = (i + .5) / n + ((rnd % 100) / 100 - .5) * .3 / n
        if vertical:
            x = x0 + (x1 - x0) * f
            wob = (x1 - x0) * .06
            out.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f" % (x, y0, x + wob, (y0 + y1) / 2, x, y1), "none", col, lw, .28))
        else:
            y = y0 + (y1 - y0) * f
            wob = (y1 - y0) * .06
            out.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f" % (x0, y, (x0 + x1) / 2, y + wob, x1, y), "none", col, lw, .28))
    return "".join(out)


def shaft(ctx, x, y0, y1, w0, w1, col, kind="wood", grain_n=3):
    """Vertical tapered shaft from y0 (top) to y1 (bottom)."""
    pts = [(x - w0 / 2, y0), (x + w0 / 2, y0), (x + w1 / 2, y1), (x - w1 / 2, y1)]
    fill = ctx.wood(col) if kind == "wood" else (ctx.metal(col) if kind == "metal" else ctx.soft(col))
    s = P_(pth(pts), fill, OUT, ctx.lw)
    if kind == "wood" and grain_n:
        s += grain(x - min(w0, w1) * .3, y0, x + min(w0, w1) * .3, y1, dk(col, .5), grain_n, ctx.lw * .35)
    if kind != "metal":
        s += line(x - min(w0, w1) * .22, y0 + (y1 - y0) * .02, x - min(w0, w1) * .22, y1 - (y1 - y0) * .02, lt(col, .6),
                  min(w0, w1) * .12, .45)
    return s


def tassel(ctx, x, y, length, col, metal):
    s = []
    for i in range(7):
        a = -0.35 + i * .7 / 6
        s.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f" % (x, y, x + math.sin(a) * length * .4, y + length * .5,
                                                       x + math.sin(a) * length * .55, y + length),
                    "none", dk(col, .1 + .25 * (i % 2)), length * .07))
    s.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f" % (x - length * .05, y, x - length * .12, y + length * .5,
                                                   x - length * .1, y + length * .9), "none", lt(col, .4), length * .03, .7))
    s.append(circ(x, y, length * .1, ctx.ball(metal), OUT, ctx.lw * .5))
    return "".join(s)


def flame(ctx, x, y, h, core="#FFF3B0", mid="#FFB233", outer="#E0531F"):
    """Tear-drop flame with soft glow, base at (x, y)."""
    s = soft_glow(x, y - h * .45, h * .9, "#FFD36B", 6, .07)
    for c, k in ((outer, 1.0), (mid, .72), (core, .45)):
        w = h * .32 * k
        hh = h * k
        d = "M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f Z" % (
            x, y, x - w * 1.3, y - hh * .25, x - w * .2, y - hh * .7, x + w * .25, y - hh,
            x + w * .3, y - hh * .6, x + w * 1.3, y - hh * .3, x, y)
        s += P_(d, c, op=.95)
    return s


# ===================================================================================================================
# per-type renderers. Each: f(ctx, P, L, view) -> (svg_body, bbox) or (None, None)
# ===================================================================================================================
def r_bow(ctx, P, L, view, long=False):
    H = L * .485
    B = L * (.10 if long else .17)
    R = L * (0.0 if long else .13)
    tn = .965 if long else .84
    body = P["body"]

    def X(t):
        a = abs(t)
        x = -B * a ** 1.8
        if not long:
            x += B * .22 * math.exp(-(a / .16) ** 2)
            if a > .7:
                x += R * ((a - .7) / .3) ** 2.2
        if long and a > .92:
            x += L * .015 * ((a - .92) / .08) ** 2
        return x

    def W(t):
        a = abs(t)
        return L * (.0095 + .012 * math.exp(-(a / .085) ** 2) + .0095 * (1 - a))

    N = 140
    ts = [-1 + 2 * i / N for i in range(N + 1)]
    C = [(X(t), -t * H) for t in ts]
    Ws = [W(t) for t in ts]
    left, right, norms = ribbon(C, Ws)
    g = []
    bb = BB().pts(left).pts(right)
    poly = left + right[::-1]
    g.append(P_(smooth(poly, True), body, OUT, ctx.lw))
    # rounded shading: lit edge on -x side, shadow on +x side
    lit = [(C[i][0] - abs(norms[i][0]) * Ws[i] * .25, C[i][1]) for i in range(N + 1)]
    shd = [(C[i][0] + abs(norms[i][0]) * Ws[i] * .28, C[i][1]) for i in range(N + 1)]
    g.append(P_(smooth(shd), "none", cl(dk(body, .45), .4), L * .006, .55))
    g.append(P_(smooth(lit), "none", lt(body, .55), L * .0045, .6))
    g.append(P_(smooth([(C[i][0] - abs(norms[i][0]) * Ws[i] * .3, C[i][1]) for i in range(8, N - 7)]),
                "none", SPEC, L * .0014, .7))
    if lum(body) < .55:
        g.append(P_(smooth([(C[i][0] + Ws[i] * .08, C[i][1]) for i in range(4, N - 3)]), "none", lt(body, .35),
                    L * .0012, .35))
    # grip wrap
    gi = [i for i, t in enumerate(ts) if abs(t) <= .075]
    grip = [left[i] for i in gi] + [right[i] for i in gi[::-1]]
    acc = P["accent"]
    g.append(P_(pth(grip), ctx.soft(acc), OUT, ctx.lw * .8))
    for k in range(gi[0], gi[-1] - 1, 2):
        g.append(line(left[k][0], left[k][1], right[k + 2][0], right[k + 2][1], dk(acc, .45), L * .0016, .8))
    # structural bands at grip ends
    for t in (-.085, .085):
        i = int(round((t + 1) / 2 * N))
        nx, ny = norms[i]
        ang = math.degrees(math.atan2(ny, nx))
        g.append(band(ctx, C[i][0], C[i][1], Ws[i] * .62, L * .012, ang, P["metal"]))
    # tips: metal curl finials
    tips = []
    for i, sgn in ((N, -1), (0, 1)):
        x, y = C[i]
        tips.append(circ(x, y, L * .011, ctx.ball(P["metal"]), OUT, ctx.lw * .6))
        tips.append(P_("M%.2f,%.2f q%.2f,%.2f %.2f,%.2f" % (x, y, L * .02, sgn * L * .006, L * .014, sgn * L * .022),
                       "none", OUT, L * .008))
        tips.append(P_("M%.2f,%.2f q%.2f,%.2f %.2f,%.2f" % (x, y, L * .02, sgn * L * .006, L * .014, sgn * L * .022),
                       "none", lt(P["metal"], .2), L * .005))
        bb.add(x + L * .03, y + sgn * L * .03)
    # ornament anchors
    def at(t):
        i = int(round((t + 1) / 2 * N))
        nx, ny = norms[i]
        return C[i], Ws[i], math.degrees(math.atan2(ny, nx))

    (px, py), pw, _ = at(.17)
    bands = []
    for t in (-.62, -.36, .36, .62):
        (bx, by), bw, ang = at(t)
        bands.append((bx, by, bw * .62, ang))
    paths = [[C[i] for i in range(N + 1) if .2 < ts[i] < .72], [C[i] for i in range(N + 1) if -.72 < ts[i] < -.2]]
    g.append(ornament(ctx, P, (px, py, max(pw * .85, L * .02)), bands, paths))
    # string
    it, ib = int(round((tn + 1) / 2 * N)), int(round((-tn + 1) / 2 * N))
    sx_t = C[it][0] - Ws[it] * .5
    sx_b = C[ib][0] - Ws[ib] * .5
    sw = max(.12, L * .0022)
    g.insert(0, line(sx_t, C[it][1], sx_b, C[ib][1], "#E9DFC4", sw * 1.0))
    g.insert(0, line(sx_t + sw * .6, C[it][1], sx_b + sw * .6, C[ib][1], OUT, sw * 1.2, .55))
    g.append(circ(sx_t + Ws[it] * .3, C[it][1], Ws[it] * .45, "none", "#E9DFC4", sw * 1.2))
    g.append(circ(sx_b + Ws[ib] * .3, C[ib][1], Ws[ib] * .45, "none", "#E9DFC4", sw * 1.2))
    bb.add(sx_t, C[it][1]).add(sx_b, C[ib][1])
    g.extend(tips)
    svg = "".join(g)
    if view == "alt":
        return crop(ctx, svg, X(.06), -.07 * H, L * .15)
    return svg, bb.get(L * .01)


def r_arrow(ctx, P, L, view):
    top, bot = -.85 * L, .15 * L
    w = L * .012
    g = []
    wood = P["wood"] if P["wood"] != DEF_COL["wood"] else P["body"]
    g.append(shaft(ctx, 0, top + L * .1, bot, w, w, wood, grain_n=1))
    # fletching
    fc = P["cloth"] if P["cloth"] != DEF_COL["cloth"] else "#E6DCC6"
    fy0, fy1 = bot - L * .21, bot - L * .03
    for sgn in (-1, 1):
        d = "M0,%.2f L%.2f,%.2f Q%.2f,%.2f %.2f,%.2f L0,%.2f Z" % (
            fy0, sgn * L * .03, fy0 + L * .06, sgn * L * .045, (fy0 + fy1) / 2, sgn * L * .04, fy1, fy1 - L * .01)
        g.append(P_(d, ctx.soft(fc, "x" if sgn < 0 else "-x"), OUT, ctx.lw * .7))
        for k in range(5):
            yy = fy0 + L * .05 + k * L * .025
            g.append(line(0, yy, sgn * L * .035, yy + L * .012, dk(fc, .45), L * .002, .6))
    g.append(band(ctx, 0, fy0 - L * .005, w * .8, L * .008, 0, P["metal"]))
    g.append(band(ctx, 0, fy1 + L * .004, w * .8, L * .008, 0, P["metal"]))
    g.append(P_(pth([(-w * .6, bot), (w * .6, bot), (w * .6, bot + L * .012), (0, bot + L * .006),
                     (-w * .6, bot + L * .012)]), dk(wood, .3), OUT, ctx.lw * .6))
    # head: leaf blade with midrib + socket
    hy0 = top + L * .1
    hw = L * .022
    d = "M0,%.2f C%.2f,%.2f %.2f,%.2f 0,%.2f C%.2f,%.2f %.2f,%.2f 0,%.2f Z" % (
        hy0, hw * 1.6, hy0 - L * .02, hw * .9, top + L * .035, top, -hw * .9, top + L * .035, -hw * 1.6, hy0 - L * .02, hy0)
    g.append(P_(d, ctx.metal(P["metal"] if P["ornament"] in ("gems", "filigree", "sun") else "#C9CDD2"), OUT, ctx.lw * .8))
    g.append(line(0, hy0 - L * .005, 0, top + L * .01, lt("#C9CDD2", .6), L * .002, .8))
    g.append(band(ctx, 0, hy0 + L * .008, w * .9, L * .018, 0, P["metal"]))
    g.append(ornament(ctx, P, None, [(0, hy0 + L * .05, w * .75, 0), (0, fy0 - L * .03, w * .75, 0)], []))
    svg = "".join(g)
    bb = BB().box(-L * .05, top, L * .05, bot + L * .015)
    if view == "alt":
        return crop(ctx, svg, 0, top + L * .07, L * .09)
    return svg, bb.get(L * .01)


def r_quiver(ctx, P, L, view):
    if view == "held":
        return None, None
    body, m, acc = P["body"], P["metal"], P["accent"]
    wt, wb = L * .2, L * .16
    top, bot = -L * .5, L * .5
    n = max(1, min(30, P["count"] or 9))
    fc = P["cloth"] if P["cloth"] != DEF_COL["cloth"] else "#E8DFC8"
    if view == "alt":
        g = [ell(0, 0, wt * .56, wt * .56, ctx.soft(body), OUT, ctx.lw)]
        g.append(circ(0, 0, wt * .5, dk(body, .55)))
        for i in range(n):
            a = i * 2.4
            r = wt * .38 * math.sqrt((i + .5) / n)
            x, y = r * math.cos(a), r * math.sin(a)
            for k in range(3):
                b = a + k * 2.094
                g.append(ell(x + math.cos(b) * L * .018, y + math.sin(b) * L * .018, L * .02, L * .007, ctx.soft(fc),
                             OUT, ctx.lw * .4, rot=math.degrees(b)))
            g.append(circ(x, y, L * .008, dk(P["wood"], .2), OUT, ctx.lw * .4))
        g.append(circ(0, 0, wt * .52, "none", ctx.metal(m, "d"), wt * .08))
        return "".join(g), (-wt * .6, -wt * .6, wt * .6, wt * .6)
    g = []
    # arrows sticking out (behind body)
    for i in range(n):
        f = (i + .5) / n - .5
        x = f * wt * .75
        ang = f * 18
        tip_y = top - L * .26 - abs(math.cos(i * 1.7)) * L * .03
        tx = x + math.sin(math.radians(ang)) * L * .25
        seg = ('<g transform="rotate(%.1f %.2f %.2f)">' % (ang, x, top))
        seg += line(x, top + L * .05, x, tip_y, P["wood"], L * .012)
        for sgn in (-1, 1):
            seg += P_("M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f L%.2f,%.2f Z" % (
                x, tip_y + L * .02, x + sgn * L * .022, tip_y + L * .04, x + sgn * L * .022, tip_y + L * .15, x,
                tip_y + L * .17), ctx.soft(fc), OUT, ctx.lw * .5)
        seg += line(x, tip_y + L * .01, x, tip_y + L * .19, dk(P["wood"], .3), L * .004)
        seg += "</g>"
        g.append(seg)
    d = "M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f Q0,%.2f %.2f,%.2f Z" % (
        -wt / 2, top, wt / 2, top, wb / 2, bot - L * .05, bot + L * .02, -wb / 2, bot - L * .05)
    g.append(P_(d, ctx.soft(body), OUT, ctx.lw))
    g.append(grain(-wt * .35, top, wt * .35, bot - L * .05, dk(body, .5), 4, ctx.lw * .4))
    # strap
    g.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (wt * .45, top + L * .12, wt * 1.4, top + L * .3,
                                                              wt * 1.3, bot - L * .3, wb * .45, bot - L * .2),
                "none", OUT, L * .035, .9))
    g.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (wt * .45, top + L * .12, wt * 1.4, top + L * .3,
                                                              wt * 1.3, bot - L * .3, wb * .45, bot - L * .2),
                "none", acc, L * .026))
    # rims
    g.append(band(ctx, 0, top + L * .015, wt * .56, L * .04, 0, m))
    g.append(band(ctx, 0, bot - L * .06, wb * .55, L * .03, 0, m))
    g.append(band(ctx, 0, top + L * .32, (wt * .8 + wb * .2) * .52, L * .015, 0, m))
    g.append(ornament(ctx, P, (0, top + L * .5, wt * .28), [(0, top + L * .7, (wt * .3 + wb * .7) * .52, 0)],
                      [[(-wt * .38, top + L * .2), (wt * .38, top + L * .2)], [(-wb * .38, bot - L * .15), (wb * .38, bot - L * .15)]]))
    g.append(line(-wt * .3, top + L * .06, -wb * .28, bot - L * .1, lt(body, .5), L * .01, .35))
    svg = "".join(g)
    return svg, BB().box(-wt * 1.0, top - L * .33, wt * 1.45, bot + L * .03).get(L * .01)


def r_mace(ctx, P, L, view):
    body, m = P["body"], P["metal"]
    yb = .18 * L
    Rh = .155 * L
    yc = yb - L + .07 * L + Rh
    g = []
    if view == "alt":   # top view of the head
        if P.get("shape") == "octagonal":
            oct_ = [(math.cos(math.radians(22.5 + 45 * i)) * Rh, math.sin(math.radians(22.5 + 45 * i)) * Rh) for i in range(8)]
            g.append(P_(pth(oct_), ctx.ball(body), OUT, ctx.lw))
            for (x, y) in oct_:
                g.append(line(0, 0, x, y, dk(body, .45), L * .004, .6))
        else:
            g.append(circ(0, 0, Rh, ctx.ball(body), OUT, ctx.lw))
        for i in range(10):
            a = math.radians(i * 36)
            g.append(line(math.cos(a) * Rh * .22, math.sin(a) * Rh * .22, math.cos(a) * Rh * .97, math.sin(a) * Rh * .97,
                          dk(body, .45), L * .004, .55))
            g.append(line(math.cos(a + .08) * Rh * .24, math.sin(a + .08) * Rh * .24, math.cos(a + .08) * Rh * .95,
                          math.sin(a + .08) * Rh * .95, lt(body, .5), L * .002, .5))
        if P["ornament"] in ("gems", "band", "filigree", "rings"):
            for i in range(10):
                a = math.radians(i * 36 + 18)
                g.append(circ(math.cos(a) * Rh * .7, math.sin(a) * Rh * .7, Rh * .07, ctx.ball(m), OUT, ctx.lw * .4))
        g.append(circ(0, 0, Rh * .22, ctx.ball(m), OUT, ctx.lw * .7))
        for i in range(8):
            a = math.radians(i * 45)
            g.append(ell(math.cos(a) * Rh * .16, math.sin(a) * Rh * .16, Rh * .09, Rh * .045, ctx.ball(m), OUT,
                         ctx.lw * .4, rot=i * 45))
        g.append(circ(0, 0, Rh * .07, ctx.ball(m), OUT, ctx.lw * .4))
        return "".join(g), (-Rh * 1.05, -Rh * 1.05, Rh * 1.05, Rh * 1.05)
    # shaft
    g.append(shaft(ctx, 0, yc + Rh * .7, yb, L * .042, L * .036, body if lum(body) < .7 else P["wood"], kind="metal"))
    g.append(line(-L * .011, yc + Rh, -L * .01, yb - L * .02, lt(body, .6), L * .004, .45))
    # grip wrap
    acc = P["accent"]
    gy0, gy1 = -L * .07, yb - L * .04
    g.append(P_(pth([(-L * .021, gy0), (L * .021, gy0), (L * .02, gy1), (-L * .02, gy1)]), ctx.soft(acc), OUT, ctx.lw * .7))
    k = gy0
    while k < gy1 - L * .01:
        g.append(line(-L * .02, k, L * .02, k + L * .012, dk(acc, .45), L * .002, .7))
        k += L * .012
    g.append(band(ctx, 0, gy0, L * .026, L * .014, 0, m))
    g.append(band(ctx, 0, gy1, L * .026, L * .014, 0, m))
    # pommel
    g.append(circ(0, yb + L * .01, L * .028, ctx.ball(m), OUT, ctx.lw * .8))
    g.append(P_(pth([(-L * .008, yb + L * .035), (L * .008, yb + L * .035), (0, yb + L * .06)]), ctx.metal(m), OUT, ctx.lw * .5))
    # collar: lotus cup
    cy0 = yc + Rh * .78
    for i, a in enumerate((-60, -30, 0, 30, 60)):
        x = math.sin(math.radians(a)) * Rh * .38
        g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (
            x - Rh * .13, cy0 + Rh * .22, x - Rh * .14, cy0 - Rh * .02, x, cy0 - Rh * .12, x + Rh * .14, cy0 - Rh * .02,
            x + Rh * .13, cy0 + Rh * .22), ctx.metal(m, "d"), OUT, ctx.lw * .6))
    g.append(band(ctx, 0, cy0 + Rh * .26, L * .03, L * .02, 0, m))
    # head
    if P.get("shape") == "octagonal":
        # eight-sided faceted head seen side-on: four visible facets, tapered top and bottom
        H = Rh * 1.04
        xs = [math.sin(math.radians(-67.5 + 45 * i)) * Rh for i in range(4)]
        edges = [-Rh] + [ (xs[i] + xs[i + 1]) / 2 for i in range(3)] + [Rh]
        top, bot = yc - H, yc + H
        for i in range(4):
            x0, x1 = edges[i], edges[i + 1]
            t = .55 * (1 - (x0 + x1) / (2 * Rh))  # lighter on the left facet
            fc = lt(body, .32) if i == 1 else (dk(body, .25) if i == 3 else (lt(body, .12) if i == 0 else body))
            g.append(P_(pth([(x0 * .62, top + H * .22), (x1 * .62, top + H * .22), (x1, yc - H * .25), (x1, yc + H * .25),
                             (x1 * .62, bot - H * .22), (x0 * .62, bot - H * .22), (x0, yc + H * .25), (x0, yc - H * .25)]),
                        ctx.soft(fc), OUT, ctx.lw * .7))
        g.append(P_(pth([(-Rh * .62, top + H * .22), (Rh * .62, top + H * .22), (Rh * .3, top), (-Rh * .3, top)]),
                    ctx.soft(lt(body, .2)), OUT, ctx.lw * .7))
        g.append(P_(pth([(-Rh * .62, bot - H * .22), (Rh * .62, bot - H * .22), (Rh * .3, bot), (-Rh * .3, bot)]),
                    ctx.soft(dk(body, .3)), OUT, ctx.lw * .7))
    else:
        g.append(ell(0, yc, Rh, Rh * 1.04, ctx.ball(body), OUT, ctx.lw * 1.1))
    for k in ((-3, -2, -1, 1, 2, 3) if P.get("shape") != "octagonal" else ()):
        rx = abs(math.sin(k * math.pi / 8)) * Rh
        sweep = 1 if k > 0 else 0
        d = "M0,%.2f A%.2f,%.2f 0 0 %d 0,%.2f" % (yc - Rh * 1.04, rx, Rh * 1.04, sweep, yc + Rh * 1.04)
        g.append(P_(d, "none", dk(body, .5), L * .0035, .45))
        d2 = "M%.2f,%.2f A%.2f,%.2f 0 0 %d %.2f,%.2f" % (-L * .003, yc - Rh, rx, Rh, sweep, -L * .003, yc + Rh)
        g.append(P_(d2, "none", lt(body, .55), L * .0016, .4))
    # equator band
    orn = P["ornament"]
    g.append(ell(0, yc, Rh * 1.005, Rh * .2, "none", OUT, L * .03))
    g.append(ell(0, yc, Rh * 1.005, Rh * .2, "none", ctx.metal(m, "y"), L * .022))
    if orn in ("gems", "band", "rings"):
        for i in range(-4, 5):
            a = i * math.pi / 10
            x = math.sin(a) * Rh
            y = yc + math.cos(a) * Rh * .2
            r = Rh * .07 * (0.55 + .45 * math.cos(a))
            if orn == "gems":
                g.append(gem(ctx, x, y, r * 1.2, P["accent"] if i % 2 else "#2E8A5E"))
            else:
                g.append(circ(x, y, r, ctx.ball(m), OUT, ctx.lw * .4))
    elif orn == "filigree":
        pts = [(math.sin(i * math.pi / 20) * Rh * .95, yc + math.cos(i * math.pi / 20) * Rh * .2) for i in range(-9, 10)]
        g.append(curls_along(pts, Rh * .12, m, Rh * .016))
    # golden knobs (bosses) above/below band
    if orn in ("gems", "band", "rings", "filigree"):
        for row in (-.55, .55):
            for i in range(-3, 4):
                a = i * math.pi / 8
                x = math.sin(a) * Rh * math.cos(row) * .98
                y = yc + row * Rh * 1.04 * .95
                r = Rh * .06 * (0.5 + .5 * math.cos(a))
                g.append(circ(x, y, r, ctx.ball(m), OUT, ctx.lw * .35))
    elif orn not in ("none",):
        g.append(medallion(ctx, 0, yc - Rh * .42, Rh * .28, orn, P))
    # crown finial
    ty = yc - Rh * 1.02
    g.append(P_("M%.2f,%.2f Q%.2f,%.2f 0,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (
        -Rh * .2, ty + Rh * .03, -Rh * .22, ty - Rh * .14, ty - Rh * .3, Rh * .22, ty - Rh * .14, Rh * .2, ty + Rh * .03),
        ctx.metal(m, "d"), OUT, ctx.lw * .6))
    g.append(P_(pth([(-L * .006, ty - Rh * .28), (L * .006, ty - Rh * .28), (0, ty - Rh * .45)]), ctx.metal(m), OUT, ctx.lw * .5))
    # specular bloom on head
    g.append(ell(-Rh * .42, yc - Rh * .45, Rh * .16, Rh * .09, SPEC, op=.55, rot=-40))
    svg = "".join(g)
    bb = BB().box(-Rh * 1.02, ty - Rh * .47, Rh * 1.02, yb + L * .062)
    return svg, bb.get(L * .01)


def r_sword(ctx, P, L, view):
    m = P["metal"]
    blade = P["body"]
    tip = -.9 * L
    gy = -.06 * L
    bw0, bw1 = L * .052, L * .068
    g = []
    by0 = gy - L * .015
    d = "M%.2f,%.2f L%.2f,%.2f Q%.2f,%.2f %.2f,%.2f Q%.2f,%.2f 0,%.2f Q%.2f,%.2f %.2f,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (
        -bw0 / 2, by0, bw0 / 2, by0, bw1 / 2 + L * .004, -.55 * L, bw1 / 2, -.78 * L, bw1 * .45, -.85 * L, tip,
        -bw1 * .45, -.85 * L, -bw1 / 2, -.78 * L, -bw1 / 2 - L * .004, -.55 * L, -bw0 / 2, by0)
    g.append(P_(d, ctx.metal(blade), OUT, ctx.lw))
    # bevel and fuller
    g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f" % (-bw0 * .28, by0 - L * .05, -bw1 * .28, -.6 * L, -bw1 * .05, tip + L * .04),
                "none", lt(blade, .7), L * .003, .8))
    g.append(line(L * .003, by0 - L * .07, L * .003, -.74 * L, dk(blade, .45), L * .005, .55))
    g.append(line(L * .0005, by0 - L * .07, L * .0005, -.74 * L, lt(blade, .8), L * .0016, .6))
    g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f" % (bw0 * .42, by0 - L * .03, bw1 * .5, -.6 * L, bw1 * .18, tip + L * .03),
                "none", cl(dk(blade, .5), .3), L * .003, .5))
    # ricasso plate with ornament
    g.append(P_(pth([(-bw0 * .55, by0), (bw0 * .55, by0), (bw0 * .5, by0 - L * .06), (0, by0 - L * .085),
                     (-bw0 * .5, by0 - L * .06)]), ctx.metal(m), OUT, ctx.lw * .7))
    g.append(ornament(ctx, P, (0, by0 - L * .038, bw0 * .36), [], [[(-bw0 * .3, by0 - L * .01), (bw0 * .3, by0 - L * .01)]]))
    # guard: crescent quillons
    g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f Q0,%.2f %.2f,%.2f Q%.2f,%.2f %.2f,%.2f Q0,%.2f %.2f,%.2f Z" % (
        -L * .09, gy + L * .02, -L * .07, gy - L * .02, -L * .03, gy - L * .018, gy - L * .024, L * .03, gy - L * .018,
        L * .07, gy - L * .02, L * .09, gy + L * .02, gy + L * .004, -L * .09, gy + L * .02), ctx.metal(m, "y"), OUT, ctx.lw * .8))
    for sx in (-1, 1):
        g.append(circ(sx * L * .09, gy + L * .022, L * .008, ctx.ball(m), OUT, ctx.lw * .5))
    # grip
    acc = P["accent"]
    g.append(P_(pth([(-L * .016, gy + L * .004), (L * .016, gy + L * .004), (L * .018, L * .055), (-L * .018, L * .055)]),
                ctx.soft(acc), OUT, ctx.lw * .7))
    for k in range(6):
        yy = gy + L * .012 + k * L * .016
        g.append(line(-L * .016, yy, L * .016, yy + L * .008, dk(acc, .45), L * .0025, .8))
    g.append(band(ctx, 0, L * .02, L * .02, L * .008, 0, m))
    # pommel disc + dome + spike
    g.append(ell(0, L * .065, L * .045, L * .012, ctx.metal(m, "y"), OUT, ctx.lw * .7))
    g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f Z" % (-L * .03, L * .07, L * .11, L * .03, L * .07), ctx.metal(m), OUT, ctx.lw * .7))
    g.append(circ(0, L * .1, L * .008, ctx.ball(m), OUT, ctx.lw * .5))
    svg = "".join(g)
    if view == "alt":
        return crop(ctx, svg, 0, -L * .03, L * .14)
    return svg, BB().box(-L * .095, tip, L * .095, L * .11).get(L * .01)


def _pole_head(ctx, P, L, view, kind):
    """spear / trident / axe: hafted weapons."""
    m, acc = P["metal"], P["accent"]
    head = P["body"] if kind == "trident" else "#BFC4CA"
    if kind in ("spear", "trident"):
        bot, top = .42 * L, -.58 * L
    else:
        bot, top = .25 * L, -.75 * L
    wood = P["wood"] if kind == "trident" and P["body"] == TYPE_BODY["trident"] else (P["body"] if kind != "trident" else P["wood"])
    w = L * (.016 if kind != "axe" else .03)
    g = []
    headlen = L * (.16 if kind == "spear" else (.2 if kind == "trident" else .25))
    sy = top + headlen if kind != "axe" else top + L * .04
    g.append(shaft(ctx, 0, sy, bot, w, w * .9, wood, grain_n=3))
    g.append(P_(pth([(-w * .45, bot), (w * .45, bot), (0, bot + L * .03)]), ctx.metal(m), OUT, ctx.lw * .6))
    g.append(band(ctx, 0, bot - L * .005, w * .6, L * .012, 0, m))
    bands = [(0, sy + L * .12, w * .62, 0), (0, -L * .05, w * .62, 0), (0, L * .05, w * .62, 0)]
    bb = BB().box(-w, top, w, bot + L * .03)
    hm = ctx.metal(head)
    if kind == "spear":
        hw = L * .028
        g.append(tassel(ctx, 0, sy + L * .018, L * .07, acc, m))
        d = "M0,%.2f C%.2f,%.2f %.2f,%.2f 0,%.2f C%.2f,%.2f %.2f,%.2f 0,%.2f Z" % (
            sy - L * .03, hw * 1.7, sy - L * .06, hw * .8, top + L * .04, top, -hw * .8, top + L * .04, -hw * 1.7,
            sy - L * .06, sy - L * .03)
        g.append(P_(d, hm, OUT, ctx.lw))
        g.append(line(0, sy - L * .035, 0, top + L * .015, dk(head, .4), L * .003, .6))
        g.append(line(-L * .002, sy - L * .035, -L * .002, top + L * .015, SPEC, L * .0015, .7))
        g.append(P_(pth([(-w * .65, sy + L * .01), (w * .65, sy + L * .01), (w * .5, sy - L * .035), (-w * .5, sy - L * .035)]),
                    ctx.metal(m), OUT, ctx.lw * .7))
        bb.add(-hw * 1.4, 0).add(hw * 1.4, 0).add(L * .04, sy + L * .09).add(-L * .04, 0)
        prim = (0, sy - L * .07, hw * .45)
    elif kind == "trident":
        cy = sy - L * .01
        d = "M0,%.2f C%.2f,%.2f %.2f,%.2f 0,%.2f C%.2f,%.2f %.2f,%.2f 0,%.2f Z" % (
            cy, L * .03, cy - L * .05, L * .016, top + L * .04, top, -L * .016, top + L * .04, -L * .03, cy - L * .05, cy)
        for sx in (-1, 1):
            d2 = "M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f Z" % (
                sx * L * .012, cy, sx * L * .09, cy - L * .005, sx * L * .095, cy - L * .05, sx * L * .07, top + L * .06,
                sx * L * .085, cy - L * .07, sx * L * .07, cy - L * .025, sx * L * .045, cy - L * .022,
                sx * L * .03, cy - L * .02, sx * L * .02, cy - L * .01, sx * L * .012, cy - L * .004)
            g.append(P_(d2, hm, OUT, ctx.lw * .9))
        g.append(P_(d, hm, OUT, ctx.lw))
        g.append(line(0, cy - L * .01, 0, top + L * .02, dk(head, .45), L * .003, .55))
        g.append(ell(0, cy + L * .006, L * .04, L * .012, ctx.metal(m, "y"), OUT, ctx.lw * .7))
        g.append(P_(pth([(-w * .7, cy + L * .016), (w * .7, cy + L * .016), (w * .55, sy + L * .04), (-w * .55, sy + L * .04)]),
                    ctx.metal(m), OUT, ctx.lw * .7))
        # ribbon
        g.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (w * .5, sy + L * .035, L * .06, sy + L * .05,
                                                                  L * .02, sy + L * .12, L * .07, sy + L * .17),
                    "none", acc, L * .012))
        bb.add(-L * .1, 0).add(L * .1, sy + L * .18)
        prim = (0, cy + L * .006, L * .016)
    else:  # axe
        hy0, hy1 = top + L * .03, top + L * .22
        mid = (hy0 + hy1) / 2
        d = "M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f Q%.2f,%.2f %.2f,%.2f Q%.2f,%.2f %.2f,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (
            w * .5, hy0 + L * .045, L * .1, hy0 + L * .04, L * .2, hy0 - L * .035, L * .27, mid, L * .2, hy1 + L * .035,
            L * .1, hy1 - L * .04, w * .5, hy1 - L * .045, L * .06, mid, w * .5, hy0 + L * .045)
        g.append(P_(d, hm, OUT, ctx.lw))
        g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f" % (L * .195, hy0 - L * .015, L * .25, mid, L * .195, hy1 + L * .015),
                    "none", SPEC, L * .006, .75))
        g.append(P_("M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f Z" % (-w * .5, hy0 + L * .06, -L * .09, (hy0 + hy1) / 2 - L * .01,
                                                          -w * .5, hy1 - L * .06), hm, OUT, ctx.lw * .8))
        g.append(P_(pth([(-w * .7, hy0), (w * .7, hy0), (w * .7, hy1), (-w * .7, hy1)]), ctx.metal(m), OUT, ctx.lw * .8))
        g.append(circ(0, top + L * .015, L * .022, ctx.ball(m), OUT, ctx.lw * .6))
        g.append(P_(pth([(-L * .006, top + L * .0), (L * .006, top), (0, top - L * .04)]), ctx.metal(m), OUT, ctx.lw * .5))
        bb.add(L * .24, hy0 - L * .04).add(L * .24, hy1 + L * .04).add(-L * .095, hy1).add(0, top - L * .045)
        prim = (L * .13, (hy0 + hy1) / 2, L * .03)
    g.append(ornament(ctx, P, prim, bands, [], always_bands=False))
    svg = "".join(g)
    if view == "alt":
        r = L * (.12 if kind == "spear" else (.13 if kind == "trident" else .17))
        cx = 0 if kind != "axe" else L * .06
        return crop(ctx, svg, cx, top + r * .95, r)
    return svg, bb.get(L * .01)


def r_spear(ctx, P, L, view):
    return _pole_head(ctx, P, L, view, "spear")


def r_trident(ctx, P, L, view):
    return _pole_head(ctx, P, L, view, "trident")


def r_axe(ctx, P, L, view):
    return _pole_head(ctx, P, L, view, "axe")


def _discus_face(ctx, P, r):
    m, body, acc = P["metal"], P["body"], P["accent"]
    spokes = P["spokes"] or (P["count"] if P["count"] else 8)
    spokes = max(3, min(32, spokes))
    g = []
    if P["ornament"] == "sun":
        for i in range(24):
            a = math.radians(i * 15 + 7)
            g.append(flame_ray(ctx, a, r * 1.02, r * (1.32 if i % 2 else 1.22), r * .1))
    teeth = []
    nt = 48
    for i in range(nt * 2):
        a = math.radians(i * 360 / (nt * 2))
        R = r if i % 2 == 0 else r * .9
        teeth.append((R * math.cos(a), R * math.sin(a)))
    g.append(P_(pth(teeth), ctx.metal(body, "d"), OUT, r * .012))
    g.append(circ(0, 0, r * .89, ctx.ball(body), OUT, r * .01))
    g.append(circ(0, 0, r * .77, "none", ctx.metal(m, "d"), r * .1))
    g.append(circ(0, 0, r * .82, "none", OUT, r * .008, .6))
    g.append(circ(0, 0, r * .72, "none", OUT, r * .008, .6))
    orn = P["ornament"]
    if orn == "gems":
        for i in range(16):
            a = math.radians(i * 22.5)
            g.append(gem(ctx, math.cos(a) * r * .77, math.sin(a) * r * .77, r * .04, acc if i % 2 else "#2E8A5E"))
    elif orn in ("filigree", "sun", "lotus"):
        pts = [(math.cos(math.radians(a)) * r * .77, math.sin(math.radians(a)) * r * .77) for a in range(0, 361, 6)]
        g.append(curls_along(pts, r * .075, m, r * .012))
    else:
        for i in range(32):
            a = math.radians(i * 360 / 32)
            g.append(circ(math.cos(a) * r * .77, math.sin(a) * r * .77, r * .022, ctx.ball(m), OUT, r * .004))
    # open centre with spokes
    g.append(circ(0, 0, r * .71, dk(body, .55), op=.25))
    for i in range(spokes):
        a = math.radians(i * 360 / spokes - 90)
        ca, sa = math.cos(a), math.sin(a)
        px, py = -sa, ca
        r0, r1 = r * .2, r * .72
        pts = [(ca * r0 + px * r * .05, sa * r0 + py * r * .05), (ca * r * .45 + px * r * .065, sa * r * .45 + py * r * .065),
               (ca * r1 + px * r * .03, sa * r1 + py * r * .03), (ca * r1 - px * r * .03, sa * r1 - py * r * .03),
               (ca * r * .45 - px * r * .065, sa * r * .45 - py * r * .065), (ca * r0 - px * r * .05, sa * r0 - py * r * .05)]
        g.append(P_(smooth(pts, True), ctx.metal(m, "d"), OUT, r * .008))
        g.append(line(ca * r * .25 - px * r * .02, sa * r * .25 - py * r * .02, ca * r * .66 - px * r * .012,
                      sa * r * .66 - py * r * .012, SPEC, r * .008, .55))
    # hub lotus
    for i in range(8):
        a = i * 45
        g.append(ell(math.cos(math.radians(a)) * r * .12, math.sin(math.radians(a)) * r * .12, r * .09, r * .045,
                     ctx.metal(m, "d"), OUT, r * .006, rot=a))
    g.append(circ(0, 0, r * .1, ctx.ball(m), OUT, r * .008))
    g.append(circ(0, 0, r * .045, dk(body, .6), OUT, r * .006))
    g.append(P_("M%.2f,%.2f A%.2f,%.2f 0 0 1 %.2f,%.2f" % (-r * .6, -r * .55, r * .82, r * .82, r * .2, -r * .8),
                "none", SPEC, r * .02, .45))
    return "".join(g)


def flame_ray(ctx, a, r0, r1, w):
    ca, sa = math.cos(a), math.sin(a)
    px, py = -sa, ca
    tip = (ca * r1 + px * w * .8, sa * r1 + py * w * .8)
    d = "M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (
        ca * r0 - px * w, sa * r0 - py * w, ca * (r0 + r1) / 2 - px * w * .2, sa * (r0 + r1) / 2 - py * w * .2, tip[0],
        tip[1], ca * (r0 + r1) / 2 + px * w * 1.2, sa * (r0 + r1) / 2 + py * w * 1.2, ca * r0 + px * w, sa * r0 + py * w)
    return P_(d, "#F08A24", op=.85) + P_(d, "#FFD25A", op=.5, extra=' transform="scale(.97)"')


def r_discus(ctx, P, L, view):
    r = L / 2
    if P.get("shape") == "wheel":   # a plain spoked chariot wheel (Abhimanyu's last weapon), not a weapon-discus
        sp = P["spokes"] or 8
        if view == "held":
            return wheel(ctx, 0, -r * 1.02, r, sp, P["wood"], P["metal"]), (-r * 1.02, -r * 2.05, r * 1.02, r * .02)
        if view == "alt":   # edge-on: the felloe as a thin band with the hub
            g = P_(pth([(-L * .03, -r), (L * .03, -r), (L * .03, r), (-L * .03, r)]), ctx.wood(P["wood"], "d"), OUT, ctx.lw)
            g += P_(pth([(-L * .09, -L * .06), (L * .09, -L * .06), (L * .09, L * .06), (-L * .09, L * .06)]), ctx.metal(P["metal"]), OUT, ctx.lw * .7)
            return g, (-L * .1, -r * 1.02, L * .1, r * 1.02)
        return wheel(ctx, 0, 0, r, sp, P["wood"], P["metal"]), (-r * 1.02, -r * 1.02, r * 1.02, r * 1.02)
    face = _discus_face(ctx, P, r)
    ext = r * (1.34 if P["ornament"] == "sun" else 1.0)
    if view == "alt":
        k = .36
        g = '<g transform="translate(0 %.2f) scale(1 %.2f)">%s</g>' % (r * .03, k, circ(0, 0, r, shade(P["body"], .5), OUT, r * .02))
        g += '<g transform="scale(1 %.2f)">%s</g>' % (k, face)
        return g, (-ext, -ext * k - r * .05, ext, ext * k + r * .08)
    if view == "held":
        cy = -r * 1.03
        g = '<g transform="translate(0 %.2f)">%s</g>' % (cy, face)
        for k in range(3):
            rr = r * (1.08 + k * .07)
            g += P_("M%.2f,%.2f A%.2f,%.2f 0 0 1 %.2f,%.2f" % (-rr * .7, cy - rr * .7, rr, rr, rr * .7, cy - rr * .7),
                    "none", "#F3B33D", r * .015, .5 - k * .12)
        g += circ(0, 0, r * .03, OUT)
        return g, (-ext * 1.15, cy - ext * 1.15, ext * 1.15, r * .05)
    return face, (-ext, -ext, ext, ext)


def r_conch(ctx, P, L, view):
    body, m, acc = P["body"], P["metal"], P["accent"]
    lip = mix(body, "#E8977A", .55)
    if view == "alt":   # end view down the spire
        R = L * .3
        g = [circ(0, 0, R, ctx.softball(body), OUT, ctx.lw)]
        g.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (R * .9, -R * .45, R * 1.25, 0, R * 1.05, R * .7,
                                                                  R * .5, R * .9), ctx.soft(lip, "-x"), OUT, ctx.lw * .8))
        pts = []
        for i in range(140):
            th = i / 139 * 3.3 * 2 * math.pi
            rr = R * .95 * (1 - th / (3.4 * 2 * math.pi))
            pts.append((rr * math.cos(th), rr * math.sin(th)))
        g.append(P_(smooth(pts), "none", dk(body, .4), L * .004, .7))
        g.append(P_(smooth([(x - L * .002, y - L * .002) for x, y in pts]), "none", SPEC, L * .002, .7))
        if P["ornament"] != "none":
            g.append(circ(0, 0, R * .12, ctx.ball(m), OUT, ctx.lw * .6))
        return "".join(g), (-R * 1.05, -R * 1.05, R * 1.2, R * 1.05)
    Lf = [(0, 0), (.035, -.02), (.05, -.032), (.075, -.036), (.09, -.055), (.12, -.06), (.135, -.085), (.17, -.09),
          (.185, -.12), (.23, -.13), (.25, -.17), (.32, -.215), (.42, -.235), (.53, -.215), (.64, -.165), (.75, -.105),
          (.85, -.06), (.94, -.035), (1, -.028)]
    Rf = [(0, 0), (.035, .02), (.05, .032), (.075, .036), (.09, .055), (.12, .06), (.135, .085), (.17, .09), (.185, .12),
          (.23, .13), (.26, .19), (.32, .27), (.42, .3), (.54, .29), (.65, .24), (.76, .165), (.86, .085), (.94, .045),
          (1, .03)]

    def pt(s, x):
        return (x * L, (s - .5) * L)

    outline = [pt(s, x) for s, x in Lf] + [pt(s, x) for s, x in reversed(Rf)][1:]
    d = smooth(outline, True)
    g = [P_(d, ctx.softball(body), OUT, ctx.lw)]
    cid = ctx.clip('<path d="%s"/>' % d)
    inner = []
    # cool shadow on right side, warm bounce
    for k in range(6):
        inner.append(ell(L * (.36 - k * .03), L * .06, L * (.06 + k * .035), L * (.5 - k * .02), cl(dk(body, .12), .55), op=.09))
    for k in range(4):
        inner.append(ell(-L * .1, L * .5, L * (.12 + k * .05), L * (.08 + k * .03), cl(dk(body, .1), .5), op=.08))
    # spire whorl ridges
    for s in (.035, .075, .12, .17, .23):
        y = (s - .5) * L
        w = dict(Lf)[s] * L if s in dict(Lf) else L * .1
        inner.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f" % (w * 1.05, y + L * .012, y + L * .03, -w * 1.05, y + L * .012),
                        "none", dk(body, .35), L * .004, .6))
        inner.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f" % (w * .9, y + L * .018, y + L * .036, -w * .9, y + L * .018),
                        "none", SPEC, L * .002, .6))
    # body spiral ridges (tubercles)
    for k in range(5):
        y0 = (.28 + k * .1 - .5) * L
        inner.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (L * .3, y0 - L * .03, L * .1, y0, -L * .05,
                                                                      y0 + L * .06, -L * .25, y0 + L * .1),
                        "none", dk(body, .3), L * .007, .55))
        inner.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (L * .3, y0 - L * .022, L * .1, y0 + L * .008, -L * .05,
                                                                      y0 + L * .068, -L * .25, y0 + L * .108),
                        "none", SPEC, L * .003, .6))
        for j in range(3):
            tx = -L * .12 + j * L * .1
            ty = y0 + L * .045 - j * L * .025
            inner.append(ell(tx, ty, L * .014, L * .009, lt(body, .5), op=.7))
    # shoulder tubercles
    for i in range(8):
        f = i / 7
        tx = -L * .21 + f * L * .4
        ty = -L * .235 + math.sin(f * math.pi) * L * .03
        inner.append(ell(tx + L * .004, ty + L * .006, L * .022, L * .014, cl(dk(body, .25), .4), op=.5))
        inner.append(ell(tx, ty, L * .02, L * .012, lt(body, .35)))
        inner.append(ell(tx - L * .006, ty - L * .004, L * .007, L * .004, SPEC, op=.9))
    # twisted siphonal canal
    for k in range(4):
        y = L * (.3 + k * .045)
        inner.append(P_("M%.2f,%.2f L%.2f,%.2f" % (-L * .1, y, L * .1, y - L * .035), "none", dk(body, .3), L * .004, .5))
    # aperture lip
    lipd = "M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f Z" % (
        L * .19, -L * .25, L * .32, -L * .18, L * .33, L * .05, L * .2, L * .32,
        L * .17, L * .3, L * .22, L * .05, L * .2, -L * .1, L * .19, -L * .16, L * .17, -L * .2, L * .19, -L * .25)
    inner.append(P_(lipd, ctx.soft(lip, "-x"), OUT, ctx.lw * .7))
    inner.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (L * .2, -L * .22, L * .3, -L * .15, L * .31, L * .05,
                                                                  L * .2, L * .3), "none", lt(lip, .6), L * .006, .8))
    # highlight
    inner.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (-L * .16, -L * .22, -L * .2, -L * .1, -L * .17,
                                                                  L * .02, -L * .1, L * .12), "none", SPEC, L * .018, .6))
    g.append('<g clip-path="%s">%s</g>' % (cid, "".join(inner)))
    g.append(P_(d, "none", OUT, ctx.lw))
    # fittings
    orn = P["ornament"]
    if orn != "none":
        g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f L%.2f,%.2f Q0,%.2f %.2f,%.2f Z" % (
            -L * .05, -L * .44, -L * .43, L * .05, -L * .44, L * .02, -L * .5, -L * .49, -L * .02, -L * .5),
            ctx.metal(m), OUT, ctx.lw * .7))
        y = -.26 * L
        g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f L%.2f,%.2f Q0,%.2f %.2f,%.2f Z" % (
            -L * .175, y - L * .012, y + L * .02, L * .2, y - L * .012, L * .205, y + L * .022, y + L * .055, -L * .18,
            y + L * .022), ctx.metal(m), OUT, ctx.lw * .7))
        if orn == "gems":
            for i in range(-3, 4):
                g.append(gem(ctx, i * L * .05, y + L * .02 + L * .01 * (1 - abs(i) / 3), L * .012, acc if i % 2 else "#2E8A5E"))
        elif orn == "filigree":
            g.append(curls_along([(-L * .16, y + L * .012), (L * .18, y + L * .012)], L * .02, m, L * .003))
        elif orn == "rings":
            for yy in (-.2 * L, -.15 * L):
                g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f" % (-L * .2, yy, yy + L * .02, L * .24, yy), "none", ctx.metal(m), L * .008))
        elif orn not in ("band",):
            g.append(medallion(ctx, -L * .04, L * .0, L * .055, orn, P))
    svg = "".join(g)
    return svg, BB().box(-L * .25, -L * .51, L * .31, L * .5).get(L * .01)


# ---- horse + chariot -----------------------------------------------------------------------------------------------
def horse(ctx, col, mane, cloth, metal, acc, darken=0.0):
    """Side-view horse facing right, hooves on y=0, withers about 150 cm."""
    c = cl(dk(col, darken * .5), darken) if darken else col
    mn = cl(dk(mane, darken * .5), darken) if darken else mane
    grad = ctx.lin([(0, lt(c, .35)), (.5, c), (1, cl(dk(c, .28), .45))], 0, -215, 0, 0, user=True, key=("horse", c))
    far = cl(dk(c, .25), .35)
    hoof = "#3A2F2B"
    lw = 1.5
    g = []

    def leg(pts, fill, dx=0.0):
        p = [(x + dx, y) for x, y in pts]
        return P_(smooth(p, True), fill, OUT, lw)

    front = [(52, -100), (57, -70), (61, -54), (62, -20), (62, -9), (78, -8), (76, -20), (75, -56), (79, -72), (86, -100)]
    hind = [(-84, -112), (-84, -84), (-78, -52), (-73, -38), (-71, -18), (-71, -8), (-57, -8), (-58, -20), (-60, -42),
            (-62, -60), (-50, -92), (-44, -112)]

    def hooves(dx, fx, col_):
        return (P_(pth([(fx - 9 + dx, -10), (fx + 7 + dx, -10), (fx + 9 + dx, 0), (fx - 10 + dx, 0)]), col_, OUT, lw))
    # far legs (behind body), in a slight stride
    g.append(leg(front, far, -16) + hooves(-16, 70, hoof))
    g.append(leg(hind, far, 16) + hooves(16, -64, hoof))
    # tail
    tail = [(-78, -146), (-94, -140), (-106, -116), (-106, -86), (-100, -58), (-94, -50), (-90, -62), (-92, -88),
            (-90, -114), (-80, -132)]
    g.append(P_(smooth(tail, True), ctx.soft(mn, "x"), OUT, lw))
    for k in range(4):
        g.append(P_(smooth([(-84 - k * 4, -136), (-96 - k * 2, -112), (-98 - k, -80), (-96, -60 + k * 2)]), "none",
                    dk(mn, .25), .9, .6))
    # near legs
    g.append(leg(front, grad) + hooves(0, 70, hoof))
    g.append(leg(hind, grad) + hooves(0, -64, hoof))
    for fx, fy in ((68, -20), (-64, -20)):
        g.append(ell(fx, fy, 6, 4, dk(c, .15), op=.5))
    body = [(-80, -140), (-60, -153), (-25, -147), (8, -147), (34, -160), (60, -186), (86, -206), (106, -216),
            (126, -201), (146, -172), (157, -152), (152, -141), (140, -143), (126, -155), (114, -167), (106, -164), (96, -140),
            (84, -116), (70, -97), (40, -88), (-20, -86), (-55, -94), (-74, -108), (-89, -126)]
    bd = smooth(body, True)
    g.append(P_(bd, grad, OUT, lw))
    cid = ctx.clip('<path d="%s"/>' % bd)
    inner = [ell(-10, -84, 85, 16, cl(c, .6), op=.3), ell(-70, -110, 26, 30, cl(c, .5), op=.2),
             ell(20, -150, 60, 8, SPEC, op=.25)]
    g.append('<g clip-path="%s">%s</g>' % (cid, "".join(inner)))
    # muscle / anatomy lines
    g.append(P_("M66,-140 Q54,-118 58,-100", "none", dk(c, .3), 1, .5))
    g.append(P_("M-52,-140 Q-40,-118 -54,-98", "none", dk(c, .3), 1, .45))
    g.append(P_("M117,-169 Q104,-182 112,-198", "none", dk(c, .3), 1, .55))
    # caparison
    cap = [(-46, -150), (-10, -146), (28, -152), (32, -128), (26, -112), (-10, -110), (-42, -114), (-48, -132)]
    g.append(P_(smooth(cap, True), ctx.soft(cloth, "y"), OUT, 1.2))
    g.append(P_(smooth([(-44, -122), (-10, -119), (28, -121), (26, -112), (-10, -110), (-42, -114)], True), metal, op=.9))
    for i in range(6):
        x = -38 + i * 12
        g.append(line(x, -110, x, -104, metal, 1.4) + circ(x, -103, 1.8, metal, OUT, .5))
    # mane: crest band with a ragged lower edge
    crest = [(108, -215), (96, -211), (82, -202), (68, -191), (54, -177), (38, -162)]
    lower = []
    for i, (x, y) in enumerate(reversed(crest)):
        lower.append((x - 10, y + (20 if i % 2 == 0 else 13)))
    mane_pts = [(x, y - 5) for x, y in crest] + lower
    g.append(P_(smooth(mane_pts, True), ctx.soft(mn, "y"), OUT, lw))
    for (x, y) in crest[1:-1]:
        g.append(P_("M%.1f,%.1f q-3,6 -7,11" % (x, y), "none", dk(mn, .3), .9, .6))
    g.append(P_(smooth([(110, -214), (120, -206), (124, -196), (118, -198)], True), mn, OUT, 1))
    # ears
    g.append(P_(smooth([(102, -212), (100, -232), (110, -214)], True), dk(c, .08), OUT, lw))
    g.append(P_(smooth([(98, -210), (94, -228), (104, -212)], True), far, OUT, lw))
    # face
    g.append(ell(124, -191, 3, 2.3, "#1A1410", rot=-20) + circ(123.3, -191.8, .8, "#FFFFFF", op=.8))
    g.append(ell(150, -156, 2.4, 1.6, "#3A2620", rot=50))
    g.append(P_("M148,-144 Q144,-146 140,-145", "none", OUT, 1))
    # bridle, breast collar, yoke pad
    g.append(P_("M106,-210 Q112,-186 126,-170 Q140,-156 154,-160 M128,-176 Q140,-168 150,-170", "none", metal, 2.2))
    g.append(circ(128, -175, 2.6, metal, OUT, .6))
    g.append(P_("M38,-156 Q76,-148 82,-122 Q82,-104 72,-98", "none", OUT, 6))
    g.append(P_("M38,-156 Q76,-148 82,-122 Q82,-104 72,-98", "none", acc, 4))
    for t in (.2, .45, .7):
        bx = (1 - t) ** 2 * 38 + 2 * (1 - t) * t * 76 + t * t * 82
        by = (1 - t) ** 2 * -156 + 2 * (1 - t) * t * -148 + t * t * -122
        g.append(circ(bx, by, 2.4, ctx.ball(metal), OUT, .6))
    # plume
    pl = [(96, -209), (90, -226), (88, -244), (96, -260), (98, -248), (96, -230), (102, -211)]
    g.append(P_(smooth(pl, True), ctx.soft(acc, "x"), OUT, 1.1))
    g.append(P_("M94,-214 Q91,-232 95,-254", "none", lt(acc, .5), 1, .7))
    return "".join(g)


def wheel(ctx, cx, cy, R, spokes, wood, metal, dark=0.0):
    w = cl(dk(wood, dark), dark * .6) if dark else wood
    m = cl(dk(metal, dark), dark * .6) if dark else metal
    g = []
    for i in range(spokes):
        a = math.radians(i * 360 / spokes + 8)
        ca, sa = math.cos(a), math.sin(a)
        px, py = -sa, ca
        r0, r1 = R * .17, R * .86
        g.append(P_(pth([(cx + ca * r0 + px * R * .045, cy + sa * r0 + py * R * .045), (cx + ca * r1 + px * R * .028, cy + sa * r1 + py * R * .028),
                         (cx + ca * r1 - px * R * .028, cy + sa * r1 - py * R * .028), (cx + ca * r0 - px * R * .045, cy + sa * r0 - py * R * .045)]),
                    ctx.wood(w, "d"), OUT, R * .012))
    g.append(circ(cx, cy, R * .93, "none", OUT, R * .17))
    g.append(circ(cx, cy, R * .93, "none", ctx.wood(w, "d"), R * .14))
    g.append(circ(cx, cy, R * .995, "none", ctx.metal(m, "d"), R * .03))
    g.append(circ(cx, cy, R * .865, "none", OUT, R * .01, .7))
    for i in range(spokes * 2):
        a = math.radians(i * 180 / spokes + 8)
        g.append(circ(cx + math.cos(a) * R * .93, cy + math.sin(a) * R * .93, R * .018, ctx.ball(m), OUT, R * .004))
    g.append(circ(cx, cy, R * .2, ctx.ball(m), OUT, R * .015))
    for i in range(8):
        a = i * 45
        g.append(ell(cx + math.cos(math.radians(a)) * R * .12, cy + math.sin(math.radians(a)) * R * .12, R * .07, R * .035,
                     ctx.metal(m, "d"), OUT, R * .005, rot=a))
    g.append(circ(cx, cy, R * .07, ctx.ball(m), OUT, R * .01))
    g.append(P_("M%.2f,%.2f A%.2f,%.2f 0 0 1 %.2f,%.2f" % (cx - R * .7, cy - R * .62, R * .93, R * .93, cx + R * .1, cy - R * .93),
                "none", SPEC, R * .02, .45))
    return "".join(g)


def standard(ctx, P, x, y, H, emb, wave=True):
    """Flag-staff (dhvaja) from base (x, y) up H, flag flying right. Returns (svg, BB)."""
    m, acc = P["metal"], P["accent"]
    cloth = P["cloth"] if P["cloth"] != DEF_COL["cloth"] or P["type"] != "banner" else P["body"]
    pw = max(H * .014, 3.2)
    top = y - H
    g = []
    bb = BB()
    pole_col = m if P["type"] == "chariot" else (P["wood"] if P["wood"] != DEF_COL["wood"] else m)
    g.append(shaft(ctx, x, top + H * .05, y, pw, pw * 1.25, pole_col, kind="metal" if pole_col == m else "wood"))
    for k in range(1, 8):
        g.append(band(ctx, x, top + H * (.05 + k * .12), pw * .72, pw * .8, 0, m))
    # flag
    FW = max(H * .34, 70)
    FH = FW * .7
    fy = top + H * .07
    x0 = x + pw * .5
    a = FH * .08 if wave else 0
    pts_top = [(x0 + FW * t, fy + math.sin(t * math.pi * 2) * a - t * FH * .04) for t in (0, .25, .5, .75, 1)]
    pts_bot = [(x0 + FW * t, fy + FH + math.sin(t * math.pi * 2 + .6) * a - t * FH * .02) for t in (1, .75, .5, .25, 0)]
    tail_in = (x0 + FW * .84, fy + FH * .5)
    shape = pts_top + [tail_in] + pts_bot
    d = smooth(pts_top) + " L%.2f,%.2f " % tail_in + smooth(pts_bot).replace("M", "L", 1) + "Z"
    fill = ctx.lin([(0, lt(cloth, .2)), (.2, cloth), (.35, lt(cloth, .15)), (.55, dk(cloth, .12)), (.75, lt(cloth, .1)),
                    (1, cl(dk(cloth, .25), .3))], 0, 0, 1, 0, key=("flag", cloth))
    g.append(P_(d, fill, OUT, max(ctx.lw * .6, .6)))
    cid = ctx.clip('<path d="%s"/>' % d)
    inner = [P_(d, "none", m, FH * .1)]
    inner.append(P_(d, "none", dk(m, .3), FH * .02, extra=' transform="translate(0 0)"'))
    g.append('<g clip-path="%s">%s</g>' % (cid, "".join(inner)))
    g.append(P_(d, "none", OUT, max(ctx.lw * .6, .6)))
    # tassels along bottom
    for i in range(1, 7):
        t = i / 7 * .8
        bx = x0 + FW * t
        by = fy + FH + math.sin(t * math.pi * 2 + .6) * a - t * FH * .02
        g.append(line(bx, by, bx, by + FH * .1, acc, FH * .025))
        g.append(circ(bx, by + FH * .12, FH * .03, ctx.ball(m), OUT, FH * .006))
    # emblem
    if emb:
        cx, cy = x0 + FW * .4, fy + FH * .5 - FH * .02
        g.append(circ(cx, cy, FH * .4, dk(cloth, .3), op=.35))
        g.append(emblem(ctx, emb, cx, cy, FH * .78, m, ow=2.0))
    # finial: kalasha + spike + small pennant streamer
    g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f L%.2f,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (
        x - pw * 1.5, top + H * .05, x - pw * 2.4, top + H * .02, x - pw * .6, top + H * .005, x + pw * .6,
        top + H * .005, x + pw * 2.4, top + H * .02, x + pw * 1.5, top + H * .05), ctx.metal(m), OUT, ctx.lw * .6))
    g.append(P_(pth([(x - pw * .6, top + H * .006), (x + pw * .6, top + H * .006), (x, top - H * .04)]), ctx.metal(m), OUT, ctx.lw * .5))
    g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f Q%.2f,%.2f %.2f,%.2f" % (
        x, top + H * .0, x + FW * .25, top - H * .01, x + FW * .45, top + H * .02, x + FW * .25, top + H * .015, x,
        top + H * .02), acc, OUT, ctx.lw * .4))
    bb.box(x - pw * 2.5, top - H * .045, x0 + FW + 2, fy + FH + FH * .17).add(x, y)
    return "".join(g), bb, (x0 + FW * .4, fy + FH * .5, FH * .72)


def r_banner(ctx, P, L, view):
    if view == "held":
        return None, None
    svg, bb, (fx, fy, fr) = standard(ctx, P, 0, 0, L, P["emblem"])
    if view == "alt":
        return crop(ctx, svg, fx, fy, fr)
    return svg, bb.get(L * .01)


def r_chariot(ctx, P, L, view):
    if view == "held":
        return None, None
    base_len = 700.0
    s = max(.5, min(2.0, L / base_len)) if L else 1.0
    wood, m, cloth, acc = P["body"], P["metal"], P["cloth"], P["accent"]
    n = max(1, min(6, P["count"] or 4))
    spokes = max(4, min(24, P["spokes"] or 12))
    hc = P["horses"]
    mane = dk(hc, .18) if lum(hc) > .7 else lt(hc, .25) if lum(hc) < .25 else dk(hc, .35)
    g = []
    R = 72
    ax, ay = -10, -R
    # ground shadow
    g.append(ell(150, 2, 330, 9, cl("#B8A88A", .3), op=.35))
    # standard behind the car
    stH = 520
    stsvg, stbb, (fx, fy, fr) = standard(ctx, P, -78, -98, stH, P["emblem"] or "flag")
    g.append(stsvg)
    # far wheel
    g.append(wheel(ctx, ax + 10, ay - 6, R, spokes, wood, m, .3))
    # far horses
    yokeX = 290
    hx = yokeX - 44
    order = list(range(n))
    far = [i for i in order if i < n // 2]
    near = [i for i in order if i >= n // 2]

    def put(i):
        k = n - 1 - i
        dx, dy = k * 15, -k * 7
        return '<g transform="translate(%.2f %.2f)">%s</g>' % (hx + dx, dy, horse(ctx, hc, mane, cloth, m, acc, min(.5, k * .13)))
    for i in far:
        g.append(put(i))
    # pole (isha) and yoke
    g.append(P_("M84,-100 Q200,-104 %.2f,-150" % (yokeX + 4), "none", OUT, 11))
    g.append(P_("M84,-100 Q200,-104 %.2f,-150" % (yokeX + 4), "none", ctx.wood(wood, "y"), 8))
    for t in (.3, .6):
        bx = 84 + (yokeX + 4 - 84) * t
        g.append(band(ctx, bx, -100 - 50 * t * t - 3, 6, 4, 90, m))
    for i in near:
        g.append(put(i))
    g.append(P_(pth([(yokeX - 14, -168), (yokeX + 22, -168), (yokeX + 20, -156), (yokeX - 12, -156)]), ctx.metal(m, "y"), OUT, 1.2))
    g.append(circ(yokeX + 4, -172, 5, ctx.ball(m), OUT, .8))
    # car body
    car = [(-96, -96), (86, -96), (100, -140), (98, -196), (84, -214), (68, -206), (64, -174), (-84, -168), (-98, -158)]
    g.append(P_(smooth(car, True), ctx.wood(wood, "y"), OUT, 1.6))
    cid = ctx.clip('<path d="%s"/>' % smooth(car, True))
    inner = [ell(60, -150, 60, 70, cl(wood, .5), op=.25)]
    # carved panels
    for row, (y0, y1) in enumerate(((-162, -134), (-130, -102))):
        for k in range(5):
            x0 = -84 + k * 32
            x1 = x0 + 27
            inner.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="3" fill="%s" stroke="%s" stroke-width="2.2"/>' % (
                x0, y0, x1 - x0, y1 - y0, dk(wood, .25), m))
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if (k + row) % 2 == 0:
                inner.append(emblem(ctx, "lotus", cx, cy + 1, 22, m, 2.5))
            else:
                inner.append(curl(cx - 4, cy, 12, 0, m, 1.6) + curl(cx + 4, cy, 12, 180, m, 1.6))
    inner.append(P_("M76,-102 Q92,-140 88,-196", "none", m, 3))
    inner.append(curls_along([(78, -110), (90, -140), (88, -190)], 10, m, 1.5))
    g.append('<g clip-path="%s">%s</g>' % (cid, "".join(inner)))
    g.append(P_(smooth(car, True), "none", OUT, 1.6))
    # car-fence rail with posts
    g.append(P_("M-98,-160 Q-10,-178 66,-176", "none", OUT, 7))
    g.append(P_("M-98,-160 Q-10,-178 66,-176", "none", ctx.metal(m, "y"), 5))
    for k in range(6):
        x = -94 + k * 31
        g.append(circ(x, -166 - (k * 2.2), 3.2, ctx.ball(m), OUT, .7))
    # front prow finial
    g.append(curl(80, -214, 22, 200, m, 3.5))
    g.append(circ(84, -214, 5, ctx.ball(m), OUT, .8))
    # floor beam + quiver tied on the side
    g.append('<rect x="-102" y="-100" width="196" height="10" rx="2" fill="%s" stroke="%s" stroke-width="1.2"/>' % (ctx.wood(dk(wood, .25), "y"), OUT))
    g.append(P_(pth([(-60, -210), (-44, -212), (-40, -112), (-56, -110)]), ctx.soft(dk(wood, .1)), OUT, 1))
    for k in range(5):
        g.append(line(-57 + k * 3.5, -210, -64 + k * 5, -238, "#E8DFC8", 2.4))
    g.append(band(ctx, -50, -200, 9, 4, -3, m))
    g.append(band(ctx, -48, -122, 9, 4, -3, m))
    # near wheel + axle
    g.append(wheel(ctx, ax, ay, R, spokes, wood, m))
    # reins
    for i in range(min(n, 3)):
        hxo = hx + (n - 1 - i) * 15
        g.append(P_("M%.2f,%.2f Q%.2f,%.2f 90,-196" % (hxo + 132, -160 - (n - 1 - i) * 7, hxo, -230), "none", dk(acc, .3), 1.2, .9))
    svg = "".join(g)
    bb = BB().box(ax - R - 6, -98 - stH * 1.05, hx + 15 * (n - 1) + 150, 6)
    bb.add(*stbb.get()[2:])
    bbx = bb.get(4)
    if view == "alt":
        svg2, box = crop(ctx, svg, fx, fy, fr * 1.05)
        return ('<g transform="scale(%.4f)">%s</g>' % (s, svg2)), tuple(v * s for v in box)
    return '<g transform="scale(%.4f)">%s</g>' % (s, svg), tuple(v * s for v in bbx)


def r_umbrella(ctx, P, L, view):
    cloth = P["body"]
    m, acc = P["metal"], P["accent"]
    W = .72 * L
    yr = -.72 * L
    dh = .15 * L
    if view == "alt":
        R = W / 2
        g = [circ(0, 0, R * 1.08, dk(acc, .1), OUT, ctx.lw)]
        for i in range(16):
            a0, a1 = math.radians(i * 22.5), math.radians((i + 1) * 22.5)
            c = lt(cloth, .15) if i % 2 else cl(cloth, .1)
            g.append(P_(pth([(0, 0), (R * math.cos(a0), R * math.sin(a0)), (R * math.cos(a1), R * math.sin(a1))]), c, OUT, ctx.lw * .4))
        g.append(circ(0, 0, R, "none", ctx.metal(m, "d"), R * .05))
        g.append(circ(0, 0, R * .12, ctx.ball(m), OUT, ctx.lw * .6))
        if P["ornament"] not in ("none", "band", "rings"):
            g.append(medallion(ctx, 0, 0, R * .2, P["ornament"], P) if P["ornament"] != "filigree" else
                     emblem(ctx, "filigree", 0, 0, R * .4, m))
        return "".join(g), (-R * 1.1, -R * 1.1, R * 1.1, R * 1.1)
    g = []
    bot = .28 * L
    g.append(shaft(ctx, 0, yr - dh * .9, bot, L * .018, L * .02, m if P["wood"] == DEF_COL["wood"] else P["wood"],
                   kind="metal" if P["wood"] == DEF_COL["wood"] else "wood"))
    g.append(circ(0, bot, L * .015, ctx.ball(m), OUT, ctx.lw * .6))
    # ribs under canopy
    for k in (-.4, -.2, 0, .2, .4):
        g.append(line(0, yr + L * .08, k * W, yr + L * .005, dk(m, .2), L * .004))
    # canopy
    d = "M%.2f,%.2f C%.2f,%.2f %.2f,%.2f 0,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f Q0,%.2f %.2f,%.2f Z" % (
        -W / 2, yr, -W * .48, yr - dh * .7, -W * .25, yr - dh, yr - dh, W * .25, yr - dh, W * .48, yr - dh * .7, W / 2, yr,
        yr + dh * .12, -W / 2, yr)
    g.append(P_(d, ctx.soft(cloth, "d"), OUT, ctx.lw))
    for k in (-.36, -.2, -.06, .08, .22, .36):
        g.append(P_("M0,%.2f Q%.2f,%.2f %.2f,%.2f" % (yr - dh, k * W * .7, yr - dh * .9, k * W * 1.25, yr + dh * .05),
                    "none", dk(cloth, .25), L * .003, .5))
    g.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (-W * .42, yr - dh * .25, -W * .38, yr - dh * .75, -W * .2,
                                                              yr - dh * .95, -W * .02, yr - dh * .98), "none", SPEC, L * .006, .5))
    # rim band and scallops with pearl pendants
    g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f" % (-W / 2, yr, yr + dh * .12, W / 2, yr), "none", OUT, L * .022))
    g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f" % (-W / 2, yr, yr + dh * .12, W / 2, yr), "none", ctx.metal(m, "y"), L * .016))
    ns = 12
    for i in range(ns):
        x0 = -W / 2 + W * i / ns
        x1 = x0 + W / ns
        y0 = yr + dh * .12 * (1 - ((x0 / (W / 2)) ** 2)) + L * .006
        y1 = yr + dh * .12 * (1 - ((x1 / (W / 2)) ** 2)) + L * .006
        g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (x0, y0, (x0 + x1) / 2, (y0 + y1) / 2 + L * .06, x1, y1),
                    ctx.soft(acc, "y"), OUT, ctx.lw * .6))
        g.append(line(x1, y1, x1, y1 + L * .07, lt(m, .3), L * .0025))
        for j in range(4):
            g.append(circ(x1, y1 + L * .015 * (j + 1), L * .005, "#F4F0E6", OUT, ctx.lw * .2))
        g.append(circ(x1, y1 + L * .075, L * .009, ctx.ball(m), OUT, ctx.lw * .3))
    if P["ornament"] not in ("none", "band", "rings"):
        if P["ornament"] == "filigree":
            g.append(curls_along([(-W * .35, yr - dh * .35), (0, yr - dh * .55), (W * .35, yr - dh * .35)], L * .03, m, L * .004))
        else:
            g.append(medallion(ctx, 0, yr - dh * .45, dh * .32, P["ornament"], P))
    # finial
    g.append(P_("M%.2f,%.2f Q%.2f,%.2f 0,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (
        -L * .03, yr - dh * .95, -L * .04, yr - dh - L * .04, yr - dh - L * .08, L * .04, yr - dh - L * .04, L * .03, yr - dh * .95),
        ctx.metal(m), OUT, ctx.lw * .6))
    g.append(circ(0, yr - dh - L * .09, L * .012, ctx.ball(m), OUT, ctx.lw * .5))
    svg = "".join(g)
    return svg, BB().box(-W / 2 - L * .01, yr - dh - L * .105, W / 2 + L * .01, bot + L * .02).get(L * .005)


def r_flute(ctx, P, L, view):
    body, m, acc = P["body"], P["metal"], P["accent"]
    r = L * .026
    x0, x1 = -L / 2, L / 2
    g = [P_("M%.2f,%.2f L%.2f,%.2f A%.2f,%.2f 0 0 1 %.2f,%.2f L%.2f,%.2f A%.2f,%.2f 0 0 1 %.2f,%.2f Z" % (
        x0 + r * .4, -r, x1 - r * .4, -r, r * .4, r, x1 - r * .4, r, x0 + r * .4, r, r * .4, r, x0 + r * .4, -r),
        ctx.wood(body, "y"), OUT, ctx.lw)]
    g.append(line(x0 + r, -r * .45, x1 - r, -r * .45, SPEC, r * .18, .6))
    for nx in (-.18, .42):
        g.append(line(nx * L, -r, nx * L, r, dk(body, .35), L * .003, .8))
        g.append(line(nx * L + L * .003, -r, nx * L + L * .003, r, lt(body, .5), L * .002, .7))
    holes = [-.33] + [.0 + i * .055 for i in range(6)]
    for i, hx in enumerate(holes):
        rr = r * (.42 if i == 0 else .34)
        g.append(ell(hx * L, -r * .15, rr * 1.15, rr * .8, dk(body, .7), OUT, ctx.lw * .4))
        g.append(P_("M%.2f,%.2f a%.2f,%.2f 0 0 0 %.2f,0" % (hx * L - rr, -r * .15, rr, rr * .7, rr * 2), "none", lt(body, .6), L * .0015, .8))
    # binding bands
    for bx in (-.44, -.26, .36, .46):
        g.append(band(ctx, bx * L, 0, r * 1.06, L * .012, 90, m) if P["ornament"] not in ("none",) else
                 '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="%s" stroke-width="%s"/>' % (
                     bx * L - L * .006, -r, L * .012, 2 * r, ctx.soft(acc, "y"), OUT, n2(ctx.lw * .5)))
    orn = P["ornament"]
    bb = BB().box(x0, -r * 1.1, x1, r * 1.1)
    if orn == "peacock":
        fx, fy = x1 - L * .06, r
        g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f" % (fx, fy, fx + L * .05, fy + L * .12, fx + L * .02, fy + L * .3), "none", OUT, L * .006))
        cx, cy = fx + L * .02, fy + L * .27
        for i in range(14):
            t = i / 13
            yy = fy + L * .05 + t * L * .25
            for sx in (-1, 1):
                g.append(line(cx - L * .01 + t * L * .01, yy, cx - L * .01 + t * L * .01 + sx * L * .035 * math.sin(t * math.pi),
                              yy + L * .02, "#3F7D5A", L * .003, .8))
        g.append(ell(cx, cy, L * .025, L * .035, "#2E7D6B", OUT, ctx.lw * .4))
        g.append(ell(cx, cy + L * .004, L * .016, L * .022, "#C9A227"))
        g.append(ell(cx, cy + L * .006, L * .01, L * .013, "#1E3F9C"))
        g.append(ell(cx, cy + L * .007, L * .005, L * .006, "#111A40"))
        bb.add(cx + L * .05, cy + L * .05).add(cx - L * .05, cy)
    else:
        g.append(tassel(ctx, x0 + L * .04, r * 1.05, L * .12, acc, m))
        bb.add(x0 - L * .04, r + L * .13).add(x0 + L * .1, 0)
        g.append(ornament(ctx, P, (L * .2, 0, r * .8), [], [[(x0 + L * .07, 0), (x0 + L * .2, 0)]]))
    svg = "".join(g)
    if view == "held":
        b = bb.get(L * .01)
        return '<g transform="rotate(-90)">%s</g>' % svg, (b[1], -b[2], b[3], -b[0])
    if view == "alt":
        return crop(ctx, svg, x1 - L * .1 if orn == "peacock" else x0 + L * .1, L * .08 if orn == "peacock" else r * 1.5, L * .15)
    return svg, bb.get(L * .01)


def r_crown(ctx, P, L, view):
    if view == "held":
        return None, None
    m, acc = P["body"], P["accent"]
    gold = P["metal"] if P["body"] == TYPE_BODY["crown"] else P["body"]
    side = view == "alt"
    W = L * .64
    orn = P["ornament"]
    g = []
    bb = BB()
    if orn == "sun" and not side:
        for i in range(20):
            a = math.radians(-180 + i * 9.5 + 4)
            g.append(flame_ray(ctx, a, L * .32, L * (.52 if i % 2 else .45), L * .028).replace("<path", '<path transform="translate(0 %.2f)"' % (-L * .45), 1)
                     if False else '<g transform="translate(0 %.2f)">%s</g>' % (-L * .45, flame_ray(ctx, a, L * .32, L * (.52 if i % 2 else .45), L * .028)))
        g.append(circ(0, -L * .45, L * .34, ctx.ball(gold), OUT, ctx.lw))
        bb.box(-L * .53, -L * .98, L * .53, 0)
    if orn == "peacock":
        fx, fy = -W * .2, -L * .78
        g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f" % (fx, fy, fx - L * .05, fy - L * .2, fx - L * .16, fy - L * .36), "none", OUT, L * .01))
        cx, cy = fx - L * .17, fy - L * .38
        for i in range(16):
            t = i / 15
            bx, by = fx - L * .16 * t, fy - L * .36 * t
            for sx in (-1, 1):
                g.append(line(bx, by, bx + sx * L * .06 * math.sin(t * math.pi) - L * .02, by - L * .03, "#3F7D5A", L * .005, .85))
        g.append(ell(cx, cy, L * .045, L * .06, "#2E7D6B", OUT, ctx.lw * .5, rot=-25))
        g.append(ell(cx, cy + L * .006, L * .03, L * .04, "#C9A227", rot=-25))
        g.append(ell(cx, cy + L * .01, L * .019, L * .025, "#1E3F9C", rot=-25))
        g.append(ell(cx, cy + L * .012, L * .009, L * .011, "#111A40", rot=-25))
        bb.add(cx - L * .07, cy - L * .07)
    sx = .8 if side else 1.0
    tw = W * sx

    def cw(y):  # half width of the cone at height y (negative up)
        t = (-y - L * .12) / (L * .74)
        t = max(0.0, min(1.0, t))
        return tw * (.41 - .31 * (1 - (1 - t) ** 1.6))
    # ear flanges: scalloped fans (front view only)
    if not side:
        for s_ in (-1, 1):
            ox, oy = s_ * tw * .46, -L * .08
            pts = [(ox, oy + L * .04)]
            for i in range(9):
                a = math.radians(-10 - i * 13)
                rr = L * (.2 if i % 2 == 0 else .15)
                pts.append((ox + s_ * rr * math.cos(a), oy + rr * math.sin(a)))
            pts.append((ox, oy - L * .1))
            g.append(P_(smooth(pts, True), ctx.metal(gold, "x" if s_ < 0 else "-x"), OUT, ctx.lw))
            for i in range(0, 9, 2):
                a = math.radians(-10 - i * 13)
                g.append(line(ox, oy, ox + s_ * L * .15 * math.cos(a), oy + L * .15 * math.sin(a), dk(gold, .35), L * .004, .6))
            g.append(gem(ctx, ox + s_ * L * .03, oy - L * .02, L * .022, "#2E8A5E"))
        bb.box(-tw / 2 - L * .2, -L * .3, tw / 2 + L * .2, 0)
    # tall cone with concave sides
    ys = [-L * .12 - L * .74 * i / 20 for i in range(21)]
    cone = [(-cw(y), y) for y in ys] + [(cw(y), y) for y in reversed(ys)]
    g.append(P_(smooth(cone, True), ctx.metal(gold), OUT, ctx.lw))
    for k, fy in enumerate((.34, .5, .64, .76)):
        y = -L * fy
        w = cw(y)
        g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f" % (-w, y, y + L * .02, w, y), "none", OUT, L * .016))
        g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f" % (-w, y, y + L * .02, w, y), "none", ctx.metal(gold, "y"), L * .011))
        nn = max(2, int(w / (L * .03)))
        for j in range(nn):
            px = -w * .8 + j * (w * 1.6) / max(1, nn - 1)
            g.append(circ(px, y + L * .012 * (1 - (px / w) ** 2), L * .006, "#F4F0E6" if k % 2 else "#C42D3A", OUT, ctx.lw * .25))
        # hanging pointed petals under each ring
        for j in range(nn):
            px = -w * .8 + j * (w * 1.6) / max(1, nn - 1)
            yy = y + L * .02
            g.append(P_(pth([(px - L * .01, yy), (px + L * .01, yy), (px, yy + L * .035)]), lt(gold, .15), OUT, ctx.lw * .35))
    g.append(line(-tw * .1, -L * .16, -tw * .04, -L * .8, SPEC, L * .01, .45))
    # crest row of petal plaques
    n_ = 7 if not side else 5
    pw_ = tw / n_ * 1.12
    for i in range(n_):
        px = -tw / 2 + tw * (i + .5) / n_
        h = L * (.17 + .05 * (1 - abs(i - (n_ - 1) / 2) / ((n_ - 1) / 2)))
        d = "M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (
            px - pw_ / 2, -L * .1, px - pw_ * .55, -L * .1 - h * .65, px, -L * .1 - h, px + pw_ * .55, -L * .1 - h * .65,
            px + pw_ / 2, -L * .1)
        g.append(P_(d, ctx.metal(gold, "d"), OUT, ctx.lw * .8))
        g.append(P_(d, "none", lt(gold, .35), L * .004, .7, extra=' transform="translate(%.2f %.2f) scale(.75) translate(%.2f %.2f)"' % (
            px, -L * .1, -px, L * .1)))
        g.append(gem(ctx, px, -L * .1 - h * .42, L * (.018 if i != (n_ - 1) // 2 else .026),
                     ["#C42D3A", "#2E8A5E", "#2E5FA8"][i % 3] if orn == "gems" else ("#C42D3A" if i % 2 == 0 else "#2E8A5E")))
    # base band with gems
    g.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%.2f" fill="%s" stroke="%s" stroke-width="%s"/>' % (
        -tw / 2, -L * .12, tw, L * .12, L * .01, ctx.metal(gold), OUT, n2(ctx.lw)))
    g.append(line(-tw / 2, -L * .105, tw / 2, -L * .105, dk(gold, .4), L * .004))
    g.append(line(-tw / 2, -L * .015, tw / 2, -L * .015, dk(gold, .4), L * .004))
    for k in range(13 if not side else 9):
        gx = -tw * .46 + k * tw * .92 / (12 if not side else 8)
        g.append(circ(gx, -L * .012, L * .006, "#F4F0E6", OUT, ctx.lw * .25))
    g.append(curls_along([(-tw * .45, -L * .06), (tw * .45, -L * .06)], L * .035, gold, L * .004))
    if not side:
        if orn in ("gems", "none", "band", "rings", "sun", "peacock", "filigree"):
            g.append(circ(0, -L * .06, L * .05, ctx.ball(gold), OUT, ctx.lw * .6))
            g.append(gem(ctx, 0, -L * .06, L * .038, acc if acc != DEF_COL["accent"] else "#C42D3A"))
        else:
            g.append(medallion(ctx, 0, -L * .45, L * .065, orn, P))
            g.append(gem(ctx, 0, -L * .06, L * .03, "#C42D3A"))
    else:
        g.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (tw * .45, -L * .06, tw * .7, -L * .02, tw * .65, L * .1,
                                                                  tw * .75, L * .2), "none", acc, L * .03))
        bb.add(tw * .8, L * .22)
    # finial: lotus bud + spike
    fy = -L * .86
    g.append(P_("M%.2f,%.2f Q%.2f,%.2f 0,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (-L * .04, fy + L * .01, -L * .05, fy - L * .05, fy - L * .1,
                                                                       L * .05, fy - L * .05, L * .04, fy + L * .01), ctx.metal(gold, "d"), OUT, ctx.lw * .7))
    g.append(P_(pth([(-L * .012, fy - L * .095), (L * .012, fy - L * .095), (0, -L * 1.02)]), ctx.metal(gold), OUT, ctx.lw * .5))
    g.append(gem(ctx, 0, fy - L * .045, L * .016, "#C42D3A"))
    bb.box(-tw / 2, -L * 1.02, tw / 2, 0)
    return "".join(g), bb.get(L * .02)


def _ladle(ctx, P, L, view):
    """sruva / sruk: a long wooden handle ending in a small shallow cup (Vedic sacrificial ladle)."""
    wood, m, acc = P["wood"] if P["wood"] else P["body"], P["metal"], P["accent"]
    if view == "alt":   # looking into the cup
        r = L * .07
        g = [circ(0, 0, r, ctx.wood(wood, "d"), OUT, ctx.lw), circ(0, 0, r * .72, ctx.rad([(0, lt(acc, .3)), (1, dk(acc, .3))], .45, .45, .6, key=("lad", acc)))]
        g.append(P_(pth([(r * .8, -L * .012), (r * 1.0 + L * .5, -L * .008), (r * 1.0 + L * .5, L * .008), (r * .8, L * .012)]), ctx.wood(wood), OUT, ctx.lw * .7))
        return "".join(g), (-r * 1.05, -r * 1.05, r + L * .52, r * 1.05)
    oy = -L if view == "held" else -L * .5
    g = []
    # handle (vertical, tapering, with carved rings)
    g.append(shaft(ctx, 0, oy + L * .12, oy + L, L * .026, L * .018, wood))
    for k in (.32, .36, .9):
        g.append(band(ctx, 0, oy + L * k, L * .02, L * .012, 0, m))
    g.append(circ(0, oy + L + L * .006, L * .02, ctx.ball(m), OUT, ctx.lw * .5))
    # cup: a shallow spoon-bowl with a pouring lip, seen from the side and slightly above
    cw, ch = L * .085, L * .055
    cy = oy + L * .07
    g.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f 0,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f Z" % (
        -cw, cy, -cw, cy + ch * .9, -cw * .4, cy + ch * 1.1, cy + ch * 1.1, cw * .4, cy + ch * 1.1, cw * 1.15, cy + ch * .5, cw * 1.25, cy - ch * .15),
        ctx.wood(wood, "d"), OUT, ctx.lw * .8))
    g.append(ell(0, cy, cw * 1.02, ch * .32, ctx.wood(lt(wood, .15)), OUT, ctx.lw * .6, rot=-6))
    g.append(ell(-cw * .08, cy + ch * .02, cw * .8, ch * .22, ctx.rad([(0, lt(acc, .35)), (1, dk(acc, .2))], .4, .4, .7, key=("lad2", acc)), rot=-6))
    g.append(circ(cw * 1.3, cy - ch * .05, L * .007, acc, OUT, ctx.lw * .3))   # one drop of ghee at the lip
    g.append(band(ctx, 0, cy + ch * 1.15, L * .022, L * .014, 0, m))
    return "".join(g), BB().box(-cw * 1.05, cy - ch * .5, cw * 1.4, oy + L + L * .03).get(L * .01)


def r_vessel(ctx, P, L, view):
    if P.get("shape") == "ladle":
        return _ladle(ctx, P, L, view)
    body, m = P["body"], P["metal"]
    R = L / 2
    D = L * .42
    orn = P["ornament"]
    if view == "alt":
        g = [circ(0, 0, R * 1.04, ctx.metal(body, "d"), OUT, ctx.lw)]
        g.append(circ(0, 0, R * .93, ctx.rad([(0, lt(body, .15)), (.6, dk(body, .2)), (1, dk(body, .5))], .55, .58, .6, key=("vin", body))))
        if orn == "sun":
            g.append(soft_glow(0, 0, R * .8, "#FFD86B", 6, .12))
        g.append(circ(0, 0, R * .98, "none", lt(body, .4), R * .02, .8))
        return "".join(g), (-R * 1.06, -R * 1.06, R * 1.06, R * 1.06)
    g = []
    oy = -D - L * .05 if view == "held" else 0
    d = "M%.2f,%.2f C%.2f,%.2f %.2f,%.2f 0,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f Z" % (
        -R, oy, -R, oy + D * .75, -R * .55, oy + D, oy + D, R * .55, oy + D, R, oy + D * .75, R, oy)
    g.append(P_("M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f L%.2f,%.2f Z" % (-R * .3, oy + D * .95, R * .3, oy + D * .95, R * .36,
                                                                  oy + D + L * .04, -R * .36, oy + D + L * .04),
                ctx.metal(body), OUT, ctx.lw * .8))
    g.append(P_(d, ctx.metal(body), OUT, ctx.lw))
    # incised bands
    for k in (.18, .32):
        g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f" % (-R * .985, oy + D * k, oy + D * k + R * .12, R * .985, oy + D * k),
                    "none", dk(body, .4), L * .005, .7))
    if orn in ("filigree",):
        g.append(curls_along([(-R * .85, oy + D * .25), (R * .85, oy + D * .25)], L * .045, m, L * .005))
    elif orn == "gems":
        for i in range(-3, 4):
            g.append(gem(ctx, i * R * .25, oy + D * .25 + R * .05 * (1 - abs(i) / 3), L * .02, "#C42D3A" if i % 2 else "#2E8A5E"))
    elif orn in ("band", "rings"):
        g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f" % (-R * .97, oy + D * .25, oy + D * .25 + R * .12, R * .97, oy + D * .25),
                    "none", ctx.metal(m, "y"), L * .03))
    elif orn != "none":
        g.append(medallion(ctx, 0, oy + D * .5, D * .24, orn, P))
    # rim (ellipse) + interior
    g.append(ell(0, oy, R, R * .2, ctx.metal(lt(body, .1), "y"), OUT, ctx.lw))
    g.append(ell(0, oy + R * .015, R * .92, R * .16, ctx.lin([(0, dk(body, .55)), (1, dk(body, .2))], 0, 0, 0, 1, key=("vint", body))))
    if orn == "sun":
        g.append(soft_glow(0, oy - L * .05, R * .7, "#FFD86B", 7, .1))
    g.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (-R * .78, oy + D * .15, -R * .8, oy + D * .5, -R * .55,
                                                              oy + D * .78, -R * .3, oy + D * .85), "none", SPEC, L * .012, .5))
    return "".join(g), BB().box(-R * 1.01, oy - R * .22 - (L * .25 if orn == "sun" else 0), R * 1.01, oy + D + L * .045).get(L * .01)


def r_kamandalu(ctx, P, L, view):
    body, m = P["body"], P["metal"]
    if view == "alt":
        R = L * .28
        g = [circ(0, 0, R, ctx.softball(body), OUT, ctx.lw)]
        g.append(P_("M%.2f,%.2f L%.2f,%.2f" % (R * .5, -R * .2, R * 1.5, -R * .55), "none", OUT, L * .05))
        g.append(P_("M%.2f,%.2f L%.2f,%.2f" % (R * .5, -R * .2, R * 1.5, -R * .55), "none", body, L * .036))
        g.append(circ(0, 0, R * .36, ctx.metal(m, "d"), OUT, ctx.lw * .7))
        g.append(circ(0, 0, R * .26, dk(body, .7)))
        g.append(line(-R * .36, 0, R * .36, 0, OUT, L * .03))
        g.append(line(-R * .36, 0, R * .36, 0, ctx.metal(m), L * .02))
        return "".join(g), (-R * 1.05, -R * 1.05, R * 1.6, R * 1.05)
    R = L * .3
    cy = L * .66
    ny = L * .3
    g = []
    # spout
    sp = "M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (R * .7, cy - R * .2, R * 1.2, cy - R * .4, R * 1.15, ny + L * .05, R * 1.45, ny - L * .02)
    g.append(P_(sp, "none", OUT, L * .055))
    g.append(P_(sp, "none", ctx.wood(body, "y"), L * .04))
    g.append(ell(R * 1.45, ny - L * .02, L * .022, L * .012, dk(body, .6), OUT, ctx.lw * .5, rot=-30))
    # handle
    hd = "M%.2f,%.2f C%.2f,%.2f %.2f,%.2f 0,0 C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (-R * .42, ny + L * .03, -R * .5, ny - L * .2,
                                                                         -R * .2, -L * .02, R * .2, -L * .02, R * .5, ny - L * .2, R * .42, ny + L * .03)
    g.append(P_(hd, "none", OUT, L * .035))
    g.append(P_(hd, "none", ctx.metal(m, "y") if P["ornament"] != "none" else ctx.wood(body, "y"), L * .022))
    # neck + body
    g.append(P_(pth([(-R * .32, ny), (R * .32, ny), (R * .42, cy - R * .8), (-R * .42, cy - R * .8)]), ctx.wood(body), OUT, ctx.lw))
    g.append(ell(0, cy, R, R * .92, ctx.softball(body), OUT, ctx.lw))
    g.append(ell(0, ny, R * .38, R * .1, ctx.metal(m, "y"), OUT, ctx.lw * .7))
    g.append(ell(0, ny - R * .01, R * .28, R * .06, dk(body, .7)))
    g.append(band(ctx, 0, cy - R * .82, R * .44, L * .025, 0, m))
    g.append(ornament(ctx, P, (0, cy + R * .1, R * .28), [(0, cy - R * .4, R * .82, 0)],
                      [[(-R * .8, cy - R * .35), (R * .8, cy - R * .35)]]))
    g.append(ell(-R * .45, cy - R * .38, R * .2, R * .1, SPEC, op=.5, rot=-35))
    g.append(ell(0, cy + R * .95, R * .45, R * .07, dk(body, .3), OUT, ctx.lw * .5))
    return "".join(g), BB().box(-R * 1.02, -L * .04, R * 1.55, cy + R * 1.03).get(L * .01)


def r_garland(ctx, P, L, view):
    if view == "held":
        return None, None
    a, b = P["body"], P["accent"] if P["accent"] != DEF_COL["accent"] else "#E2522C"
    leaf = "#557A38"
    orn = P["ornament"]
    pts = []
    for i in range(61):
        th = i / 60 * math.pi
        pts.append((L * .24 * math.cos(th), L * .86 * math.sin(th) ** .85))
    g = [P_(smooth(pts), "none", dk(leaf, .3), L * .006)]
    step = 2
    for i in range(0, 61, step):
        x, y = pts[i]
        if i % 6 == 3:
            for s in (-1, 1):
                g.append(ell(x + s * L * .018, y, L * .016, L * .006, ctx.soft(leaf), OUT, ctx.lw * .3, rot=s * 30))
    for i in range(0, 61, step):
        x, y = pts[i]
        big = orn == "lotus" and i % 10 == 0
        r = L * (.03 if big else .02)
        col = (a if (i // step) % 3 else b) if not big else "#E995AA"
        for k in range(8 if not big else 7):
            ang = k * 360 / (8 if not big else 7)
            g.append(ell(x + math.cos(math.radians(ang)) * r * .55, y + math.sin(math.radians(ang)) * r * .55, r * .48, r * .3,
                         ctx.softball(col), OUT, ctx.lw * .25, rot=ang))
        g.append(circ(x, y, r * .32, lt(col, .4) if not big else "#F0C93A", OUT, ctx.lw * .2))
        if orn == "gems" and (i // step) % 4 == 1:
            g.append(gem(ctx, x, y + r * .9, r * .5, "#2E5FA8"))
    by = L * .86
    g.append(tassel(ctx, 0, by + L * .025, L * .12, b, P["metal"]))
    g.append(circ(0, by + L * .02, L * .03, ctx.softball(a), OUT, ctx.lw * .4))
    svg = "".join(g)
    if view == "alt":
        return crop(ctx, svg, 0, by, L * .14)
    return svg, BB().box(-L * .28, -L * .04, L * .28, by + L * .16).get(L * .005)


def r_shield(ctx, P, L, view):
    body, m, acc = P["body"], P["metal"], P["accent"]
    R = L / 2
    orn = P["ornament"]
    if view == "alt":
        d = "M%.2f,%.2f Q%.2f,0 %.2f,%.2f L%.2f,%.2f Q%.2f,0 %.2f,%.2f Z" % (
            -R * .02, -R, R * .2, -R * .02, R, R * .06, R, R * .26, R * .06, -R)
        g = [P_(d, ctx.soft(body), OUT, ctx.lw)]
        g.append(P_("M%.2f,%.2f Q%.2f,0 %.2f,%.2f" % (R * .02, -R * .98, R * .24, R * .02, R * .98), "none", ctx.metal(m), R * .05))
        g.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (R * .1, -R * .2, R * .35, -R * .2, R * .35, R * .2, R * .1, R * .2),
                    "none", acc, R * .05))
        g.append(ell(-R * .02, 0, R * .07, R * .14, ctx.ball(m), OUT, ctx.lw * .5))
        return "".join(g), (-R * .12, -R * 1.02, R * .4, R * 1.02)
    g = [circ(0, 0, R, ctx.softball(body), OUT, ctx.lw)]
    g.append(circ(0, 0, R * .94, "none", ctx.metal(m, "d"), R * .1))
    g.append(circ(0, 0, R * .99, "none", OUT, ctx.lw * .5))
    g.append(circ(0, 0, R * .88, "none", OUT, ctx.lw * .5, .7))
    for i in range(24):
        a = math.radians(i * 15)
        g.append(circ(math.cos(a) * R * .94, math.sin(a) * R * .94, R * .02, ctx.ball(m), OUT, ctx.lw * .2))
    if orn in ("filigree",):
        pts = [(math.cos(math.radians(a)) * R * .7, math.sin(math.radians(a)) * R * .7) for a in range(0, 361, 6)]
        g.append(curls_along(pts, R * .1, m, R * .015))
    elif orn == "gems":
        for i in range(8):
            a = math.radians(i * 45 + 22.5)
            g.append(gem(ctx, math.cos(a) * R * .65, math.sin(a) * R * .65, R * .06, "#C42D3A" if i % 2 else "#2E8A5E"))
    elif orn not in ("none", "band", "rings"):
        g.append(emblem(ctx, orn, 0, 0, R * 1.3, m, 2.2))
    for i in range(4):
        a = math.radians(45 + i * 90)
        g.append(circ(math.cos(a) * R * .55, math.sin(a) * R * .55, R * .085, ctx.ball(m), OUT, ctx.lw * .5))
    if orn in ("none", "band", "rings", "filigree", "gems"):
        g.append(circ(0, 0, R * .2, ctx.ball(m), OUT, ctx.lw * .6))
        for i in range(8):
            g.append(ell(math.cos(math.radians(i * 45)) * R * .25, math.sin(math.radians(i * 45)) * R * .25, R * .07, R * .035,
                         ctx.metal(m, "d"), OUT, ctx.lw * .3, rot=i * 45))
    g.append(P_("M%.2f,%.2f A%.2f,%.2f 0 0 1 %.2f,%.2f" % (-R * .75, -R * .3, R * .8, R * .8, -R * .2, -R * .78), "none", SPEC, R * .03, .4))
    return "".join(g), (-R * 1.01, -R * 1.01, R * 1.01, R * 1.01)


def r_plough(ctx, P, L, view):
    wood, m = P["body"], P["metal"]
    bot, top = .35 * L, -.6 * L
    w = L * .028
    g = [shaft(ctx, 0, top, bot, w, w * 1.1, wood, grain_n=3)]
    g.append(circ(0, bot, w * .7, ctx.ball(m), OUT, ctx.lw * .6))
    beam = "M0,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (top + L * .02, L * .04, top - L * .06, L * .15, top - L * .06, L * .2, top + L * .03)
    g.append(P_(beam, "none", OUT, w * 1.25))
    g.append(P_(beam, "none", ctx.wood(wood, "y"), w * .95))
    share = "M%.2f,%.2f L%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f Z" % (
        L * .175, top + L * .02, L * .225, top + L * .01, L * .25, top + L * .08, L * .24, top + L * .15, L * .21, top + L * .22,
        L * .205, top + L * .14, L * .19, top + L * .08, L * .175, top + L * .02)
    g.append(P_(share, ctx.metal(P["metal"]), OUT, ctx.lw))
    g.append(P_("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (L * .215, top + L * .03, L * .235, top + L * .08, L * .225,
                                                              top + L * .14, L * .212, top + L * .19), "none", SPEC, L * .004, .7))
    g.append(band(ctx, L * .2, top + L * .025, w * .75, L * .02, 20, m))
    g.append(ornament(ctx, P, (L * .02, top + L * .02, w * .9),
                      [(0, top + L * .15, w * .62, 0), (0, -L * .06, w * .62, 0), (0, L * .06, w * .62, 0), (0, bot - L * .05, w * .62, 0)],
                      [[(0, top + L * .2), (0, top + L * .4)]], always_bands=True))
    svg = "".join(g)
    if view == "alt":
        return crop(ctx, svg, L * .14, top + L * .07, L * .15)
    return svg, BB().box(-w, top - L * .055, L * .255, bot + w * .7).get(L * .01)


def r_noose(ctx, P, L, view):
    rope, m = P["body"], P["metal"]
    coils = 1 if L <= 150 else (2 if L <= 260 else 3)   # a long rope is carried coiled, not as one huge loop
    L = min(L, 110.0)
    r = L * .14
    ky = -L * .22
    lc = ky - r * .95
    orn = P["ornament"]
    serp = orn == "serpent"
    col = rope if not serp else ("#3E6B3A" if rope == TYPE_BODY["noose"] else rope)
    loop = []
    for i in range(41):
        th = math.pi / 2 + i / 40 * 2 * math.pi
        loop.append((r * math.cos(th) * (1 + .05 * math.sin(3 * th)), lc + r * math.sin(th) * 1.05))
    path = smooth([(0, L * .03), (L * .01, -L * .08), (0, ky)] + loop + [(0, ky), (L * .05, ky + L * .06), (L * .1, ky + L * .2), (L * .08, ky + L * .3)])
    w = L * .02
    g = [P_(path, "none", OUT, w * 1.35), P_(path, "none", ctx.lin([(0, lt(col, .3)), (1, dk(col, .2))], 0, 0, 1, 1, key=("rope", col)), w)]
    g.append(P_(path, "none", dk(col, .45), w * .9, .55, extra=' stroke-dasharray="%s %s"' % (n2(w * .55), n2(w * .65))))
    g.append(P_(path, "none", lt(col, .55), w * .18, .55, extra=' transform="translate(%.2f %.2f)"' % (-w * .2, -w * .2)))
    for k in range(1, coils):   # extra coils lying inside the main loop
        rr = r * (1 - .14 * k)
        cpts = [(rr * math.cos(math.pi / 2 + i / 40 * 2 * math.pi) + r * .04 * k, lc + r * .05 * k + rr * math.sin(math.pi / 2 + i / 40 * 2 * math.pi) * 1.05) for i in range(41)]
        cd = smooth(cpts, True)
        g.append(P_(cd, "none", OUT, w * 1.35))
        g.append(P_(cd, "none", ctx.lin([(0, lt(col, .3)), (1, dk(col, .2))], 0, 0, 1, 1, key=("rope", col)), w))
        g.append(P_(cd, "none", dk(col, .45), w * .9, .55, extra=' stroke-dasharray="%s %s"' % (n2(w * .55), n2(w * .65))))
    # knot
    g.append(ell(0, ky, w * 1.3, w * 1.6, ctx.softball(col), OUT, ctx.lw * .6))
    g.append(line(-w, ky - w * .5, w, ky + w * .4, dk(col, .5), w * .25, .7))
    # end: weight or serpent head
    ex, ey = L * .08, ky + L * .3
    if serp:
        g.append(ell(ex, ey + w, w * 1.6, w * 2.2, col, OUT, ctx.lw * .6, rot=-15))
        g.append(circ(ex - w * .5, ey + w * .4, w * .25, "#E0B030"))
    else:
        g.append(circ(ex, ey + w, w * 1.5, ctx.ball(m), OUT, ctx.lw * .6))
    # handle toggle
    g.append(P_(pth([(-w * 1.1, L * .02), (w * 1.1, L * .02), (w * .9, L * .1), (-w * .9, L * .1)]), ctx.wood(P["wood"]), OUT, ctx.lw * .7))
    g.append(band(ctx, 0, L * .025, w * 1.15, L * .012, 0, m))
    g.append(band(ctx, 0, L * .1, w * 1.0, L * .012, 0, m))
    if orn not in ("none", "serpent", "band", "rings"):
        g.append(medallion(ctx, 0, lc - r * 1.05, r * .2, orn, P))
    svg = "".join(g)
    if view == "alt":
        return crop(ctx, svg, 0, ky, L * .08)
    return svg, BB().box(-r * 1.1, lc - r * 1.3, max(r * 1.1, L * .12), L * .11).get(L * .01)


def r_staff(ctx, P, L, view):
    wood, m = P["body"], P["metal"]
    bot, top = .6 * L, -.4 * L
    w = L * .02
    g = [shaft(ctx, 0, top + L * .03, bot, w * .9, w * 1.05, wood, grain_n=3)]
    for k in (.22, .45, .68):
        y = top + L * k
        g.append(ell(0, y, w * .62, w * .32, ctx.wood(wood, "y"), OUT, ctx.lw * .5))
    g.append(P_(pth([(-w * .55, bot - L * .04), (w * .55, bot - L * .04), (w * .45, bot), (-w * .45, bot)]), ctx.metal(m), OUT, ctx.lw * .5))
    orn = P["ornament"]
    ty = top + L * .03
    bb = BB().box(-w, top - L * .02, w, bot)
    if orn == "serpent":
        pts = []
        for i in range(40):
            t = i / 39
            pts.append((math.sin(t * math.pi * 5) * w * .9, ty + L * .25 - t * L * .25))
        sc = "#3E6B3A"
        g.append(P_(smooth(pts), "none", OUT, w * .75))
        g.append(P_(smooth(pts), "none", sc, w * .55))
        g.append(ell(w * .3, ty - L * .035, w * 1.2, w * 1.5, sc, OUT, ctx.lw * .5))
        g.append(circ(w * .1, ty - L * .04, w * .2, "#E0B030"))
        bb.add(-w * 1.5, ty - L * .06).add(w * 1.6, 0)
    elif orn == "sun":
        g.append('<g transform="translate(0 %.2f)">%s</g>' % (ty - L * .04, emblem(ctx, "sun", 0, 0, L * .08, m)))
        bb.add(-L * .04, ty - L * .085).add(L * .04, 0)
    elif orn == "lotus":
        g.append(emblem(ctx, "lotus", 0, ty - L * .03, L * .07, "#E995AA"))
        bb.add(-L * .035, ty - L * .07).add(L * .035, 0)
    elif orn == "flag":
        g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (
            w * .4, ty, L * .08, ty + L * .01, L * .12, ty - L * .01, L * .07, ty + L * .04, w * .4, ty + L * .06),
            ctx.soft(P["accent"]), OUT, ctx.lw * .5))
        g.append(circ(0, ty - L * .005, w * .7, ctx.ball(m), OUT, ctx.lw * .5))
        bb.add(L * .125, ty)
    else:
        g.append(P_("M%.2f,%.2f Q%.2f,%.2f 0,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (
            -w * .6, ty, -w * 1.2, ty - L * .02, ty - L * .045, w * 1.2, ty - L * .02, w * .6, ty), ctx.metal(m, "d"), OUT, ctx.lw * .6))
        g.append(circ(0, ty - L * .05, w * .5, ctx.ball(m), OUT, ctx.lw * .5))
        bb.add(-w * 1.2, ty - L * .06)
    g.append(ornament(ctx, P, (0, ty + L * .07, w * 1.1) if orn not in ("serpent", "sun", "lotus", "flag") else None,
                      [(0, ty + L * .01, w * .6, 0), (0, -L * .04, w * .6, 0), (0, L * .04, w * .6, 0)],
                      [[(0, ty + L * .02), (0, ty + L * .12)]]))
    svg = "".join(g)
    if view == "alt":
        return crop(ctx, svg, 0, ty + L * .02, L * .1)
    return svg, bb.get(L * .01)


def r_vajra(ctx, P, L, view):
    m = P["body"] if P["body"] != TYPE_BODY["vajra"] else P["metal"]
    H = L / 2
    g = []
    if view == "alt":
        R = L * .13
        g.append(circ(0, 0, R * 1.05, ctx.ball(m), OUT, ctx.lw))
        for i in range(4):
            a = math.radians(45 + i * 90)
            g.append(ell(math.cos(a) * R * .65, math.sin(a) * R * .65, R * .25, R * .14, ctx.metal(m, "d"), OUT, ctx.lw * .6, rot=45 + i * 90))
        g.append(circ(0, 0, R * .25, ctx.ball(m), OUT, ctx.lw * .6))
        return "".join(g), (-R * 1.1, -R * 1.1, R * 1.1, R * 1.1)
    for s in (-1, 1):
        y0 = s * L * .1
        tip = s * H
        for sx in (-1, 1):
            d = "M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (sx * L * .05, y0, sx * L * .16, y0 + s * L * .1, sx * L * .12,
                                                             y0 + s * L * .3, 0, tip - s * L * .03)
            g.append(P_(d, "none", OUT, L * .032))
            g.append(P_(d, "none", ctx.metal(m), L * .022))
            g.append(P_(d, "none", SPEC, L * .005, .5, extra=' transform="translate(-%.2f 0)"' % (L * .004)))
        g.append(P_(pth([(-L * .014, y0), (L * .014, y0), (0, tip)]), ctx.metal(m), OUT, ctx.lw * .8))
        g.append(circ(0, tip, L * .012, ctx.ball(m), OUT, ctx.lw * .5))
        for i, a in enumerate((-55, -25, 0, 25, 55)):
            x = math.sin(math.radians(a)) * L * .05
            g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (
                x - L * .025, s * L * .045, x - L * .028, s * L * .09, x, s * L * .11, x + L * .028, s * L * .09, x + L * .025,
                s * L * .045), ctx.metal(m, "d"), OUT, ctx.lw * .5))
    g.append(P_(pth([(-L * .03, -L * .05), (L * .03, -L * .05), (L * .03, L * .05), (-L * .03, L * .05)]), ctx.metal(m), OUT, ctx.lw * .6))
    for y in (-L * .05, 0, L * .05):
        g.append(ell(0, y, L * .045, L * .014, ctx.metal(m, "y"), OUT, ctx.lw * .5))
    if P["ornament"] == "gems":
        g.append(gem(ctx, 0, 0, L * .025, "#C42D3A"))
    return "".join(g), BB().box(-L * .16, -H - L * .015, L * .16, H + L * .015).get(L * .01)


def r_lotus(ctx, P, L, view):
    pc = P["body"]
    leaf = "#557A38"
    if view == "alt":
        R = L * .2
        g = []
        for layer, (rr, n_, off) in enumerate(((1.0, 10, 0), (.75, 8, 18), (.5, 6, 0))):
            for i in range(n_):
                a = math.radians(i * 360 / n_ + off)
                g.append(ell(math.cos(a) * R * rr * .55, math.sin(a) * R * rr * .55, R * rr * .45, R * rr * .2,
                             ctx.softball(lt(pc, .12 * layer)), OUT, ctx.lw * .4, rot=math.degrees(a)))
        g.append(circ(0, 0, R * .22, ctx.softball("#D8C24A"), OUT, ctx.lw * .5))
        for i in range(7):
            a = math.radians(i * 51)
            g.append(circ(math.cos(a) * R * .12, math.sin(a) * R * .12, R * .025, dk("#D8C24A", .4)))
        return "".join(g), (-R * 1.02, -R * 1.02, R * 1.02, R * 1.02)
    fy = -.62 * L
    bot = .38 * L
    g = [P_("M0,%.2f C%.2f,%.2f %.2f,%.2f 0,%.2f" % (bot, L * .04, bot - L * .3, -L * .03, fy + L * .4, fy + L * .08), "none", OUT, L * .028)]
    g.append(P_("M0,%.2f C%.2f,%.2f %.2f,%.2f 0,%.2f" % (bot, L * .04, bot - L * .3, -L * .03, fy + L * .4, fy + L * .08), "none", ctx.soft(leaf), L * .02))
    for i in range(6):
        y = bot - L * .1 - i * L * .1
        g.append(circ(L * .012 * math.sin(i), y, L * .003, dk(leaf, .4), op=.6))
    # petals: back, side, front
    PW, PH = L * .085, L * .25

    def petal(x, y, ang, col, sc=1.0):
        d = "M0,0 C%.2f,%.2f %.2f,%.2f 0,%.2f C%.2f,%.2f %.2f,%.2f 0,0 Z" % (
            PW * sc, -PH * sc * .2, PW * sc * .9, -PH * sc * .75, -PH * sc, -PW * sc * .9, -PH * sc * .75, -PW * sc, -PH * sc * .2)
        grad = ctx.lin([(0, lt(col, .5)), (.6, col), (1, dk(col, .1))], 0, 1, 0, 0, key=("petal", col))
        vein = "M0,%.2f Q%.2f,%.2f 0,%.2f" % (-PH * sc * .1, PW * sc * .1, -PH * sc * .5, -PH * sc * .9)
        return '<g transform="translate(%.2f %.2f) rotate(%.1f)">%s%s</g>' % (
            x, y, ang, P_(d, grad, OUT, ctx.lw * .6), P_(vein, "none", dk(col, .2), ctx.lw * .4, .6))
    base = fy + L * .1
    for a in (-75, 75):
        g.append(petal(0, base, a, dk(pc, .12), .85))
    for a in (-50, 50, -25, 25):
        g.append(petal(0, base, a, pc if abs(a) == 50 else lt(pc, .1), .95))
    g.append(petal(0, base, 0, lt(pc, .18), 1.0))
    g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f" % (-L * .05, base + L * .005, base + L * .04, L * .05, base + L * .005),
                ctx.soft(dk(leaf, .1)), OUT, ctx.lw * .5))
    svg = "".join(g)
    return svg, BB().box(-L * .27, fy - L * .17, L * .27, bot).get(L * .01)


def _die(ctx, x, y, ln, w, col, pips, rot=0):
    """Oblong pasaka die in a simple oblique view; returns svg."""
    dx, dy = w * .55, -w * .4
    top = [(0, 0), (ln, 0), (ln + dx, dy), (dx, dy)]
    front = [(0, 0), (ln, 0), (ln, w), (0, w)]
    end = [(ln, 0), (ln + dx, dy), (ln + dx, dy + w), (ln, w)]
    s = P_(pth(front), lt(col, .05), OUT, ln * .02)
    s += P_(pth(top), lt(col, .35), OUT, ln * .02)
    s += P_(pth(end), cl(dk(col, .2), .3), OUT, ln * .02)
    for k in range(pips):
        px = ln * (k + 1) / (pips + 1)
        s += circ(px, w / 2, w * .17, "none", dk(col, .6), w * .07) + circ(px, w / 2, w * .05, dk(col, .6))
    for k in range(min(4, pips + 1)):
        px = ln * (k + 1) / (min(4, pips + 1) + 1) + dx * .5
        s += ell(px, dy * .5, w * .14, w * .08, "none", dk(col, .5), w * .05)
    return '<g transform="translate(%.2f %.2f) rotate(%.1f)">%s</g>' % (x, y, rot, s)


def r_dice(ctx, P, L, view):
    col = P["body"]
    ln, w = L, L * .24
    if view == "alt":
        g = []
        for i in range(4):
            y = i * w * 1.5
            g.append('<rect x="0" y="%.2f" width="%.2f" height="%.2f" rx="%.2f" fill="%s" stroke="%s" stroke-width="%s"/>' % (
                y, ln, w, w * .1, ctx.soft(col, "y"), OUT, n2(ln * .015)))
            for k in range(i + 1):
                px = ln * (k + 1) / (i + 2)
                g.append(circ(px, y + w / 2, w * .2, "none", dk(col, .6), w * .07) + circ(px, y + w / 2, w * .06, dk(col, .6)))
        return "".join(g), (-ln * .05, -w * .1, ln * 1.05, w * 1.5 * 3 + w * 1.1)
    if view == "held":
        g = _die(ctx, -ln * .45, -w * 1.2, ln, w, col, 3, -12) + _die(ctx, -ln * .5, -w * .3, ln, w, col, 1, 6)
        return g, (-ln * .55, -w * 2.2 - ln * .2, ln * .7, w * 1.3 + ln * .1)
    cloth = P["cloth"] if P["cloth"] != DEF_COL["cloth"] else "#7A2E2A"
    g = []
    cw, ch = ln * 3.4, ln * 1.5
    g.append(P_(pth([(-cw * .5, ch * .1), (cw * .5, ch * .1), (cw * .62, -ch * .5), (-cw * .38, -ch * .5)]), ctx.soft(cloth, "y"), OUT, ln * .015))
    g.append(P_(pth([(-cw * .44, ch * .04), (cw * .44, ch * .04), (cw * .55, -ch * .44), (-cw * .32, -ch * .44)]), "none", P["metal"], ln * .02))
    g.append(line(-cw * .44 + cw * .44, ch * .04, cw * .06 + .11 * cw, -ch * .44, P["metal"], ln * .012, .8))
    g.append(line(-cw * .32 - cw * .06 * 0 - cw * .06, -ch * .2, cw * .5, -ch * .2, P["metal"], ln * .012, .8))
    g.append(_die(ctx, -ln * 1.2, -ch * .3, ln, w, col, 4, -8))
    g.append(_die(ctx, -ln * .1, -ch * .15, ln, w, col, 2, 14))
    g.append(_die(ctx, ln * .3, -ch * .4, ln, w, col, 3, -24))
    return "".join(g), BB().box(-cw * .52, -ch * .75, cw * .64, ch * .14).get(ln * .02)


def r_rosary(ctx, P, L, view):
    col = P["body"]
    acc = P["accent"]
    n = 54
    pts = []
    for i in range(n + 1):
        t = i / n * 2 * math.pi
        x = L * .13 * math.sin(t)
        y = L * .44 * (1 - math.cos(t)) / 2 ** 1.0 * (.95 + .05 * math.cos(t))
        pts.append((x, y))
    bead = ctx.rad([(0, lt(col, .6)), (.35, lt(col, .1)), (.75, col), (1, dk(col, .4))], .38, .32, .7, key=("bead", col))
    g = [P_(smooth(pts), "none", dk(acc, .2), L * .004)]
    br = L * .0125
    for i, (x, y) in enumerate(pts[1:-1]):
        g.append(circ(x, y, br, bead, OUT, ctx.lw * .3))
        g.append(line(x - br * .3, y - br * .7, x - br * .3, y + br * .7, dk(col, .5), br * .15, .6))
    my = L * .44
    g.append(circ(0, my + br * 1.6, br * 1.5, ctx.ball(P["metal"]) if P["ornament"] != "none" else bead, OUT, ctx.lw * .4))
    g.append(tassel(ctx, 0, my + br * 3.2, L * .1, acc, P["metal"]))
    g.append(line(0, -L * .01, 0, L * .0, OUT, L * .004))
    svg = "".join(g)
    if view == "alt":
        return crop(ctx, svg, 0, my, L * .07)
    return svg, BB().box(-L * .15, -L * .02, L * .15, my + br * 3.2 + L * .11).get(L * .01)


def r_pot(ctx, P, L, view):
    body, m = P["body"], P["metal"]
    R = L * .4
    if view == "alt":
        g = [circ(0, 0, R, ctx.softball(body), OUT, ctx.lw), circ(0, 0, R * .4, ctx.metal(body, "d"), OUT, ctx.lw * .8),
             circ(0, 0, R * .3, dk(body, .7))]
        return "".join(g), (-R * 1.02, -R * 1.02, R * 1.02, R * 1.02)
    cy = -L * .38
    g = []
    g.append(ell(0, -L * .02, R * .45, L * .03, dk(body, .2), OUT, ctx.lw * .6))
    g.append(P_(pth([(-R * .32, -L * .78), (R * .32, -L * .78), (R * .45, cy - R * .6), (-R * .45, cy - R * .6)]), ctx.soft(body), OUT, ctx.lw))
    g.append(ell(0, cy, R, R * .92, ctx.softball(body), OUT, ctx.lw))
    g.append(P_("M%.2f,%.2f L%.2f,%.2f Q%.2f,%.2f %.2f,%.2f L%.2f,%.2f Q%.2f,%.2f %.2f,%.2f Z" % (
        -R * .32, -L * .78, -R * .48, -L * .86, 0, -L * .9, R * .48, -L * .86, R * .32, -L * .78, 0, -L * .8, -R * .32, -L * .78),
        ctx.soft(body, "y"), OUT, ctx.lw))
    g.append(ell(0, -L * .86, R * .48, R * .08, dk(body, .5), OUT, ctx.lw * .7))
    for k in (-.2, .1):
        g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f" % (-R * .97, cy + R * k, cy + R * k + R * .15, R * .97, cy + R * k), "none", dk(body, .4), L * .006, .7))
    orn = P["ornament"]
    if orn == "lotus":
        for i, a in enumerate((-60, -30, 0, 30, 60)):
            g.append('<g transform="translate(%.2f %.2f)">%s</g>' % (math.sin(math.radians(a)) * R * .55, cy + R * .2,
                                                                     emblem(ctx, "lotus", 0, 0, R * .3, P["metal"])))
    else:
        g.append(ornament(ctx, P, (0, cy + R * .05, R * .26), [], [[(-R * .9, cy - R * .25), (R * .9, cy - R * .25)]]))
        if orn in ("band", "rings"):
            g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f" % (-R * .97, cy - R * .05, cy + R * .12, R * .97, cy - R * .05), "none", ctx.metal(m, "y"), L * .03))
    g.append(ell(-R * .45, cy - R * .4, R * .22, R * .12, SPEC, op=.45, rot=-35))
    return "".join(g), BB().box(-R * 1.01, -L * .92, R * 1.01, 0).get(L * .01)


def r_lamp(ctx, P, L, view):
    m = P["body"]
    if view == "alt":
        g = [P_("M%.2f,0 C%.2f,%.2f %.2f,%.2f %.2f,0 C%.2f,%.2f %.2f,%.2f %.2f,0 Z" % (
            -L * .25, -L * .25, -L * .2, L * .15, -L * .22, L * .4, L * .15, L * .2, L * .1, -L * .25, L * .2), ctx.metal(m, "d"), OUT, ctx.lw)]
        g.append(soft_glow(L * .32, 0, L * .2, "#FFD36B", 6, .12))
        g.append(circ(L * .32, 0, L * .04, "#FFF3B0"))
        return "".join(g), (-L * .3, -L * .3, L * .52, L * .3)
    oy = L * .45 if view == "held" else 0
    g = []
    g.append(ell(0, oy, L * .25, L * .05, ctx.metal(m, "y"), OUT, ctx.lw))
    g.append(P_(pth([(-L * .25, oy), (L * .25, oy), (L * .23, oy - L * .05), (-L * .23, oy - L * .05)]), ctx.metal(m), OUT, ctx.lw))
    g.append(ell(0, oy - L * .05, L * .23, L * .045, ctx.metal(m, "y"), OUT, ctx.lw * .8))
    g.append(shaft(ctx, 0, oy - L * .55, oy - L * .07, L * .05, L * .07, m, kind="metal"))
    for y in (oy - L * .2, oy - L * .35):
        g.append(ell(0, y, L * .05, L * .02, ctx.ball(m), OUT, ctx.lw * .6))
    by = oy - L * .58
    d = "M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f L%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f Z" % (
        -L * .25, by - L * .03, -L * .22, by + L * .08, L * .12, by + L * .08, L * .25, by - L * .02, L * .36, by - L * .07,
        L * .2, by - L * .05, L * .05, by - L * .05, -L * .25, by - L * .03)
    g.append(P_(d, ctx.metal(m), OUT, ctx.lw))
    g.append(ell(-L * .01, by - L * .04, L * .22, L * .025, dk(m, .5), OUT, ctx.lw * .5))
    g.append(ornament(ctx, P, (0, by + L * .02, L * .035), [], []))
    g.append(line(L * .3, by - L * .06, L * .34, by - L * .1, "#3A2A20", L * .012))
    g.append(flame(ctx, L * .34, by - L * .09, L * .3))
    svg = "".join(g)
    return svg, BB().box(-L * .26, by - L * .42, L * .5, oy + L * .055).get(L * .01)


def r_fan(ctx, P, L, view):
    m = P["metal"]
    plume = P["body"]
    hy0, hy1 = -.22 * L, .18 * L
    orn = P["ornament"]
    g = []
    cy = -.55 * L
    if orn == "peacock":
        for i in range(17):
            a = math.radians(-90 + (i - 8) * 9)
            x1, y1 = math.cos(a) * L * .6, hy0 + math.sin(a) * L * .6
            g.append(line(0, hy0, x1, y1, "#6F7F3A", L * .004))
            g.append(ell(x1, y1, L * .04, L * .055, "#2E7D6B", OUT, ctx.lw * .3, rot=math.degrees(a) + 90))
            g.append(ell(x1, y1, L * .026, L * .036, "#C9A227", rot=math.degrees(a) + 90))
            g.append(ell(x1, y1, L * .015, L * .02, "#1E3F9C", rot=math.degrees(a) + 90))
        bb = BB().box(-L * .45, hy0 - L * .66, L * .45, hy1 + L * .03)
    else:
        top_ = hy0 - L * .64
        tear = [(0, hy0 - L * .01), (-L * .07, hy0 - L * .1), (-L * .17, hy0 - L * .3), (-L * .16, hy0 - L * .48),
                (-L * .08, top_ + L * .05), (0, top_), (L * .07, top_ + L * .06), (L * .16, hy0 - L * .47),
                (L * .17, hy0 - L * .3), (L * .07, hy0 - L * .1)]
        td = smooth(tear, True)
        g.append(P_(td, ctx.softball(plume), OUT, ctx.lw * .6))
        cid = ctx.clip('<path d="%s"/>' % td)
        strands = []
        for i in range(34):
            t = i / 33 - .5
            x2 = t * L * .36
            y2 = top_ + abs(t) * L * .25 + L * .02
            cx_ = t * L * .42
            d = "M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f" % (t * L * .02, hy0, cx_, hy0 - L * .3, x2, y2)
            colr = [dk(plume, .18), lt(plume, .4), plume][i % 3]
            strands.append(P_(d, "none", colr, L * .006, .7))
        strands.append(ell(-L * .06, hy0 - L * .38, L * .05, L * .16, SPEC, op=.3, rot=-8))
        strands.append(ell(L * .09, hy0 - L * .3, L * .06, L * .2, cl(plume, .5), op=.18))
        g.append('<g clip-path="%s">%s</g>' % (cid, "".join(strands)))
        for i in range(9):
            t = i / 8 - .5
            x0_ = t * L * .26
            y0_ = top_ + abs(t) * L * .22 + L * .04
            g.append(P_("M%.2f,%.2f q%.2f,%.2f %.2f,%.2f" % (x0_, y0_, t * L * .06, -L * .04, t * L * .1, -L * .07),
                        "none", lt(plume, .2), L * .004, .7))
        bb = BB().box(-L * .2, hy0 - L * .72, L * .2, hy1 + L * .03)
    g.append(P_("M%.2f,%.2f Q0,%.2f %.2f,%.2f L%.2f,%.2f L%.2f,%.2f Z" % (-L * .05, hy0 - L * .02, hy0 - L * .07, L * .05, hy0 - L * .02,
                                                                         L * .02, hy0 + L * .03, -L * .02, hy0 + L * .03), ctx.metal(m, "d"), OUT, ctx.lw * .7))
    g.append(shaft(ctx, 0, hy0 + L * .03, hy1, L * .03, L * .03, m, kind="metal"))
    for y in (hy0 + L * .08, -L * .02, hy1 - L * .05):
        g.append(ell(0, y, L * .025, L * .01, ctx.ball(m), OUT, ctx.lw * .4))
    g.append(circ(0, hy1 + L * .01, L * .02, ctx.ball(m), OUT, ctx.lw * .5))
    if orn == "gems":
        g.append(gem(ctx, 0, hy0 + L * .01, L * .018, "#C42D3A"))
    svg = "".join(g)
    if view == "alt":
        return crop(ctx, svg, 0, -L * .05, L * .2)
    return svg, bb.get(L * .01)


def r_jewel(ctx, P, L, view):
    col, m = P["body"], P["metal"]
    R = L * .5
    oy = -R * 1.25 if view == "held" else 0
    orn = P["ornament"]
    g = []
    if view == "alt":
        d = [(-R * .62, 0), (-R * .45, -R * .25), (R * .45, -R * .25), (R * .62, 0), (0, R * .7)]
        g.append(P_(pth(d), dk(col, .2), OUT, ctx.lw))
        g.append(P_(pth([(-R * .45, -R * .25), (R * .45, -R * .25), (R * .3, 0), (-R * .3, 0)]), lt(col, .3), OUT, ctx.lw * .5))
        g.append(P_(pth([(-R * .62, 0), (-R * .3, 0), (0, R * .7)]), lt(col, .1), OUT, ctx.lw * .4))
        g.append(P_(pth([(R * .62, 0), (R * .3, 0), (0, R * .7)]), cl(dk(col, .35), .3), OUT, ctx.lw * .4))
        g.append(P_(pth([(-R * .7, -R * .02), (R * .7, -R * .02), (R * .66, R * .1), (-R * .66, R * .1)]), ctx.metal(m, "y"), OUT, ctx.lw * .6))
        g.append(circ(-R * .2, -R * .17, R * .05, "#FFFFFF", op=.9))
        return "".join(g), (-R * .75, -R * .3, R * .75, R * .75)
    if orn == "sun":
        for i in range(16):
            a = math.radians(i * 22.5)
            g.append('<g transform="translate(0 %.2f)">%s</g>' % (oy, flame_ray(ctx, a, R * .85, R * (1.35 if i % 2 else 1.2), R * .1)))
        g.append(soft_glow(0, oy, R * 1.3, "#FFD86B", 6, .08))
    # setting frame with scalloped petals
    pts = []
    for i in range(48):
        a = math.radians(i * 7.5)
        rr = R * (.82 + .06 * math.cos(i * math.pi / 3 * 2))
        pts.append((rr * math.cos(a), oy + rr * math.sin(a)))
    g.append(P_(smooth(pts, True), ctx.metal(m, "d"), OUT, ctx.lw))
    for i in range(16):
        a = math.radians(i * 22.5)
        g.append(circ(math.cos(a) * R * .76, oy + math.sin(a) * R * .76, R * .05, "#F4F0E6", OUT, ctx.lw * .3))
    if orn == "filigree":
        g.append(curls_along([(math.cos(math.radians(a)) * R * .68, oy + math.sin(math.radians(a)) * R * .68) for a in range(0, 361, 10)], R * .12, m, R * .02))
    g.append(gem(ctx, 0, oy, R * .6, col, ctx.lw))
    # bail
    g.append(ell(0, oy - R * .95, R * .14, R * .2, "none", OUT, R * .09))
    g.append(ell(0, oy - R * .95, R * .14, R * .2, "none", ctx.metal(m), R * .06))
    ext = R * (1.4 if orn == "sun" else .92)
    return "".join(g), (-ext, oy - max(ext, R * 1.17), ext, oy + ext)


def r_book(ctx, P, L, view):
    leaf, wood, acc, m = P["body"], P["wood"], P["accent"], P["metal"]
    W = L * .14
    if view == "alt":
        g = ['<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%.2f" fill="%s" stroke="%s" stroke-width="%s"/>' % (
            -L / 2, -W / 2, L, W, W * .2, ctx.soft(leaf, "y"), OUT, n2(ctx.lw))]
        for hx in (-L * .25, L * .25):
            g.append(circ(hx, 0, W * .06, dk(leaf, .6)))
        for row in range(4):
            y = -W * .32 + row * W * .2
            x = -L * .46
            k = 0
            while x < L * .44:
                seg = L * (.02 + .015 * ((k * 7) % 5) / 5)
                if abs(x + seg / 2 + L * .25) > W * .12 and abs(x + seg / 2 - L * .25) > W * .12:
                    g.append(P_("M%.2f,%.2f q%.2f,%.2f %.2f,0" % (x, y, seg / 2, -W * .05, seg), "none", "#3A2A20", W * .025, .75))
                    g.append(line(x, y - W * .06, x + seg, y - W * .06, "#3A2A20", W * .015, .55))
                x += seg + L * .008
                k += 1
        return "".join(g), (-L / 2 - 1, -W / 2 - 1, L / 2 + 1, W / 2 + 1)
    T = L * .1
    dx, dy = W * .6, -W * .45

    def P3(u, v, w):
        return (u - L / 2 + w * .6, -v - w * .45 + T / 2)
    g = []
    for (v0, v1, col, fill_kind) in ((0, T * .2, wood, "wood"), (T * .2, T * .8, leaf, "soft"), (T * .8, T, wood, "wood")):
        front = [P3(0, v0, 0), P3(L, v0, 0), P3(L, v1, 0), P3(0, v1, 0)]
        end = [P3(L, v0, 0), P3(L, v0, W), P3(L, v1, W), P3(L, v1, 0)]
        top = [P3(0, v1, 0), P3(L, v1, 0), P3(L, v1, W), P3(0, v1, W)]
        f = ctx.wood(col, "y") if fill_kind == "wood" else ctx.soft(col, "y")
        g.append(P_(pth(front), f, OUT, ctx.lw * .7))
        g.append(P_(pth(end), cl(dk(col, .2), .3), OUT, ctx.lw * .7))
        g.append(P_(pth(top), lt(col, .25), OUT, ctx.lw * .7))
        if fill_kind == "soft":
            for k in range(1, 7):
                v = v0 + (v1 - v0) * k / 7
                a, b = P3(0, v, 0), P3(L, v, 0)
                g.append(line(a[0], a[1], b[0], b[1], dk(col, .3), L * .0015, .6))
    # painted cover decoration
    tc = [P3(L * .06, T, W * .2), P3(L * .94, T, W * .2), P3(L * .94, T, W * .8), P3(L * .06, T, W * .8)]
    g.append(P_(pth(tc), "none", m, L * .004))
    orn = P["ornament"]
    if orn in ("lotus", "sun", "palm", "ape", "elephant", "peacock", "serpent", "flag"):
        cx, cy = P3(L * .5, T, W * .5)
        g.append('<g transform="translate(%.2f %.2f) scale(1 .55) skewX(-30)">%s</g>' % (cx, cy, emblem(ctx, orn, 0, 0, W * .8, m)))
    elif orn == "filigree":
        g.append(curls_along([P3(L * .1, T, W * .5), P3(L * .9, T, W * .5)], L * .03, m, L * .003))
    elif orn == "gems":
        for k in range(5):
            cx, cy = P3(L * (.2 + k * .15), T, W * .5)
            g.append(gem(ctx, cx, cy, W * .1, "#C42D3A" if k % 2 else "#2E8A5E"))
    # string through two holes, tied
    for hu in (L * .25, L * .75):
        a = P3(hu, T, W * .5)
        b = P3(hu, 0, W * .5)
        g.append(line(a[0], a[1], a[0], b[1] + 2, acc, L * .006))
        g.append(circ(a[0], a[1], L * .008, ctx.ball(m), OUT, ctx.lw * .3))
    k1 = P3(L * .5, T, W * .5)
    g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f" % (P3(L * .25, T, W * .5) + (k1[0], k1[1] - L * .03) + k1), "none", acc, L * .006))
    g.append(P_("M%.2f,%.2f Q%.2f,%.2f %.2f,%.2f" % (P3(L * .75, T, W * .5) + (k1[0], k1[1] - L * .03) + k1), "none", acc, L * .006))
    g.append(tassel(ctx, k1[0], k1[1], L * .08, acc, m))
    svg = "".join(g)
    bb = BB().pts([P3(0, 0, 0), P3(L, T, W), P3(0, T, W), P3(L, 0, 0)]).add(k1[0], k1[1] + L * .09)
    b = bb.get(L * .01)
    if view == "held":
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        return ('<g transform="rotate(-90) translate(%.2f %.2f)">%s</g>' % (-cx, -cy, svg),
                (-(b[3] - cy), -(b[2] - cx), (b[3] - cy), (b[2] - cx)))
    return svg, b


def r_chain(ctx, P, L, view):
    m = P["body"]
    ll = L * .07
    n = int(L / (ll * .78))
    g = [circ(0, -ll * .3, ll * .45, "none", OUT, ll * .2), circ(0, -ll * .3, ll * .45, "none", ctx.metal(P["metal"], "d"), ll * .13)]
    for i in range(n):
        y = i * ll * .78 + ll * .4
        x = math.sin(i * .35) * ll * .15
        if i % 2 == 0:
            g.append(ell(x, y, ll * .3, ll * .5, "none", OUT, ll * .2))
            g.append(ell(x, y, ll * .3, ll * .5, "none", ctx.metal(m), ll * .13))
            g.append(P_("M%.2f,%.2f A%.2f,%.2f 0 0 1 %.2f,%.2f" % (x - ll * .3, y, ll * .3, ll * .5, x, y - ll * .5), "none", SPEC, ll * .04, .6))
        else:
            g.append(P_(pth([(x - ll * .07, y - ll * .5), (x + ll * .07, y - ll * .5), (x + ll * .07, y + ll * .5), (x - ll * .07, y + ll * .5)]),
                        ctx.metal(m), OUT, ll * .04))
    ye = n * ll * .78 + ll * .4
    g.append(circ(0, ye, ll * .35, ctx.ball(m), OUT, ll * .05))
    if P["ornament"] not in ("none", "band", "rings"):
        g.append(medallion(ctx, 0, ye + ll * .5, ll * .5, P["ornament"], P) if P["ornament"] != "filigree" else "")
    svg = "".join(g)
    if view == "alt":
        return crop(ctx, svg, 0, ll * 3, ll * 1.6)
    return svg, BB().box(-ll * .6, -ll * .85, ll * .6, ye + ll * 1.05).get(ll * .1)


def r_club(ctx, P, L, view):
    wood, m = P["body"], P["metal"]
    bot, top = .15 * L, -.85 * L
    pts_r = [(L * .022, bot), (L * .024, -L * .05), (L * .04, -L * .35), (L * .055, -L * .6), (L * .062, -L * .78), (L * .04, top + L * .01), (0, top)]
    knobs = []
    for i, (x, y) in enumerate(pts_r[2:-1]):
        knobs.append((x + L * .012, y + L * .03))
    right = [(L * .022, bot), (L * .024, -L * .05), (L * .04, -L * .32), (L * .058, -L * .38), (L * .05, -L * .45),
             (L * .062, -L * .58), (L * .072, -L * .62), (L * .062, -L * .7), (L * .068, -L * .78), (L * .06, -L * .83), (L * .035, top + L * .005)]
    left = [(-x * (.95 if i % 2 else 1.05), y + (L * .02 if i % 3 == 1 else 0)) for i, (x, y) in enumerate(right)]
    sil = right + [(0, top - L * .005)] + left[::-1]
    g = [P_(smooth(sil, True), ctx.wood(wood), OUT, ctx.lw)]
    g.append(grain(-L * .03, top + L * .05, L * .03, bot, dk(wood, .5), 4, ctx.lw * .5))
    g.append(P_(smooth([(-L * .02, bot - L * .02), (-L * .025, -L * .3), (-L * .04, -L * .6), (-L * .03, top + L * .06)]), "none", lt(wood, .5), L * .006, .5))
    # iron studs
    for i in range(14):
        y = -L * .4 - (i // 3) * L * .1 - (i % 3) * L * .02
        x = ((i % 3) - 1) * L * .03
        g.append(P_(pth([(x - L * .009, y + L * .008), (x + L * .009, y + L * .008), (x, y - L * .012)]), ctx.metal(m), OUT, ctx.lw * .4))
    g.append(band(ctx, 0, -L * .35, L * .045, L * .025, 0, m))
    g.append(band(ctx, 0, -L * .05, L * .028, L * .015, 0, m))
    g.append(ornament(ctx, P, (0, -L * .2, L * .03), [(0, bot - L * .02, L * .026, 0)], []))
    svg = "".join(g)
    if view == "alt":
        return crop(ctx, svg, 0, -L * .62, L * .2)
    return svg, BB().box(-L * .08, top - L * .01, L * .08, bot).get(L * .01)


def r_longbow(ctx, P, L, view):
    return r_bow(ctx, P, L, view, long=True)


RENDER = {
    "bow": r_bow, "longbow": r_longbow, "arrow": r_arrow, "quiver": r_quiver, "mace": r_mace, "sword": r_sword,
    "spear": r_spear, "trident": r_trident, "axe": r_axe, "discus": r_discus, "conch": r_conch, "chariot": r_chariot,
    "banner": r_banner, "umbrella": r_umbrella, "flute": r_flute, "crown": r_crown, "vessel": r_vessel,
    "kamandalu": r_kamandalu, "garland": r_garland, "shield": r_shield, "plough": r_plough, "noose": r_noose,
    "staff": r_staff, "vajra": r_vajra, "lotus": r_lotus, "dice": r_dice, "rosary": r_rosary, "pot": r_pot,
    "lamp": r_lamp, "fan": r_fan, "jewel": r_jewel, "book": r_book, "chain": r_chain, "club": r_club,
}


# ===================================================================================================================
# entry point
# ===================================================================================================================
# optional params.shape values, per type: mace "octagonal", vessel "ladle", discus "wheel"
SHAPES = ("octagonal", "ladle", "wheel")


def _int(v):
    try:
        if v is None or isinstance(v, bool):
            return None
        i = int(v)
        return i if i > 0 else None
    except (TypeError, ValueError):
        return None


def parse(spec):
    typ = spec.get("type") if isinstance(spec, dict) else None
    typ = typ if typ in RENDER else "staff"
    params = spec.get("params") if isinstance(spec, dict) else None
    params = params if isinstance(params, dict) else {}

    def col(k, d):
        v = params.get(k)
        return v if isinstance(v, str) and HEXRE.match(v.strip()) else d
    P = {k: col(k, DEF_COL[k]) for k in DEF_COL}
    P["body"] = col("body", TYPE_BODY.get(typ, DEF_COL["body"]))
    orn = params.get("ornament", "none")
    P["ornament"] = orn if orn in ORN else "none"
    emb = params.get("emblem")
    P["emblem"] = emb if emb in EMB else (P["ornament"] if P["ornament"] in EMB else None)
    P["count"] = _int(params.get("count"))
    P["spokes"] = _int(params.get("spokes"))
    shp = params.get("shape")
    P["shape"] = shp if shp in SHAPES else None
    P["type"] = typ
    L = spec.get("length_m") if isinstance(spec, dict) else None
    try:
        L = float(L)
        if not (0.005 <= L <= 40):
            L = None
    except (TypeError, ValueError):
        L = None
    L = (L or DEF_LEN.get(typ, 1.0)) * 100.0
    return typ, P, L


def render_prop(spec, view, uid="p"):
    """Render a prop. Returns (svg_fragment, bbox) or (None, None) for a 'held' view of a non hand-held prop."""
    view = view if view in ("main", "alt", "held") else "main"
    try:
        typ, P, L = parse(spec or {})
        ctx = Ctx(uid, L)
        svg, bb = RENDER[typ](ctx, P, L, view)
        if svg is None:
            return None, None
        bb = tuple(float(v) for v in bb)
        return ctx.wrap(svg), bb
    except Exception as e:   # never crash a sheet build
        if view == "held":
            return None, None
        msg = re.sub(r"[<>&\"]", "", repr(e))[:60]
        return ('<g><rect x="-20" y="-50" width="40" height="100" rx="4" fill="#E9DFC9" stroke="%s" stroke-width="1"/>'
                '<text x="0" y="0" font-size="4" text-anchor="middle" fill="%s">%s</text></g>' % (OUT, OUT, msg),
                (-22.0, -52.0, 22.0, 52.0))
