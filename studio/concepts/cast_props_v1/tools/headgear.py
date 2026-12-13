"""Headgear renderer for the cast concept sheets (painted Indian-epic style).

API
---
headgear(hg, view, head_center, head_r, uid) -> (behind_svg, front_svg)

  hg          the spec's "headgear" object: type, crest, color, accent, feather (bool).
  view        "front", "side" (profile facing the viewer's right) or "back".
  head_center (cx, cy) centre of the head circle, cm, SVG y-down.
  head_r      head radius in cm (adult about 11-12).
  uid         unique prefix for every id this call emits.

behind_svg is drawn before the head (fans, cobra hoods, falling veils, mail curtains),
front_svg after the head (and after the hair). Both strings carry the same inline
<defs> block, so either can be used alone; ids are prefixed with uid.

Colour use by type:
  crown_tall / crown_flame / crown_low / diadem / helmet : color = metal, accent = gem / trim
  turban / hood_cloth / veil                              : color = cloth, accent = band / border (gold)
  jata_crescent                                           : color = hair, accent = tie band
  cobra_hood                                              : color = hood, accent = belly plates
  flower_wreath                                           : color = petals, accent = flower centres

Also exported: crest_svg(kind, x, y, s, metal, accent, uid, angle=0) to draw one crest alone,
and the small colour helpers shade() / mix().
"""
import math

GOLD = "#D9A21B"
RUBY = "#B3122E"
LEAF = "#4F7A3A"
CRESCENT = "#EEF1F4"

# ----------------------------------------------------------------- colour helpers

def _rgb(h):
    h = (h or "#888888").lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(c)))) for c in rgb)


def shade(h, f):
    """f > 0 lightens toward white, f < 0 darkens toward black."""
    r, g, b = _rgb(h)
    if f >= 0:
        return _hex((r + (255 - r) * f, g + (255 - g) * f, b + (255 - b) * f))
    f = -f
    return _hex((r * (1 - f), g * (1 - f), b * (1 - f)))


def mix(a, b, t):
    ra, rb = _rgb(a), _rgb(b)
    return _hex(tuple(ra[i] + (rb[i] - ra[i]) * t for i in range(3)))


def _lum(h):
    r, g, b = _rgb(h)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0


def _f(v):
    return f"{v:.2f}"


# ----------------------------------------------------------------- gradients

def _metal_grad(gid, base, horizontal=True):
    x2, y2 = ("1", "0") if horizontal else ("0", "1")
    stops = [(0, shade(base, -0.5)), (0.18, shade(base, -0.12)), (0.36, shade(base, 0.55)),
             (0.5, shade(base, 0.12)), (0.78, shade(base, -0.18)), (1, shade(base, -0.55))]
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
            + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
            + "</linearGradient>")


def _cloth_grad(gid, base, horizontal=True):
    x2, y2 = ("1", "0") if horizontal else ("0", "1")
    stops = [(0, shade(base, -0.32)), (0.3, shade(base, 0.12)), (0.45, shade(base, 0.22)),
             (0.65, base), (1, shade(base, -0.35))]
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
            + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
            + "</linearGradient>")


def _gem_grad(gid, base):
    return (f'<radialGradient id="{gid}" cx="0.5" cy="0.5" r="0.55" fx="0.35" fy="0.3">'
            f'<stop offset="0" stop-color="{shade(base, 0.75)}"/>'
            f'<stop offset="0.3" stop-color="{shade(base, 0.15)}"/>'
            f'<stop offset="0.75" stop-color="{base}"/>'
            f'<stop offset="1" stop-color="{shade(base, -0.55)}"/></radialGradient>')


def _orb_grad(gid, base):
    return (f'<radialGradient id="{gid}" cx="0.5" cy="0.5" r="0.6" fx="0.38" fy="0.32">'
            f'<stop offset="0" stop-color="{shade(base, 0.7)}"/>'
            f'<stop offset="0.45" stop-color="{base}"/>'
            f'<stop offset="1" stop-color="{shade(base, -0.5)}"/></radialGradient>')


# ----------------------------------------------------------------- frame / path mapping

class Frame:
    """Maps head-relative coordinates (units of head_r, origin at head centre) to cm.

    kx compresses x (side views), ox shifts in head_r units, mir mirrors."""

    def __init__(self, cx, cy, r, kx=1.0, ox=0.0, mir=1):
        self.cx, self.cy, self.r, self.kx, self.ox, self.mir = cx, cy, r, kx, ox, mir

    def x(self, u):
        return self.cx + (self.ox + u * self.kx * self.mir) * self.r

    def y(self, v):
        return self.cy + v * self.r

    def pt(self, u, v):
        return self.x(u), self.y(v)

    def d(self, s):
        """Path string with only absolute M L C Q S T Z commands, numbers in head_r units."""
        out, nums = [], []
        for tok in s.replace(",", " ").split():
            if tok.isalpha():
                out.append(tok)
            else:
                nums.append(float(tok))
                if len(nums) == 2:
                    x, y = self.pt(*nums)
                    out.append(f"{_f(x)} {_f(y)}")
                    nums = []
        return " ".join(out)

    def sub(self, kx=None, ox=None, mir=None):
        return Frame(self.cx, self.cy, self.r, self.kx if kx is None else kx,
                     self.ox if ox is None else ox, self.mir if mir is None else mir)


class Ctx:
    def __init__(self, hg, view, cx, cy, r, uid):
        self.hg, self.view, self.cx, self.cy, self.r, self.uid = hg, view, cx, cy, r, uid
        self.defs = {}
        self.sw = max(0.08, r * 0.018)          # outline width

    def grad(self, kind, base, horizontal=True):
        key = f"{kind}_{base.lstrip('#')}_{'h' if horizontal else 'v'}"
        gid = f"{self.uid}_{key}"
        if gid not in self.defs:
            if kind == "metal":
                self.defs[gid] = _metal_grad(gid, base, horizontal)
            elif kind == "cloth":
                self.defs[gid] = _cloth_grad(gid, base, horizontal)
            elif kind == "gem":
                self.defs[gid] = _gem_grad(gid, base)
            elif kind == "orb":
                self.defs[gid] = _orb_grad(gid, base)
        return f"url(#{gid})"

    def defs_svg(self):
        return "<defs>" + "".join(self.defs.values()) + "</defs>" if self.defs else ""


# ----------------------------------------------------------------- small primitives

def _beads(F, pts, rr, metal, ctx):
    o = []
    for u, v in pts:
        x, y = F.pt(u, v)
        o.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(rr)}" fill="{shade(metal, 0.25)}" '
                 f'stroke="{shade(metal, -0.5)}" stroke-width="{_f(rr * 0.25)}"/>')
        o.append(f'<circle cx="{_f(x - rr * 0.3)}" cy="{_f(y - rr * 0.3)}" r="{_f(rr * 0.35)}" '
                 f'fill="#FFF6D8" opacity="0.8"/>')
    return "".join(o)


def _gem(x, y, rx, ry, gem, metal, ctx, setting=True):
    o = []
    if setting:
        o.append(f'<ellipse cx="{_f(x)}" cy="{_f(y)}" rx="{_f(rx * 1.45)}" ry="{_f(ry * 1.45)}" '
                 f'fill="{ctx.grad("metal", metal)}" stroke="{shade(metal, -0.55)}" stroke-width="{_f(ctx.sw * 0.8)}"/>')
        n = 10
        for i in range(n):
            a = 2 * math.pi * i / n
            o.append(f'<circle cx="{_f(x + math.cos(a) * rx * 1.3)}" cy="{_f(y + math.sin(a) * ry * 1.3)}" '
                     f'r="{_f(min(rx, ry) * 0.13)}" fill="{shade(metal, 0.45)}"/>')
    o.append(f'<ellipse cx="{_f(x)}" cy="{_f(y)}" rx="{_f(rx)}" ry="{_f(ry)}" fill="{ctx.grad("gem", gem)}" '
             f'stroke="{shade(gem, -0.6)}" stroke-width="{_f(ctx.sw * 0.6)}"/>')
    o.append(f'<ellipse cx="{_f(x - rx * 0.32)}" cy="{_f(y - ry * 0.38)}" rx="{_f(rx * 0.28)}" '
             f'ry="{_f(ry * 0.18)}" fill="#FFFFFF" opacity="0.75"/>')
    return "".join(o)


def _flame_local(w, h, hook=0.0):
    """Flame petal in local coords: base centred on (0,0), tip up at (hook*w, -h)."""
    t = hook * w
    return (f"M {_f(-w / 2)} 0 C {_f(-w * 0.62)} {_f(-h * 0.42)} {_f(-w * 0.18 + t * 0.3)} {_f(-h * 0.62)} "
            f"{_f(t)} {_f(-h)} C {_f(w * 0.22 + t * 0.4)} {_f(-h * 0.6)} {_f(w * 0.62)} {_f(-h * 0.42)} "
            f"{_f(w / 2)} 0 Q 0 {_f(w * 0.16)} {_f(-w / 2)} 0 Z")


def _flame(x, y, w, h, ang, metal, ctx, hook=0.0, gem=None, dark=0.0, inner=True, curl=False):
    base = shade(metal, -dark) if dark else metal
    o = [f'<g transform="translate({_f(x)} {_f(y)}) rotate({_f(ang)})">',
         f'<path d="{_flame_local(w, h, hook)}" fill="{ctx.grad("metal", base)}" '
         f'stroke="{shade(base, -0.6)}" stroke-width="{_f(ctx.sw)}" stroke-linejoin="round"/>']
    if inner:
        o.append(f'<path d="{_flame_local(w * 0.55, h * 0.72, hook)}" fill="none" '
                 f'stroke="{shade(base, -0.45)}" stroke-width="{_f(ctx.sw * 0.7)}" transform="translate(0 {_f(-h * 0.06)})"/>')
        o.append(f'<path d="M {_f(-w * 0.28)} {_f(-h * 0.15)} Q {_f(-w * 0.3)} {_f(-h * 0.55)} {_f(hook * w * 0.6)} {_f(-h * 0.85)}" '
                 f'fill="none" stroke="#FFF4C8" stroke-width="{_f(ctx.sw * 0.9)}" opacity="0.55" stroke-linecap="round"/>')
    if curl:
        # rolled curl near the tip, turning outward (kirti-mukha flame curl)
        sgn = 1 if hook >= 0 else -1
        ccx, ccy, cr = hook * w * 0.75, -h * 0.74, w * 0.2
        o.append(f'<circle cx="{_f(ccx)}" cy="{_f(ccy)}" r="{_f(cr)}" fill="{ctx.grad("orb", shade(base, 0.1))}" '
                 f'stroke="{shade(base, -0.6)}" stroke-width="{_f(ctx.sw * 0.8)}"/>')
        pts = []
        for i in range(22):
            t = i / 21
            a = sgn * t * 2.4 * math.pi
            rr = cr * 0.85 * (1 - t * 0.85)
            pts.append((ccx + math.cos(a) * rr, ccy + math.sin(a) * rr))
        o.append(f'<path d="M {" L ".join(f"{_f(px)} {_f(py)}" for px, py in pts)}" fill="none" '
                 f'stroke="{shade(base, -0.55)}" stroke-width="{_f(ctx.sw * 0.7)}" stroke-linecap="round"/>')
    if gem:
        o.append(_gem(0, -h * 0.2, w * 0.14, w * 0.17, gem, metal, ctx, setting=False))
    o.append("</g>")
    return "".join(o)


