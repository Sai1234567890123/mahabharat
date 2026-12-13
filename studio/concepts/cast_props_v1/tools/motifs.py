"""Textile and metalwork motifs for the cast concept sheets.

API
---
border_band(kind, color, accent, uid, size=3.0, x0=0.0, y0=0.0, angle=0.0) -> (defs_svg, fill_ref)
    An SVG <pattern> (patternUnits userSpaceOnUse, tile `size` cm, default 3 cm) for filling a band
    or a whole garment: <rect ... fill="{fill_ref}"/>. kinds: plain, stripes, checks, floral_border,
    temple_border, dots, lotus, filigree (unknown kinds fall back to plain). `color` is the ground,
    `accent` the motif. x0 / y0 (cm) set the tile origin so a border motif can be aligned with a
    band edge (temple_border spires stand on the tile bottom: use y0 = band_bottom - size);
    angle rotates the pattern (degrees). Put defs_svg anywhere in the document before use.

ornament_medallion(cx, cy, r, metal, gem, uid) -> svg   round gold medallion, beaded rim, petals, gem.
filigree_strip(x, y, w, h, metal, uid) -> svg            metal strip with bead rows and scrolls.

Rendering note: cairosvg renders a pattern tile at one pixel per user unit, which blurs small cm
tiles. Every pattern here is therefore drawn at 100x scale and shrunk with patternTransform,
which keeps tiles sharp at any output size.
"""
import math

try:
    from headgear import shade, _metal_grad, _gem_grad, _orb_grad
except ImportError:  # imported as tools.motifs
    from .headgear import shade, _metal_grad, _gem_grad, _orb_grad

K = 100.0  # internal pattern scale


def _f(v):
    return f"{v:.2f}"


def _petal(cx, cy, rx, ry, ang, fill, stroke, sw):
    return (f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(rx)}" ry="{_f(ry)}" transform="rotate({_f(ang)} {_f(cx)} {_f(cy)})" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{_f(sw)}"/>')