def _goldish(h):
    r, g, b = _rgb(h)
    return r >= g > b and (r - b) > 90 and g > 100


def _scroll(F, u, v, s, metal, ctx, mir=1):
    """Spiral filigree curl centred near (u,v), size s (head_r units)."""
    pts = []
    for i in range(26):
        t = i / 25
        a = mir * (t * 2.6 * math.pi)
        rad = s * (1 - t * 0.85)
        pts.append(F.pt(u + mir * math.cos(a) * rad, v + math.sin(a) * rad))
    d = "M " + " L ".join(f"{_f(x)} {_f(y)}" for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{shade(metal, -0.5)}" stroke-width="{_f(ctx.sw * 0.75)}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


# ----------------------------------------------------------------- crests

def crest_svg(kind, x, y, s, metal, accent, uid, angle=0.0, ctx=None):
    """One crest standing on its base point (x, y), scale s (about head_r)."""
    own = ctx is None
    if own:
        ctx = Ctx({}, "front", x, y, s, uid)
    sw = ctx.sw
    o = [f'<g transform="rotate({_f(angle)} {_f(x)} {_f(y)})">']
    if kind == "palm":
        # palmyra fan: short stem, nine lanceolate leaves
        sx, sy = x, y - s * 0.28
        o.append(f'<path d="M {_f(x - s * 0.05)} {_f(y)} L {_f(sx - s * 0.03)} {_f(sy)} L {_f(sx + s * 0.03)} {_f(sy)} '
                 f'L {_f(x + s * 0.05)} {_f(y)} Z" fill="{ctx.grad("metal", metal)}" stroke="{shade(metal, -0.55)}" stroke-width="{_f(sw * 0.6)}"/>')
        for i in range(9):
            a = math.radians(-72 + i * 18)
            L = s * (0.55 - abs(i - 4) * 0.035)
            w = s * 0.075
            tx, ty = sx + math.sin(a) * L, sy - math.cos(a) * L
            nx, ny = math.cos(a) * w, math.sin(a) * w
            mx, my = sx + math.sin(a) * L * 0.5, sy - math.cos(a) * L * 0.5
            o.append(f'<path d="M {_f(sx)} {_f(sy)} Q {_f(mx - nx)} {_f(my - ny)} {_f(tx)} {_f(ty)} '
                     f'Q {_f(mx + nx)} {_f(my + ny)} {_f(sx)} {_f(sy)} Z" fill="{ctx.grad("metal", metal)}" '
                     f'stroke="{shade(metal, -0.55)}" stroke-width="{_f(sw * 0.5)}"/>')
            o.append(f'<path d="M {_f(sx)} {_f(sy)} L {_f(tx)} {_f(ty)}" stroke="{shade(metal, -0.4)}" stroke-width="{_f(sw * 0.35)}"/>')
        o.append(f'<circle cx="{_f(sx)}" cy="{_f(sy)}" r="{_f(s * 0.07)}" fill="{ctx.grad("gem", accent if accent else RUBY)}" '
                 f'stroke="{shade(metal, -0.5)}" stroke-width="{_f(sw * 0.6)}"/>')
    elif kind == "peacock_feather":
        o.append(_peacock(x, y, s * 1.0, 0, ctx))
    elif kind == "jewel":
        cy = y - s * 0.24
        o.append(f'<path d="M {_f(x)} {_f(cy - s * 0.42)} L {_f(x + s * 0.06)} {_f(cy - s * 0.16)} L {_f(x - s * 0.06)} {_f(cy - s * 0.16)} Z" '
                 f'fill="{ctx.grad("metal", metal)}" stroke="{shade(metal, -0.55)}" stroke-width="{_f(sw * 0.5)}"/>')
        for i in range(8):
            a = 2 * math.pi * i / 8
            px, py = x + math.cos(a) * s * 0.17, cy + math.sin(a) * s * 0.17
            o.append(f'<ellipse cx="{_f(px)}" cy="{_f(py)}" rx="{_f(s * 0.075)}" ry="{_f(s * 0.045)}" '
                     f'transform="rotate({_f(math.degrees(a))} {_f(px)} {_f(py)})" fill="{ctx.grad("metal", metal)}" '
                     f'stroke="{shade(metal, -0.55)}" stroke-width="{_f(sw * 0.4)}"/>')
        o.append(_gem(x, cy, s * 0.12, s * 0.14, accent if accent else RUBY, metal, ctx, setting=False))
    elif kind == "sun_disc":
        cy, R = y - s * 0.4, s * 0.25
        for i in range(16):
            a = 2 * math.pi * i / 16
            L = R * (1.7 if i % 2 == 0 else 1.45)
            a1, a2 = a - 0.11, a + 0.11
            o.append(f'<path d="M {_f(x + math.cos(a1) * R)} {_f(cy + math.sin(a1) * R)} L {_f(x + math.cos(a) * L)} {_f(cy + math.sin(a) * L)} '
                     f'L {_f(x + math.cos(a2) * R)} {_f(cy + math.sin(a2) * R)} Z" fill="{ctx.grad("metal", metal)}" '
                     f'stroke="{shade(metal, -0.5)}" stroke-width="{_f(sw * 0.4)}"/>')
        o.append(f'<circle cx="{_f(x)}" cy="{_f(cy)}" r="{_f(R)}" fill="{ctx.grad("orb", metal)}" stroke="{shade(metal, -0.55)}" stroke-width="{_f(sw * 0.7)}"/>')
        o.append(f'<circle cx="{_f(x)}" cy="{_f(cy)}" r="{_f(R * 0.6)}" fill="{ctx.grad("orb", "#E0561B")}" />')
        o.append(f'<path d="M {_f(x)} {_f(y)} L {_f(x)} {_f(cy + R)}" stroke="{shade(metal, -0.3)}" stroke-width="{_f(s * 0.06)}"/>')
    elif kind == "crescent":
        o.append(f'<path d="M {_f(x)} {_f(y)} L {_f(x)} {_f(y - s * 0.3)}" stroke="{shade(metal, -0.2)}" stroke-width="{_f(s * 0.05)}"/>')
        o.append(_crescent(x, y - s * 0.62, s * 0.36, ctx, tilt=0))
    elif kind == "lotus":
        o.append(_lotus(x, y, s * 0.8, ctx, metal))
    elif kind == "plume":
        col = accent if accent and accent.upper() != metal.upper() and not _goldish(accent) else "#A8232F"
        o.append(f'<path d="M {_f(x - s * 0.06)} {_f(y)} L {_f(x - s * 0.05)} {_f(y - s * 0.25)} L {_f(x + s * 0.05)} {_f(y - s * 0.25)} L {_f(x + s * 0.06)} {_f(y)} Z" '
                 f'fill="{ctx.grad("metal", metal)}" stroke="{shade(metal, -0.55)}" stroke-width="{_f(sw * 0.5)}"/>')
        by = y - s * 0.22
        for k, (dx, h, bend, c) in enumerate([(-0.02, 1.05, -0.75, shade(col, -0.25)), (0.0, 1.2, -0.55, col),
                                             (0.02, 0.95, -0.25, shade(col, 0.2))]):
            tx, ty = x + bend * s, by - h * s * 0.8
            o.append(f'<path d="M {_f(x + dx * s - s * 0.05)} {_f(by)} C {_f(x - s * 0.25)} {_f(by - h * s * 0.7)} '
                     f'{_f(tx + s * 0.1)} {_f(ty - s * 0.15)} {_f(tx)} {_f(ty + s * 0.02)} '
                     f'C {_f(tx + s * 0.35)} {_f(ty - s * 0.08)} {_f(x + s * 0.18)} {_f(by - h * s * 0.55)} {_f(x + dx * s + s * 0.05)} {_f(by)} Z" '
                     f'fill="{c}" stroke="{shade(col, -0.5)}" stroke-width="{_f(sw * 0.5)}"/>')
            for j in range(5):
                t = 0.25 + j * 0.15
                px = x + (tx - x) * t * 0.9
                py = by + (ty - by) * t
                o.append(f'<path d="M {_f(px)} {_f(py)} l {_f(s * 0.12)} {_f(s * 0.05)}" stroke="{shade(c, 0.35)}" stroke-width="{_f(sw * 0.4)}" opacity="0.7"/>')
    o.append("</g>")
    body = "".join(o)
    if own:
        return ctx.defs_svg() + body
    return body


def _peacock(x, y, s, ang, ctx):
    """Peacock feather standing on (x, y), length about 1.15 s, rotated ang degrees."""
    sw = ctx.sw
    green, teal = "#2F7D3A", "#1E7F7A"
    o = [f'<g transform="rotate({_f(ang)} {_f(x)} {_f(y)})">']
    top = y - s * 1.15
    # shaft
    o.append(f'<path d="M {_f(x)} {_f(y)} Q {_f(x + s * 0.06)} {_f(y - s * 0.6)} {_f(x)} {_f(top + s * 0.1)}" fill="none" '
             f'stroke="#C9B27A" stroke-width="{_f(s * 0.03)}" stroke-linecap="round"/>')
    # barbs: fan of thin strokes forming the vane
    for i in range(22):
        t = 0.28 + i * 0.033
        py = y - s * 1.15 * t
        span = s * 0.2 * math.sin(min(1.0, (t - 0.25) / 0.75) * math.pi * 0.9 + 0.15)
        for side in (-1, 1):
            o.append(f'<path d="M {_f(x + s * 0.03)} {_f(py)} q {_f(side * span * 0.6)} {_f(-s * 0.02)} {_f(side * span)} {_f(-s * 0.09)}" '
                     f'fill="none" stroke="{green if i % 2 else teal}" stroke-width="{_f(sw * 0.45)}" opacity="0.85"/>')
    # soft vane body
    ey = top + s * 0.3
    o.append(f'<ellipse cx="{_f(x + s * 0.02)}" cy="{_f(ey + s * 0.05)}" rx="{_f(s * 0.21)}" ry="{_f(s * 0.32)}" fill="{green}" opacity="0.35"/>')
    # eye
    for rx, ry, c in [(0.17, 0.22, "#B8862B"), (0.135, 0.175, "#2E8B57"), (0.1, 0.13, "#1F7FA8"),
                      (0.07, 0.095, "#1A3FA0"), (0.04, 0.055, "#0B1B4A")]:
        o.append(f'<ellipse cx="{_f(x + s * 0.02)}" cy="{_f(ey - (0.22 - ry) * s * 0.4)}" rx="{_f(rx * s)}" ry="{_f(ry * s)}" fill="{c}"/>')
    o.append(f'<ellipse cx="{_f(x - s * 0.02)}" cy="{_f(ey - s * 0.1)}" rx="{_f(s * 0.025)}" ry="{_f(s * 0.035)}" fill="#FFFFFF" opacity="0.6"/>')
    o.append("</g>")
    return "".join(o)


def _crescent(x, y, R, ctx, tilt=0.0, color=CRESCENT):
    """Crescent moon centred on (x, y), horns up, radius R."""
    d = (f"M {_f(x - R)} {_f(y)} A {_f(R)} {_f(R)} 0 0 0 {_f(x + R)} {_f(y)} "
         f"A {_f(R * 0.82)} {_f(R * 0.62)} 0 0 1 {_f(x - R)} {_f(y)} Z")
    return (f'<g transform="rotate({_f(tilt)} {_f(x)} {_f(y)})">'
            f'<path d="{d}" fill="{ctx.grad("metal", color)}" stroke="{shade(color, -0.45)}" stroke-width="{_f(ctx.sw * 0.7)}"/>'
            f'<path d="M {_f(x - R * 0.7)} {_f(y + R * 0.45)} Q {_f(x)} {_f(y + R * 0.95)} {_f(x + R * 0.7)} {_f(y + R * 0.45)}" fill="none" '
            f'stroke="#FFFFFF" stroke-width="{_f(ctx.sw * 0.9)}" opacity="0.7" stroke-linecap="round"/></g>')


def _lotus(x, y, s, ctx, metal):
    pink, deep = "#F3B5C4", "#C9557A"
    o = []
    for ang, h, w in [(-62, 0.55, 0.22), (62, 0.55, 0.22), (-32, 0.8, 0.26), (32, 0.8, 0.26), (0, 0.95, 0.3)]:
        d = _flame_local(w * s, h * s, 0)
        o.append(f'<g transform="translate({_f(x)} {_f(y - s * 0.08)}) rotate({ang})">'
                 f'<path d="{d}" fill="{ctx.grad("cloth", pink, False)}" stroke="{deep}" stroke-width="{_f(ctx.sw * 0.5)}"/>'
                 f'<path d="M 0 {_f(-s * 0.05)} L 0 {_f(-h * s * 0.8)}" stroke="{deep}" stroke-width="{_f(ctx.sw * 0.35)}" opacity="0.6"/></g>')
    o.append(f'<ellipse cx="{_f(x)}" cy="{_f(y - s * 0.06)}" rx="{_f(s * 0.22)}" ry="{_f(s * 0.08)}" fill="{ctx.grad("metal", metal)}" '
             f'stroke="{shade(metal, -0.5)}" stroke-width="{_f(ctx.sw * 0.5)}"/>')
    return "".join(o)


# ----------------------------------------------------------------- shared crown pieces

def _band(F, ctx, metal, gem, view, y0=-0.34, y1=-0.62, half=1.0, gem_frame=None):
    """Forehead band of a crown with beaded edges and a centre gem (front/side)."""
    o = [f'<path d="{F.d(f"M {-half} {y0} Q 0 {y0 + 0.13} {half} {y0} L {half - 0.02} {y1} Q 0 {y1 + 0.1} {-half + 0.02} {y1} Z")}" '
         f'fill="{ctx.grad("metal", metal)}" stroke="{shade(metal, -0.6)}" stroke-width="{_f(ctx.sw)}" stroke-linejoin="round"/>']
    # bead rows along both edges
    n = 15
    top, bot = [], []
    for i in range(n):
        u = -half * 0.94 + i * (2 * half * 0.94) / (n - 1)
        k = 1 - (u / half) ** 2
        bot.append((u, y0 + 0.065 * k * 2 - 0.045))
        top.append((u, y1 + 0.05 * k * 2 + 0.03))
    br = ctx.r * 0.03
    o.append(_beads(F, bot, br, metal, ctx))
    o.append(_beads(F, top, br * 0.85, metal, ctx))
    # little scroll pairs along the band
    if view != "back":
        for u in (-0.62, -0.32, 0.32, 0.62):
            uu = u if gem_frame is None else u * 0.8 + 0.1
            o.append(_scroll(F, uu, (y0 + y1) / 2 + 0.03, 0.06, metal, ctx, 1 if u > 0 else -1))
        G = gem_frame or F
        gx, gy = G.pt(0, (y0 + y1) / 2 + 0.04)
        o.append(_gem(gx, gy, ctx.r * 0.07 * (G.kx if gem_frame else 1), ctx.r * 0.085, gem, metal, ctx))
    return "".join(o)


def _back_ties(F, ctx, color, y=-0.48, length=1.9):
    """Two ribbons and a rosette at the back of a crown or band (back view)."""
    o = []
    c = color
    for side in (-1, 1):
        d = F.d(f"M {0.04 * side} {y} C {0.18 * side} {y + 0.6} {0.05 * side} {y + 1.1} {0.3 * side} {y + length} "
                f"L {0.16 * side} {y + length - 0.12} L {0.06 * side} {y + length + 0.02} "
                f"C {-0.08 * side} {y + 1.1} {0.08 * side} {y + 0.6} {-0.05 * side} {y} Z")
        o.append(f'<path d="{d}" fill="{ctx.grad("cloth", c)}" stroke="{shade(c, -0.5)}" stroke-width="{_f(ctx.sw * 0.7)}"/>')
    x, yy = F.pt(0, y)
    o.append(f'<circle cx="{_f(x)}" cy="{_f(yy)}" r="{_f(ctx.r * 0.1)}" fill="{ctx.grad("orb", c)}" stroke="{shade(c, -0.5)}" stroke-width="{_f(ctx.sw * 0.6)}"/>')
    return "".join(o)


def _frames(ctx):
    """Main frame and ornament frame for the view."""
    F = Frame(ctx.cx, ctx.cy, ctx.r)
    if ctx.view == "side":
        return F.sub(kx=0.95, ox=-0.04), F.sub(kx=0.5, ox=0.5)
    return F, None


# ----------------------------------------------------------------- headgear types

def _crown_tall(ctx):
    metal, gem = ctx.metal, ctx.gem
    F, G = _frames(ctx)
    view = ctx.view
    behind, front = [], []
    # fan of flame curls (prabha) behind the tower
    if view == "side":
        FF = Frame(ctx.cx, ctx.cy, ctx.r, kx=0.42, ox=-0.5)
    else:
        FF = Frame(ctx.cx, ctx.cy, ctx.r)
    fan = []
    for i, th in enumerate([-72, -50, -29, -10, 10, 29, 50, 72]):
        a = math.radians(th)
        bu, bv = 0.8 * math.sin(a), -1.05 - 0.8 * math.cos(a)
        x, y = FF.pt(bu, bv)
        ang = th * (FF.kx if view == "side" else 1)
        if view == "side":
            ang = th * 0.5 - 20
        w = ctx.r * 0.55
        h = ctx.r * (0.95 if abs(th) > 40 else 1.08)
        fan.append(_flame(x, y, w * (0.6 if view == "side" else 1), h, ang, metal, ctx,
                          hook=(0.42 if th > 0 else -0.42), dark=0.1, inner=True, curl=True))
    if view == "back":
        front.extend(fan)
    else:
        behind.extend(fan)

    # side wings at the band ends
    wings = []
    if view != "side":
        for side in (-1, 1):
            x, y = F.pt(0.93 * side, -0.62)
            wings.append(_flame(x, y, ctx.r * 0.3, ctx.r * 0.55, 38 * side, metal, ctx, hook=0.3 * side, dark=0.05))
    front.extend(wings)

    # tower
    tower = "M -0.86 -0.6 C -0.8 -1.2 -0.56 -1.8 -0.46 -2.2 L 0.46 -2.2 C 0.56 -1.8 0.8 -1.2 0.86 -0.6 Q 0 -0.5 -0.86 -0.6 Z"
    front.append(f'<path d="{F.d(tower)}" fill="{ctx.grad("metal", metal)}" stroke="{shade(metal, -0.6)}" '
                 f'stroke-width="{_f(ctx.sw)}" stroke-linejoin="round"/>')

    def hw(v):  # half width of tower at height v
        t = (v + 0.6) / (-1.6)
        return 0.86 - (0.86 - 0.46) * (t ** 0.85)

    # tier rings with beads
    for v in (-1.0, -1.5, -2.0):
        h = hw(v) + 0.05
        ring = f"M {-h} {v + 0.08} Q 0 {v + 0.16} {h} {v + 0.08} L {h} {v - 0.06} Q 0 {v + 0.02} {-h} {v - 0.06} Z"
        front.append(f'<path d="{F.d(ring)}" fill="{ctx.grad("metal", shade(metal, 0.08))}" stroke="{shade(metal, -0.6)}" stroke-width="{_f(ctx.sw * 0.8)}"/>')
        pts = [(-h * 0.9 + i * (1.8 * h) / 9, v + 0.05 + 0.06 * (1 - ((-h * 0.9 + i * (1.8 * h) / 9) / h) ** 2)) for i in range(10)]
        front.append(_beads(F, pts, ctx.r * 0.026, metal, ctx))
    # filigree scrolls on the panels
    if view != "back":
        for v in (-0.8, -1.25, -1.75):
            for side in (-1, 1):
                u = side * hw(v) * 0.55
                if G is not None:
                    u = u * 0.6 + 0.12
                front.append(_scroll(F, u, v, 0.11, metal, ctx, side))
    else:
        for v in (-0.8, -1.25, -1.75):
            for side in (-1, 1):
                front.append(_scroll(F, side * hw(v) * 0.4, v, 0.1, metal, ctx, side))
    # finial
    cap = "M -0.5 -2.14 Q -0.52 -2.42 -0.22 -2.5 Q -0.06 -2.56 0 -2.92 Q 0.06 -2.56 0.22 -2.5 Q 0.52 -2.42 0.5 -2.14 Q 0 -2.06 -0.5 -2.14 Z"
    front.append(f'<path d="{F.d(cap)}" fill="{ctx.grad("metal", metal)}" stroke="{shade(metal, -0.6)}" stroke-width="{_f(ctx.sw)}"/>')
    ox, oy = F.pt(0, -2.98)
    front.append(f'<circle cx="{_f(ox)}" cy="{_f(oy)}" r="{_f(ctx.r * 0.1)}" fill="{ctx.grad("orb", metal)}" stroke="{shade(metal, -0.6)}" stroke-width="{_f(ctx.sw * 0.7)}"/>')
    # central plaque with gem (front and side)
    if view != "back":
        P = G or F
        plq = "M 0 -1.82 C 0.3 -1.6 0.32 -1.2 0 -1.06 C -0.32 -1.2 -0.3 -1.6 0 -1.82 Z"
        front.append(f'<path d="{P.d(plq)}" fill="{ctx.grad("metal", shade(metal, 0.1))}" stroke="{shade(metal, -0.6)}" stroke-width="{_f(ctx.sw)}"/>')
        px, py = P.pt(0, -1.36)
        front.append(_gem(px, py, ctx.r * 0.1 * P.kx, ctx.r * 0.13, gem, metal, ctx))
        sx, sy = P.pt(0, -1.62)
        front.append(f'<circle cx="{_f(sx)}" cy="{_f(sy)}" r="{_f(ctx.r * 0.05)}" fill="{ctx.grad("gem", gem)}"/>')
    front.append(_band(F, ctx, metal, gem, view, gem_frame=G))
    if view == "back":
        front.append(_back_ties(F, ctx, ctx.gem))
    anchors = {"crest": F.pt(0, -2.62), "crest_s": 0.85, "feather": F.pt(-0.52, -1.75), "feather_ang": -18}
    return behind, front, anchors


def _crown_flame(ctx):
    metal, gem = ctx.metal, ctx.gem
    F, G = _frames(ctx)
    view = ctx.view
    front = []
    us = [-0.7, -0.36, 0.0, 0.36, 0.7]
    hs = [0.95, 1.3, 1.65, 1.3, 0.95]
    angs = [-22, -10, 0, 10, 22]
    # back row of flames, darker, between the front ones
    for u, h, a in zip([-0.53, -0.18, 0.18, 0.53], [1.1, 1.45, 1.45, 1.1], [-16, -5, 5, 16]):
        x, y = F.pt(u, -0.6)
        front.append(_flame(x, y, ctx.r * 0.36 * F.kx, ctx.r * h, a, metal, ctx, hook=0.2 * (1 if u > 0 else -1), dark=0.28, inner=False))
    for i, (u, h, a) in enumerate(zip(us, hs, angs)):
        x, y = F.pt(u, -0.58)
        g = gem if view != "back" and (i == 2 or view == "front") else None
        front.append(_flame(x, y, ctx.r * 0.42 * F.kx, ctx.r * h, a, metal, ctx, hook=0.0 if i == 2 else 0.22 * (1 if u > 0 else -1), gem=g))
    front.append(_band(F, ctx, metal, gem, view, gem_frame=G))
    if view == "back":
        front.append(_back_ties(F, ctx, gem))
    anchors = {"crest": F.pt(0, -2.15), "crest_s": 0.75, "feather": F.pt(-0.5, -1.45), "feather_ang": -20}
    return [], front, anchors


def _crown_low(ctx):
    metal, gem = ctx.metal, ctx.gem
    F, G = _frames(ctx)
    view = ctx.view
    front = []
    path = ("M -0.98 -0.6 L -0.95 -0.84 Q -0.82 -0.8 -0.7 -1.0 Q -0.58 -0.82 -0.42 -0.88 Q -0.26 -0.92 -0.2 -1.06 "
            "Q -0.1 -1.0 0 -1.28 Q 0.1 -1.0 0.2 -1.06 Q 0.26 -0.92 0.42 -0.88 Q 0.58 -0.82 0.7 -1.0 "
            "Q 0.82 -0.8 0.95 -0.84 L 0.98 -0.6 Q 0 -0.5 -0.98 -0.6 Z")
    front.append(f'<path d="{F.d(path)}" fill="{ctx.grad("metal", metal)}" stroke="{shade(metal, -0.6)}" stroke-width="{_f(ctx.sw)}" stroke-linejoin="round"/>')
    inner = ("M -0.82 -0.66 Q -0.72 -0.78 -0.7 -0.9 Q -0.6 -0.76 -0.45 -0.8 M -0.3 -0.68 Q -0.14 -0.82 0 -1.12 "
             "Q 0.14 -0.82 0.3 -0.68 M 0.45 -0.8 Q 0.6 -0.76 0.7 -0.9 Q 0.72 -0.78 0.82 -0.66")
    front.append(f'<path d="{F.d(inner)}" fill="none" stroke="{shade(metal, -0.45)}" stroke-width="{_f(ctx.sw * 0.7)}"/>')
    for u, v in [(-0.7, -1.0), (0, -1.28), (0.7, -1.0), (-0.2, -1.06), (0.2, -1.06)]:
        x, y = F.pt(u, v - 0.04)
        front.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(ctx.r * 0.045)}" fill="{ctx.grad("orb", shade(metal, 0.2))}" stroke="{shade(metal, -0.5)}" stroke-width="{_f(ctx.sw * 0.4)}"/>')
    if view != "back":
        P = G or F
        for u, v, k in [(0, -0.85, 1.0), (-0.7, -0.78, 0.7), (0.7, -0.78, 0.7)]:
            if G is not None and u < 0:
                continue
            x, y = P.pt(u, v)
            front.append(_gem(x, y, ctx.r * 0.06 * k * P.kx, ctx.r * 0.075 * k, gem, metal, ctx, setting=False))
    front.append(_band(F, ctx, metal, gem, view, gem_frame=G))
    if view == "back":
        front.append(_back_ties(F, ctx, gem))
    anchors = {"crest": F.pt(0, -1.25), "crest_s": 0.7, "feather": F.pt(-0.45, -0.95), "feather_ang": -22}
    return [], front, anchors


def _diadem(ctx):
    metal, gem = ctx.metal, ctx.gem
    F, G = _frames(ctx)
    view = ctx.view
    front = []
    d = "M -0.99 -0.36 Q 0 -0.24 0.99 -0.36 L 0.97 -0.5 Q 0 -0.38 -0.97 -0.5 Z"
    front.append(f'<path d="{F.d(d)}" fill="{ctx.grad("metal", metal)}" stroke="{shade(metal, -0.6)}" stroke-width="{_f(ctx.sw * 0.8)}"/>')
    pts = [(-0.9 + i * 0.12, -0.43 + 0.06 * (1 - ((-0.9 + i * 0.12) / 1.0) ** 2)) for i in range(16)]
    front.append(_beads(F, pts, ctx.r * 0.022, metal, ctx))
    if view != "back":
        P = G or F
        # small upward point and a pendant drop onto the forehead
        pk = "M -0.12 -0.42 Q -0.04 -0.5 0 -0.66 Q 0.04 -0.5 0.12 -0.42 Z"
        front.append(f'<path d="{P.d(pk)}" fill="{ctx.grad("metal", metal)}" stroke="{shade(metal, -0.6)}" stroke-width="{_f(ctx.sw * 0.6)}"/>')
        x, y = P.pt(0, -0.37)
        front.append(_gem(x, y, ctx.r * 0.06 * P.kx, ctx.r * 0.07, gem, metal, ctx))
        x2, y2 = P.pt(0, -0.22)
        front.append(f'<line x1="{_f(x)}" y1="{_f(y)}" x2="{_f(x2)}" y2="{_f(y2)}" stroke="{metal}" stroke-width="{_f(ctx.sw * 0.6)}"/>')
        front.append(f'<ellipse cx="{_f(x2)}" cy="{_f(y2)}" rx="{_f(ctx.r * 0.035 * P.kx)}" ry="{_f(ctx.r * 0.05)}" fill="{ctx.grad("gem", gem)}" stroke="{shade(metal, -0.5)}" stroke-width="{_f(ctx.sw * 0.4)}"/>')
    else:
        front.append(_back_ties(F, ctx, gem, y=-0.42, length=1.6))
    anchors = {"crest": F.pt(0, -0.95), "crest_s": 0.6, "feather": F.pt(-0.45, -0.85), "feather_ang": -24}
    return [], front, anchors