def _tile(kind, color, accent, T):
    """Tile content for a T x T tile (T = size * K)."""
    a, c = accent, color
    da, dc = shade(accent, -0.45), shade(color, -0.3)
    la = shade(accent, 0.45)
    sw = T * 0.012
    o = [f'<rect width="{_f(T)}" height="{_f(T)}" fill="{c}"/>']
    if kind == "stripes":
        o.append(f'<rect x="{_f(T * 0.12)}" width="{_f(T * 0.2)}" height="{_f(T)}" fill="{a}"/>')
        o.append(f'<rect x="{_f(T * 0.42)}" width="{_f(T * 0.05)}" height="{_f(T)}" fill="{a}"/>')
        o.append(f'<rect x="{_f(T * 0.62)}" width="{_f(T * 0.05)}" height="{_f(T)}" fill="{da}" opacity="0.7"/>')
        o.append(f'<rect x="{_f(T * 0.16)}" width="{_f(T * 0.03)}" height="{_f(T)}" fill="{la}" opacity="0.8"/>')
    elif kind == "checks":
        o.append(f'<rect y="{_f(T * 0.0)}" width="{_f(T)}" height="{_f(T * 0.5)}" fill="{a}" opacity="0.45"/>')
        o.append(f'<rect x="0" width="{_f(T * 0.5)}" height="{_f(T)}" fill="{a}" opacity="0.45"/>')
        for p in (0.25, 0.75):
            o.append(f'<rect x="{_f(T * p - T * 0.01)}" width="{_f(T * 0.02)}" height="{_f(T)}" fill="{da}" opacity="0.5"/>')
            o.append(f'<rect y="{_f(T * p - T * 0.01)}" width="{_f(T)}" height="{_f(T * 0.02)}" fill="{da}" opacity="0.5"/>')
    elif kind == "dots":
        for (x, y, r) in [(0.25, 0.25, 0.1), (0.75, 0.75, 0.1), (0.75, 0.25, 0.04), (0.25, 0.75, 0.04)]:
            o.append(f'<circle cx="{_f(x * T)}" cy="{_f(y * T)}" r="{_f(r * T)}" fill="{a}" stroke="{da}" stroke-width="{_f(sw)}"/>')
            o.append(f'<circle cx="{_f((x - r * 0.3) * T)}" cy="{_f((y - r * 0.3) * T)}" r="{_f(r * 0.35 * T)}" fill="{la}" opacity="0.7"/>')
    elif kind == "floral_border":
        # thin rules top and bottom, a four-petal flower with leaf sprigs in the middle
        o.append(f'<rect y="{_f(T * 0.04)}" width="{_f(T)}" height="{_f(T * 0.06)}" fill="{a}"/>')
        o.append(f'<rect y="{_f(T * 0.9)}" width="{_f(T)}" height="{_f(T * 0.06)}" fill="{a}"/>')
        cx, cy = T * 0.5, T * 0.5
        for s in (-1, 1):
            o.append(f'<path d="M {_f(cx + s * T * 0.12)} {_f(cy)} Q {_f(cx + s * T * 0.3)} {_f(cy - T * 0.2)} {_f(cx + s * T * 0.5)} {_f(cy)}" '
                     f'fill="none" stroke="{da}" stroke-width="{_f(sw * 1.5)}"/>')
            o.append(_petal(cx + s * T * 0.33, cy - T * 0.12, T * 0.08, T * 0.035, s * -35, shade(a, -0.2), da, sw))
            o.append(_petal(cx + s * T * 0.42, cy + T * 0.04, T * 0.07, T * 0.03, s * 30, shade(a, -0.2), da, sw))
        for k in range(4):
            ang = 45 + k * 90
            px = cx + math.cos(math.radians(ang)) * T * 0.08
            py = cy + math.sin(math.radians(ang)) * T * 0.08
            o.append(_petal(px, py, T * 0.1, T * 0.055, ang, a, da, sw))
        o.append(f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(T * 0.045)}" fill="{dc}" stroke="{da}" stroke-width="{_f(sw)}"/>')
    elif kind == "temple_border":
        # stepped temple spire (gopuram silhouette) standing on a base rule
        base = T * 0.86
        o.append(f'<rect y="{_f(base)}" width="{_f(T)}" height="{_f(T * 0.1)}" fill="{a}"/>')
        o.append(f'<rect y="{_f(T * 0.04)}" width="{_f(T)}" height="{_f(T * 0.04)}" fill="{a}"/>')
        cx = T * 0.5
        steps = 4
        pts = [(cx - T * 0.42, base)]
        for i in range(steps):
            w0 = T * (0.42 - i * 0.09)
            w1 = T * (0.42 - (i + 1) * 0.09)
            y0 = base - i * T * 0.14
            y1 = y0 - T * 0.14
            pts += [(cx - w0, y1 + T * 0.03), (cx - w1, y1 + T * 0.03)]
        pts += [(cx, base - steps * T * 0.14 - T * 0.12)]
        right = [(2 * cx - x, y) for x, y in reversed(pts)]
        poly = pts + right
        d = "M " + " L ".join(f"{_f(x)} {_f(y)}" for x, y in poly) + " Z"
        o.append(f'<path d="{d}" fill="{a}" stroke="{da}" stroke-width="{_f(sw)}" stroke-linejoin="round"/>')
        # inner contrasting spire and a dot finial
        inner = [(cx - T * 0.22, base), (cx, base - T * 0.5), (cx + T * 0.22, base)]
        o.append(f'<path d="M {" L ".join(f"{_f(x)} {_f(y)}" for x, y in inner)} Z" fill="{dc}" opacity="0.55"/>')
        o.append(f'<circle cx="{_f(cx)}" cy="{_f(base - steps * T * 0.14 - T * 0.15)}" r="{_f(T * 0.035)}" fill="{a}"/>')
        # small triangles between spires
        for x in (0, T):
            o.append(f'<path d="M {_f(x - T * 0.07)} {_f(base)} L {_f(x)} {_f(base - T * 0.16)} L {_f(x + T * 0.07)} {_f(base)} Z" fill="{a}"/>')
    elif kind == "lotus":
        cx, cy = T * 0.5, T * 0.72
        for ang, h, w in [(-58, 0.3, 0.12), (58, 0.3, 0.12), (-28, 0.42, 0.14), (28, 0.42, 0.14), (0, 0.5, 0.16)]:
            hh, ww = h * T, w * T
            d = (f"M {_f(-ww / 2)} 0 C {_f(-ww * 0.62)} {_f(-hh * 0.42)} {_f(-ww * 0.18)} {_f(-hh * 0.62)} 0 {_f(-hh)} "
                 f"C {_f(ww * 0.18)} {_f(-hh * 0.62)} {_f(ww * 0.62)} {_f(-hh * 0.42)} {_f(ww / 2)} 0 Z")
            o.append(f'<g transform="translate({_f(cx)} {_f(cy)}) rotate({ang})"><path d="{d}" fill="{a}" stroke="{da}" stroke-width="{_f(sw)}"/>'
                     f'<path d="M 0 {_f(-hh * 0.1)} L 0 {_f(-hh * 0.75)}" stroke="{da}" stroke-width="{_f(sw * 0.8)}"/></g>')
        o.append(f'<path d="M {_f(cx - T * 0.2)} {_f(cy + T * 0.02)} Q {_f(cx)} {_f(cy + T * 0.12)} {_f(cx + T * 0.2)} {_f(cy + T * 0.02)}" fill="none" stroke="{a}" stroke-width="{_f(sw * 3)}"/>')
        o.append(f'<circle cx="0" cy="{_f(T * 0.2)}" r="{_f(T * 0.035)}" fill="{a}"/><circle cx="{_f(T)}" cy="{_f(T * 0.2)}" r="{_f(T * 0.035)}" fill="{a}"/>')
    elif kind == "filigree":
        # interlocking S-scrolls on a ground, with tiny bead dots
        for y in (0.3, 0.7):
            d = (f"M 0 {_f(T * y)} C {_f(T * 0.15)} {_f(T * (y - 0.18))} {_f(T * 0.35)} {_f(T * (y - 0.18))} {_f(T * 0.5)} {_f(T * y)} "
                 f"C {_f(T * 0.65)} {_f(T * (y + 0.18))} {_f(T * 0.85)} {_f(T * (y + 0.18))} {_f(T)} {_f(T * y)}")
            o.append(f'<path d="{d}" fill="none" stroke="{a}" stroke-width="{_f(sw * 4)}"/>')
        for (x, y, s) in [(0.25, 0.2, 1), (0.75, 0.38, -1), (0.25, 0.6, 1), (0.75, 0.78, -1)]:
            pts = []
            for i in range(20):
                t = i / 19
                ang = s * t * 2.2 * math.pi
                rad = T * 0.13 * (1 - t * 0.8)
                pts.append((T * x + math.cos(ang) * rad, T * y + math.sin(ang) * rad))
            o.append(f'<path d="M {" L ".join(f"{_f(px)} {_f(py)}" for px, py in pts)}" fill="none" stroke="{a}" stroke-width="{_f(sw * 3)}" stroke-linecap="round"/>')
        for (x, y) in [(0.5, 0.3), (0.0, 0.7), (1.0, 0.7), (0.5, 0.5), (0.0, 0.5), (1.0, 0.5)]:
            o.append(f'<circle cx="{_f(T * x)}" cy="{_f(T * y)}" r="{_f(T * 0.025)}" fill="{la}" stroke="{da}" stroke-width="{_f(sw * 0.5)}"/>')
    return "".join(o)