def _turban(ctx):
    cloth, band = ctx.color, ctx.accent if ctx.accent else GOLD
    view = ctx.view
    F = Frame(ctx.cx, ctx.cy, ctx.r)
    behind, front = [], []
    dark = shade(cloth, -0.35)
    lite = shade(cloth, 0.35) if _lum(cloth) < 0.85 else "#FFFFFF"
    if view == "side":
        outline = ("M 0.86 -0.3 C 1.1 -0.85 1.0 -1.8 0.15 -2.05 C -0.6 -2.15 -1.25 -1.6 -1.25 -0.85 "
                   "C -1.25 -0.45 -1.05 -0.15 -0.9 -0.05 Q -0.1 -0.2 0.86 -0.3 Z")
    else:
        outline = ("M -1.04 -0.28 C -1.3 -1.0 -1.08 -1.98 -0.1 -2.08 Q 0 -2.1 0.1 -2.08 C 1.08 -1.98 1.3 -1.0 1.04 -0.28 "
                   "Q 0 -0.12 -1.04 -0.28 Z")
    front.append(f'<path d="{F.d(outline)}" fill="{ctx.grad("cloth", cloth)}" stroke="{shade(cloth, -0.55)}" stroke-width="{_f(ctx.sw)}" stroke-linejoin="round"/>')
    # wrap folds: criss-crossing bands
    folds = []
    if view == "front":
        for k in range(6):
            v = -0.5 - k * 0.28
            folds.append(f"M -1.1 {v + 0.12} Q -0.2 {v - 0.25} 0.5 {v - 0.45}")
            folds.append(f"M 1.1 {v + 0.02} Q 0.3 {v - 0.2} -0.3 {v - 0.5}")
    elif view == "side":
        for k in range(7):
            v = -0.35 - k * 0.26
            folds.append(f"M 0.95 {v + 0.02 - k * 0.02} Q 0.0 {v - 0.25} -1.2 {v + 0.35 - k * 0.04}")
    else:  # back: wraps converge on a knot
        for k in range(5):
            v = -0.45 - k * 0.27
            folds.append(f"M -1.1 {v + 0.15} Q -0.4 {v - 0.05} 0 {-0.9 - k * 0.12}")
            folds.append(f"M 1.1 {v + 0.15} Q 0.4 {v - 0.05} 0 {-0.9 - k * 0.12}")
    clip = f"{ctx.uid}_turclip_{view}"
    ctx.defs[clip] = f'<clipPath id="{clip}"><path d="{F.d(outline)}"/></clipPath>'
    fd = " ".join(F.d(f) for f in folds)
    front.append(f'<g clip-path="url(#{clip})">'
                 f'<path d="{fd}" fill="none" stroke="{dark}" stroke-width="{_f(ctx.sw * 2.2)}" opacity="0.45" stroke-linecap="round"/>'
                 f'<path d="{fd}" fill="none" stroke="{lite}" stroke-width="{_f(ctx.sw * 1.1)}" opacity="0.55" stroke-linecap="round" transform="translate(0 {_f(ctx.r * 0.05)})"/>'
                 f'</g>')
    # gold diadem band around the base
    if view == "side":
        bd = "M 0.9 -0.32 Q -0.1 -0.2 -0.98 -0.04 L -1.04 -0.2 Q -0.1 -0.38 0.92 -0.5 Z"
    else:
        bd = "M -1.04 -0.28 Q 0 -0.12 1.04 -0.28 L 1.06 -0.44 Q 0 -0.28 -1.06 -0.44 Z"
    front.append(f'<path d="{F.d(bd)}" fill="{ctx.grad("metal", band)}" stroke="{shade(band, -0.6)}" stroke-width="{_f(ctx.sw * 0.8)}"/>')
    if view == "side":
        pts = [(0.85 - i * 0.13, -0.41 + i * 0.024) for i in range(14)]
    else:
        pts = [(-0.95 + i * 0.127, -0.36 + 0.08 * (1 - ((-0.95 + i * 0.127) / 1.05) ** 2)) for i in range(16)]
    front.append(_beads(F, pts, ctx.r * 0.024, band, ctx))
    gem = RUBY
    if view == "front":
        x, y = F.pt(0, -0.38)
        front.append(_gem(x, y, ctx.r * 0.07, ctx.r * 0.08, gem, band, ctx))
        # sarpech: jewelled ornament rising at the front of the turban
        sp = "M -0.12 -0.5 C -0.2 -0.85 -0.06 -1.1 0 -1.32 C 0.06 -1.1 0.2 -0.85 0.12 -0.5 Q 0 -0.44 -0.12 -0.5 Z"
        front.append(f'<path d="{F.d(sp)}" fill="{ctx.grad("metal", band)}" stroke="{shade(band, -0.6)}" stroke-width="{_f(ctx.sw * 0.7)}"/>')
        x, y = F.pt(0, -0.8)
        front.append(_gem(x, y, ctx.r * 0.05, ctx.r * 0.065, "#2D7D5A", band, ctx, setting=False))
        anchors = {"crest": F.pt(0, -1.25), "crest_s": 0.85, "feather": F.pt(-0.4, -1.4), "feather_ang": -18}
    elif view == "side":
        x, y = F.pt(0.82, -0.42)
        front.append(_gem(x, y, ctx.r * 0.04, ctx.r * 0.075, gem, band, ctx))
        sp = "M 0.74 -0.5 C 0.74 -0.85 0.82 -1.1 0.86 -1.3 C 0.92 -1.1 0.96 -0.85 0.9 -0.5 Z"
        front.append(f'<path d="{F.d(sp)}" fill="{ctx.grad("metal", band)}" stroke="{shade(band, -0.6)}" stroke-width="{_f(ctx.sw * 0.7)}"/>')
        anchors = {"crest": F.pt(0.78, -1.2), "crest_s": 0.85, "feather": F.pt(0.2, -1.6), "feather_ang": -12}
    else:
        # knot and hanging tail (shamla) at the back
        kx, ky = F.pt(0, -0.95)
        front.append(f'<ellipse cx="{_f(kx)}" cy="{_f(ky)}" rx="{_f(ctx.r * 0.22)}" ry="{_f(ctx.r * 0.16)}" fill="{ctx.grad("cloth", cloth)}" stroke="{shade(cloth, -0.55)}" stroke-width="{_f(ctx.sw * 0.8)}"/>')
        tail = "M -0.12 -0.85 C -0.25 -0.2 -0.3 0.4 -0.38 1.15 L 0.12 1.08 C 0.12 0.4 0.15 -0.2 0.12 -0.85 Z"
        front.append(f'<path d="{F.d(tail)}" fill="{ctx.grad("cloth", cloth)}" stroke="{shade(cloth, -0.55)}" stroke-width="{_f(ctx.sw * 0.8)}"/>')
        tb = "M -0.37 1.0 L 0.12 0.93 L 0.12 1.08 L -0.38 1.15 Z"
        front.append(f'<path d="{F.d(tb)}" fill="{ctx.grad("metal", band)}" stroke="{shade(band, -0.6)}" stroke-width="{_f(ctx.sw * 0.5)}"/>')
        anchors = {"crest": F.pt(0, -1.25), "crest_s": 0.85, "feather": F.pt(0.4, -1.4), "feather_ang": 18}
    return behind, front, anchors


def _jata(ctx):
    hair, tie = ctx.color, ctx.accent if ctx.accent else "#8A5A2B"
    view = ctx.view
    F = Frame(ctx.cx, ctx.cy, ctx.r)
    behind, front = [], []
    dark, lite = shade(hair, -0.5), shade(hair, 0.3)
    sw = ctx.sw
    r = ctx.r
    # matted locks falling behind the shoulders (front / side) or down the back (back)
    locks = []
    xs = [-0.98, -0.82, -0.66, 0.66, 0.82, 0.98] if view == "front" else (
        [-0.98, -0.82, -0.66, -0.5] if view == "side" else [-0.85, -0.55, -0.25, 0.05, 0.35, 0.65, 0.9])
    for i, u in enumerate(xs):
        end = 2.5 + (i % 3) * 0.3
        sway = 0.18 * (1 if (u > 0) == (i % 2 == 0) else -1)
        d = F.d(f"M {u} -0.4 C {u + sway} 0.4 {u - sway} 1.3 {u + sway * 0.6} {end - 0.4} "
                f"Q {u + sway * 0.8} {end - 0.1} {u + sway * 0.3} {end}")
        locks.append(f'<path d="{d}" fill="none" stroke="{dark}" stroke-width="{_f(r * 0.19)}" stroke-linecap="round"/>'
                     f'<path d="{d}" fill="none" stroke="{hair}" stroke-width="{_f(r * 0.13)}" stroke-linecap="round"/>'
                     f'<path d="{d}" fill="none" stroke="{lite}" stroke-width="{_f(r * 0.025)}" opacity="0.55" '
                     f'transform="translate({_f(-r * 0.03)} 0)" stroke-linecap="round"/>')
        # matted clumps along each lock
        for k in range(3):
            v = 0.3 + k * 0.7 + (i % 2) * 0.2
            x, y = F.pt(u + sway * (0.3 - k * 0.2), v)
            locks.append(f'<ellipse cx="{_f(x)}" cy="{_f(y)}" rx="{_f(r * 0.085)}" ry="{_f(r * 0.05)}" fill="{dark}" opacity="0.6"/>')
    if view == "back":
        front.extend(locks)
    else:
        behind.extend(locks)
    # hair over the skull, drawn as strands combed up into the pile
    if view == "front":
        cap = ("M -1.03 -0.05 C -1.12 -0.75 -0.65 -1.1 0 -1.1 C 0.65 -1.1 1.12 -0.75 1.03 -0.05 "
               "Q 0.95 -0.3 0.82 -0.32 Q 0.7 -0.45 0.5 -0.44 Q 0.25 -0.52 0 -0.46 Q -0.25 -0.52 -0.5 -0.44 "
               "Q -0.7 -0.45 -0.82 -0.32 Q -0.95 -0.3 -1.03 -0.05 Z")
        strands = [f"M {u} {-0.4 - abs(u) * 0.05} Q {u * 0.7} -0.85 {u * 0.35} -1.02" for u in (-0.9, -0.7, -0.5, -0.3, -0.1, 0.1, 0.3, 0.5, 0.7, 0.9)]
    elif view == "side":
        cap = ("M -1.03 0.2 C -1.12 -0.75 -0.65 -1.1 0 -1.1 C 0.6 -1.1 0.95 -0.78 0.92 -0.42 "
               "Q 0.7 -0.5 0.45 -0.44 Q 0.25 -0.4 0.1 -0.32 C -0.15 -0.1 -0.3 0.1 -0.42 0.3 Q -0.7 0.15 -1.03 0.2 Z")
        strands = [f"M {u} {v} Q {u * 0.6 - 0.1} -0.8 -0.25 -1.05" for u, v in ((0.8, -0.45), (0.5, -0.42), (0.2, -0.3), (-0.2, 0.0), (-0.6, 0.1), (-0.95, 0.1))]
    else:
        cap = ("M -1.04 0.25 C -1.12 -0.75 -0.65 -1.1 0 -1.1 C 0.65 -1.1 1.12 -0.75 1.04 0.25 "
               "Q 0.85 0.45 0.65 0.32 Q 0.45 0.5 0.2 0.35 Q 0 0.52 -0.2 0.35 Q -0.45 0.5 -0.65 0.32 Q -0.85 0.45 -1.04 0.25 Z")
        strands = [f"M {u} 0.35 Q {u * 0.9} -0.5 {u * 0.35} -1.02" for u in (-0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9)]
    front.append(f'<path d="{F.d(cap)}" fill="{hair}" stroke="{dark}" stroke-width="{_f(sw)}"/>')
    sd = " ".join(F.d(x) for x in strands)
    front.append(f'<path d="{sd}" fill="none" stroke="{dark}" stroke-width="{_f(sw * 1.1)}" opacity="0.7"/>'
                 f'<path d="{sd}" fill="none" stroke="{lite}" stroke-width="{_f(sw * 0.5)}" opacity="0.45" transform="translate({_f(r * 0.04)} 0)"/>')
    # piled matted locks: loops of rope, slightly staggered, narrowing upward
    bx = 0.0 if view != "side" else -0.25
    loops = [(bx - 0.22, -1.1, 0.42, 0.2, -14), (bx + 0.24, -1.12, 0.4, 0.2, 12), (bx + 0.02, -1.3, 0.46, 0.21, 3),
             (bx - 0.16, -1.52, 0.34, 0.19, -12), (bx + 0.17, -1.56, 0.32, 0.19, 14), (bx, -1.76, 0.3, 0.18, -4),
             (bx + 0.03, -1.96, 0.2, 0.15, 8)]
    # cone of matted hair under the loops, so the pile reads as one mass
    cone = F.d(f"M {bx - 0.66} -1.0 C {bx - 0.6} -1.5 {bx - 0.32} -1.95 {bx} -2.12 C {bx + 0.32} -1.95 {bx + 0.6} -1.5 {bx + 0.66} -1.0 Z")
    front.append(f'<path d="{cone}" fill="{shade(hair, -0.25)}" stroke="{dark}" stroke-width="{_f(sw)}"/>')
    for (u, v, w, h, rot) in loops:
        x, y = F.pt(u, v)
        W, H = w * r, h * r
        g = [f'<g transform="translate({_f(x)} {_f(y)}) rotate({rot})">']
        d = (f"M {_f(-W)} 0 C {_f(-W)} {_f(-H * 1.5)} {_f(W)} {_f(-H * 1.5)} {_f(W)} 0 "
             f"C {_f(W)} {_f(H * 0.75)} {_f(-W)} {_f(H * 0.75)} {_f(-W)} 0 Z")
        g.append(f'<path d="{d}" fill="{ctx.grad("cloth", hair, False)}" stroke="{dark}" stroke-width="{_f(sw)}"/>')
        for j in range(7):
            t = -0.85 + j * 0.28
            g.append(f'<path d="M {_f(t * W)} {_f(-H * 0.75)} Q {_f(t * W + W * 0.18)} {_f(-H * 0.2)} {_f(t * W + W * 0.08)} {_f(H * 0.4)}" '
                     f'stroke="{dark}" stroke-width="{_f(sw * 0.8)}" fill="none" opacity="0.75"/>')
        g.append(f'<path d="M {_f(-W * 0.55)} {_f(-H * 0.8)} Q {_f(-W * 0.1)} {_f(-H * 1.15)} {_f(W * 0.35)} {_f(-H * 0.95)}" '
                 f'stroke="{lite}" stroke-width="{_f(sw * 1.0)}" fill="none" opacity="0.55" stroke-linecap="round"/>')
        g.append("</g>")
        front.append("".join(g))
    # tie band at the base of the pile
    tb = F.d(f"M {bx - 0.62} -0.98 Q {bx} -0.86 {bx + 0.62} -0.98 L {bx + 0.6} -1.1 Q {bx} -0.99 {bx - 0.6} -1.1 Z")
    front.append(f'<path d="{tb}" fill="{ctx.grad("metal", tie)}" stroke="{shade(tie, -0.5)}" stroke-width="{_f(sw * 0.7)}"/>')
    # crescent moon tucked at the side of the pile (viewer's right in front)
    if view != "back":
        cu = bx + 0.55 if view == "front" else bx + 0.42
        x, y = F.pt(cu, -1.58)
        front.append(_crescent(x, y, r * 0.32, ctx, tilt=28))
    else:
        x, y = F.pt(-0.55, -1.58)
        front.insert(0, _crescent(x, y, r * 0.32, ctx, tilt=-28))
    anchors = {"crest": F.pt(bx, -2.12), "crest_s": 0.7, "feather": F.pt(bx - 0.4, -1.6), "feather_ang": -22}
    return behind, front, anchors