def border_band(kind, color, accent, uid, size=3.0, x0=0.0, y0=0.0, angle=0.0):
    """Return (defs_svg, fill_ref) for a repeating motif pattern."""
    kinds = ("plain", "stripes", "checks", "floral_border", "temple_border", "dots", "lotus", "filigree")
    if kind not in kinds:
        kind = "plain"
    color = color or "#F2EFE6"
    accent = accent or "#D9A21B"
    pid = f"{uid}_pat_{kind}"
    T = size * K
    tr = f"rotate({_f(angle)}) " if angle else ""
    defs = (f'<pattern id="{pid}" patternUnits="userSpaceOnUse" x="{_f(x0 * K)}" y="{_f(y0 * K)}" '
            f'width="{_f(T)}" height="{_f(T)}" patternTransform="{tr}scale({1 / K})">'
            f'{_tile(kind, color, accent, T)}</pattern>')
    return defs, f"url(#{pid})"


def ornament_medallion(cx, cy, r, metal, gem, uid):
    """Round metal medallion: beaded rim, petal ring, central cabochon gem."""
    gm, gg, go = f"{uid}_medm", f"{uid}_medg", f"{uid}_medo"
    sw = max(0.04, r * 0.04)
    o = [f'<defs>{_metal_grad(gm, metal, True)}{_gem_grad(gg, gem)}{_orb_grad(go, metal)}</defs>']
    o.append(f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r)}" fill="url(#{go})" stroke="{shade(metal, -0.6)}" stroke-width="{_f(sw)}"/>')
    n = max(12, int(r * 5))
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = cx + math.cos(a) * r * 0.88, cy + math.sin(a) * r * 0.88
        o.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(r * 0.075)}" fill="{shade(metal, 0.35)}" stroke="{shade(metal, -0.5)}" stroke-width="{_f(sw * 0.4)}"/>')
    o.append(f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r * 0.76)}" fill="none" stroke="{shade(metal, -0.5)}" stroke-width="{_f(sw * 0.8)}"/>')
    for i in range(8):
        a = 2 * math.pi * i / 8
        x, y = cx + math.cos(a) * r * 0.52, cy + math.sin(a) * r * 0.52
        o.append(_petal(x, y, r * 0.22, r * 0.11, math.degrees(a), f"url(#{gm})", shade(metal, -0.55), sw * 0.6))
    o.append(f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r * 0.36)}" fill="url(#{gm})" stroke="{shade(metal, -0.6)}" stroke-width="{_f(sw * 0.7)}"/>')
    o.append(f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r * 0.27)}" fill="url(#{gg})" stroke="{shade(gem, -0.6)}" stroke-width="{_f(sw * 0.5)}"/>')
    o.append(f'<ellipse cx="{_f(cx - r * 0.09)}" cy="{_f(cy - r * 0.1)}" rx="{_f(r * 0.08)}" ry="{_f(r * 0.05)}" fill="#FFFFFF" opacity="0.8"/>')
    return "".join(o)


def filigree_strip(x, y, w, h, metal, uid):
    """Horizontal metal strip (x, y, w, h in cm) with beaded edges and running scrolls."""
    gm, cp = f"{uid}_film", f"{uid}_filc"
    sw = max(0.03, h * 0.04)
    o = [f'<defs>{_metal_grad(gm, metal, False)}<clipPath id="{cp}"><rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}"/></clipPath></defs>']
    o.append(f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="url(#{gm})" stroke="{shade(metal, -0.6)}" stroke-width="{_f(sw)}"/>')
    o.append(f'<g clip-path="url(#{cp})">')
    br = h * 0.09
    n = max(2, int(w / (br * 2.6)))
    for row in (y + br * 1.3, y + h - br * 1.3):
        for i in range(n + 1):
            bx = x + i * w / n
            o.append(f'<circle cx="{_f(bx)}" cy="{_f(row)}" r="{_f(br)}" fill="{shade(metal, 0.4)}" stroke="{shade(metal, -0.5)}" stroke-width="{_f(sw * 0.5)}"/>')
    # running C-scrolls along the centre line
    mid = y + h / 2
    step = h * 1.1
    k = int(w / step) + 1
    dark = shade(metal, -0.55)
    for i in range(k):
        sx = x + i * step + step / 2
        s = 1 if i % 2 == 0 else -1
        pts = []
        for j in range(18):
            t = j / 17
            ang = s * t * 2.0 * math.pi + (math.pi if s < 0 else 0)
            rad = h * 0.26 * (1 - t * 0.8)
            pts.append((sx + math.cos(ang) * rad, mid + math.sin(ang) * rad))
        o.append(f'<path d="M {" L ".join(f"{_f(px)} {_f(py)}" for px, py in pts)}" fill="none" stroke="{dark}" stroke-width="{_f(sw * 1.3)}" stroke-linecap="round"/>')
        o.append(f'<circle cx="{_f(sx + step / 2)}" cy="{_f(mid)}" r="{_f(h * 0.07)}" fill="{shade(metal, 0.5)}" stroke="{dark}" stroke-width="{_f(sw * 0.4)}"/>')
    o.append(f'<rect x="{_f(x)}" y="{_f(y + h * 0.18)}" width="{_f(w)}" height="{_f(h * 0.1)}" fill="#FFF6D8" opacity="0.35"/>')
    o.append("</g>")
    return "".join(o)


__all__ = ["border_band", "ornament_medallion", "filigree_strip"]