def _cobra(ctx):
    hood, belly = ctx.color, ctx.accent if ctx.accent else "#D8C38A"
    view = ctx.view
    n = int(ctx.hg.get("heads", 5) or 5)
    behind, front = [], []
    sw = ctx.sw
    r = ctx.r
    if view == "side":
        F = Frame(ctx.cx, ctx.cy, r, kx=0.55, ox=-0.6)
    else:
        F = Frame(ctx.cx, ctx.cy, r)
    span = 34 if n <= 5 else 26
    angs = [(-(n - 1) / 2 + i) * span for i in range(n)]
    out = []
    centres = []
    for a_deg in angs:
        a = math.radians(a_deg)
        R = 1.32
        centres.append((R * math.sin(a), -0.62 - R * math.cos(a) * 0.95))
    # necks: thick tapered columns rising from behind the nape to each hood
    dhood = shade(hood, -0.2)
    for (hu, hv), a_deg in zip(centres, angs):
        a = math.radians(a_deg)
        d = F.d(f"M {0.22 * math.sin(a)} {0.45 if view == 'side' else 0.7} Q {hu * 0.35} {hv + 0.9} {hu * 0.92} {hv + 0.32}")
        out.append(f'<path d="{d}" fill="none" stroke="{shade(hood, -0.6)}" stroke-width="{_f(r * 0.36)}" stroke-linecap="round"/>'
                   f'<path d="{d}" fill="none" stroke="{dhood}" stroke-width="{_f(r * 0.3)}" stroke-linecap="round"/>'
                   f'<path d="{d}" fill="none" stroke="{shade(hood, 0.25)}" stroke-width="{_f(r * 0.05)}" opacity="0.5" '
                   f'transform="translate({_f(-r * 0.06)} 0)"/>')
    order = sorted(range(n), key=lambda i: -abs(angs[i]))
    for i in order:
        hu, hv = centres[i]
        x, y = F.pt(hu, hv)
        rot = angs[i] * 0.85
        if view == "side":
            rot = angs[i] * 0.5 + 18
        w, h = r * 0.8 * (0.72 if view == "side" else 1), r * 0.92
        g = [f'<g transform="translate({_f(x)} {_f(y)}) rotate({_f(rot)})">']
        hood_d = (f"M 0 {_f(-h * 0.52)} C {_f(w * 0.58)} {_f(-h * 0.55)} {_f(w * 0.62)} {_f(h * 0.0)} {_f(w * 0.17)} {_f(h * 0.5)} "
                  f"L {_f(-w * 0.17)} {_f(h * 0.5)} C {_f(-w * 0.62)} {_f(h * 0.0)} {_f(-w * 0.58)} {_f(-h * 0.55)} 0 {_f(-h * 0.52)} Z")
        g.append(f'<path d="{hood_d}" fill="{ctx.grad("cloth", hood)}" stroke="{shade(hood, -0.6)}" stroke-width="{_f(sw)}"/>')
        # scale rows on the hood
        for k in range(4):
            yy = -h * 0.3 + k * h * 0.18
            g.append(f'<path d="M {_f(-w * 0.42)} {_f(yy)} Q 0 {_f(yy + h * 0.12)} {_f(w * 0.42)} {_f(yy)}" stroke="{shade(hood, -0.4)}" '
                     f'stroke-width="{_f(sw * 0.45)}" fill="none" opacity="0.55"/>')
        if view != "back":
            bd = (f"M 0 {_f(-h * 0.36)} C {_f(w * 0.24)} {_f(-h * 0.32)} {_f(w * 0.26)} {_f(h * 0.2)} {_f(w * 0.1)} {_f(h * 0.5)} "
                  f"L {_f(-w * 0.1)} {_f(h * 0.5)} C {_f(-w * 0.26)} {_f(h * 0.2)} {_f(-w * 0.24)} {_f(-h * 0.32)} 0 {_f(-h * 0.36)} Z")
            g.append(f'<path d="{bd}" fill="{ctx.grad("cloth", belly)}" stroke="{shade(belly, -0.45)}" stroke-width="{_f(sw * 0.6)}"/>')
            for k in range(6):
                yy = -h * 0.24 + k * h * 0.12
                g.append(f'<path d="M {_f(-w * 0.19)} {_f(yy)} Q 0 {_f(yy + h * 0.05)} {_f(w * 0.19)} {_f(yy)}" stroke="{shade(belly, -0.4)}" stroke-width="{_f(sw * 0.5)}" fill="none"/>')
            # head bowing forward over the hood, eyes toward the viewer
            hd = (f"M {_f(-w * 0.2)} {_f(-h * 0.5)} C {_f(-w * 0.22)} {_f(-h * 0.72)} {_f(w * 0.22)} {_f(-h * 0.72)} {_f(w * 0.2)} {_f(-h * 0.5)} "
                  f"Q {_f(w * 0.12)} {_f(-h * 0.36)} 0 {_f(-h * 0.35)} Q {_f(-w * 0.12)} {_f(-h * 0.36)} {_f(-w * 0.2)} {_f(-h * 0.5)} Z")
            g.append(f'<path d="{hd}" fill="{ctx.grad("orb", hood)}" stroke="{shade(hood, -0.6)}" stroke-width="{_f(sw * 0.7)}"/>')
            for s in (-1, 1):
                g.append(f'<ellipse cx="{_f(s * w * 0.1)}" cy="{_f(-h * 0.53)}" rx="{_f(w * 0.045)}" ry="{_f(w * 0.035)}" fill="#E8C020" stroke="#111" stroke-width="{_f(sw * 0.3)}"/>'
                         f'<ellipse cx="{_f(s * w * 0.1)}" cy="{_f(-h * 0.53)}" rx="{_f(w * 0.012)}" ry="{_f(w * 0.03)}" fill="#111"/>')
            g.append(f'<path d="M 0 {_f(-h * 0.36)} l 0 {_f(h * 0.06)} l {_f(-w * 0.035)} {_f(h * 0.05)} M 0 {_f(-h * 0.3)} l {_f(w * 0.035)} {_f(h * 0.05)}" '
                     f'stroke="#B3122E" stroke-width="{_f(sw * 0.45)}" fill="none"/>')
        else:
            # dorsal spectacle mark
            for s in (-1, 1):
                g.append(f'<ellipse cx="{_f(s * w * 0.17)}" cy="{_f(-h * 0.08)}" rx="{_f(w * 0.12)}" ry="{_f(h * 0.09)}" fill="none" stroke="{shade(belly, 0.1)}" stroke-width="{_f(sw * 1.1)}"/>')
            g.append(f'<path d="M {_f(-w * 0.05)} {_f(-h * 0.08)} L {_f(w * 0.05)} {_f(-h * 0.08)}" stroke="{shade(belly, 0.1)}" stroke-width="{_f(sw * 1.1)}"/>')
            g.append(f'<ellipse cx="0" cy="{_f(-h * 0.52)}" rx="{_f(w * 0.19)}" ry="{_f(h * 0.12)}" fill="{ctx.grad("orb", hood)}" stroke="{shade(hood, -0.6)}" stroke-width="{_f(sw * 0.7)}"/>')
        g.append(f'<path d="M {_f(-w * 0.38)} {_f(-h * 0.25)} Q {_f(-w * 0.48)} {_f(h * 0.02)} {_f(-w * 0.22)} {_f(h * 0.35)}" fill="none" stroke="{shade(hood, 0.45)}" stroke-width="{_f(sw * 0.9)}" opacity="0.5"/>')
        g.append("</g>")
        out.append("".join(g))
    if view == "back":
        front.extend(out)
    else:
        behind.extend(out)
    anchors = {"crest": F.pt(0, -1.0) if view != "side" else Frame(ctx.cx, ctx.cy, r).pt(0, -1.0),
               "crest_s": 0.6, "feather": Frame(ctx.cx, ctx.cy, r).pt(-0.45, -0.9), "feather_ang": -22}
    return behind, front, anchors


def _helmet(ctx):
    metal, trim = ctx.color, ctx.accent if ctx.accent else GOLD
    view = ctx.view
    F = Frame(ctx.cx, ctx.cy, ctx.r)
    behind, front = [], []
    sw = ctx.sw
    # mail curtain (aventail) behind the head
    if view == "side":
        av = "M -1.12 -0.3 L -1.2 1.25 Q -0.6 1.4 -0.1 1.25 L 0.2 0.6 L -0.2 -0.3 Z"
    else:
        av = "M -1.12 -0.3 L -1.2 1.25 Q 0 1.45 1.2 1.25 L 1.12 -0.3 Z"
    clip = f"{ctx.uid}_avclip_{view}"
    ctx.defs[clip] = f'<clipPath id="{clip}"><path d="{F.d(av)}"/></clipPath>'
    mail = [f'<path d="{F.d(av)}" fill="{shade(metal, -0.25)}" stroke="{shade(metal, -0.6)}" stroke-width="{_f(sw)}"/>',
            f'<g clip-path="url(#{clip})">']
    rr = ctx.r * 0.07
    for j in range(13):
        for i in range(-9, 10):
            x = ctx.cx + i * rr * 1.7 + (j % 2) * rr * 0.85
            y = ctx.cy - 0.3 * ctx.r + j * rr * 1.25
            mail.append(f'<path d="M {_f(x - rr)} {_f(y)} Q {_f(x)} {_f(y + rr * 1.6)} {_f(x + rr)} {_f(y)}" fill="none" stroke="{shade(metal, 0.3)}" stroke-width="{_f(sw * 0.5)}" opacity="0.8"/>')
    mail.append("</g>")
    if view == "back":
        front.extend(mail)
    else:
        behind.extend(mail)
    # dome with a raised ridge and finial spike
    if view == "side":
        dome = "M -1.1 -0.2 C -1.2 -1.0 -0.7 -1.5 0.05 -1.55 C 0.65 -1.5 1.02 -1.0 1.0 -0.38 Q 0.0 -0.3 -1.1 -0.2 Z"
    else:
        dome = "M -1.08 -0.3 C -1.15 -1.05 -0.6 -1.5 0 -1.56 C 0.6 -1.5 1.15 -1.05 1.08 -0.3 Q 0 -0.16 -1.08 -0.3 Z"
    front.append(f'<path d="{F.d(dome)}" fill="{ctx.grad("metal", metal)}" stroke="{shade(metal, -0.6)}" stroke-width="{_f(sw)}"/>')
    if view != "side":
        ridge = "M -0.07 -1.55 Q -0.08 -0.9 -0.1 -0.42 L 0.1 -0.42 Q 0.08 -0.9 0.07 -1.55 Z"
        front.append(f'<path d="{F.d(ridge)}" fill="{ctx.grad("metal", trim)}" stroke="{shade(trim, -0.55)}" stroke-width="{_f(sw * 0.6)}"/>')
        for side in (-1, 1):
            front.append(f'<path d="{F.d(f"M {0.55 * side} -0.4 Q {0.62 * side} -1.0 {0.25 * side} -1.42")}" fill="none" stroke="{shade(metal, -0.45)}" stroke-width="{_f(sw * 0.8)}"/>')
    else:
        front.append(f'<path d="{F.d("M -1.05 -0.6 Q -0.4 -1.75 0.85 -0.9")}" fill="none" stroke="{trim}" stroke-width="{_f(sw * 2)}"/>')
    # brow band
    if view == "side":
        bb = "M -1.1 -0.2 Q 0 -0.3 1.0 -0.38 L 1.02 -0.52 Q 0 -0.46 -1.12 -0.36 Z"
    else:
        bb = "M -1.08 -0.3 Q 0 -0.16 1.08 -0.3 L 1.1 -0.46 Q 0 -0.32 -1.1 -0.46 Z"
    front.append(f'<path d="{F.d(bb)}" fill="{ctx.grad("metal", trim)}" stroke="{shade(trim, -0.6)}" stroke-width="{_f(sw * 0.8)}"/>')
    if view == "side":
        pts = [(0.9 - i * 0.14, -0.44 + i * 0.012) for i in range(14)]
    else:
        pts = [(-0.98 + i * 0.14, -0.38 + 0.07 * (1 - ((-0.98 + i * 0.14) / 1.08) ** 2)) for i in range(15)]
    front.append(_beads(F, pts, ctx.r * 0.022, trim, ctx))
    if view == "front":
        # nasal guard
        ng = "M -0.06 -0.32 L -0.05 0.12 Q 0 0.17 0.05 0.12 L 0.06 -0.32 Z"
        front.append(f'<path d="{F.d(ng)}" fill="{ctx.grad("metal", metal)}" stroke="{shade(metal, -0.6)}" stroke-width="{_f(sw * 0.6)}"/>')
    elif view == "side":
        ng = "M 0.92 -0.4 L 1.04 0.1 Q 1.0 0.16 0.96 0.12 L 0.84 -0.38 Z"
        front.append(f'<path d="{F.d(ng)}" fill="{ctx.grad("metal", metal)}" stroke="{shade(metal, -0.6)}" stroke-width="{_f(sw * 0.6)}"/>')
    # finial
    fx = 0.05 if view == "side" else 0
    fin = f"M {fx - 0.12} -1.5 Q {fx - 0.14} -1.66 {fx - 0.05} -1.72 L {fx} -2.0 L {fx + 0.05} -1.72 Q {fx + 0.14} -1.66 {fx + 0.12} -1.5 Z"
    front.append(f'<path d="{F.d(fin)}" fill="{ctx.grad("metal", trim)}" stroke="{shade(trim, -0.6)}" stroke-width="{_f(sw * 0.7)}"/>')
    anchors = {"crest": F.pt(fx, -1.7), "crest_s": 0.85, "feather": F.pt(-0.5, -1.3), "feather_ang": -20}
    return behind, front, anchors


def _veil(ctx, opaque=False):
    cloth, border = ctx.color, ctx.accent if ctx.accent else GOLD
    view = ctx.view
    F = Frame(ctx.cx, ctx.cy, ctx.r)
    behind, front = [], []
    sw = ctx.sw
    r = ctx.r
    op_back = 1.0 if opaque else 0.62
    op_front = 1.0 if opaque else 0.5
    fold_c = shade(cloth, -0.35)

    def edge_strokes(d):
        return (f'<path d="{d}" fill="none" stroke="{shade(border, -0.45)}" stroke-width="{_f(r * 0.1)}" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="none" stroke="{border}" stroke-width="{_f(r * 0.075)}" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="none" stroke="{shade(border, 0.6)}" stroke-width="{_f(r * 0.025)}" '
                f'stroke-dasharray="{_f(r * 0.02)} {_f(r * 0.06)}" stroke-linecap="round"/>')

    if view == "back":
        cover = ("M -1.12 0.2 C -1.22 -0.95 -0.7 -1.26 0 -1.26 C 0.7 -1.26 1.22 -0.95 1.12 0.2 "
                 "C 1.3 1.0 1.6 2.2 1.75 3.3 L -1.75 3.3 C -1.6 2.2 -1.3 1.0 -1.12 0.2 Z")
        folds = [f"M {u * 0.45} -0.9 Q {u * 0.8} 1.2 {u} 3.25" for u in (-1.5, -0.95, -0.45, 0.05, 0.55, 1.05, 1.5)]
        front.append(f'<path d="{F.d(cover)}" fill="{ctx.grad("cloth", cloth)}" opacity="{op_back}" stroke="{shade(cloth, -0.45)}" stroke-width="{_f(sw * 0.7)}"/>')
        front.append(f'<path d="{" ".join(F.d(f) for f in folds)}" fill="none" stroke="{fold_c}" stroke-width="{_f(sw * 1.3)}" opacity="0.45"/>')
        front.append(edge_strokes(F.d("M -1.75 3.3 L 1.75 3.3")))
        anchors = {"crest": F.pt(0, -1.24), "crest_s": 0.6, "feather": F.pt(0.4, -1.05), "feather_ang": 20}
        return behind, front, anchors

    if view == "side":
        fall = ("M 0.35 -1.0 C -0.7 -1.32 -1.38 -0.6 -1.45 0.4 C -1.55 1.4 -1.6 2.4 -1.72 3.3 L 0.3 3.3 "
                "C 0.1 2.4 -0.15 1.6 -0.35 0.9 C -0.5 0.3 -0.3 -0.3 0.35 -0.72 Z")
        folds_b = [f"M {u} -0.2 Q {u - 0.1} 1.5 {u - 0.2} 3.25" for u in (-1.3, -1.0, -0.7, -0.4)]
        hem = "M -1.72 3.3 L 0.3 3.3"
        drape = ("M 0.62 -0.76 C 0.3 -1.22 -0.65 -1.28 -1.08 -0.68 C -1.28 -0.15 -1.2 0.6 -1.18 1.2 "
                 "C -1.2 1.7 -1.25 2.1 -1.32 2.5 L -0.55 2.5 C -0.5 2.0 -0.45 1.6 -0.45 1.15 "
                 "C -0.5 0.5 -0.35 -0.1 0.05 -0.5 C 0.3 -0.68 0.5 -0.73 0.62 -0.76 Z")
        edge = "M 0.62 -0.76 C 0.5 -0.73 0.3 -0.68 0.05 -0.5 C -0.35 -0.1 -0.5 0.5 -0.45 1.15 C -0.45 1.6 -0.5 2.0 -0.55 2.5"
        folds_f = ["M -0.85 2.4 Q -0.95 0.6 -0.75 -0.5 Q -0.4 -1.0 0.2 -1.05", "M -1.1 2.4 Q -1.1 0.8 -1.0 -0.2"]
    else:
        fall = "M -0.7 -1.0 C -1.3 -0.3 -1.45 1.2 -1.75 3.3 L 1.75 3.3 C 1.45 1.2 1.3 -0.3 0.7 -1.0 Z"
        folds_b = [f"M {u * 0.55} -0.3 Q {u * 0.85} 1.3 {u} 3.25" for u in (-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5)]
        hem = "M -1.75 3.3 L 1.75 3.3"
        drape = ("M -1.55 2.6 C -1.36 1.2 -1.26 0.0 -1.16 -0.7 C -0.96 -1.2 -0.4 -1.28 0 -1.28 C 0.4 -1.28 0.96 -1.2 1.16 -0.7 "
                 "C 1.26 0.0 1.36 1.2 1.55 2.6 L 1.0 2.6 C 0.92 1.8 0.88 1.3 0.86 0.95 C 0.9 0.2 0.85 -0.5 0.55 -0.66 "
                 "Q 0 -0.86 -0.55 -0.66 C -0.85 -0.5 -0.9 0.2 -0.86 0.95 C -0.88 1.3 -0.92 1.8 -1.0 2.6 Z")
        edge = ("M -1.0 2.6 C -0.92 1.8 -0.88 1.3 -0.86 0.95 C -0.9 0.2 -0.85 -0.5 -0.55 -0.66 Q 0 -0.86 0.55 -0.66 "
                "C 0.85 -0.5 0.9 0.2 0.86 0.95 C 0.88 1.3 0.92 1.8 1.0 2.6")
        folds_f = ["M -1.3 2.5 Q -1.2 0.4 -1.0 -0.6 Q -0.6 -1.1 -0.2 -1.15", "M 1.3 2.5 Q 1.2 0.4 1.0 -0.6 Q 0.6 -1.1 0.2 -1.15",
                   "M -1.15 2.5 Q -1.1 1.2 -1.05 0.4", "M 1.15 2.5 Q 1.1 1.2 1.05 0.4"]
    behind.append(f'<path d="{F.d(fall)}" fill="{ctx.grad("cloth", cloth)}" opacity="{op_back}" stroke="{shade(cloth, -0.45)}" stroke-width="{_f(sw * 0.7)}"/>'
                  f'<path d="{" ".join(F.d(f) for f in folds_b)}" fill="none" stroke="{fold_c}" stroke-width="{_f(sw * 1.3)}" opacity="0.45"/>'
                  + edge_strokes(F.d(hem)))
    front.append(f'<path d="{F.d(drape)}" fill="{ctx.grad("cloth", cloth)}" opacity="{op_front}" stroke="{shade(cloth, -0.4)}" stroke-width="{_f(sw * 0.6)}"/>')
    fc = fold_c if opaque else "#FFFFFF"
    front.append(f'<path d="{" ".join(F.d(f) for f in folds_f)}" fill="none" stroke="{fc}" stroke-width="{_f(sw * 1.3)}" opacity="{0.55 if opaque else 0.35}"/>')
    front.append(edge_strokes(F.d(edge)))
    # lower hem of the side drapes
    if view == "side":
        front.append(edge_strokes(F.d("M -1.32 2.5 L -0.55 2.5")))
    else:
        front.append(edge_strokes(F.d("M -1.55 2.6 L -1.0 2.6")) + edge_strokes(F.d("M 1.0 2.6 L 1.55 2.6")))
    anchors = {"crest": F.pt(0, -1.26), "crest_s": 0.6, "feather": F.pt(-0.4, -1.12), "feather_ang": -20}
    return behind, front, anchors


def _wreath(ctx):
    petal, centre = ctx.color, ctx.accent if ctx.accent else GOLD
    view = ctx.view
    F = Frame(ctx.cx, ctx.cy, ctx.r)
    front = []
    sw = ctx.sw
    # positions along the visible arc of the ring
    if view == "side":
        ts = [i / 8 for i in range(9)]
        pts = [(0.9 - 1.95 * t, -0.48 - 0.12 * math.sin(t * math.pi) + 0.05 * t) for t in ts]
    else:
        pts = [(math.cos(math.radians(a)) * 0.9, -0.6 + math.sin(math.radians(a)) * 0.22) for a in range(180, -1, -18)]
        if view == "back":
            pts = [(u, v + 0.05) for u, v in pts]
    vine = " ".join(("M" if i == 0 else "L") + f" {_f(F.x(u))} {_f(F.y(v))}" for i, (u, v) in enumerate(pts))
    front.append(f'<path d="{vine}" fill="none" stroke="{shade(LEAF, -0.3)}" stroke-width="{_f(ctx.r * 0.06)}"/>')
    for i, (u, v) in enumerate(pts):
        x, y = F.pt(u, v)
        rr = ctx.r * 0.13
        for s in (-1, 1):
            lx, ly = x + s * rr * 0.9, y - rr * 0.35
            front.append(f'<ellipse cx="{_f(lx)}" cy="{_f(ly)}" rx="{_f(rr * 0.7)}" ry="{_f(rr * 0.28)}" transform="rotate({_f(s * -30)} {_f(lx)} {_f(ly)})" '
                         f'fill="{LEAF}" stroke="{shade(LEAF, -0.4)}" stroke-width="{_f(sw * 0.4)}"/>')
    for i, (u, v) in enumerate(pts):
        x, y = F.pt(u, v)
        rr = ctx.r * (0.12 if i % 2 == 0 else 0.1)
        for k in range(5):
            a = 2 * math.pi * k / 5 - math.pi / 2
            px, py = x + math.cos(a) * rr * 0.6, y + math.sin(a) * rr * 0.6
            front.append(f'<ellipse cx="{_f(px)}" cy="{_f(py)}" rx="{_f(rr * 0.55)}" ry="{_f(rr * 0.4)}" transform="rotate({_f(math.degrees(a))} {_f(px)} {_f(py)})" '
                         f'fill="{ctx.grad("orb", petal)}" stroke="{shade(petal, -0.4)}" stroke-width="{_f(sw * 0.4)}"/>')
        front.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(rr * 0.3)}" fill="{ctx.grad("orb", centre)}"/>')
    anchors = {"crest": F.pt(0, -0.85), "crest_s": 0.6, "feather": F.pt(-0.5, -0.75), "feather_ang": -25}
    return [], front, anchors


def _none(ctx):
    F = Frame(ctx.cx, ctx.cy, ctx.r)
    return [], [], {"crest": F.pt(0, -0.98), "crest_s": 0.6, "feather": F.pt(-0.45, -0.85), "feather_ang": -22}


_TYPES = {
    "crown_tall": _crown_tall, "crown_flame": _crown_flame, "crown_low": _crown_low, "diadem": _diadem,
    "turban": _turban, "jata_crescent": _jata, "cobra_hood": _cobra, "helmet": _helmet,
    "veil": _veil, "hood_cloth": lambda c: _veil(c, opaque=True), "flower_wreath": _wreath, "none": _none,
}

_METAL_TYPES = {"crown_tall", "crown_flame", "crown_low", "diadem", "helmet"}


def headgear(hg, view, head_center, head_r, uid):
    """Return (behind_svg, front_svg) for the headgear spec in the given view."""
    hg = dict(hg or {})
    typ = hg.get("type") or "none"
    if typ not in _TYPES:
        typ = "none"
    view = view if view in ("front", "side", "back") else "front"
    cx, cy = head_center
    ctx = Ctx(hg, view, float(cx), float(cy), float(head_r), uid)
    color = hg.get("color") or (GOLD if typ in _METAL_TYPES else "#EDE6D6")
    accent = hg.get("accent") or None
    ctx.color, ctx.accent = color, accent
    ctx.metal = color
    gem = accent if accent and accent.upper() != color.upper() else RUBY
    # a gold accent on a gold crown would vanish: use a ruby instead
    if typ in _METAL_TYPES and accent and abs(_lum(accent) - _lum(color)) < 0.08:
        gem = RUBY
    ctx.gem = gem
    behind, front, anc = _TYPES[typ](ctx)

    # crest
    crest = hg.get("crest") or "none"
    if crest != "none":
        cmetal = color if typ in _METAL_TYPES else (accent or GOLD)
        if _lum(cmetal) > 0.9 or typ in ("jata_crescent", "cobra_hood", "flower_wreath"):
            cmetal = accent if accent and typ in ("turban", "veil", "hood_cloth") else GOLD
        cacc = gem if typ in _METAL_TYPES else RUBY
        x, y = anc["crest"]
        s = head_r * anc.get("crest_s", 0.8)
        if view == "side" and crest in ("palm", "peacock_feather", "plume", "lotus"):
            angle = -8
        else:
            angle = 0
        c_svg = crest_svg(crest, x, y, s, cmetal, cacc, uid, angle=angle, ctx=ctx)
        if view == "back" and crest not in ("palm", "plume"):
            front.insert(0, c_svg)  # the crest sits on the far side, partly hidden by the headgear
        else:
            front.append(c_svg)

    # tucked peacock feather (front left)
    if hg.get("feather"):
        fx, fy = anc["feather"]
        ang = anc.get("feather_ang", -20)
        s = head_r * 0.95
        if view == "front":
            front.append(_peacock(fx, fy, s, ang, ctx))
        elif view == "side":
            behind.append(_peacock(fx - head_r * 0.1, fy, s, ang + 8, ctx))
        else:
            mx = 2 * cx - fx
            front.insert(0, _peacock(mx, fy, s, -ang, ctx))
    d = ctx.defs_svg()
    return d + "".join(behind), d + "".join(front)


__all__ = ["headgear", "crest_svg", "shade", "mix"]
