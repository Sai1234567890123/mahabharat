"""Character figure renderer for the cast/props concept sheets (v1).

API
---
render_figure(spec, view, uid="f") -> str
    SVG fragment (no <svg> root) in centimetres. Origin at the midpoint between the feet on the
    ground, x to the right, y DOWN, so a 180 cm figure spans y = -180 .. 0 (headgear may rise above).
    view: "front", "side" (profile facing the viewer's right) or "back". All gradient ids are prefixed
    with uid, and the <defs> are inline in the returned fragment.

anchors(spec, view) -> dict
    head_center (x, y), head_r, neck, shoulder_l, shoulder_r, hand_l, hand_r, hip (x, y), height,
    hand_l_angle, hand_r_angle (degrees, direction a held shaft points: 0 = straight up, positive =
    tilted clockwise on screen, i.e. the top leans toward +x / the viewer's right), plus
    hand_l_kind / hand_r_kind ("relaxed", "grip", "abhaya", "folded", "namaste") and
    hand_l_front / hand_r_front (False when the hand is hidden behind the body in that view).
    "_l"/"_r" are the CHARACTER's left/right: in front view the right hand is on the viewer's left;
    in side view the right side is the near side; in back view the right hand is on the viewer's right.

Internally everything is laid out in head units (1 = head height, y from the top of the skull) and
converted to centimetres on output, so every part, stroke and helper output is in the same cm frame.
"""
import math
import sys

# --------------------------------------------------------------------------- colour helpers

def _rgb(c, default=(150, 140, 130)):
    try:
        c = str(c).strip().lstrip('#')
        if len(c) == 3:
            c = ''.join(ch * 2 for ch in c)
        return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))
    except Exception:
        return default


def _hex(t):
    return '#%02X%02X%02X' % tuple(max(0, min(255, int(round(v)))) for v in t)


def mix(a, b, t):
    A, B = _rgb(a), _rgb(b)
    return _hex(tuple(A[i] + (B[i] - A[i]) * t for i in range(3)))


def okc(c, default):
    """Validated colour or default."""
    if isinstance(c, str) and c.strip().startswith('#') and len(c.strip()) in (4, 7):
        try:
            _hex(_rgb(c, None))
            return c.strip()
        except Exception:
            pass
    return default


def lum(c):
    r, g, b = _rgb(c)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0


WARM_LIGHT = '#FFE9B8'
COOL_SHADOW = '#3A3468'
WARM_DARK = '#3A1E0C'


def outline_of(c, k=0.55):
    return mix(c, WARM_DARK, k)


def shade_of(c, k=0.38):
    return mix(c, COOL_SHADOW, k)


def light_of(c, k=0.35):
    return mix(c, WARM_LIGHT, k)


def is_goldish(c):
    r, g, b = _rgb(c)
    return r > 150 and g > 100 and b < 110 and r > b + 70


# --------------------------------------------------------------------------- geometry helpers

def _f(v):
    return ('%.2f' % v).rstrip('0').rstrip('.') if abs(v) < 1e6 else '0'


def clamp(v, a, b):
    return max(a, min(b, v))


def lerp(a, b, t):
    return a + (b - a) * t


def num(v, default):
    try:
        if v is None:
            return default
        v = float(v)
        if math.isnan(v) or math.isinf(v):
            return default
        return v
    except Exception:
        return default


def sub(d, key):
    v = d.get(key) if isinstance(d, dict) else None
    return v if isinstance(v, dict) else {}


def enum(v, allowed, default):
    v = (str(v).strip().lower() if v is not None else '')
    return v if v in allowed else default


# --------------------------------------------------------------------------- spec resolution

BUILD_F = {  # shoulder, waist, hip, limb
    'slim': (0.90, 0.90, 0.93, 0.86), 'athletic': (1.0, 1.0, 1.0, 1.0), 'heroic': (1.10, 1.0, 1.02, 1.12),
    'heavy': (1.12, 1.40, 1.20, 1.20), 'giant': (1.15, 1.12, 1.08, 1.22), 'elder_frail': (0.88, 0.92, 0.90, 0.80),
    'child': (1.0, 1.0, 1.0, 1.0), 'petite': (0.92, 0.95, 0.96, 0.88),
}


class Ctx(object):
    def __init__(self, spec, view, uid):
        spec = spec if isinstance(spec, dict) else {}
        self.spec = spec
        self.view = view if view in ('front', 'side', 'back') else 'front'
        self.uid = str(uid or 'f')
        self.defs = []
        self.gcache = {}
        self.nid = 0
        k = enum(spec.get('kind'), ('human', 'deity', 'rakshasa', 'naga', 'sage', 'child', 'animal_form', 'celestial'), 'human')
        self.kind = k
        self.sex = enum(spec.get('sex'), ('male', 'female'), 'male')
        self.female = self.sex == 'female'
        build = enum(spec.get('build'), tuple(BUILD_F), '')
        age = num(spec.get('age'), None)
        if age is None:
            age = 9 if (k == 'child' or build == 'child') else (70 if k == 'sage' else 30)
        self.age = clamp(age, 0.5, 300)
        child = (k == 'child' or build == 'child' or self.age < 15)
        self.child = child
        if not build:
            build = 'child' if child else ('slim' if k == 'sage' else ('heavy' if k == 'rakshasa' else 'athletic'))
        if k == 'sage' and build in ('athletic', 'heroic'):
            build = 'slim'
        self.build = build
        # height
        if child:
            dh = 74 + 6.3 * min(self.age, 15)
        else:
            dh = 160 if self.female else 172
        self.height = clamp(num(spec.get('height_cm'), dh), 40, 3000)
        # heads tall
        if child:
            a = self.age
            N = 4.0 if a <= 2 else 4.6 if a <= 5 else 5.2 if a <= 8 else 5.8 if a <= 11 else 6.6 if a <= 14 else 7.0
        else:
            N = {'heroic': 7.6, 'giant': 7.8, 'elder_frail': 7.2, 'heavy': 7.4, 'petite': 7.2}.get(build, 7.5)
            if self.female and build != 'heroic':
                N = min(N, 7.3)
        self.N = N
        self.H = self.height / N
        self.top = -self.height
        t = clamp((N - 4.2) / 3.3, 0.0, 1.0)  # 0 toddler .. 1 adult
        self.tad = t
        bf = list(BUILD_F.get(build, BUILD_F['athletic']))
        if k == 'rakshasa' and build not in ('heavy', 'giant'):
            bf = [bf[0] * 1.10, bf[1] * 1.22, bf[2] * 1.10, bf[3] * 1.15]
        self.bf = bf
        if self.female:
            sw, ww, hw, nw = 0.80, 0.47, 0.72, 0.145
        else:
            sw, ww, hw, nw = 1.0, 0.58, 0.68, 0.2
        csw, cww, chw, cnw = 0.70, 0.56, 0.58, 0.17
        self.sw = lerp(csw, sw, t) * bf[0]
        self.ww = lerp(cww, ww, t) * bf[1]
        self.hw = lerp(chw, hw, t) * bf[2]
        self.nw = lerp(cnw, nw, t) * (1 + (bf[0] - 1) * 0.6)
        self.lf = bf[3] * (0.86 if self.female else 1.0)
        self.neck = 0.17 + 0.16 * t
        self.ys = 1.0 + self.neck
        self.yk = 1.0 + (N - 1.0) * 0.445
        L = self.yk - self.ys
        self.yc = self.ys + L * 0.27
        self.yw = self.ys + L * 0.64
        self.yh = self.yk - 0.22 * L / 2.57
        self.yknee = self.yk + (N - self.yk) * 0.49
        self.foot_h = 0.17 + 0.04 * t
        self.yank = N - self.foot_h
        arm = L * 1.12
        self.ua, self.fa, self.hl = arm * 0.5, arm * 0.4, arm * 0.25
        self.stoop = 0.08 if (build == 'elder_frail' or (k == 'sage' and self.age >= 70)) else 0.0
        # head geometry (front)
        self.hcx = 0.0
        self.hcy = 0.5 + self.stoop * 0.5
        self.hrx = 0.36 if not child else 0.40
        if k == 'rakshasa':
            self.hrx *= 1.06
        # colours
        self.skin = okc(spec.get('skin'), '#B07A52')
        hair = sub(spec, 'hair')
        self.hair_style = enum(hair.get('style'), ('bald', 'shaved_tuft', 'short', 'shoulder', 'long_loose', 'curly_long', 'top_knot', 'jata', 'braid', 'bun', 'wild'), 'shoulder' if not self.female else 'braid')
        self.hair_col = okc(hair.get('color'), '#1E1612')
        beard = sub(spec, 'beard')
        bst = enum(beard.get('style'), ('none', 'stubble', 'moustache', 'short', 'full', 'long', 'long_white_sage'), 'none')
        if self.female or (child and self.age < 13):
            bst = 'none'
        self.beard_style = bst
        self.beard_col = okc(beard.get('color'), self.hair_col)
        hg = sub(spec, 'headgear')
        self.hg = hg
        self.hg_type = enum(hg.get('type'), ('none', 'crown_tall', 'crown_flame', 'crown_low', 'diadem', 'turban', 'jata_crescent', 'cobra_hood', 'helmet', 'veil', 'flower_wreath', 'hood_cloth'), 'none')
        mk = sub(spec, 'mark')
        self.mark = enum(mk.get('type'), ('none', 'tilak_u', 'tripundra', 'bindi', 'vertical_line', 'ash'), 'none')
        self.mark_col = okc(mk.get('color'), '#C8102E' if self.mark in ('bindi',) else '#F2EFE6')
        up = sub(spec, 'upper')
        self.up_type = enum(up.get('type'), ('bare', 'cuirass', 'scale_mail', 'breast_band', 'bark', 'deerskin', 'shawl_wrap', 'kancuka_armour', 'skins_rough'), 'bare')
        if self.female and self.up_type == 'bare' and not (child and self.age < 9):
            self.up_type = 'breast_band'
        self.up_col = okc(up.get('color'), '#B8862B' if self.up_type in ('cuirass', 'scale_mail', 'kancuka_armour') else '#C9A36A')
        self.up_acc = okc(up.get('accent'), '#D9A21B')
        ut = sub(spec, 'uttariya')
        self.utt = enum(ut.get('type'), ('none', 'left_shoulder', 'both_shoulders', 'over_head', 'waist_tied'), 'none')
        self.utt_col = okc(ut.get('color'), '#E9D9B0')
        self.utt_border = okc(ut.get('border'), mix(self.utt_col, '#7A4A10', 0.5))
        lo = sub(spec, 'lower')
        self.lo_type = enum(lo.get('type'), ('dhoti_short', 'dhoti_long', 'antariya_pleated', 'skirt_long', 'bark_skirt', 'loincloth', 'tiger_skin'), 'antariya_pleated' if self.female else 'dhoti_long')
        self.lo_col = okc(lo.get('color'), '#E7DCC2')
        self.lo_border = okc(lo.get('border'), '#C08A2A')
        self.lo_pat = enum(lo.get('pattern'), ('plain', 'stripes', 'checks', 'floral_border', 'temple_border', 'dots'), 'plain')
        gd = sub(spec, 'girdle')
        self.gd_type = enum(gd.get('type'), ('none', 'sash', 'gold_belt', 'plaque_girdle', 'rope'), 'none')
        self.gd_col = okc(gd.get('color'), '#D9A21B')
        jw = sub(spec, 'jewellery')
        self.metal = okc(jw.get('metal'), '#D9A21B')
        self.collar = enum(jw.get('collar'), ('none', 'thin', 'broad', 'layered'), 'none')
        self.earrings = enum(jw.get('earrings'), ('none', 'studs', 'hoops', 'kundala', 'lotus', 'serpent'), 'none')
        self.bracelets = enum(jw.get('bracelets'), ('none', 'thin', 'stacked', 'wide'), 'none')
        self.necklace = enum(jw.get('necklace'), ('none', 'pearls', 'rudraksha', 'beads', 'medallion', 'kaustubha'), 'none')
        self.garland = enum(jw.get('garland'), ('none', 'flowers', 'vaijayanti', 'skulls_none_for_now', 'lotus'), 'none')
        if self.garland == 'skulls_none_for_now':
            self.garland = 'none'
        self.armlets = bool(jw.get('armlets'))
        self.anklets = bool(jw.get('anklets'))
        self.thread = bool(jw.get('sacred_thread'))
        self.feet = enum(spec.get('feet'), ('bare', 'sandals', 'wrapped'), 'bare')
        held = spec.get('held') if isinstance(spec.get('held'), dict) else {}
        self.held_r = held.get('right')
        self.held_l = held.get('left')
        self.pose = enum(spec.get('pose'), ('stand', 'hands_folded', 'holds_weapon_low', 'weapon_shoulder', 'namaste', 'blessing', 'staff'), 'stand')
        ex = spec.get('extras') if isinstance(spec.get('extras'), list) else []
        self.extras = set(str(e).strip().lower() for e in ex)
        self.line_k = 0.62 if k == 'rakshasa' else 0.55
        self.sw_line = 0.016  # outline width in head units
        if self.H > 40:
            self.sw_line = 0.016 * 40 / self.H + 0.004

    # ------------------------------------------------------------------ coordinate conversion
    def X(self, x):
        return x * self.H

    def Y(self, y):
        return self.top + y * self.H

    def P(self, x, y):
        return _f(self.X(x)) + ',' + _f(self.Y(y))

    def L(self, v):
        return v * self.H

    # ------------------------------------------------------------------ ids & gradients
    def nid_(self, p='e'):
        self.nid += 1
        return '%s_%s%d' % (self.uid, p, self.nid)

    def grad(self, color, kind='cloth'):
        key = (color, kind)
        if key in self.gcache:
            return self.gcache[key]
        gid = self.nid_('g')
        c = color
        if kind == 'skin':
            stops = [(0, light_of(c, 0.30)), (0.42, c), (1, shade_of(c, 0.42))]
            self.defs.append(_lin(gid, stops, 0, 0, 1, 0.3))
        elif kind == 'metal':
            stops = [(0, mix(c, '#5A3608', 0.35)), (0.22, mix(c, '#FFF7D6', 0.62)), (0.42, c), (0.75, mix(c, '#6A3E0A', 0.35)), (1, shade_of(c, 0.45))]
            self.defs.append(_lin(gid, stops, 0, 0, 1, 0.45))
        elif kind == 'metal_v':
            stops = [(0, mix(c, '#FFF7D6', 0.55)), (0.45, c), (1, mix(c, '#5A3608', 0.45))]
            self.defs.append(_lin(gid, stops, 0, 0, 0.3, 1))
        elif kind == 'vert':
            stops = [(0, light_of(c, 0.22)), (0.55, c), (1, shade_of(c, 0.32))]
            self.defs.append(_lin(gid, stops, 0, 0, 0.35, 1))
        elif kind == 'head':
            stops = [(0, light_of(c, 0.32)), (0.55, c), (1, shade_of(c, 0.38))]
            self.defs.append('<radialGradient id="%s" cx="0.36" cy="0.32" r="0.78" fx="0.3" fy="0.25">%s</radialGradient>' % (gid, ''.join('<stop offset="%s" stop-color="%s"/>' % (o, s) for o, s in stops)))
        elif kind == 'hair':
            stops = [(0, mix(c, '#8A7A9A', 0.28) if lum(c) < 0.3 else light_of(c, 0.25)), (0.5, c), (1, shade_of(c, 0.3))]
            self.defs.append(_lin(gid, stops, 0, 0, 1, 0.5))
        else:  # cloth
            stops = [(0, light_of(c, 0.26)), (0.45, c), (1, shade_of(c, 0.36))]
            self.defs.append(_lin(gid, stops, 0, 0, 1, 0.35))
        url = 'url(#%s)' % gid
        self.gcache[key] = url
        return url

    def fill_for(self, color, kind='cloth'):
        if kind == 'auto':
            kind = 'metal' if is_goldish(color) else 'cloth'
        return self.grad(color, kind)

    # ------------------------------------------------------------------ path builders (unit coords)
    def smooth(self, pts, closed=True, tension=1.0):
        """Catmull-Rom through points; a point given as (x, y, 'c') is a sharp corner."""
        P = [(p[0], p[1], len(p) > 2) for p in pts]
        n = len(P)
        if n < 2:
            return ''
        out = ['M' + self.P(P[0][0], P[0][1])]
        rng = range(n) if closed else range(n - 1)
        for i in rng:
            p0 = P[(i - 1) % n] if (closed or i > 0) else P[i]
            p1 = P[i]
            p2 = P[(i + 1) % n]
            p3 = P[(i + 2) % n] if (closed or i + 2 < n) else p2
            k = tension / 6.0
            if p1[2]:
                c1 = (p1[0], p1[1])
            else:
                c1 = (p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k)
            if p2[2]:
                c2 = (p2[0], p2[1])
            else:
                c2 = (p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k)
            out.append('C%s %s %s' % (self.P(*c1), self.P(*c2), self.P(p2[0], p2[1])))
        if closed:
            out.append('Z')
        return ''.join(out)

    def poly(self, pts, closed=True):
        d = 'M' + ' L'.join(self.P(x, y) for x, y in pts)
        return d + ('Z' if closed else '')

    def limb(self, p1, p2, r1, r2, bulge=0.0, bpos=0.4):
        x1, y1 = p1
        x2, y2 = p2
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy) or 1e-6
        ux, uy = dx / d, dy / d
        nx, ny = -uy, ux
        rm = lerp(r1, r2, bpos) + bulge
        mx, my = x1 + dx * bpos, y1 + dy * bpos
        pts = []
        # side A
        pts.append((x1 + nx * r1, y1 + ny * r1))
        pts.append((mx + nx * rm, my + ny * rm))
        pts.append((x2 + nx * r2, y2 + ny * r2))
        pts.append((x2 + ux * r2 * 0.9, y2 + uy * r2 * 0.9))
        pts.append((x2 - nx * r2, y2 - ny * r2))
        pts.append((mx - nx * rm, my - ny * rm))
        pts.append((x1 - nx * r1, y1 - ny * r1))
        pts.append((x1 - ux * r1 * 0.9, y1 - uy * r1 * 0.9))
        return self.smooth(pts)

    def ell(self, cx, cy, rx, ry, rot=0.0):
        if rot:
            return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" transform="rotate(%s %s %s)"' % (
                _f(self.X(cx)), _f(self.Y(cy)), _f(self.L(rx)), _f(self.L(ry)), _f(rot), _f(self.X(cx)), _f(self.Y(cy)))
        return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s"' % (_f(self.X(cx)), _f(self.Y(cy)), _f(self.L(rx)), _f(self.L(ry)))

    # ------------------------------------------------------------------ element emitters
    def path(self, d, fill='none', stroke=None, w=None, op=None, extra=''):
        if not d:
            return ''
        s = '<path d="%s" fill="%s"' % (d, fill)
        if stroke:
            s += ' stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round"' % (stroke, _f(self.L(w if w is not None else self.sw_line)))
        if op is not None:
            s += ' opacity="%s"' % _f(op)
        return s + extra + '/>'

    def shape(self, d, color, kind='cloth', w=None, op=None, outline=True, extra=''):
        fill = self.fill_for(color, kind) if kind else color
        return self.path(d, fill, outline_of(color, self.line_k) if outline else None, w, op, extra)

    def line(self, d, color, w=0.012, op=0.6):
        return self.path(d, 'none', color, w, op)

    def ellipse(self, cx, cy, rx, ry, fill, stroke=None, w=None, op=None, rot=0.0):
        s = self.ell(cx, cy, rx, ry, rot) + ' fill="%s"' % fill
        if stroke:
            s += ' stroke="%s" stroke-width="%s"' % (stroke, _f(self.L(w if w is not None else self.sw_line)))
        if op is not None:
            s += ' opacity="%s"' % _f(op)
        return s + '/>'

    def clip(self, d):
        cid = self.nid_('c')
        self.defs.append('<clipPath id="%s"><path d="%s"/></clipPath>' % (cid, d))
        return 'url(#%s)' % cid


def _lin(gid, stops, x1, y1, x2, y2):
    return '<linearGradient id="%s" x1="%s" y1="%s" x2="%s" y2="%s">%s</linearGradient>' % (
        gid, x1, y1, x2, y2, ''.join('<stop offset="%s" stop-color="%s"/>' % (o, c) for o, c in stops))


# =========================================================================== arms / pose

def _arm_geom(c, side):
    """Return dict with S, E, W (unit coords in the view frame), hand kind, hand dir, angle, front flag."""
    v = c.view
    held = c.held_r if side == 'r' else c.held_l
    pose = c.pose
    ys, yw, yc, ua, fa = c.ys, c.yw, c.yc, c.ua, c.fa
    if v == 'side':
        near = side == 'r'
        sx = -0.02 + c.stoop * 0.8
        S = (sx, ys + 0.18)
        p = pose
        if side == 'l' and p in ('blessing', 'weapon_shoulder', 'staff'):
            p = 'stand'
        if side == 'l' and p == 'holds_weapon_low' and not held:
            p = 'stand'
        if p == 'hands_folded':
            E, W, kind, ang = (sx - 0.08, ys + 0.18 + ua * 0.93), (0.46, yw + 0.28), 'folded', 90
        elif p == 'namaste':
            E, W, kind, ang = (sx + 0.0, ys + 0.18 + ua * 0.85), (0.5, yc + 0.38), 'namaste', 0
        elif p == 'blessing':
            E, W, kind, ang = (sx + 0.02, ys + 0.18 + ua * 0.86), (0.36, ys + 0.52), 'abhaya', 0
        elif p == 'holds_weapon_low':
            E = (sx + 0.0, ys + 0.18 + ua * 0.97)
            W, kind, ang = (sx + 0.3, E[1] + fa * 0.95), 'grip', 15
        elif p == 'weapon_shoulder':
            E, W, kind, ang = (sx + 0.05, ys + 0.18 + ua * 0.88), (sx + 0.36, ys + 0.66), 'grip', -28
        elif p == 'staff':
            E, W, kind, ang = (sx + 0.18, ys + 0.18 + ua * 0.86), (sx + 0.6, ys + 1.1), 'grip', 0
        else:
            E = (sx - 0.05, ys + 0.18 + ua * 0.98)
            W = (sx + 0.08, E[1] + fa * 0.98)
            kind, ang = ('grip', 0) if held else ('relaxed', 0)
        if not near:
            S, E, W = (S[0] - 0.07, S[1]), (E[0] - 0.07, E[1]), (W[0] - 0.05, W[1])
        return {'S': S, 'E': E, 'W': W, 'kind': kind, 'ang': ang, 'front': near or kind in ('namaste',), 'near': near,
                'behind': not near}
    # front / back: (o, y) with o outward from the centre
    sgn = (-1 if side == 'r' else 1) * (1 if v == 'front' else -1)
    So = c.sw - 0.17 * c.bf[0]
    S = (So, ys + 0.18)
    p = pose
    if side == 'l' and p in ('blessing', 'weapon_shoulder', 'staff'):
        p = 'varada' if pose == 'blessing' else 'stand'
    if side == 'l' and p == 'holds_weapon_low' and not held:
        p = 'stand'
    behind_in_back = False
    if p == 'hands_folded':
        E, W, kind, ang = (So + 0.1, ys + 0.18 + ua * 0.9), (-0.02 if side == 'r' else 0.06, yw + 0.30), 'folded', -90
        behind_in_back = True
    elif p == 'namaste':
        E, W, kind, ang = (So + 0.14, ys + 0.18 + ua * 0.84), (0.07, yc + 0.4), 'namaste', 0
        behind_in_back = True
    elif p == 'blessing':
        E, W, kind, ang = (So + 0.2, ys + 0.18 + ua * 0.84), (So + 0.02, ys + 0.5), 'abhaya', 0
        behind_in_back = True
    elif p == 'varada':
        E = (So + 0.14, ys + 0.18 + ua * 0.97)
        W, kind, ang = (So + 0.3, E[1] + fa * 0.9), ('grip' if held else 'varada'), 8
    elif p == 'holds_weapon_low':
        E = (So + 0.2, ys + 0.18 + ua * 0.95)
        W, kind, ang = (So + 0.4, E[1] + fa * 0.93), 'grip', 12
    elif p == 'weapon_shoulder':
        E, W, kind, ang = (So + 0.2, ys + 0.18 + ua * 0.88), (So - 0.3, ys + 0.72), 'grip', 22
        behind_in_back = True
    elif p == 'staff':
        E, W, kind, ang = (So + 0.36, ys + 0.18 + ua * 0.84), (So + 0.52, ys + 1.12), 'grip', 0
    else:
        E = (So + 0.1, ys + 0.18 + ua * 0.98)
        W = (So + 0.17, E[1] + fa * 0.98)
        kind, ang = ('grip', 4) if held else ('relaxed', 0)
    conv = lambda q: (q[0] * sgn, q[1])
    return {'S': conv(S), 'E': conv(E), 'W': conv(W), 'kind': kind, 'ang': ang * sgn,
            'front': not (v == 'back' and behind_in_back), 'near': True,
            'behind': (v == 'back' and behind_in_back), 'sgn': sgn}


def _hand_center(c, g):
    E, W = g['E'], g['W']
    k = g['kind']
    if k == 'namaste':
        x = 0.0 if c.view != 'side' else W[0] + 0.04
        return (x, W[1] - 0.22)
    if k == 'abhaya':
        return (W[0], W[1] - 0.2)
    if k == 'folded':
        return (W[0] * 0.5, W[1] + 0.02)
    dx, dy = W[0] - E[0], W[1] - E[1]
    d = math.hypot(dx, dy) or 1
    r = 0.16 if k == 'grip' else 0.3
    return (W[0] + dx / d * c.hl * r * 1.0, W[1] + dy / d * c.hl * r * 1.0)


# =========================================================================== drawing parts

def _shadow(c):
    out = []
    w = max(c.hw, c.sw * 0.8) * (1.5 if c.view == 'side' else 1.35)
    for i, (k, o) in enumerate(((1.35, 0.06), (1.12, 0.08), (0.92, 0.1), (0.7, 0.12))):
        out.append(c.ellipse(0.06, c.N, w * k, 0.13 * k, '#5A4636', op=o))
    return ''.join(out)


def _skin_limb(c, a, b, r1, r2, bulge=0.0, bpos=0.4, dark=False):
    col = shade_of(c.skin, 0.18) if dark else c.skin
    return c.shape(c.limb(a, b, r1, r2, bulge, bpos), col, 'skin')


# ---------------------------------------------------------------- legs & feet

def _legs(c):
    out = []
    v = c.view
    lf = c.lf
    rt, rk, ra = 0.29 * lf * (c.hw / 0.68) ** 0.5, 0.165 * lf, 0.085 * lf
    if v == 'side':
        for near, dx in ((False, -0.1), (True, 0.03)):
            hip = (dx, c.yh)
            knee = (dx + 0.07, c.yknee)
            ank = (dx - 0.01, c.yank)
            out.append(_skin_limb(c, hip, knee, rt, rk, 0.02, 0.35, dark=not near))
            ln = c.yank - c.yknee
            ccol = shade_of(c.skin, 0.18) if not near else c.skin
            out.append(c.ellipse(dx + 0.07 - rk * 0.45, c.yknee + ln * 0.3, rk * 0.6, ln * 0.2, c.fill_for(ccol, 'skin'),
                                 outline_of(ccol, c.line_k), None, rot=8))
            out.append(_skin_limb(c, knee, ank, rk, ra, 0.035, 0.3, dark=not near))
            out.append(_foot(c, ank, near=near, dark=not near))
        return ''.join(out)
    fx = 0.28 * (c.hw / 0.68)
    for s in (-1, 1):
        hip = (s * c.hw * 0.5, c.yh)
        knee = (s * (fx + 0.03), c.yknee)
        ank = (s * fx, c.yank)
        out.append(_skin_limb(c, hip, knee, rt, rk, 0.0, 0.3))
        ln = c.yank - c.yknee
        out.append(c.ellipse(s * (fx + 0.03 + rk * 0.42), c.yknee + ln * 0.3, rk * 0.62, ln * 0.2, c.fill_for(c.skin, 'skin'),
                             outline_of(c.skin, c.line_k), None, rot=-s * 6))
        out.append(_skin_limb(c, knee, ank, rk, ra, 0.04, 0.28))
        if v == 'front':
            out.append(c.line(c.smooth([(s * (fx + 0.02), c.yknee - 0.05), (s * (fx + 0.05), c.yknee + 0.02), (s * (fx + 0.02), c.yknee + 0.08)], closed=False), outline_of(c.skin), 0.01, 0.45))
        out.append(_foot(c, ank, s=s, dark=False))
    return ''.join(out)


def _foot(c, ank, s=1, near=True, dark=False):
    out = []
    x, y = ank
    N = c.N
    fl = 0.62 * (0.85 + 0.15 * c.tad) * c.lf ** 0.3
    col = shade_of(c.skin, 0.18) if dark else c.skin
    v = c.view
    if v == 'side':
        pts = [(x - 0.1, y - 0.02), (x + 0.07, y), (x + 0.16, N - 0.09), (x + fl * 0.62, N - 0.05), (x + fl * 0.72, N - 0.015, 'c'),
               (x + fl * 0.6, N, 'c'), (x - 0.1, N, 'c'), (x - 0.15, N - 0.05)]
        out.append(c.shape(c.smooth(pts), col, 'skin'))
        top = (x + fl * 0.62, N - 0.05)
    elif v == 'front':
        pts = [(x - s * 0.085, y), (x + s * 0.085, y), (x + s * 0.15, N - 0.07), (x + s * 0.13, N, 'c'), (x - s * 0.11, N, 'c'), (x - s * 0.12, N - 0.06)]
        out.append(c.shape(c.smooth(pts), col, 'skin'))
        for i in range(4):
            tx = x - s * 0.07 + s * i * 0.06
            out.append(c.line(c.poly([(tx, N - 0.05), (tx, N - 0.005)], closed=False), outline_of(c.skin), 0.008, 0.4))
    else:  # back: heels
        pts = [(x - s * 0.085, y), (x + s * 0.085, y), (x + s * 0.11, N - 0.04), (x + s * 0.08, N, 'c'), (x - s * 0.09, N, 'c'), (x - s * 0.11, N - 0.04)]
        out.append(c.shape(c.smooth(pts), col, 'skin'))
    # footwear
    if c.feet == 'sandals':
        strap = '#4A2E1A'
        if v == 'side':
            out.append(c.path(c.poly([(x - 0.13, N - 0.005), (x + fl * 0.72, N - 0.005), (x + fl * 0.7, N + 0.025), (x - 0.14, N + 0.025)]), strap))
            out.append(c.line(c.smooth([(x - 0.08, y + 0.01), (x + 0.02, y + 0.06), (x + 0.12, y + 0.02)], closed=False), strap, 0.03, 0.95))
            out.append(c.line(c.smooth([(x + 0.05, y + 0.06), (x + fl * 0.35, N - 0.04), (x + fl * 0.5, N - 0.01)], closed=False), strap, 0.025, 0.95))
        else:
            out.append(c.path(c.poly([(x - 0.14, N - 0.005), (x + 0.15, N - 0.005), (x + 0.15, N + 0.02), (x - 0.14, N + 0.02)]), strap))
            out.append(c.line(c.poly([(x - 0.09, y + 0.03), (x + 0.09, y + 0.03)], closed=False), strap, 0.03, 0.95))
            out.append(c.line(c.poly([(x - 0.12, N - 0.06), (x + 0.13, N - 0.06)], closed=False), strap, 0.025, 0.95))
    elif c.feet == 'wrapped':
        wc = '#B9A47E'
        for i in range(3):
            yy = y - 0.08 + i * 0.07
            if v == 'side':
                out.append(c.line(c.poly([(x - 0.11, yy), (x + 0.09, yy + 0.03)], closed=False), wc, 0.035, 0.9))
            else:
                out.append(c.line(c.poly([(x - 0.1, yy), (x + 0.1, yy + 0.02 * s)], closed=False), wc, 0.035, 0.9))
    if c.anklets:
        if v == 'side':
            out.append(c.line(c.smooth([(x - 0.1, y - 0.05), (x - 0.01, y - 0.02), (x + 0.08, y - 0.04)], closed=False), c.metal, 0.03, 1))
        else:
            out.append(c.line(c.smooth([(x - 0.095, y - 0.05), (x, y - 0.02), (x + 0.095, y - 0.05)], closed=False), c.metal, 0.03, 1))
            for i in range(-2, 3):
                out.append(c.ellipse(x + i * 0.04, y - 0.0, 0.012, 0.012, light_of(c.metal, 0.3)))
    return ''.join(out)


# ---------------------------------------------------------------- torso

def _torso_d(c):
    v = c.view
    ys, yc, yw, yh, yk = c.ys, c.yc, c.yw, c.yh, c.yk
    sw, ww, hw, nw = c.sw, c.ww, c.hw, c.nw
    if v == 'side':
        belly = 0.02 + max(0.0, c.bf[1] - 1.0) * 0.75 + (0.04 if c.child else 0)
        chest = 0.4 * (c.bf[0] ** 0.8) * (0.95 if c.female else 1.0)
        st = c.stoop
        pts = [(-0.14 + st * 0.5, ys - 0.3), (-0.3 + st * 0.3, ys + 0.02), (-0.37 - st * 0.4, c.yc - 0.05), (-0.27, yw - 0.12), (-0.33, yh - 0.05),
               (-0.4, yk - 0.12), (-0.26, yk + 0.12), (0.12, yk + 0.12), (0.31, yh), (0.28 + belly, yw), (0.3 + belly * 0.6, yc + 0.32),
               (chest + st * 0.3, yc), (0.3 + st * 0.5, ys + 0.12), (0.15 + st * 0.8, ys - 0.26)]
        return c.smooth(pts)
    R = [(nw * 1.05, ys - 0.24), (sw * 0.6, ys - 0.03), (sw * 0.86, ys + 0.13), (sw * 0.84, ys + 0.45),
         (sw * 0.74, yc + 0.18), (ww * 1.05, (yc + yw) / 2 + 0.12), (ww, yw), (hw * 0.99, yh), (hw * 0.93, yk + 0.1, 'c')]
    L = [(-p[0], p[1]) + tuple(p[2:]) for p in reversed(R)]
    return c.smooth(R + L)


def _neck(c):
    v = c.view
    nw = c.nw
    if v == 'side':
        st = c.stoop
        pts = [(-0.12 + st, 0.78), (0.12 + st, 0.86), (0.17 + st * 0.9, c.ys - 0.2), (-0.16 + st * 0.5, c.ys - 0.22)]
        return c.shape(c.smooth(pts), c.skin, 'skin')
    pts = [(-nw * 0.9, 0.78), (nw * 0.9, 0.78), (nw * 1.12, c.ys - 0.12), (nw * 1.5, c.ys - 0.02, 'c'), (-nw * 1.5, c.ys - 0.02, 'c'), (-nw * 1.12, c.ys - 0.12)]
    s = c.shape(c.smooth(pts), c.skin, 'skin')
    if v == 'front':
        s += c.ellipse(0, 0.97, nw * 0.95, 0.07, shade_of(c.skin, 0.4), op=0.45)
    return s


def _torso(c):
    out = [c.shape(_torso_d(c), c.skin, 'skin')]
    v = c.view
    ol = outline_of(c.skin)
    ys, yc, yw = c.ys, c.yc, c.yw
    if c.up_type in ('bare', 'breast_band', 'deerskin', 'skins_rough', 'bark') or True:
        if v == 'front':
            # clavicles
            for s in (-1, 1):
                out.append(c.line(c.smooth([(s * 0.08, ys + 0.02), (s * c.sw * 0.35, ys + 0.0), (s * c.sw * 0.6, ys - 0.02)], closed=False), ol, 0.01, 0.35))
            if not c.female and not c.child:
                for s in (-1, 1):  # pecs
                    out.append(c.line(c.smooth([(s * 0.04, yc - 0.02), (s * c.sw * 0.3, yc + 0.18), (s * c.sw * 0.62, yc + 0.08), (s * c.sw * 0.74, yc - 0.12)], closed=False), ol, 0.013, 0.5))
                    out.append(c.ellipse(s * c.sw * 0.4, yc + 0.05, 0.02, 0.018, mix(c.skin, '#5A2A20', 0.5), op=0.6))
                if c.bf[1] < 1.2:
                    out.append(c.line(c.poly([(0, yc + 0.3), (0, yw - 0.12)], closed=False), ol, 0.01, 0.35))
                    for k in range(3):
                        yy = yc + 0.42 + k * (yw - yc - 0.5) / 3.0
                        out.append(c.line(c.smooth([(-c.ww * 0.6, yy + 0.02), (0, yy), (c.ww * 0.6, yy + 0.02)], closed=False), ol, 0.008, 0.25))
                else:
                    out.append(c.line(c.smooth([(-c.ww * 0.9, yw - 0.35), (0, yw - 0.2), (c.ww * 0.9, yw - 0.35)], closed=False), ol, 0.01, 0.3))
            out.append(c.ellipse(0, yw - 0.03, 0.025, 0.035, mix(c.skin, '#4A2418', 0.5), op=0.7))
            # side shadow strip
            out.append(c.path(c.smooth([(c.sw * 0.84, ys + 0.45), (c.sw * 0.74, yc + 0.18), (c.ww * 1.05, (yc + yw) / 2 + 0.12), (c.ww, yw),
                                         (c.ww * 0.82, yw), (c.ww * 0.9, (yc + yw) / 2), (c.sw * 0.62, yc + 0.1)]), shade_of(c.skin, 0.5), op=0.35))
        elif v == 'back':
            out.append(c.line(c.poly([(0, ys - 0.1), (0, yw + 0.2)], closed=False), ol, 0.012, 0.4))
            for s in (-1, 1):
                out.append(c.line(c.smooth([(s * 0.12, ys + 0.2), (s * c.sw * 0.5, ys + 0.45), (s * c.sw * 0.45, yc + 0.25), (s * 0.15, yc + 0.35)], closed=False), ol, 0.01, 0.35))
            out.append(c.path(c.smooth([(c.sw * 0.84, ys + 0.45), (c.sw * 0.74, yc + 0.18), (c.ww * 1.05, (yc + yw) / 2 + 0.12), (c.ww, yw),
                                         (c.ww * 0.82, yw), (c.ww * 0.9, (yc + yw) / 2), (c.sw * 0.62, yc + 0.1)]), shade_of(c.skin, 0.5), op=0.35))
        else:
            if not c.female and not c.child:
                out.append(c.line(c.smooth([(0.15, yc - 0.25), (0.36, yc + 0.02), (0.3, yc + 0.2)], closed=False), ol, 0.012, 0.4))
            out.append(c.ellipse(0.3 + max(0, c.bf[1] - 1) * 0.7, yw - 0.02, 0.012, 0.03, mix(c.skin, '#4A2418', 0.5), op=0.6))
    return ''.join(out)


# ---------------------------------------------------------------- upper garments

def _upper(c):
    t = c.up_type
    if t == 'bare':
        return ''
    v = c.view
    out = []
    tor = _torso_d(c)
    clipu = c.clip(tor)
    col, acc = c.up_col, c.up_acc
    ys, yc, yw, yk, sw, ww = c.ys, c.yc, c.yw, c.yk, c.sw, c.ww
    big = 3.0
    if t in ('cuirass', 'scale_mail', 'kancuka_armour', 'shawl_wrap'):
        bottom = yw + 0.12 if t != 'kancuka_armour' else yk + 0.05
        if t == 'shawl_wrap':
            bottom = yw + 0.05
        top = ys - 0.3 if t != 'cuirass' else ys - 0.12
        if v == 'front':
            neck = [(-c.nw * 1.25, top), (0, ys + (0.22 if t == 'cuirass' else 0.05)), (c.nw * 1.25, top)]
        elif v == 'back':
            neck = [(-c.nw * 1.25, top), (0, ys - 0.05), (c.nw * 1.25, top)]
        else:
            neck = [(-0.2, top + 0.05), (0.1, top + 0.15), (0.25, ys + 0.1)]
        cov = [(-big, top)] + neck + [(big, top), (big, bottom), (big * 0.3, bottom + 0.12), (0, bottom + 0.15), (-big * 0.3, bottom + 0.12), (-big, bottom)]
        dcov = c.smooth([(p[0], p[1], 'c') for p in cov[:1]] + [(p[0], p[1]) for p in cov[1:-6]] + [(p[0], p[1], 'c') for p in cov[-6:]])
        kind = 'metal' if (t != 'shawl_wrap' and (is_goldish(col) or lum(col) > 0.6 and t != 'kancuka_armour')) else 'cloth'
        if t == 'scale_mail' and not is_goldish(col):
            kind = 'metal'
        out.append('<g clip-path="%s">' % clipu)
        out.append(c.path(dcov, c.grad(col, kind), outline_of(col), 0.02))
        if t == 'kancuka_armour' and v != 'side':
            # extend coat over hips (torso clip ends at crotch) - quilting lines
            pass
        if t == 'scale_mail':
            rows = int((bottom - top) / 0.11)
            for r in range(rows):
                yy = top + 0.1 + r * 0.11
                off = 0.06 if r % 2 else 0
                xs = -1.3 + off
                while xs < 1.3:
                    out.append(c.line(c.smooth([(xs - 0.06, yy - 0.03), (xs, yy + 0.03), (xs + 0.06, yy - 0.03)], closed=False), outline_of(col, 0.5), 0.012, 0.7))
                    out.append(c.line(c.smooth([(xs - 0.04, yy - 0.04), (xs, yy + 0.0), (xs + 0.04, yy - 0.04)], closed=False), light_of(col, 0.5), 0.007, 0.6))
                    xs += 0.12
        if t == 'kancuka_armour':
            for i in range(-8, 9):
                out.append(c.line(c.poly([(i * 0.18, top), (i * 0.18 + 0.6, bottom)], closed=False), outline_of(col, 0.4), 0.008, 0.35))
                out.append(c.line(c.poly([(i * 0.18, top), (i * 0.18 - 0.6, bottom)], closed=False), outline_of(col, 0.4), 0.008, 0.35))
        if t == 'shawl_wrap':
            for k in range(5):
                xx = -sw * 0.7 + k * sw * 0.35
                out.append(c.line(c.smooth([(xx, ys + 0.1), (xx + 0.1, yc + 0.3), (xx + 0.02, yw)], closed=False), outline_of(col, 0.45), 0.012, 0.45))
        # trims
        out.append(c.line(dcov, acc, 0.05, 1.0))
        out.append('</g>')
        if t == 'kancuka_armour':
            # skirt of the coat over the hips
            hw = c.hw * 1.12
            sk = [(-ww * 1.05, yw), (ww * 1.05, yw), (hw, c.yh), (hw * 1.05, yk + 0.55, 'c'), (-hw * 1.05, yk + 0.55, 'c'), (-hw, c.yh)]
            if v == 'side':
                sk = [(-0.3, yw), (0.32, yw), (0.38, c.yh), (0.42, yk + 0.55, 'c'), (-0.42, yk + 0.55, 'c'), (-0.38, c.yh)]
            dsk = c.smooth(sk)
            out.append(c.path(dsk, c.grad(col, 'cloth'), outline_of(col), 0.016))
            cl = c.clip(dsk)
            out.append('<g clip-path="%s">' % cl)
            for i in range(-6, 7):
                out.append(c.line(c.poly([(i * 0.18, yw), (i * 0.18 + 0.5, yk + 0.6)], closed=False), outline_of(col, 0.4), 0.008, 0.35))
                out.append(c.line(c.poly([(i * 0.18, yw), (i * 0.18 - 0.5, yk + 0.6)], closed=False), outline_of(col, 0.4), 0.008, 0.35))
            out.append('</g>')
            out.append(c.line(c.poly([sk[3][:2], sk[4][:2]], closed=False), acc, 0.05, 1))
        if v == 'front' and t in ('cuirass', 'scale_mail'):
            # centre medallion and plates
            r = 0.2 * (c.sw / 1.0)
            cy = yc + 0.12
            out.append(c.ellipse(0, cy, r * 1.15, r * 1.15, c.grad(acc, 'metal'), outline_of(acc), 0.014))
            out.append(c.ellipse(0, cy, r * 0.75, r * 0.75, c.grad(mix(acc, '#8A1F1F', 0.35) if t == 'cuirass' else acc, 'metal'), outline_of(acc), 0.01))
            for k in range(12):
                a = k * math.pi / 6
                out.append(c.line(c.poly([(math.cos(a) * r * 0.8, cy + math.sin(a) * r * 0.8), (math.cos(a) * r * 1.1, cy + math.sin(a) * r * 1.1)], closed=False), outline_of(acc), 0.012, 0.6))
            out.append(c.ellipse(-r * 0.25, cy - r * 0.3, r * 0.22, r * 0.12, '#FFF8DC', op=0.55))
            for k in range(2):
                yy = yw - 0.18 + k * 0.13
                out.append(c.line(c.smooth([(-ww * 0.95, yy), (0, yy + 0.06), (ww * 0.95, yy)], closed=False), outline_of(col), 0.014, 0.6))
        if v == 'back' and t in ('cuirass', 'scale_mail'):
            out.append(c.line(c.poly([(0, ys), (0, yw)], closed=False), outline_of(col), 0.014, 0.5))
            for s in (-1, 1):
                out.append(c.line(c.smooth([(s * 0.1, ys + 0.05), (s * sw * 0.55, yc - 0.05), (s * ww, yw - 0.1)], closed=False), acc, 0.04, 0.9))
        if v == 'side' and t in ('cuirass', 'scale_mail'):
            out.append(c.line(c.smooth([(0.0, ys - 0.05), (0.05, yc), (0.0, yw)], closed=False), acc, 0.04, 0.9))
        return ''.join(out)
    if t == 'breast_band':
        top, bot = yc - 0.3, yc + (0.2 if c.female else 0.12)
        if v == 'side':
            cov = [(-big, top - 0.05, 'c'), (big, top - 0.15, 'c'), (big, bot, 'c'), (-big, bot + 0.05, 'c')]
        else:
            cov = [(-big, top, 'c'), (0, top + 0.06), (big, top, 'c'), (big, bot, 'c'), (0, bot + 0.05), (-big, bot, 'c')]
        dcov = c.smooth(cov)
        out.append('<g clip-path="%s">' % clipu)
        out.append(c.path(dcov, c.fill_for(col), outline_of(col), 0.016))
        if v == 'front' and c.female:
            for s in (-1, 1):
                out.append(c.line(c.smooth([(s * 0.04, bot - 0.02), (s * sw * 0.32, bot - 0.06), (s * sw * 0.55, top + 0.18)], closed=False), outline_of(col, 0.45), 0.014, 0.5))
                out.append(c.ellipse(s * sw * 0.3, yc - 0.06, sw * 0.18, 0.1, light_of(col, 0.4), op=0.3))
        out.append(c.line(c.smooth(cov[:3] if v != 'side' else cov[:2], closed=False), acc, 0.035, 1))
        out.append(c.line(c.smooth(cov[3:] if v != 'side' else cov[2:], closed=False), acc, 0.035, 1))
        out.append('</g>')
        if v == 'front':
            out.append(c.ellipse(0, bot + 0.02, 0.045, 0.045, c.grad(acc, 'metal'), outline_of(acc), 0.01))
        return ''.join(out)
    # diagonal drapes: bark, deerskin, skins_rough (over character's left shoulder)
    lx = 1 if v == 'front' else -1  # x sign of character's left in front/back
    if v == 'side':
        cov = [(-big, ys - 0.4), (big, ys - 0.4), (big, yw + 0.1), (-big, yw + 0.15)]
        rough = t != 'bark'
        dcov = c.smooth([(p[0], p[1], 'c') for p in cov])
    else:
        if t == 'bark':
            cov = [(lx * -big, ys + 0.35, 'c'), (lx * -sw * 0.3, ys + 0.1), (lx * 0.1, ys - 0.25, 'c'), (lx * big, ys - 0.3, 'c'), (lx * big, yw + 0.12, 'c'), (lx * -big, yw + 0.12, 'c')]
        else:
            cov = [(lx * -big, yc + 0.25, 'c'), (lx * -sw * 0.2, yc - 0.1), (lx * sw * 0.05, ys - 0.25, 'c'), (lx * big, ys - 0.3, 'c'), (lx * big, yw + 0.15, 'c'), (lx * -big, yw + 0.3, 'c')]
        dcov = c.smooth(cov)
    out.append('<g clip-path="%s">' % clipu)
    out.append(c.path(dcov, c.grad(col, 'cloth'), outline_of(col), 0.016))
    if t == 'bark':
        for k in range(10):
            yy = ys - 0.2 + k * (yw - ys + 0.3) / 10.0
            out.append(c.line(c.smooth([(-1.5, yy + 0.02), (-0.5, yy - 0.02), (0.5, yy + 0.03), (1.5, yy)], closed=False), outline_of(col, 0.45), 0.014, 0.55))
    elif t == 'deerskin':
        import random
        rnd = random.Random(7)
        for k in range(26):
            out.append(c.ellipse(rnd.uniform(-1.2, 1.2), rnd.uniform(ys - 0.2, yw + 0.2), 0.035, 0.025, mix(col, '#F4EAD6', 0.75), op=0.85))
    else:
        for k in range(10):
            x0 = -1.2 + k * 0.25
            out.append(c.line(c.smooth([(x0, ys - 0.2), (x0 + 0.08, yc), (x0 - 0.02, yw)], closed=False), outline_of(col, 0.4), 0.012, 0.45))
    out.append('</g>')
    return ''.join(out)


def _pauldrons(c, side, g):
    if c.up_type not in ('cuirass', 'scale_mail', 'kancuka_armour'):
        return ''
    S, E = g['S'], g['E']
    col, acc = c.up_col, c.up_acc
    dx, dy = E[0] - S[0], E[1] - S[1]
    d = math.hypot(dx, dy) or 1
    cx, cy = S[0] + dx / d * 0.12, S[1] + dy / d * 0.12 - 0.04
    r = 0.21 * c.bf[0] * c.lf ** 0.3
    ang = math.degrees(math.atan2(dy, dx)) - 90
    pc = acc if (c.up_type == 'cuirass' and lum(acc) > 0.22) else col   # a near-black accent reads as a hole, so use the armour colour
    out = [c.ellipse(cx, cy, r * 1.05, r * 0.7, c.grad(pc, 'metal'), outline_of(pc), 0.014, rot=ang)]
    out.append(c.ellipse(cx, cy + r * 0.28, r * 0.95, r * 0.42, 'none', outline_of(pc), 0.01, rot=ang))
    out.append(c.ellipse(cx - 0.05, cy - 0.06, r * 0.4, r * 0.22, '#FFF8DC', op=0.35, rot=ang))
    return ''.join(out)


# ---------------------------------------------------------------- lower garments

def _border_strip(c, a, b, h, color, acc=None):
    """A border band along segment a-b (unit coords), height h towards +y."""
    x1, y1 = a
    x2, y2 = b
    d = c.poly([(x1, y1), (x2, y2), (x2, y2 - h), (x1, y1 - h)])
    out = [c.path(d, c.fill_for(color, 'auto'), outline_of(color), 0.008)]
    acc = acc or mix(color, '#FFF3CC', 0.5)
    n = max(2, int(abs(x2 - x1) / 0.07))
    for i in range(n):
        t = (i + 0.5) / n
        out.append(c.ellipse(lerp(x1, x2, t), lerp(y1, y2, t) - h * 0.5, h * 0.16, h * 0.16, acc, op=0.9))
    out.append(c.line(c.poly([(x1, y1 - h * 0.12), (x2, y2 - h * 0.12)], closed=False), outline_of(color, 0.3), 0.006, 0.8))
    out.append(c.line(c.poly([(x1, y1 - h * 0.88), (x2, y2 - h * 0.88)], closed=False), outline_of(color, 0.3), 0.006, 0.8))
    return ''.join(out)


def _pattern_overlay(c, d):
    pat = c.lo_pat
    if pat == 'plain':
        return ''
    cl = c.clip(d)
    out = ['<g clip-path="%s">' % cl]
    b = c.lo_border
    y0, y1 = c.yw - 0.2, c.N + 0.1
    if pat == 'stripes':
        for i in range(-12, 13):
            out.append(c.line(c.poly([(i * 0.12, y0), (i * 0.12, y1)], closed=False), b, 0.018, 0.45))
    elif pat == 'checks':
        for i in range(-12, 13):
            out.append(c.line(c.poly([(i * 0.14, y0), (i * 0.14, y1)], closed=False), b, 0.012, 0.4))
        yy = y0
        while yy < y1:
            out.append(c.line(c.poly([(-2, yy), (2, yy)], closed=False), b, 0.012, 0.4))
            yy += 0.14
    elif pat == 'dots':
        yy = y0
        r = 0
        while yy < y1:
            for i in range(-12, 13):
                out.append(c.ellipse(i * 0.14 + (0.07 if r % 2 else 0), yy, 0.018, 0.018, b, op=0.75))
            yy += 0.14
            r += 1
    out.append('</g>')
    return ''.join(out)


def _lower(c):
    t = c.lo_type
    v = c.view
    col, bc = c.lo_col, c.lo_border
    yw, yh, yk, kn, N = c.yw, c.yh, c.yk, c.yknee, c.N
    ww, hw = c.ww, c.hw
    out = []
    folds = outline_of(col, 0.42)
    bh = 0.075 if c.lo_pat not in ('floral_border', 'temple_border') else 0.13
    top = yw + 0.06
    if t in ('dhoti_long', 'dhoti_short'):
        long_ = t == 'dhoti_long'
        hem = (N - 0.3) if long_ else (kn + 0.22)
        fx = 0.28 * (hw / 0.68)
        if v == 'side':
            fb = max(0.0, c.bf[1] - 1) * 0.5
            if long_:
                pts = [(-0.32, top, 'c'), (0.32 + fb, top, 'c'), (0.42 + fb * 0.6, yh), (0.52, yk + 0.3), (0.46, kn), (0.36, lerp(kn, hem, 0.6)),
                       (0.28, hem, 'c'), (-0.26, hem, 'c'), (-0.34, lerp(kn, hem, 0.6)), (-0.44, kn), (-0.54, yk + 0.1), (-0.44, yh)]
            else:
                pts = [(-0.32, top, 'c'), (0.32 + fb, top, 'c'), (0.42 + fb * 0.6, yh), (0.5, yk + 0.3), (0.4, hem, 'c'), (-0.36, hem, 'c'), (-0.52, yk + 0.1), (-0.44, yh)]
            d = c.smooth(pts)
            out.append(c.path(d, c.fill_for(col), outline_of(col), c.sw_line))
            out.append(_pattern_overlay(c, d))
            for k in range(4):
                out.append(c.line(c.smooth([(-0.3 + k * 0.12, yh + 0.2), (-0.2 + k * 0.15, (yk + kn) / 2), (-0.22 + k * 0.14, hem - 0.08)], closed=False), folds, 0.014, 0.55))
            # front pleat panel
            pp = [(0.2, top + 0.05), (0.33, top + 0.05), (0.42, (top + hem) / 2), (0.38, hem - 0.03, 'c'), (0.22, hem - 0.08, 'c'), (0.27, (top + hem) / 2)]
            out.append(c.path(c.smooth(pp), c.fill_for(light_of(col, 0.12)), outline_of(col), 0.012))
            out.append(c.line(c.smooth([(0.33, top + 0.05), (0.42, (top + hem) / 2), (0.38, hem - 0.03)], closed=False), bc, 0.05, 1))
            out.append(_border_strip(c, (-0.3, hem), (0.3, hem), bh, bc))
        else:
            if long_:
                R = [(ww * 1.06, top, 'c'), (hw * 1.16, yh + 0.05), (hw * 1.24 + 0.02, yk + 0.3), (fx + 0.37, kn - 0.05), (fx + 0.3, lerp(kn, hem, 0.62)),
                     (fx + 0.2, hem, 'c'), (fx - 0.17, hem, 'c'), (fx - 0.2, lerp(kn, hem, 0.6))]
                fork = (0.0, kn + 0.2, 'c')
            else:
                R = [(ww * 1.06, top, 'c'), (hw * 1.16, yh + 0.05), (hw * 1.2 + 0.02, yk + 0.3), (fx + 0.3, hem, 'c'), (fx - 0.2, hem, 'c')]
                fork = (0.0, hem - 0.18, 'c')
            L = [(-p[0], p[1]) + tuple(p[2:]) for p in R]
            d = c.smooth(L + [fork] + list(reversed(R)))
            out.append(c.path(d, c.fill_for(col), outline_of(col), c.sw_line))
            out.append(_pattern_overlay(c, d))
            cl = c.clip(d)
            out.append('<g clip-path="%s">' % cl)
            for s in (-1, 1):
                for k in range(4 if long_ else 3):
                    y0 = yh + 0.05 + k * 0.22
                    out.append(c.line(c.smooth([(s * 0.06, y0), (s * (hw * 0.55), y0 + 0.28 + k * 0.05), (s * (hw * 1.25), y0 + 0.12 + k * 0.08)], closed=False), folds, 0.016, 0.55))
                    out.append(c.line(c.smooth([(s * 0.08, y0 + 0.04), (s * (hw * 0.55), y0 + 0.31 + k * 0.05), (s * (hw * 1.2), y0 + 0.16 + k * 0.08)], closed=False), light_of(col, 0.45), 0.01, 0.45))
                if long_:
                    for k in range(3):
                        xx = fx - 0.1 + k * 0.14
                        out.append(c.line(c.smooth([(s * (xx + 0.05), kn - 0.1), (s * xx, lerp(kn, hem, 0.5)), (s * (xx - 0.03), hem - 0.03)], closed=False), folds, 0.013, 0.5))
            out.append('</g>')
            for s in (-1, 1):
                if long_:
                    out.append(_border_strip(c, (s * (fx - 0.17), hem), (s * (fx + 0.2), hem), bh, bc))
                else:
                    out.append(_border_strip(c, (s * (fx - 0.2), hem), (s * (fx + 0.3), hem), bh, bc))
            if v == 'front':
                # pleated front panel
                pb = hem - 0.02
                pp = [(-0.13, top + 0.06), (0.13, top + 0.06), (0.2, (top + pb) / 2), (0.24, pb, 'c'), (-0.1, pb - 0.1, 'c'), (-0.16, (top + pb) / 2)]
                dp = c.smooth(pp)
                out.append(c.path(dp, c.fill_for(light_of(col, 0.1)), outline_of(col), 0.012))
                for k in range(4):
                    xx = -0.1 + k * 0.07
                    out.append(c.line(c.smooth([(xx, top + 0.08), (xx + 0.03 + k * 0.012, (top + pb) / 2), (xx + 0.06 + k * 0.012, pb - 0.08 + k * 0.025)], closed=False), folds, 0.01, 0.55))
                # zig-zag border down the open edge
                zz = []
                n = 10
                for i in range(n + 1):
                    tt = i / float(n)
                    y = lerp(top + 0.06, pb, tt)
                    x = lerp(0.13, 0.24, tt) + (0.035 if i % 2 else -0.0)
                    zz.append((x, y))
                out.append(c.line(c.poly(zz, closed=False), bc, 0.045, 1))
                out.append(c.line(c.poly([(-0.1, pb - 0.1), (0.24, pb)], closed=False), bc, 0.05, 1))
            else:
                # back tuck (kaccha)
                out.append(c.path(c.smooth([(-0.07, top + 0.05), (0.07, top + 0.05), (0.05, yk + 0.05), (0.0, yk + 0.15, 'c'), (-0.05, yk + 0.05)]), c.fill_for(shade_of(col, 0.12)), outline_of(col), 0.01))
                out.append(c.line(c.poly([(0.0, top + 0.08), (0.0, yk + 0.1)], closed=False), bc, 0.03, 0.9))
        # waistband roll
        if v == 'side':
            out.append(c.path(c.smooth([(-0.33, top - 0.02, 'c'), (0.34, top - 0.04, 'c'), (0.36, top + 0.08, 'c'), (-0.34, top + 0.1, 'c')]), c.fill_for(shade_of(col, 0.1)), outline_of(col), 0.01))
        else:
            out.append(c.path(c.smooth([(-ww * 1.08, top - 0.03, 'c'), (0, top + 0.02), (ww * 1.08, top - 0.03, 'c'), (ww * 1.1, top + 0.08, 'c'), (0, top + 0.13), (-ww * 1.1, top + 0.08, 'c')]),
                              c.fill_for(shade_of(col, 0.08)), outline_of(col), 0.01))
            out.append(c.line(c.smooth([(-ww * 1.08, top + 0.07), (0, top + 0.12), (ww * 1.08, top + 0.07)], closed=False), bc, 0.03, 0.95))
        return ''.join(out)
    if t in ('antariya_pleated', 'skirt_long'):
        hem = N - 0.12 if t == 'antariya_pleated' else N - 0.08
        if v == 'side':
            pts = [(-0.3, top, 'c'), (0.3, top, 'c'), (0.36, yh), (0.38, kn), (0.45, hem, 'c'), (-0.42, hem, 'c'), (-0.42, kn), (-0.44, yk), (-0.38, yh)]
        else:
            R = [(ww * 1.05, top, 'c'), (hw * 1.1, yh + 0.1), (hw * 1.0, kn), (hw * 1.08 + 0.06, hem, 'c')]
            L = [(-p[0], p[1]) + tuple(p[2:]) for p in reversed(R)]
            pts = L + R
        d = c.smooth(pts)
        out.append(c.path(d, c.grad(col, 'vert' if t == 'skirt_long' else 'cloth'), outline_of(col), c.sw_line))
        out.append(_pattern_overlay(c, d))
        if v == 'side':
            for k in range(5):
                out.append(c.line(c.smooth([(-0.3 + k * 0.14, yh + 0.1), (-0.3 + k * 0.15, kn), (-0.35 + k * 0.17, hem - 0.03)], closed=False), folds, 0.013, 0.5))
            out.append(_border_strip(c, (-0.42, hem), (0.45, hem), bh, bc))
            if t == 'antariya_pleated':
                out.append(c.path(c.smooth([(0.22, top + 0.05), (0.32, top + 0.05), (0.44, hem - 0.02, 'c'), (0.26, hem - 0.02, 'c')]), c.fill_for(light_of(col, 0.1)), outline_of(col), 0.01))
                out.append(c.line(c.poly([(0.32, top + 0.05), (0.44, hem - 0.02)], closed=False), bc, 0.04, 1))
        else:
            for s in (-1, 1):
                for k in range(3):
                    out.append(c.line(c.smooth([(s * (hw * 0.9 - k * 0.15), yh + 0.2), (s * (hw * 0.8 - k * 0.15), kn), (s * (hw * 0.95 - k * 0.18), hem - 0.03)], closed=False), folds, 0.013, 0.5))
            out.append(_border_strip(c, (-(hw * 1.08 + 0.06), hem), (hw * 1.08 + 0.06, hem), bh, bc))
            if v == 'front' and t == 'antariya_pleated':
                pb = hem - 0.01
                pp = [(-0.1, top + 0.06), (0.1, top + 0.06), (0.24, pb, 'c'), (-0.24, pb, 'c')]
                out.append(c.path(c.smooth(pp), c.fill_for(light_of(col, 0.1)), outline_of(col), 0.012))
                for k in range(7):
                    xx = -0.08 + k * 0.027
                    out.append(c.line(c.poly([(xx, top + 0.08), (xx * 3.0, pb - 0.02)], closed=False), folds, 0.01, 0.6))
                out.append(c.line(c.poly([(0.1, top + 0.06), (0.24, pb)], closed=False), bc, 0.04, 1))
                out.append(c.line(c.poly([(-0.1, top + 0.06), (-0.24, pb)], closed=False), bc, 0.04, 1))
                out.append(_border_strip(c, (-0.24, pb), (0.24, pb), bh * 1.1, bc))
        # waist band
        if v != 'side':
            out.append(c.line(c.smooth([(-ww * 1.05, top + 0.03), (0, top + 0.08), (ww * 1.05, top + 0.03)], closed=False), bc, 0.05, 1))
        else:
            out.append(c.line(c.poly([(-0.3, top + 0.03), (0.3, top + 0.03)], closed=False), bc, 0.05, 1))
        return ''.join(out)
    if t in ('bark_skirt', 'tiger_skin', 'loincloth'):
        if t == 'loincloth':
            # hip band + front flap (side: flap at front)
            band = [(-c.hw * 1.02, yh - 0.12, 'c'), (c.hw * 1.02, yh - 0.12, 'c'), (c.hw * 0.98, yh + 0.05, 'c'), (0.2, yk + 0.08), (-0.2, yk + 0.08), (-c.hw * 0.98, yh + 0.05, 'c')]
            if v == 'side':
                band = [(-0.36, yh - 0.14, 'c'), (0.33, yh - 0.12, 'c'), (0.32, yk), (-0.38, yk + 0.05, 'c')]
            out.append(c.path(c.smooth(band), c.fill_for(col), outline_of(col), c.sw_line))
            if v == 'front':
                fl = [(-0.16, yh - 0.05, 'c'), (0.16, yh - 0.05, 'c'), (0.14, yk + 0.55, 'c'), (-0.14, yk + 0.55, 'c')]
                out.append(c.path(c.smooth(fl), c.fill_for(light_of(col, 0.08)), outline_of(col), 0.012))
                out.append(c.line(c.poly([(-0.14, yk + 0.5), (0.14, yk + 0.5)], closed=False), bc, 0.04, 1))
            elif v == 'side':
                fl = [(0.28, yh - 0.05, 'c'), (0.36, yh - 0.05, 'c'), (0.4, yk + 0.55, 'c'), (0.3, yk + 0.55, 'c')]
                out.append(c.path(c.smooth(fl), c.fill_for(light_of(col, 0.08)), outline_of(col), 0.012))
            out.append(c.line(c.smooth([band[0][:2], (0, yh - 0.1), band[1][:2]], closed=False) if v != 'side' else c.poly([band[0][:2], band[1][:2]], closed=False), bc, 0.035, 1))
            return ''.join(out)
        hem = (kn - 0.02) if t == 'bark_skirt' else (yk + 0.7)
        if v == 'side':
            xs = [-0.42, 0.4]
            topp = [(-0.32, top, 'c'), (0.32, top, 'c'), (0.38, yh)]
            botl = (-0.4, yh)
        else:
            xs = [-(hw * 1.12), hw * 1.12]
            topp = [(-ww * 1.08, top, 'c'), (ww * 1.08, top, 'c'), (hw * 1.12, yh + 0.05)]
            botl = (-hw * 1.12, yh + 0.05)
        jag = []
        n = 11
        for i in range(n + 1):
            x = lerp(xs[1], xs[0], i / float(n))
            jag.append((x, hem + (0.08 if i % 2 else -0.03) * (1 if t == 'bark_skirt' else 1.4), 'c'))
        d = c.smooth(topp + jag + [botl])
        out.append(c.path(d, c.grad(col, 'cloth'), outline_of(col), c.sw_line))
        cl = c.clip(d)
        out.append('<g clip-path="%s">' % cl)
        if t == 'bark_skirt':
            for i in range(-10, 11):
                out.append(c.line(c.smooth([(i * 0.09, top), (i * 0.1 + 0.02, (top + hem) / 2), (i * 0.11, hem + 0.1)], closed=False), outline_of(col, 0.45), 0.014, 0.6))
        else:
            import random
            rnd = random.Random(3)
            for i in range(14):
                x0 = rnd.uniform(-0.9, 0.9)
                y0 = rnd.uniform(top, hem)
                out.append(c.path(c.smooth([(x0 - 0.12, y0 - 0.03), (x0, y0 + 0.02), (x0 + 0.12, y0 - 0.02), (x0, y0 + 0.05)]), '#1E140C', op=0.85))
        out.append('</g>')
        out.append(c.line(c.smooth([topp[0][:2], (0, top + 0.04), topp[1][:2]], closed=False), bc, 0.04, 1))
        return ''.join(out)
    return ''


# ---------------------------------------------------------------- girdle

def _girdle(c):
    t = c.gd_type
    if t == 'none':
        return ''
    v = c.view
    col = c.gd_col
    y = c.yw + 0.08
    ww = c.ww * 1.1
    out = []
    if v == 'side':
        x0, x1 = -0.34, 0.34 + max(0, c.bf[1] - 1) * 0.5
        band = [(x0, y - 0.07, 'c'), (x1, y - 0.08, 'c'), (x1 + 0.01, y + 0.07, 'c'), (x0, y + 0.08, 'c')]
    else:
        x0, x1 = -ww, ww
        band = [(x0, y - 0.06, 'c'), (0, y - 0.02), (x1, y - 0.06, 'c'), (x1, y + 0.07, 'c'), (0, y + 0.11), (x0, y + 0.07, 'c')]
    if t == 'rope':
        out.append(c.line(c.smooth([band[0][:2], band[1][:2], band[2][:2]], closed=False) if v != 'side' else c.poly([band[0][:2], band[1][:2]], closed=False), col, 0.04, 1))
        out.append(c.line(c.smooth([band[0][:2], band[1][:2], band[2][:2]], closed=False) if v != 'side' else c.poly([band[0][:2], band[1][:2]], closed=False), outline_of(col), 0.012, 0.8))
        if v == 'front':
            out.append(c.line(c.smooth([(0.05, y), (0.08, y + 0.3), (0.04, y + 0.5)], closed=False), col, 0.035, 1))
        return ''.join(out)
    kind = 'metal' if t in ('gold_belt', 'plaque_girdle') or is_goldish(col) else 'cloth'
    out.append(c.path(c.smooth(band), c.grad(col, kind), outline_of(col), 0.012))
    if t == 'sash' and v != 'back':
        if v == 'front':
            out.append(c.path(c.smooth([(-0.12, y + 0.05), (0.06, y + 0.05), (0.1, y + 0.75, 'c'), (-0.06, y + 0.7, 'c')]), c.grad(col, kind), outline_of(col), 0.012))
            out.append(c.line(c.poly([(-0.07, y + 0.66), (0.1, y + 0.72)], closed=False), light_of(col, 0.4), 0.025, 0.9))
        else:
            out.append(c.path(c.smooth([(0.22, y + 0.05), (0.32, y + 0.05), (0.38, y + 0.65, 'c'), (0.26, y + 0.62, 'c')]), c.grad(col, kind), outline_of(col), 0.012))
    if t in ('gold_belt', 'plaque_girdle') and v != 'back':
        cx = 0 if v == 'front' else x1 - 0.03
        out.append(c.ellipse(cx, y + 0.03, 0.09, 0.075, c.grad(col, 'metal'), outline_of(col), 0.01))
        out.append(c.ellipse(cx, y + 0.03, 0.035, 0.035, '#A3242A', op=0.9))
    if t == 'plaque_girdle':
        xs = [-0.5, -0.3, -0.1, 0.1, 0.3, 0.5] if v != 'side' else [-0.25, -0.05, 0.15]
        for x in xs:
            if abs(x) > ww * 0.95:
                continue
            out.append(c.line(c.smooth([(x, y + 0.08), (x + 0.02, y + 0.22), (x, y + 0.32)], closed=False), col, 0.018, 0.95))
            out.append(c.ellipse(x, y + 0.34, 0.025, 0.03, c.grad(col, 'metal')))
    return ''.join(out)


# ---------------------------------------------------------------- uttariya

def _uttariya(c, layer):
    t = c.utt
    if t == 'none':
        return ''
    v = c.view
    col, bc = c.utt_col, c.utt_border
    ys, yc, yw, yk, sw = c.ys, c.yc, c.yw, c.yk, c.sw
    out = []
    fold = outline_of(col, 0.4)
    fill = c.fill_for(col)
    if t == 'over_head':
        if layer == 'behind':
            if v == 'side':
                d = c.smooth([(0.02, -0.06), (-0.35, 0.05), (-0.6, 0.6), (-0.55, ys + 0.6), (-0.5, yw), (-0.62, yk + 0.2, 'c'), (-0.2, yk + 0.25, 'c'), (-0.25, yc), (-0.1, ys), (0.1, 0.4)])
            else:
                d = c.smooth([(0, -0.07), (0.46, 0.1), (0.56, 0.6), (sw * 0.95, ys + 0.1), (sw * 1.05, yw), (sw * 1.0, yk + 0.25, 'c'), (-sw * 1.0, yk + 0.25, 'c'), (-sw * 1.05, yw), (-sw * 0.95, ys + 0.1), (-0.56, 0.6), (-0.46, 0.1)])
            out.append(c.path(d, fill, outline_of(col), c.sw_line))
            for k in range(4):
                xx = (-0.4 + k * 0.25) if v != 'side' else (-0.55 + k * 0.1)
                out.append(c.line(c.smooth([(xx * 0.6, 0.3), (xx, yc), (xx * 1.1, yk + 0.2)], closed=False), fold, 0.014, 0.45))
            return ''.join(out)
        if layer == 'head':
            if v == 'back':
                d = c.smooth([(0, -0.08), (0.46, 0.08), (0.52, 0.7), (sw * 0.9, ys + 0.2), (sw * 0.95, yw - 0.1), (-sw * 0.95, yw - 0.1), (-sw * 0.9, ys + 0.2), (-0.52, 0.7), (-0.46, 0.08)])
                out.append(c.path(d, fill, outline_of(col), c.sw_line))
                out.append(c.line(c.smooth([(-sw * 0.9, yw - 0.12), (0, yw - 0.05), (sw * 0.9, yw - 0.12)], closed=False), bc, 0.05, 1))
                for k in range(5):
                    xx = -0.5 + k * 0.25
                    out.append(c.line(c.smooth([(xx * 0.5, 0.2), (xx * 0.9, 0.9), (xx * 1.2, yw - 0.15)], closed=False), fold, 0.012, 0.45))
                return ''.join(out)
            if v == 'side':
                d = c.smooth([(0.22, -0.09), (-0.2, -0.04), (-0.48, 0.3), (-0.52, 0.85), (-0.3, ys + 0.3), (0.0, ys + 0.2), (-0.12, 0.9), (-0.08, 0.4), (0.14, 0.12, 'c'), (0.25, -0.02, 'c')])
                out.append(c.path(d, fill, outline_of(col), c.sw_line))
                out.append(c.line(c.smooth([(0.25, -0.03), (0.14, 0.12), (-0.08, 0.4), (-0.12, 0.9), (0.0, ys + 0.2)], closed=False), bc, 0.04, 1))
                return ''.join(out)
            # front: frame around face, falling over shoulders
            d = c.smooth([(0, -0.1), (0.47, 0.04), (0.55, 0.55), (0.5, 0.95), (sw * 0.75, ys + 0.05), (sw * 0.95, ys + 0.5), (sw * 0.7, yc + 0.35, 'c'),
                          (sw * 0.55, ys + 0.3), (0.38, 0.95), (0.42, 0.45), (0.34, 0.1), (0, 0.02), (-0.34, 0.1), (-0.42, 0.45), (-0.38, 0.95), (-sw * 0.55, ys + 0.3),
                          (-sw * 0.7, yc + 0.35, 'c'), (-sw * 0.95, ys + 0.5), (-sw * 0.75, ys + 0.05), (-0.5, 0.95), (-0.55, 0.55), (-0.47, 0.04)])
            out.append(c.path(d, fill, outline_of(col), c.sw_line))
            out.append(c.line(c.smooth([(-sw * 0.55, ys + 0.3), (-0.38, 0.95), (-0.42, 0.45), (-0.34, 0.1), (0, 0.02), (0.34, 0.1), (0.42, 0.45), (0.38, 0.95), (sw * 0.55, ys + 0.3)], closed=False), bc, 0.045, 1))
            for s in (-1, 1):
                out.append(c.line(c.smooth([(s * 0.5, 0.3), (s * 0.52, 0.8), (s * sw * 0.75, ys + 0.3)], closed=False), fold, 0.012, 0.5))
            return ''.join(out)
        return ''
    if t == 'waist_tied':
        if layer != 'front':
            return ''
        y = c.yw + 0.0
        if v == 'side':
            d = c.smooth([(-0.36, y - 0.07, 'c'), (0.36, y - 0.08, 'c'), (0.37, y + 0.08, 'c'), (-0.36, y + 0.09, 'c')])
        else:
            d = c.smooth([(-c.ww * 1.12, y - 0.06, 'c'), (0, y - 0.01), (c.ww * 1.12, y - 0.06, 'c'), (c.ww * 1.12, y + 0.08, 'c'), (0, y + 0.12), (-c.ww * 1.12, y + 0.08, 'c')])
        out.append(c.path(d, fill, outline_of(col), 0.012))
        kx = (-c.ww * 1.0 if v == 'front' else c.ww * 1.0) if v != 'side' else 0.0
        out.append(c.ellipse(kx, y + 0.02, 0.07, 0.06, fill, outline_of(col), 0.01))
        for dx in (-0.05, 0.05):
            out.append(c.path(c.smooth([(kx + dx - 0.04, y + 0.05), (kx + dx + 0.04, y + 0.05), (kx + dx * 2 + 0.03, y + 0.6, 'c'), (kx + dx * 2 - 0.05, y + 0.58, 'c')]), fill, outline_of(col), 0.01))
        out.append(c.line(c.poly([(kx - 0.15, y + 0.58), (kx + 0.15, y + 0.6)], closed=False), bc, 0.03, 0.9))
        return ''.join(out)
    if t == 'both_shoulders':
        if layer == 'behind' and v != 'back':
            if v == 'side':
                d = c.smooth([(-0.1, ys - 0.15), (-0.45, ys + 0.3), (-0.55, yw), (-0.45, yk + 0.1, 'c'), (-0.3, yk, 'c'), (-0.35, yw), (-0.25, yc)])
            else:
                d = c.smooth([(-sw * 0.9, ys + 0.05), (sw * 0.9, ys + 0.05), (sw * 1.25, yw), (sw * 1.0, yw + 0.5, 'c'), (0, yw + 0.3), (-sw * 1.0, yw + 0.5, 'c'), (-sw * 1.25, yw)])
            out.append(c.path(d, c.fill_for(shade_of(col, 0.15)), outline_of(col), c.sw_line))
            return ''.join(out)
        if layer == 'front':
            if v == 'back':
                d = c.smooth([(-sw * 0.85, ys - 0.02), (0, ys - 0.12), (sw * 0.85, ys - 0.02), (sw * 1.0, yw - 0.1), (sw * 0.8, yw + 0.35, 'c'), (0, yw + 0.15), (-sw * 0.8, yw + 0.35, 'c'), (-sw * 1.0, yw - 0.1)])
                out.append(c.path(d, fill, outline_of(col), c.sw_line))
                out.append(c.line(c.smooth([(-sw * 0.8, yw + 0.33), (0, yw + 0.13), (sw * 0.8, yw + 0.33)], closed=False), bc, 0.045, 1))
                for k in range(4):
                    xx = -0.6 + k * 0.4
                    out.append(c.line(c.smooth([(xx * 0.8, ys + 0.1), (xx, yc + 0.2), (xx * 0.9, yw + 0.1)], closed=False), fold, 0.012, 0.5))
                return ''.join(out)
            if v == 'side':
                d = c.smooth([(-0.25, ys - 0.12), (0.12, ys - 0.12), (0.22, ys + 0.3), (0.12, yk + 0.35, 'c'), (-0.05, yk + 0.3, 'c'), (0.0, yc), (-0.2, ys + 0.2)])
                out.append(c.path(d, fill, outline_of(col), c.sw_line))
                out.append(c.line(c.poly([(-0.05, yk + 0.3), (0.12, yk + 0.35)], closed=False), bc, 0.045, 1))
                return ''.join(out)
            for s in (-1, 1):
                d = c.smooth([(s * sw * 0.42, ys - 0.12), (s * sw * 0.86, ys + 0.02), (s * sw * 0.86, yc), (s * sw * 0.8, yk + 0.35, 'c'), (s * sw * 0.55, yk + 0.3, 'c'), (s * sw * 0.6, yc), (s * sw * 0.4, ys + 0.12)])
                out.append(c.path(d, fill, outline_of(col), c.sw_line))
                out.append(c.line(c.poly([(s * sw * 0.8, yk + 0.35), (s * sw * 0.55, yk + 0.3)], closed=False), bc, 0.045, 1))
                out.append(c.line(c.smooth([(s * sw * 0.45, ys + 0.1), (s * sw * 0.6, yc), (s * sw * 0.55, yk + 0.3)], closed=False), bc, 0.03, 0.9))
                out.append(c.line(c.smooth([(s * sw * 0.7, ys + 0.2), (s * sw * 0.72, yw), (s * sw * 0.68, yk + 0.25)], closed=False), fold, 0.012, 0.5))
            return ''.join(out)
        return ''
    # left_shoulder
    if layer == 'behind':
        if v == 'front':
            lx = sw * 0.7
            d = c.smooth([(lx - 0.2, ys - 0.1), (lx + 0.2, ys), (lx + 0.32, yw), (lx + 0.28, yk + 0.2, 'c'), (lx + 0.05, yk + 0.15, 'c'), (lx, yw)])
            out.append(c.path(d, c.fill_for(shade_of(col, 0.15)), outline_of(col), c.sw_line))
        return ''.join(out)
    if layer != 'front':
        return ''
    if v == 'front':
        lx = sw * 0.66
        d = c.smooth([(lx - 0.3, ys - 0.12), (lx + 0.12, ys - 0.06), (lx + 0.22, ys + 0.25), (-c.ww * 0.7, yw + 0.12), (-c.ww * 1.05, yw + 0.05), (-c.ww * 1.0, yw - 0.2), (lx - 0.25, ys + 0.2)])
        out.append(c.path(d, fill, outline_of(col), c.sw_line))
        out.append(c.line(c.smooth([(lx + 0.22, ys + 0.25), (0.0, yc + 0.5), (-c.ww * 0.7, yw + 0.12)], closed=False), bc, 0.04, 1))
        out.append(c.line(c.smooth([(lx - 0.1, ys + 0.1), (0.1, yc + 0.3), (-c.ww * 0.8, yw - 0.05)], closed=False), fold, 0.013, 0.5))
        # hanging end down the front of the left side
        d2 = c.smooth([(lx - 0.18, ys - 0.1), (lx + 0.1, ys - 0.05), (lx + 0.12, yc), (lx + 0.16, yk + 0.25, 'c'), (lx - 0.12, yk + 0.18, 'c'), (lx - 0.12, yc), (lx - 0.25, ys + 0.05)])
        out.append(c.path(d2, fill, outline_of(col), c.sw_line))
        out.append(c.line(c.poly([(lx + 0.16, yk + 0.25), (lx - 0.12, yk + 0.18)], closed=False), bc, 0.05, 1))
        out.append(c.line(c.smooth([(lx + 0.1, ys + 0.05), (lx + 0.12, yc), (lx + 0.16, yk + 0.22)], closed=False), bc, 0.035, 1))
        out.append(c.line(c.smooth([(lx - 0.03, ys + 0.15), (lx, yw), (lx + 0.02, yk + 0.15)], closed=False), fold, 0.012, 0.5))
    elif v == 'back':
        lx = -sw * 0.66
        d = c.smooth([(lx + 0.3, ys - 0.12), (lx - 0.15, ys - 0.06), (lx - 0.25, ys + 0.3), (lx - 0.2, yk + 0.25, 'c'), (lx + 0.15, yk + 0.2, 'c'), (c.ww * 0.9, yw + 0.1), (c.ww * 1.05, yw - 0.15), (lx + 0.25, ys + 0.2)])
        out.append(c.path(d, fill, outline_of(col), c.sw_line))
        out.append(c.line(c.poly([(lx - 0.2, yk + 0.25), (lx + 0.15, yk + 0.2)], closed=False), bc, 0.05, 1))
        out.append(c.line(c.smooth([(lx - 0.25, ys + 0.3), (lx - 0.22, yw), (lx - 0.2, yk + 0.22)], closed=False), bc, 0.035, 1))
        out.append(c.line(c.smooth([(lx, ys + 0.2), (lx + 0.05, yw), (lx, yk + 0.1)], closed=False), fold, 0.012, 0.5))
    else:  # side: band across the chest from the far shoulder to the near hip, end behind
        d = c.smooth([(-0.15, ys - 0.15), (0.2, ys - 0.1), (0.36, yc + 0.1), (0.28, yw + 0.12), (0.1, yw + 0.12), (0.18, yc + 0.1), (-0.05, ys + 0.15)])
        out.append(c.path(d, fill, outline_of(col), c.sw_line))
        out.append(c.line(c.smooth([(0.2, ys - 0.1), (0.36, yc + 0.1), (0.28, yw + 0.12)], closed=False), bc, 0.04, 1))
        d2 = c.smooth([(-0.18, ys - 0.12), (-0.05, ys + 0.1), (-0.32, yk + 0.25, 'c'), (-0.5, yk + 0.2, 'c'), (-0.38, ys + 0.3)])
        out.append(c.path(d2, c.fill_for(shade_of(col, 0.1)), outline_of(col), c.sw_line))
        out.append(c.line(c.poly([(-0.32, yk + 0.25), (-0.5, yk + 0.2)], closed=False), bc, 0.05, 1))
    return ''.join(out)


# ---------------------------------------------------------------- jewellery on torso

def _bead_path(c, pts, r, color, step=0.055, metal=False):
    out = []
    # walk polyline
    seg = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        seg.append((a, b, math.hypot(b[0] - a[0], b[1] - a[1])))
    total = sum(s[2] for s in seg)
    n = max(2, int(total / step))
    for k in range(n + 1):
        dist = total * k / n
        for a, b, l in seg:
            if dist <= l or (a, b, l) == seg[-1]:
                tt = dist / l if l else 0
                x, y = lerp(a[0], b[0], tt), lerp(a[1], b[1], tt)
                fill = c.grad(color, 'metal') if metal else (color if isinstance(color, str) else color[k % len(color)])
                if isinstance(color, (list, tuple)):
                    fill = color[k % len(color)]
                out.append(c.ellipse(x, y, r, r, fill, outline_of(fill if fill.startswith('#') else '#806020'), r * 0.25))
                break
            dist -= l
    return ''.join(out)


def _curve_pts(c, a, mid, b, n=14):
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * mid[0] + t * t * b[0]
        y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * mid[1] + t * t * b[1]
        pts.append((x, y))
    return pts


def _jewel_torso(c):
    v = c.view
    out = []
    ys, yc, yw, yk = c.ys, c.yc, c.yw, c.yk
    nw = c.nw
    m = c.metal
    armour = c.up_type in ('cuirass', 'scale_mail', 'kancuka_armour', 'shawl_wrap')
    # sacred thread
    if c.thread and not armour:
        if v == 'front':
            out.append(c.line(c.smooth([(c.sw * 0.55, ys - 0.02), (0.1, yc + 0.4), (-c.ww * 0.95, yw + 0.12)], closed=False), '#F4F0E4', 0.022, 0.95))
        elif v == 'back':
            out.append(c.line(c.smooth([(-c.sw * 0.55, ys - 0.02), (-0.1, yc + 0.4), (c.ww * 0.95, yw + 0.12)], closed=False), '#F4F0E4', 0.022, 0.95))
        else:
            out.append(c.line(c.smooth([(-0.05, ys - 0.1), (0.3, yc + 0.2), (0.3, yw)], closed=False), '#F4F0E4', 0.022, 0.95))
    # collar
    if c.collar != 'none':
        if v == 'front':
            if c.collar == 'broad':
                d = c.smooth([(-nw * 1.45, ys - 0.12), (0, ys + 0.0), (nw * 1.45, ys - 0.12), (nw * 2.2, ys + 0.02), (0, ys + 0.32), (-nw * 2.2, ys + 0.02)])
                out.append(c.path(d, c.grad(m, 'metal'), outline_of(m), 0.012))
                for k in range(-5, 6):
                    a = k / 5.0
                    out.append(c.ellipse(a * nw * 1.75, ys + 0.12 + (1 - a * a) * 0.1, 0.022, 0.022, '#A82A2A' if k % 2 else light_of(m, 0.4)))
            else:
                n = 1 if c.collar == 'thin' else 3
                for k in range(n):
                    out.append(c.line(c.smooth([(-nw * 1.3 - k * 0.06, ys - 0.12), (0, ys + 0.08 + k * 0.09), (nw * 1.3 + k * 0.06, ys - 0.12)], closed=False), m, 0.03, 1))
                    out.append(c.line(c.smooth([(-nw * 1.2 - k * 0.06, ys - 0.12), (0, ys + 0.07 + k * 0.09), (nw * 1.2 + k * 0.06, ys - 0.12)], closed=False), light_of(m, 0.6), 0.008, 0.8))
        elif v == 'back':
            out.append(c.line(c.smooth([(-nw * 1.2, ys - 0.15), (0, ys - 0.1), (nw * 1.2, ys - 0.15)], closed=False), m, 0.03, 1))
        else:
            w = 0.05 if c.collar == 'broad' else 0.03
            out.append(c.line(c.smooth([(-0.15, ys - 0.22), (0.05, ys - 0.05), (0.2, ys + 0.03)], closed=False), m, w + 0.02, 1))
    # necklace
    nk = c.necklace
    if nk != 'none':
        drop = yc + (0.2 if nk in ('medallion', 'kaustubha', 'rudraksha') else 0.05)
        if v == 'front':
            pts = _curve_pts(c, (-nw * 1.15, ys - 0.12), (0, drop * 2 - ys), (nw * 1.15, ys - 0.12))
            if nk == 'pearls':
                out.append(_bead_path(c, pts, 0.02, '#F6F2E8', 0.045))
            elif nk == 'rudraksha':
                out.append(_bead_path(c, pts, 0.026, '#6A3A1E', 0.055))
            elif nk == 'beads':
                out.append(_bead_path(c, pts, 0.022, ['#B03030', '#2E6E4A', '#D9A21B', '#2A4E9A'], 0.05))
            else:
                out.append(c.line(c.poly(pts, closed=False), m, 0.018, 1))
                cy = (pts[7][1] + 0.08)
                if nk == 'kaustubha':
                    out.append(c.ellipse(0, cy, 0.095, 0.11, c.grad(m, 'metal'), outline_of(m), 0.01))
                    out.append(c.ellipse(0, cy, 0.06, 0.075, '#B0122C', '#5A0A14', 0.008))
                    out.append(c.ellipse(-0.02, cy - 0.03, 0.02, 0.015, '#FFD6DE', op=0.8))
                else:
                    out.append(c.ellipse(0, cy, 0.08, 0.08, c.grad(m, 'metal'), outline_of(m), 0.01))
                    out.append(c.ellipse(-0.02, cy - 0.025, 0.025, 0.015, '#FFF8DC', op=0.8))
        elif v == 'side':
            pts = _curve_pts(c, (-0.1, ys - 0.2), (0.25, ys + 0.3), (0.32, drop))
            col = {'pearls': '#F6F2E8', 'rudraksha': '#6A3A1E', 'beads': '#B03030'}.get(nk, m)
            out.append(_bead_path(c, pts, 0.02, col, 0.05) if nk in ('pearls', 'rudraksha', 'beads') else c.line(c.poly(pts, closed=False), m, 0.018, 1))
            if nk in ('medallion', 'kaustubha'):
                out.append(c.ellipse(0.35, drop + 0.04, 0.03, 0.08, '#B0122C' if nk == 'kaustubha' else c.grad(m, 'metal'), outline_of(m), 0.008))
    # garland
    g = c.garland
    if g != 'none':
        cols = {'flowers': ['#F2B33D', '#F7E7B0', '#E0573A'], 'vaijayanti': ['#E8D35A', '#C2304A', '#F4EEE0', '#4F8A3A', '#3F5FB0'],
                'lotus': ['#F2A7B8', '#E57E98', '#F8D4DC']}.get(g, ['#F2B33D'])
        low = yk + (0.55 if g == 'vaijayanti' else 0.25)
        if v == 'front':
            pts = _curve_pts(c, (-nw * 1.3, ys - 0.1), (-c.sw * 0.7, (ys + low) / 2), (-0.12, low), 8) + _curve_pts(c, (0.12, low), (c.sw * 0.7, (ys + low) / 2), (nw * 1.3, ys - 0.1), 8)
            pts = _curve_pts(c, (-nw * 1.3, ys - 0.1), (-c.sw * 0.55, low + 0.1), (0, low), 10) + _curve_pts(c, (0, low), (c.sw * 0.55, low + 0.1), (nw * 1.3, ys - 0.1), 10)[1:]
            out.append(_bead_path(c, pts, 0.045, cols, 0.06))
            for i in range(0, len(pts), 2):
                out.append(c.ellipse(pts[i][0] - 0.015, pts[i][1] - 0.015, 0.014, 0.012, '#FFFFFF', op=0.5))
        elif v == 'side':
            pts = _curve_pts(c, (-0.05, ys - 0.2), (0.45, (ys + low) / 2), (0.3, low), 14)
            out.append(_bead_path(c, pts, 0.045, cols, 0.06))
        else:
            for s in (-1, 1):
                pts = _curve_pts(c, (s * nw * 1.2, ys - 0.15), (s * c.sw * 0.6, ys - 0.05), (s * c.sw * 0.75, ys + 0.05), 5)
                out.append(_bead_path(c, pts, 0.045, cols, 0.06))
    return ''.join(out)


# ---------------------------------------------------------------- arms & hands

def _arm_upper(c, side, g, dark=False):
    out = []
    S, E = g['S'], g['E']
    k = lerp(0.82, 1.0, c.tad)
    r_sh, r_el = 0.2 * c.lf * k, 0.13 * c.lf * k
    out.append(_skin_limb(c, S, E, r_sh * 1.02, r_el, 0.035 * c.lf * k, 0.22, dark))
    if c.armlets:
        t = 0.36
        x, y = lerp(S[0], E[0], t), lerp(S[1], E[1], t)
        dx, dy = E[0] - S[0], E[1] - S[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        r = lerp(r_sh, r_el, t) + 0.025
        a = (x + nx * r, y + ny * r)
        b = (x - nx * r, y - ny * r)
        out.append(c.path(c.poly([(a[0], a[1] - 0.035), (b[0], b[1] - 0.035), (b[0], b[1] + 0.035), (a[0], a[1] + 0.035)]), c.grad(c.metal, 'metal'), outline_of(c.metal), 0.008))
        out.append(c.path(c.poly([(x - 0.045, y - 0.035), (x, y - 0.11), (x + 0.045, y - 0.035)]), c.grad(c.metal, 'metal'), outline_of(c.metal), 0.008))
        out.append(c.ellipse(x, y - 0.06, 0.016, 0.016, '#A3242A'))
    return ''.join(out)


def _arm_lower(c, side, g, dark=False):
    out = []
    E, W = g['E'], g['W']
    k = lerp(0.82, 1.0, c.tad)
    r_el, r_wr = 0.125 * c.lf * k, 0.078 * c.lf * k
    out.append(_skin_limb(c, E, W, r_el, r_wr, 0.025 * c.lf * k, 0.3, dark))
    if c.bracelets != 'none':
        dx, dy = W[0] - E[0], W[1] - E[1]
        d = math.hypot(dx, dy) or 1
        ux, uy = dx / d, dy / d
        nx, ny = -uy, ux
        if c.bracelets == 'wide':
            bands = [(0.03, 0.17)]
        elif c.bracelets == 'stacked':
            bands = [(0.02, 0.05), (0.07, 0.10), (0.12, 0.15)]
        else:
            bands = [(0.04, 0.07)]
        for a0, a1 in bands:
            r = r_wr + 0.02 + a1 * 0.1
            p1 = (W[0] - ux * a0, W[1] - uy * a0)
            p2 = (W[0] - ux * a1, W[1] - uy * a1)
            pts = [(p1[0] + nx * r, p1[1] + ny * r), (p2[0] + nx * r, p2[1] + ny * r), (p2[0] - nx * r, p2[1] - ny * r), (p1[0] - nx * r, p1[1] - ny * r)]
            out.append(c.path(c.poly(pts), c.grad(c.metal, 'metal'), outline_of(c.metal), 0.008))
    out.append(_hand(c, g, dark))
    return ''.join(out)


def _hand(c, g, dark=False):
    E, W, k = g['E'], g['W'], g['kind']
    col = shade_of(c.skin, 0.18) if dark else c.skin
    hl = c.hl * (0.95 if c.female else 1.0)
    w = 0.1 * c.lf ** 0.5
    out = []
    ol = outline_of(col)
    if k == 'namaste':
        x = 0.0 if c.view != 'side' else W[0] + 0.04
        y0 = W[1] + 0.02
        if c.view == 'side':
            pts = [(x - 0.08, y0), (x + 0.07, y0), (x + 0.06, y0 - hl * 0.6), (x - 0.0, y0 - hl * 0.95, 'c'), (x - 0.06, y0 - hl * 0.55)]
        else:
            pts = [(x - 0.11, y0), (x + 0.11, y0), (x + 0.08, y0 - hl * 0.55), (x, y0 - hl * 0.95, 'c'), (x - 0.08, y0 - hl * 0.55)]
        out.append(c.shape(c.smooth(pts), col, 'skin'))
        out.append(c.line(c.poly([(x, y0 - 0.02), (x, y0 - hl * 0.85)], closed=False), ol, 0.01, 0.6))
        return ''.join(out)
    if k == 'abhaya':
        x, y = W
        if c.view == 'side':
            pts = [(x - 0.04, y), (x + 0.05, y), (x + 0.06, y - hl * 0.55), (x + 0.03, y - hl * 0.95, 'c'), (x - 0.03, y - hl * 0.9), (x - 0.05, y - hl * 0.4)]
            out.append(c.shape(c.smooth(pts), col, 'skin'))
            return ''.join(out)
        out.append(c.shape(c.smooth([(x - w, y), (x + w, y), (x + w * 1.1, y - hl * 0.45, 'c'), (x - w * 1.1, y - hl * 0.45, 'c')]), col, 'skin'))
        for i in range(4):
            fx = x - w * 0.8 + i * w * 0.53
            fl = hl * (0.42 + (0.08 if i in (1, 2) else 0))
            out.append(c.shape(c.limb((fx, y - hl * 0.42), (fx, y - hl * 0.42 - fl), w * 0.27, w * 0.22), col, 'skin', w=0.008))
        tx = x + (w * 1.1) * (-g.get('sgn', 1))
        out.append(c.shape(c.limb((x + (w * 0.8) * (-g.get('sgn', 1)), y - hl * 0.1), (tx + 0.06 * (-g.get('sgn', 1)), y - hl * 0.35), w * 0.3, w * 0.24), col, 'skin', w=0.008))
        out.append(c.line(c.smooth([(x - w * 0.6, y - hl * 0.2), (x, y - hl * 0.27), (x + w * 0.6, y - hl * 0.2)], closed=False), ol, 0.008, 0.5))
        return ''.join(out)
    dx, dy = W[0] - E[0], W[1] - E[1]
    d = math.hypot(dx, dy) or 1
    ux, uy = dx / d, dy / d
    nx, ny = -uy, ux
    if k == 'folded':
        x, y = W
        dirx = 1 if (x < 0 or (c.view == 'side')) else -1
        if c.view == 'side':
            pts = [(x - 0.05, y - 0.07), (x + 0.12, y - 0.06), (x + 0.15, y + 0.03, 'c'), (x - 0.05, y + 0.08)]
        else:
            pts = [(x - 0.12 * dirx, y - 0.09), (x + 0.12 * dirx, y - 0.06), (x + 0.15 * dirx, y + 0.04, 'c'), (x - 0.1 * dirx, y + 0.09)]
        out.append(c.shape(c.smooth(pts), col, 'skin'))
        for i in range(3):
            xx = x + (0.02 + i * 0.04) * dirx
            out.append(c.line(c.poly([(xx, y - 0.05), (xx + 0.02 * dirx, y + 0.06)], closed=False), ol, 0.007, 0.5))
        return ''.join(out)
    if k == 'grip':
        cx, cy = W[0] + ux * hl * 0.2, W[1] + uy * hl * 0.2
        pts = [(W[0] + nx * w, W[1] + ny * w), (cx + nx * w * 1.25 + ux * 0.05, cy + ny * w * 1.25 + uy * 0.05),
               (cx + ux * hl * 0.22, cy + uy * hl * 0.22), (cx - nx * w * 1.15 + ux * 0.04, cy - ny * w * 1.15 + uy * 0.04), (W[0] - nx * w, W[1] - ny * w)]
        out.append(c.shape(c.smooth(pts), col, 'skin'))
        for i in range(3):
            t = -0.04 + i * 0.07
            px, py = cx + ux * t, cy + uy * t
            out.append(c.line(c.poly([(px + nx * w * 0.2, py + ny * w * 0.2), (px + nx * w * 1.05, py + ny * w * 1.05)], closed=False), ol, 0.007, 0.55))
        return ''.join(out)
    # relaxed / varada: tapered hand following the forearm
    L = hl * (0.95 if k == 'relaxed' else 1.0)
    tip = (W[0] + ux * L, W[1] + uy * L)
    pts = [(W[0] + nx * w * 0.95, W[1] + ny * w * 0.95), (W[0] + ux * L * 0.45 + nx * w * 1.15, W[1] + uy * L * 0.45 + ny * w * 1.15),
           (W[0] + ux * L * 0.85 + nx * w * 0.6, W[1] + uy * L * 0.85 + ny * w * 0.6), tip,
           (W[0] + ux * L * 0.8 - nx * w * 0.75, W[1] + uy * L * 0.8 - ny * w * 0.75), (W[0] + ux * L * 0.35 - nx * w * 1.2, W[1] + uy * L * 0.35 - ny * w * 1.2),
           (W[0] - nx * w * 0.95, W[1] - ny * w * 0.95)]
    out.append(c.shape(c.smooth(pts), col, 'skin'))
    for f in (-0.45, 0.0, 0.45):   # three finger separations near the tip
        o = f * w * 0.75
        out.append(c.line(c.poly([(W[0] + ux * L * 0.55 + nx * o, W[1] + uy * L * 0.55 + ny * o),
                                  (W[0] + ux * L * 0.86 + nx * o * 0.7, W[1] + uy * L * 0.86 + ny * o * 0.7)], closed=False), ol, 0.006, 0.45))
    out.append(c.line(c.smooth([(W[0] + ux * L * 0.3 + nx * w * 0.6, W[1] + uy * L * 0.3 + ny * w * 0.6),
                                (W[0] + ux * L * 0.36, W[1] + uy * L * 0.36),
                                (W[0] + ux * L * 0.3 - nx * w * 0.6, W[1] + uy * L * 0.3 - ny * w * 0.6)], closed=False), ol, 0.005, 0.3))
    # thumb on the inner (front) side
    inx = 1.0 if c.view == 'side' else -g.get('sgn', 1)
    sgn_n = 1 if nx * inx > 0 else -1
    b = (W[0] + ux * L * 0.12 + nx * w * 0.75 * sgn_n, W[1] + uy * L * 0.12 + ny * w * 0.75 * sgn_n)
    tpt = (W[0] + ux * L * 0.5 + nx * w * 1.05 * sgn_n, W[1] + uy * L * 0.5 + ny * w * 1.05 * sgn_n)
    out.append(c.shape(c.limb(b, tpt, w * 0.36, w * 0.25), col, 'skin', w=0.008))
    return ''.join(out)


# ---------------------------------------------------------------- head

def _head_d(c):
    hx, hy = c.hcx, c.hcy - 0.5
    rx = c.hrx
    v = c.view
    jaw = 0.27 if not c.female else 0.22
    if c.kind == 'rakshasa' or c.build in ('heavy', 'giant'):
        jaw += 0.04
    if c.child:
        jaw = 0.3
    if v == 'side':
        st = c.stoop
        pts = [(0.02, 0.0), (0.27, 0.1), (0.35, 0.3), (0.37, 0.42), (0.355, 0.5), (0.44, 0.65, 'c'), (0.37, 0.69), (0.385, 0.75), (0.355, 0.78), (0.375, 0.83),
               (0.33, 0.93), (0.2, 0.99), (0.0, 0.9), (-0.1, 0.78), (-0.36, 0.55), (-0.4, 0.32), (-0.27, 0.07)]
        if c.child:
            pts = [(0.02, 0.0), (0.3, 0.12), (0.38, 0.35), (0.37, 0.52), (0.43, 0.64, 'c'), (0.37, 0.68), (0.38, 0.75), (0.355, 0.78), (0.37, 0.83),
                   (0.3, 0.93), (0.17, 0.97), (0.0, 0.9), (-0.12, 0.78), (-0.4, 0.55), (-0.43, 0.3), (-0.28, 0.06)]
        return c.smooth([(p[0] + hx + st, p[1] + hy) + tuple(p[2:]) for p in pts])
    R = [(0.0, 0.0), (rx * 0.8, 0.07), (rx, 0.32), (rx * 0.97, 0.58), (jaw + 0.03, 0.84), (0.13, 0.97), (0.0, 1.0)]
    if c.child:
        R = [(0.0, 0.0), (rx * 0.82, 0.07), (rx, 0.36), (rx * 0.95, 0.64), (jaw, 0.86), (0.12, 0.97), (0.0, 0.99)]
    L = [(-p[0], p[1]) for p in reversed(R[1:-1])]
    return c.smooth([(p[0] + hx, p[1] + hy) for p in R[:-1] + [R[-1]] + L])


def _ears(c):
    v = c.view
    hy = c.hcy - 0.5
    out = []
    if v == 'side':
        x = -0.06 + c.stoop
        out.append(c.shape(c.smooth([(x - 0.07, hy + 0.47), (x + 0.03, hy + 0.44), (x + 0.05, hy + 0.55), (x + 0.02, hy + 0.67), (x - 0.06, hy + 0.66)]), c.skin, 'skin'))
        out.append(c.line(c.smooth([(x - 0.03, hy + 0.5), (x + 0.01, hy + 0.55), (x - 0.02, hy + 0.62)], closed=False), outline_of(c.skin), 0.01, 0.6))
        return ''.join(out)
    for s in (-1, 1):
        x = s * c.hrx * 0.98
        out.append(c.shape(c.smooth([(x, hy + 0.44), (x + s * 0.07, hy + 0.45), (x + s * 0.08, hy + 0.56), (x + s * 0.04, hy + 0.66), (x - s * 0.01, hy + 0.64)]), c.skin, 'skin'))
    return ''.join(out)


def _earrings(c):
    t = c.earrings
    if t == 'none':
        return ''
    v = c.view
    hy = c.hcy - 0.5
    m = c.metal
    out = []
    if v == 'side':
        pos = [(-0.03 + c.stoop, hy + 0.68)]
    else:
        pos = [(s * (c.hrx * 0.98 + 0.045), hy + 0.67) for s in (-1, 1)]
    for x, y in pos:
        if t == 'studs':
            out.append(c.ellipse(x, y, 0.028, 0.028, c.grad(m, 'metal'), outline_of(m), 0.006))
        elif t == 'hoops':
            out.append(c.ellipse(x, y + 0.07, 0.06, 0.07, 'none', m, 0.018))
        elif t == 'kundala':
            out.append(c.ellipse(x, y + 0.1, 0.085, 0.1, 'none', m, 0.032))
            out.append(c.ellipse(x, y + 0.1, 0.085, 0.1, 'none', light_of(m, 0.6), 0.008))
            out.append(c.ellipse(x, y + 0.2, 0.03, 0.03, '#B0122C', outline_of(m), 0.006))
        elif t == 'lotus':
            for a in range(6):
                ang = a * 60
                out.append(c.ellipse(x + 0.035 * math.sin(math.radians(ang)), y + 0.05 + 0.035 * math.cos(math.radians(ang)), 0.03, 0.015, '#F2A7B8', outline_of('#F2A7B8'), 0.004, rot=ang + 90))
            out.append(c.ellipse(x, y + 0.05, 0.018, 0.018, c.grad(m, 'metal')))
        elif t == 'serpent':
            out.append(c.line(c.smooth([(x, y), (x + 0.05, y + 0.05), (x - 0.03, y + 0.1), (x + 0.04, y + 0.16), (x, y + 0.2)], closed=False), '#3E6B4A', 0.025, 1))
            out.append(c.ellipse(x, y + 0.21, 0.02, 0.025, '#3E6B4A'))
        else:
            out.append(c.ellipse(x, y, 0.025, 0.025, m))
    return ''.join(out)


def _face(c):
    v = c.view
    hy = c.hcy - 0.5
    out = []
    sk = c.skin
    ol = outline_of(sk, 0.62)
    dark = '#24140E'
    brow_c = mix(c.hair_col, dark, 0.4) if lum(c.hair_col) < 0.6 else mix(c.hair_col, '#6A6060', 0.5)
    ey = hy + (0.5 if not c.child else 0.56)
    heavy = c.kind == 'rakshasa'
    if v == 'side':
        st = c.stoop
        ex = 0.27 + st
        # eye
        out.append(c.path(c.smooth([(ex - 0.05, ey), (ex + 0.01, ey - 0.03), (ex + 0.06, ey + 0.005, 'c'), (ex + 0.01, ey + 0.025)]), '#F7F1E6', ol, 0.008))
        out.append(c.ellipse(ex + 0.025, ey, 0.022, 0.024, dark))
        out.append(c.line(c.smooth([(ex - 0.06, ey - 0.005), (ex, ey - 0.035), (ex + 0.065, ey + 0.0)], closed=False), dark, 0.016, 0.95))
        out.append(c.line(c.smooth([(ex - 0.06, ey - 0.08), (ex + 0.02, ey - 0.1), (ex + 0.09, ey - 0.075)], closed=False), brow_c, 0.028 if heavy else 0.02, 0.9))
        out.append(c.line(c.smooth([(0.36 + st, hy + 0.73), (0.33 + st, hy + 0.765), (0.36 + st, hy + 0.79)], closed=False), mix(sk, '#7A2A2A', 0.55), 0.012, 0.8))
        out.append(c.path(c.smooth([(0.355 + st, hy + 0.74), (0.385 + st, hy + 0.75), (0.375 + st, hy + 0.765, 'c'), (0.34 + st, hy + 0.765)]), mix(sk, '#B04050', 0.45), op=0.8))
        out.append(c.line(c.smooth([(0.38 + st, hy + 0.63), (0.41 + st, hy + 0.655), (0.38 + st, hy + 0.67)], closed=False), ol, 0.01, 0.6))
        # cheek warmth
        out.append(c.ellipse(0.22 + st, hy + 0.66, 0.08, 0.05, mix(sk, '#D0605A', 0.3), op=0.25))
        return ''.join(out)
    if v == 'back':
        return ''
    ex = 0.145 if not c.child else 0.16
    ew = 0.075 if not c.child else 0.08
    for s in (-1, 1):
        x = s * ex
        out.append(c.path(c.smooth([(x - ew, ey + 0.005, 'c'), (x - 0.01 * s, ey - 0.035), (x + ew, ey - 0.005, 'c'), (x + 0.01 * s, ey + 0.028)]), '#F7F1E6', ol, 0.008))
        out.append(c.ellipse(x + 0.005, ey - 0.002, 0.028 if not c.child else 0.033, 0.03 if not c.child else 0.035, '#2B1A12'))
        out.append(c.ellipse(x - 0.006, ey - 0.012, 0.009, 0.009, '#FFFFFF', op=0.85))
        out.append(c.line(c.smooth([(x - ew - 0.005, ey + 0.004), (x - 0.01 * s, ey - 0.04), (x + ew + 0.01, ey - 0.012)], closed=False), dark, 0.017, 0.95))
        if not heavy:
            bpts = [(x - 0.09 * s * -1 if False else x - 0.085, ey - 0.085), (x, ey - 0.105), (x + 0.085, ey - 0.08)]
            out.append(c.line(c.smooth(bpts, closed=False), brow_c, 0.02, 0.9))
        else:
            out.append(c.path(c.smooth([(s * 0.04, ey - 0.06), (s * 0.12, ey - 0.12), (s * 0.24, ey - 0.12), (s * 0.13, ey - 0.085)]), brow_c, op=0.95))
        # eyelid crease
        out.append(c.line(c.smooth([(x - ew * 0.8, ey - 0.03), (x, ey - 0.055), (x + ew * 0.8, ey - 0.035)], closed=False), ol, 0.007, 0.4))
    # nose
    ny = hy + (0.66 if not c.child else 0.69)
    out.append(c.line(c.smooth([(-0.025, ey + 0.0), (-0.035, ny - 0.04), (-0.045, ny)], closed=False), ol, 0.01, 0.4))
    out.append(c.path(c.smooth([(-0.055, ny - 0.005), (0, ny + 0.018), (0.055, ny - 0.005), (0.03, ny - 0.02), (0, ny - 0.01), (-0.03, ny - 0.02)]), shade_of(sk, 0.35), op=0.7))
    out.append(c.ellipse(0.025, ny - 0.06, 0.018, 0.04, light_of(sk, 0.5), op=0.4))
    # lips
    my = hy + (0.77 if not c.child else 0.8)
    lw = 0.085 if not c.female else 0.075
    lipc = mix(sk, '#A03848', 0.42 if not c.female else 0.55)
    out.append(c.path(c.smooth([(-lw, my, 'c'), (-0.03, my - 0.022), (0, my - 0.012), (0.03, my - 0.022), (lw, my, 'c'), (0, my + 0.008)]), mix(lipc, '#5A1A20', 0.2)))
    out.append(c.path(c.smooth([(-lw * 0.9, my + 0.002, 'c'), (lw * 0.9, my + 0.002, 'c'), (0.03, my + 0.04), (-0.03, my + 0.04)]), lipc))
    out.append(c.line(c.smooth([(-lw, my), (0, my + 0.006), (lw, my)], closed=False), mix(lipc, '#3A0A10', 0.5), 0.008, 0.9))
    out.append(c.ellipse(0.01, my + 0.025, 0.02, 0.007, '#FFFFFF', op=0.3))
    # cheeks
    for s in (-1, 1):
        out.append(c.ellipse(s * 0.2, hy + 0.67, 0.06, 0.035, mix(sk, '#D0605A', 0.4), op=0.12))
    # shading on the shadow side of the face
    out.append(c.path(c.smooth([(c.hrx * 0.98, hy + 0.32), (c.hrx * 0.97, hy + 0.58), (0.3, hy + 0.84), (0.13, hy + 0.97), (0.2, hy + 0.7), (0.27, hy + 0.45)]), shade_of(sk, 0.5), op=0.3))
    return ''.join(out)


def _mark(c):
    t = c.mark
    if t == 'none' or c.view == 'back':
        return ''
    hy = c.hcy - 0.5
    col = c.mark_col
    out = []
    if c.view == 'side':
        x = 0.355 + c.stoop
        if t in ('tripundra', 'ash'):
            for k in range(3):
                out.append(c.line(c.poly([(x - 0.12, hy + 0.27 + k * 0.035), (x - 0.005, hy + 0.27 + k * 0.035)], closed=False), col, 0.014, 0.95))
        elif t != 'none':
            out.append(c.line(c.poly([(x - 0.01, hy + 0.24), (x - 0.0, hy + 0.4)], closed=False), col, 0.016, 0.95))
        return ''.join(out)
    if t == 'tilak_u':
        out.append(c.line(c.smooth([(-0.045, hy + 0.2), (-0.04, hy + 0.37), (0, hy + 0.41), (0.04, hy + 0.37), (0.045, hy + 0.2)], closed=False), col, 0.018, 0.95))
        out.append(c.line(c.poly([(0, hy + 0.22), (0, hy + 0.38)], closed=False), '#C8102E', 0.016, 0.95))
    elif t == 'tripundra':
        for k in range(3):
            out.append(c.line(c.smooth([(-0.2, hy + 0.25 + k * 0.04), (0, hy + 0.24 + k * 0.04), (0.2, hy + 0.25 + k * 0.04)], closed=False), col, 0.016, 0.95))
        out.append(c.ellipse(0, hy + 0.29, 0.02, 0.02, '#C8102E'))
    elif t == 'bindi':
        out.append(c.ellipse(0, hy + 0.37, 0.025, 0.025, col))
    elif t == 'vertical_line':
        out.append(c.line(c.poly([(0, hy + 0.2), (0, hy + 0.38)], closed=False), col, 0.02, 0.95))
    elif t == 'ash':
        out.append(c.ellipse(0, hy + 0.27, 0.22, 0.07, col, op=0.45))
        for k in range(3):
            out.append(c.line(c.poly([(-0.18, hy + 0.24 + k * 0.035), (0.18, hy + 0.24 + k * 0.035)], closed=False), col, 0.012, 0.9))
    return ''.join(out)


# ---------------------------------------------------------------- hair

def _hair_back(c):
    """Hair mass behind head/body (drawn before the body in front & side views)."""
    st = c.hair_style
    if st in ('bald', 'shaved_tuft', 'short', 'top_knot'):
        return ''
    v = c.view
    hy = c.hcy - 0.5
    col = c.hair_col
    out = []
    fill = c.grad(col, 'hair')
    ol = outline_of(col, 0.4) if lum(col) > 0.35 else mix(col, '#000000', 0.4)
    ys, yc = c.ys, c.yc
    if st == 'bun' or st == 'braid':
        if v == 'side' and st == 'bun':
            out.append(c.ellipse(-0.38 + c.stoop, hy + 0.66, 0.16, 0.14, fill, ol, 0.012))
        if st == 'braid' and v == 'side':
            pts = [(-0.3 + c.stoop, hy + 0.7), (-0.42, ys + 0.2), (-0.45, yc + 0.4), (-0.42, c.yw + 0.1)]
            for i in range(10):
                tt = i / 9.0
                x = lerp(pts[0][0], pts[-1][0], tt) + 0.03 * math.sin(tt * 6)
                y = lerp(pts[0][1], pts[-1][1], tt)
                out.append(c.ellipse(x, y, 0.065 - tt * 0.02, 0.06, fill, ol, 0.008))
        return ''.join(out)
    length = {'shoulder': ys + 0.2, 'long_loose': yc + 0.45, 'curly_long': ys + 0.5, 'jata': yc + 0.2, 'wild': ys + 0.45}.get(st, ys + 0.2)
    if v == 'side':
        stp = c.stoop
        pts = [(0.15 + stp, hy - 0.02), (-0.3 + stp, hy + 0.03), (-0.5 + stp, hy + 0.4), (-0.52 + stp, hy + 0.9), (-0.5, length - 0.1), (-0.38, length, 'c'), (-0.12, length - 0.25, 'c'),
               (-0.15 + stp, hy + 0.9), (-0.05 + stp, hy + 0.5)]
        d = c.smooth(pts)
    else:
        w = 0.5 if st != 'wild' else 0.62
        R = [(0.0, hy - 0.04), (c.hrx + 0.06, hy + 0.15), (c.hrx + 0.1, hy + 0.55), (w + 0.02, hy + 0.95), (w + 0.05, length - 0.15), (w * 0.85, length, 'c')]
        L = [(-p[0], p[1]) + tuple(p[2:]) for p in reversed(R[1:])]
        d = c.smooth(R + L)
    if st == 'curly_long' or st == 'wild':
        out.append(c.path(d, fill, ol, 0.014))
        # scalloped curls along the lower edge
        n = 9
        for i in range(n):
            tt = i / float(n - 1)
            if v == 'side':
                x, y = lerp(-0.5, -0.15, tt), length - 0.05 - tt * 0.2
            else:
                x, y = lerp(-0.5, 0.5, tt), length - 0.04 - 0.08 * math.sin(tt * math.pi)
            out.append(c.ellipse(x, y, 0.07, 0.065, fill, ol, 0.01))
    else:
        out.append(c.path(d, fill, ol, 0.014))
    # strand lines
    for k in range(6):
        if v == 'side':
            x0 = -0.2 - k * 0.05
            out.append(c.line(c.smooth([(x0 + 0.1, hy + 0.3), (x0 - 0.15, hy + 0.8), (x0 - 0.05, length - 0.08)], closed=False), light_of(col, 0.3) if lum(col) < 0.3 else ol, 0.008, 0.4))
        else:
            x0 = -0.45 + k * 0.18
            out.append(c.line(c.smooth([(x0 * 0.7, hy + 0.5), (x0 * 1.05, hy + 1.0), (x0, length - 0.05)], closed=False), light_of(col, 0.3) if lum(col) < 0.3 else ol, 0.008, 0.4))
    return ''.join(out)


def _hair_front(c, covered):
    """Hair on the head (cap, hairline, knots). covered: headgear hides the crown."""
    st = c.hair_style
    v = c.view
    hy = c.hcy - 0.5
    col = c.hair_col
    fill = c.grad(col, 'hair')
    ol = outline_of(col, 0.4) if lum(col) > 0.35 else mix(col, '#000000', 0.4)
    hi = light_of(col, 0.35) if lum(col) < 0.3 else mix(col, '#FFFFFF', 0.4)
    out = []
    rx = c.hrx
    if st == 'bald':
        if not covered and v != 'back':
            out.append(c.ellipse(-0.1 + (c.stoop if v == 'side' else 0), hy + 0.12, 0.12, 0.05, '#FFFFFF', op=0.18))
        return ''
    if st == 'shaved_tuft':
        if not covered:
            if v == 'side':
                out.append(c.path(c.smooth([(-0.22 + c.stoop, hy + 0.02), (-0.12 + c.stoop, hy - 0.03), (-0.2 + c.stoop, hy - 0.1, 'c'), (-0.3 + c.stoop, hy + 0.06)]), fill, ol, 0.01))
            else:
                out.append(c.ellipse(0, hy - 0.02, 0.07, 0.05, fill, ol, 0.01))
        return ''.join(out)
    if v == 'side':
        stp = c.stoop
        pts = [(0.3 + stp, hy + 0.2), (0.22 + stp, hy + 0.06), (0.0 + stp, hy - 0.03), (-0.3 + stp, hy + 0.05), (-0.43 + stp, hy + 0.35), (-0.4 + stp, hy + 0.68),
               (-0.2 + stp, hy + 0.72), (-0.15 + stp, hy + 0.45, 'c'), (0.05 + stp, hy + 0.42), (0.12 + stp, hy + 0.25), (0.22 + stp, hy + 0.24)]
        if st == 'short':
            pts[5] = (-0.38 + stp, hy + 0.6)
            pts[6] = (-0.25 + stp, hy + 0.62)
        d = c.smooth(pts)
    elif v == 'back':
        L = hy + (0.8 if st in ('short',) else 0.92)
        pts = [(-rx - 0.04, hy + 0.5), (-rx - 0.03, hy + 0.15), (0, hy - 0.04), (rx + 0.03, hy + 0.15), (rx + 0.04, hy + 0.5), (rx * 0.8, L, 'c'), (0, L + 0.03), (-rx * 0.8, L, 'c')]
        d = c.smooth(pts)
    else:
        part = 0.0 if c.female or c.kind in ('deity',) else -0.08
        pts = [(-rx - 0.03, hy + 0.52, 'c'), (-rx - 0.04, hy + 0.18), (-0.18, hy - 0.035), (0.12, hy - 0.035), (rx + 0.04, hy + 0.18), (rx + 0.03, hy + 0.52, 'c'),
               (rx - 0.03, hy + 0.42), (rx - 0.07, hy + 0.27), (0.12, hy + 0.17), (part, hy + 0.2, 'c'), (-0.15, hy + 0.17), (-rx + 0.07, hy + 0.27), (-rx + 0.03, hy + 0.42)]
        d = c.smooth(pts)
    if not covered or v == 'back':
        out.append(c.path(d, fill, ol, 0.012))
        if v == 'front':
            out.append(c.line(c.smooth([(-0.22, hy + 0.02), (-0.28, hy + 0.12), (-rx, hy + 0.3)], closed=False), hi, 0.012, 0.5))
            out.append(c.line(c.smooth([(0.05, hy - 0.01), (0.22, hy + 0.06), (rx, hy + 0.28)], closed=False), hi, 0.01, 0.35))
        elif v == 'side':
            out.append(c.line(c.smooth([(0.1 + c.stoop, hy + 0.02), (-0.2 + c.stoop, hy + 0.05), (-0.36 + c.stoop, hy + 0.3)], closed=False), hi, 0.012, 0.5))
        else:
            for k in range(5):
                x0 = -0.24 + k * 0.12
                out.append(c.line(c.smooth([(x0 * 0.4, hy + 0.05), (x0, hy + 0.4), (x0 * 0.9, hy + 0.85)], closed=False), hi, 0.009, 0.4))
    else:
        # only the sideburn / temple hair under headgear
        if v == 'front':
            for s in (-1, 1):
                out.append(c.path(c.smooth([(s * (rx - 0.02), hy + 0.22), (s * (rx + 0.03), hy + 0.25), (s * (rx + 0.02), hy + 0.52, 'c'), (s * (rx - 0.04), hy + 0.42)]), fill, ol, 0.008))
        elif v == 'side':
            out.append(c.path(c.smooth([(-0.05 + c.stoop, hy + 0.2), (-0.42 + c.stoop, hy + 0.25), (-0.42 + c.stoop, hy + 0.66), (-0.2 + c.stoop, hy + 0.7), (-0.12 + c.stoop, hy + 0.42, 'c')]), fill, ol, 0.01))
    # knots / jata on top (if not under a crown)
    if not covered and st in ('top_knot', 'jata'):
        if st == 'top_knot':
            x = (-0.05 + c.stoop) if v == 'side' else 0.0
            out.append(c.ellipse(x, hy - 0.1, 0.13, 0.11, fill, ol, 0.012))
            out.append(c.ellipse(x, hy - 0.025, 0.1, 0.03, c.grad(c.metal, 'metal')))
        else:
            out.append(_jata(c, hy))
    if not covered and st == 'bun' and v == 'back':
        out.append(c.ellipse(0, hy + 0.72, 0.16, 0.14, fill, ol, 0.012))
        out.append(c.line(c.smooth([(-0.12, hy + 0.7), (0, hy + 0.62), (0.12, hy + 0.7)], closed=False), hi, 0.01, 0.5))
    if st == 'braid' and v == 'back':
        y0 = hy + 0.85
        for i in range(11):
            tt = i / 10.0
            y = lerp(y0, c.yw + 0.1, tt)
            out.append(c.ellipse(0.02 * math.sin(i), y, 0.07 - tt * 0.025, 0.065, fill, ol, 0.008))
        out.append(c.ellipse(0, c.yw + 0.2, 0.04, 0.06, c.grad(c.metal, 'metal')))
    if st in ('long_loose', 'curly_long', 'shoulder', 'wild', 'jata') and v == 'back':
        length = {'shoulder': c.ys + 0.2, 'long_loose': c.yc + 0.45, 'curly_long': c.ys + 0.5, 'jata': c.yc + 0.2, 'wild': c.ys + 0.45}.get(st)
        w = 0.5 if st != 'wild' else 0.62
        R = [(0.0, hy - 0.04), (rx + 0.06, hy + 0.15), (rx + 0.1, hy + 0.55), (w + 0.02, hy + 0.95), (w + 0.05, length - 0.15), (w * 0.85, length, 'c')]
        L = [(-p[0], p[1]) + tuple(p[2:]) for p in reversed(R[1:])]
        out.append(c.path(c.smooth(R + L), fill, ol, 0.014))
        if st in ('curly_long', 'wild'):
            for i in range(9):
                tt = i / 8.0
                out.append(c.ellipse(lerp(-0.5, 0.5, tt), length - 0.04 - 0.08 * math.sin(tt * math.pi), 0.07, 0.065, fill, ol, 0.01))
        for k in range(7):
            x0 = -0.42 + k * 0.14
            out.append(c.line(c.smooth([(x0 * 0.4, hy + 0.1), (x0, hy + 0.7), (x0 * 1.1, length - 0.06)], closed=False), hi, 0.009, 0.4))
        if st == 'jata' and not covered:
            out.append(_jata(c, hy))
    return ''.join(out)


def _jata(c, hy):
    col = c.hair_col
    fill = c.grad(col, 'hair')
    ol = outline_of(col, 0.4) if lum(col) > 0.35 else mix(col, '#000000', 0.4)
    x = (-0.05 + c.stoop) if c.view == 'side' else 0.0
    out = []
    out.append(c.path(c.smooth([(x - 0.22, hy + 0.05), (x - 0.2, hy - 0.25), (x - 0.12, hy - 0.5), (x, hy - 0.56), (x + 0.12, hy - 0.5), (x + 0.2, hy - 0.25), (x + 0.22, hy + 0.05)]), fill, ol, 0.012))
    for k in range(4):
        y = hy - 0.05 - k * 0.12
        w = 0.21 - k * 0.035
        out.append(c.line(c.smooth([(x - w, y + 0.02), (x, y - 0.04), (x + w, y + 0.02)], closed=False), ol, 0.012, 0.7))
    for k in range(5):
        xx = x - 0.16 + k * 0.08
        out.append(c.line(c.smooth([(xx, hy + 0.03), (xx * 0.8 + x * 0.2 + 0.02, hy - 0.25), (xx * 0.5 + x * 0.5, hy - 0.5)], closed=False), light_of(col, 0.3), 0.007, 0.45))
    out.append(c.ellipse(x, hy + 0.02, 0.2, 0.035, mix(col, '#6A4A30', 0.4), op=0.8))
    return ''.join(out)


def _beard(c):
    st = c.beard_style
    if st == 'none' or c.view == 'back':
        if st not in ('none',) and c.view == 'back' and st in ('long', 'long_white_sage', 'full'):
            # beard edges visible past the jaw in back view
            hy = c.hcy - 0.5
            col = c.beard_col
            return ''.join(c.ellipse(s * 0.34, hy + 0.88, 0.05, 0.1, c.grad(col, 'hair'), op=0.9) for s in (-1, 1))
        return ''
    v = c.view
    hy = c.hcy - 0.5
    col = c.beard_col
    fill = c.grad(col, 'hair')
    ol = outline_of(col, 0.4) if lum(col) > 0.35 else mix(col, '#000000', 0.4)
    hi = light_of(col, 0.3) if lum(col) < 0.3 else mix(col, '#FFFFFF', 0.4)
    out = []
    length = {'stubble': 0.0, 'moustache': 0.0, 'short': 1.07, 'full': 1.25, 'long': 1.75, 'long_white_sage': 2.35}.get(st, 1.0)
    if v == 'side':
        stp = c.stoop
        if st == 'stubble':
            out.append(c.path(c.smooth([(-0.05 + stp, hy + 0.7), (0.15 + stp, hy + 0.78), (0.32 + stp, hy + 0.85), (0.33 + stp, hy + 0.93), (0.2 + stp, hy + 0.99), (0.0 + stp, hy + 0.9)]), col, op=0.3))
        elif st != 'moustache':
            L = hy + length
            pts = [(-0.06 + stp, hy + 0.62), (0.1 + stp, hy + 0.72), (0.3 + stp, hy + 0.83), (0.4 + stp, hy + 0.92), (0.38 + stp + (0.05 if length > 1.5 else 0), L - 0.12),
                   (0.3 + stp, L, 'c'), (0.12 + stp, L - 0.2), (0.02 + stp, hy + 1.0), (-0.12 + stp, hy + 0.8)]
            out.append(c.path(c.smooth(pts), fill, ol, 0.012))
            for k in range(4):
                out.append(c.line(c.smooth([(0.15 + k * 0.05 + stp, hy + 0.85), (0.2 + k * 0.04 + stp, (hy + 0.9 + L) / 2), (0.22 + k * 0.03 + stp, L - 0.06)], closed=False), hi, 0.008, 0.5))
        if st not in ('stubble',):
            out.append(c.path(c.smooth([(0.25 + stp, hy + 0.715), (0.38 + stp, hy + 0.71), (0.42 + stp, hy + 0.75), (0.36 + stp, hy + 0.745), (0.27 + stp, hy + 0.76)]), fill, ol, 0.008))
            out.append(c.path(c.smooth([(0.355 + stp, hy + 0.74), (0.385 + stp, hy + 0.75), (0.375 + stp, hy + 0.765, 'c'), (0.34 + stp, hy + 0.765)]), mix(c.skin, '#B04050', 0.45), op=0.8) if st == 'moustache' else '')
        return ''.join(out)
    rx = c.hrx
    my = hy + (0.77 if not c.child else 0.8)
    if st == 'stubble':
        out.append(c.path(c.smooth([(-rx * 0.95, hy + 0.55), (-0.25, hy + 0.85), (0, hy + 1.0), (0.25, hy + 0.85), (rx * 0.95, hy + 0.55), (0.2, hy + 0.72), (0, hy + 0.7), (-0.2, hy + 0.72)]), col, op=0.28))
    elif st != 'moustache':
        L = hy + length
        wide = 0.33 if length < 1.5 else 0.3
        pts = [(-rx * 0.98, hy + 0.5), (-rx, hy + 0.7), (-wide, hy + 0.95), (-wide * 0.75, L - 0.25), (0, L, 'c'), (wide * 0.75, L - 0.25), (wide, hy + 0.95), (rx, hy + 0.7), (rx * 0.98, hy + 0.5),
               (rx * 0.75, hy + 0.62), (0.12, my + 0.02), (0.0, my + 0.07), (-0.12, my + 0.02), (-rx * 0.75, hy + 0.62)]
        if st == 'long_white_sage':
            pts[4] = (0.04, L, 'c')
            pts[3] = (-wide * 0.6, L - 0.3)
            pts[5] = (wide * 0.7, L - 0.35)
        out.append(c.path(c.smooth(pts), fill, ol, 0.012))
        for k in range(7):
            x0 = -0.24 + k * 0.08
            out.append(c.line(c.smooth([(x0, hy + 0.88), (x0 * 1.1 + 0.02 * math.sin(k), (hy + 0.9 + L) / 2), (x0 * 0.4, L - 0.08)], closed=False), hi if k % 2 else ol, 0.008, 0.5))
        # lower lip visible
        lipc = mix(c.skin, '#A03848', 0.42)
        out.append(c.path(c.smooth([(-0.06, my + 0.005, 'c'), (0.06, my + 0.005, 'c'), (0.025, my + 0.035), (-0.025, my + 0.035)]), lipc))
    if st != 'stubble':
        mw = 0.17 if c.kind != 'rakshasa' else 0.2
        curl = 0.05 if (c.kind == 'rakshasa' or st == 'moustache') else 0.0
        for s in (-1, 1):
            out.append(c.path(c.smooth([(s * 0.01, my - 0.045), (s * 0.08, my - 0.05), (s * mw, my - 0.01 - curl * 0.3), (s * (mw + 0.04), my - 0.02 - curl, 'c'),
                                        (s * mw, my + 0.012), (s * 0.08, my - 0.005), (s * 0.01, my - 0.015)]), fill, ol, 0.008))
    return ''.join(out)


# ---------------------------------------------------------------- headgear fallback

def _headgear_fallback(c, layer):
    t = c.hg_type
    if t == 'none':
        return ''
    v = c.view
    hy = c.hcy - 0.5
    hx = c.stoop if v == 'side' else 0.0
    col = okc(c.hg.get('color'), c.metal)
    acc = okc(c.hg.get('accent'), c.metal)
    crest = enum(c.hg.get('crest'), ('none', 'palm', 'peacock_feather', 'jewel', 'sun_disc', 'crescent', 'lotus', 'plume'), 'none')
    rx = c.hrx + 0.03
    out = []
    if layer == 'behind':
        if t == 'cobra_hood':
            d = c.smooth([(hx - 0.1, hy + 0.9), (hx - 0.62, hy + 0.3), (hx - 0.55, hy - 0.35), (hx, hy - 0.62), (hx + 0.55, hy - 0.35), (hx + 0.62, hy + 0.3), (hx + 0.1, hy + 0.9)])
            out.append(c.path(d, c.grad('#3E6B4A', 'cloth'), outline_of('#3E6B4A'), 0.014))
            for k in range(5):
                a = -1.0 + k * 0.5
                out.append(c.ellipse(hx + a * 0.42, hy - 0.25 + abs(a) * 0.25, 0.09, 0.12, mix('#3E6B4A', '#E8D28A', 0.5)))
        if t in ('veil', 'hood_cloth'):
            d = c.smooth([(hx, hy - 0.1), (hx + 0.52, hy + 0.15), (hx + 0.62, hy + 0.9), (hx + c.sw * 0.95, c.ys + 0.6, 'c'), (hx - c.sw * 0.95, c.ys + 0.6, 'c'), (hx - 0.62, hy + 0.9), (hx - 0.52, hy + 0.15)])
            out.append(c.path(d, c.fill_for(col), outline_of(col), 0.014))
        return ''.join(out)
    kind = 'metal' if is_goldish(col) or t in ('crown_tall', 'crown_flame', 'crown_low', 'diadem', 'helmet') else 'cloth'
    fill = c.grad(col, kind)
    ol = outline_of(col)
    side = v == 'side'
    bx0 = hx - rx if not side else hx - 0.4
    bx1 = hx + rx if not side else hx + 0.36
    by = hy + 0.2
    if t in ('crown_tall', 'crown_flame', 'crown_low'):
        hgt = {'crown_tall': 0.75, 'crown_flame': 0.6, 'crown_low': 0.3}[t]
        top = by - hgt
        if t == 'crown_tall':
            pts = [(bx0, by + 0.04, 'c'), (bx0 + 0.02, by - 0.25), (hx - 0.18, top + 0.18), (hx - 0.05, top, 'c'), (hx + 0.05, top, 'c'), (hx + 0.18, top + 0.18), (bx1 - 0.02, by - 0.25), (bx1, by + 0.04, 'c')]
        elif t == 'crown_flame':
            pts = [(bx0, by + 0.04, 'c'), (bx0 - 0.05, by - 0.25)]
            n = 5
            for i in range(n):
                xx = lerp(bx0 + 0.02, bx1 - 0.02, (i + 0.5) / n)
                yy = top + abs(i - (n - 1) / 2.0) * 0.08
                pts.append((xx - 0.05, by - 0.2))
                pts.append((xx, yy, 'c'))
            pts += [(bx1 + 0.05, by - 0.25), (bx1, by + 0.04, 'c')]
        else:
            pts = [(bx0, by + 0.04, 'c'), (bx0, by - 0.12)]
            for i in range(5):
                xx = lerp(bx0 + 0.05, bx1 - 0.05, i / 4.0)
                pts.append((xx, top + (0.05 if i in (0, 4) else 0.0), 'c'))
                if i < 4:
                    pts.append((xx + (bx1 - bx0 - 0.1) / 8.0, by - 0.12))
            pts += [(bx1, by - 0.12), (bx1, by + 0.04, 'c')]
        out.append(c.path(c.smooth(pts), fill, ol, 0.014))
        out.append(c.path(c.poly([(bx0, by - 0.06), (bx1, by - 0.06), (bx1, by + 0.05), (bx0, by + 0.05)]), c.grad(acc, 'metal'), outline_of(acc), 0.01))
        for i in range(5):
            out.append(c.ellipse(lerp(bx0 + 0.06, bx1 - 0.06, i / 4.0), by, 0.022, 0.022, '#A3242A' if i % 2 == 0 else '#2E5E9A'))
        for k in range(3):
            yy = by - 0.15 - k * hgt * 0.25
            if yy > top + 0.08:
                out.append(c.line(c.poly([(hx - (rx - 0.05 - k * 0.07), yy), (hx + (rx - 0.05 - k * 0.07), yy)], closed=False), outline_of(col, 0.4), 0.012, 0.6))
        out.append(c.ellipse(hx - 0.1, by - hgt * 0.45, 0.04, hgt * 0.2, '#FFF8DC', op=0.35))
        top_y = top
    elif t == 'diadem':
        out.append(c.path(c.smooth([(bx0, by + 0.05, 'c'), (hx, by - 0.04), (bx1, by + 0.05, 'c'), (bx1, by + 0.1, 'c'), (hx, by + 0.03), (bx0, by + 0.1, 'c')]), fill, ol, 0.01))
        out.append(c.path(c.smooth([(hx - 0.06, by), (hx, by - 0.14, 'c'), (hx + 0.06, by)]), fill, ol, 0.01))
        out.append(c.ellipse(hx, by - 0.02, 0.025, 0.025, '#A3242A'))
        top_y = by - 0.14
    elif t == 'turban':
        top = by - 0.42
        pts = [(bx0 - 0.04, by + 0.08, 'c'), (bx0 - 0.07, by - 0.15), (hx - 0.25, top + 0.02), (hx, top - 0.03), (hx + 0.25, top + 0.02), (bx1 + 0.07, by - 0.15), (bx1 + 0.04, by + 0.08, 'c'), (hx, by + 0.02)]
        out.append(c.path(c.smooth(pts), c.grad(col, 'cloth'), ol, 0.014))
        for k in range(4):
            yy = by - 0.05 - k * 0.09
            out.append(c.line(c.smooth([(bx0 - 0.02, yy + 0.04), (hx, yy - 0.05 + k * 0.01), (bx1 + 0.02, yy + 0.04)], closed=False), outline_of(col, 0.4), 0.014, 0.55))
        out.append(c.line(c.smooth([(bx0 - 0.04, by + 0.05), (hx, by - 0.01), (bx1 + 0.04, by + 0.05)], closed=False), acc, 0.035, 1))
        out.append(c.ellipse(hx + (0.25 if side else 0), by - 0.18, 0.05, 0.06, c.grad(acc, 'metal'), outline_of(acc), 0.01))
        top_y = top
    elif t == 'helmet':
        top = by - 0.4
        pts = [(bx0 - 0.03, by + 0.15, 'c'), (bx0 - 0.04, by - 0.15), (hx, top), (bx1 + 0.04, by - 0.15), (bx1 + 0.03, by + 0.15, 'c'), (hx, by + 0.05)]
        out.append(c.path(c.smooth(pts), fill, ol, 0.014))
        out.append(c.path(c.smooth([(hx - 0.03, top + 0.02), (hx, top - 0.15, 'c'), (hx + 0.03, top + 0.02)]), fill, ol, 0.01))
        out.append(c.ellipse(hx - 0.12, by - 0.2, 0.06, 0.12, '#FFF8DC', op=0.3))
        top_y = top - 0.15
    elif t == 'flower_wreath':
        for i in range(11):
            tt = i / 10.0
            xx = lerp(bx0, bx1, tt)
            yy = by - 0.05 - 0.07 * math.sin(tt * math.pi)
            colf = ['#F2B33D', '#F7E7B0', '#E0573A'][i % 3]
            out.append(c.ellipse(xx, yy, 0.045, 0.045, colf, outline_of(colf), 0.006))
        top_y = by - 0.15
    elif t in ('veil', 'hood_cloth'):
        d = c.smooth([(hx, hy - 0.1), (hx + 0.47, hy + 0.05), (hx + 0.52, hy + 0.55), (hx + 0.38, hy + 0.55, 'c'), (hx + 0.34, hy + 0.15), (hx, hy + 0.03), (hx - 0.34, hy + 0.15), (hx - 0.38, hy + 0.55, 'c'), (hx - 0.52, hy + 0.55), (hx - 0.47, hy + 0.05)])
        if v == 'back':
            d = c.smooth([(hx, hy - 0.1), (hx + 0.5, hy + 0.1), (hx + 0.55, hy + 0.95), (hx - 0.55, hy + 0.95), (hx - 0.5, hy + 0.1)])
        out.append(c.path(d, c.fill_for(col), ol, 0.012))
        top_y = hy - 0.1
    elif t == 'jata_crescent':
        out.append(_jata(c, hy))
        out.append(c.path(c.smooth([(hx + 0.08, hy - 0.42), (hx + 0.22, hy - 0.3), (hx + 0.2, hy - 0.12, 'c'), (hx + 0.14, hy - 0.28)]), '#F4F0E0', outline_of('#F4F0E0'), 0.008))
        top_y = hy - 0.56
    else:
        top_y = hy
    if crest != 'none':
        cx = hx + (-0.12 if (crest == 'peacock_feather' and v == 'front') else 0.0)
        cy = top_y
        if crest == 'peacock_feather':
            out.append(c.line(c.smooth([(cx, cy + 0.15), (cx - 0.02, cy - 0.1), (cx + 0.02, cy - 0.3)], closed=False), '#2E6E4A', 0.015, 1))
            out.append(c.ellipse(cx + 0.01, cy - 0.25, 0.09, 0.13, '#2E8A5A', outline_of('#2E8A5A'), 0.008))
            out.append(c.ellipse(cx + 0.01, cy - 0.24, 0.055, 0.07, '#C9A227'))
            out.append(c.ellipse(cx + 0.01, cy - 0.235, 0.035, 0.045, '#1E5AA8'))
            out.append(c.ellipse(cx + 0.01, cy - 0.23, 0.015, 0.02, '#101830'))
        elif crest == 'palm':
            for a in (-40, -20, 0, 20, 40):
                ang = math.radians(a)
                out.append(c.line(c.smooth([(cx, cy + 0.05), (cx + math.sin(ang) * 0.12, cy - 0.12), (cx + math.sin(ang) * 0.22, cy - 0.22 + abs(a) * 0.002)], closed=False), acc, 0.03, 1))
        elif crest == 'sun_disc':
            for k in range(12):
                a = k * math.pi / 6
                out.append(c.line(c.poly([(cx + math.cos(a) * 0.09, cy - 0.12 + math.sin(a) * 0.09), (cx + math.cos(a) * 0.16, cy - 0.12 + math.sin(a) * 0.16)], closed=False), acc, 0.02, 1))
            out.append(c.ellipse(cx, cy - 0.12, 0.09, 0.09, c.grad(acc, 'metal'), outline_of(acc), 0.01))
        elif crest == 'crescent':
            out.append(c.path(c.smooth([(cx - 0.12, cy - 0.12), (cx, cy - 0.02), (cx + 0.12, cy - 0.12), (cx + 0.06, cy - 0.06, 'c'), (cx - 0.06, cy - 0.06, 'c')]), '#F4F0E0', outline_of('#F4F0E0'), 0.008))
        elif crest == 'lotus':
            for a in (-50, -25, 0, 25, 50):
                out.append(c.ellipse(cx + a * 0.002, cy - 0.08, 0.035, 0.08, '#F2A7B8', outline_of('#F2A7B8'), 0.006, rot=a))
        elif crest == 'plume':
            out.append(c.path(c.smooth([(cx - 0.02, cy + 0.05), (cx - 0.08, cy - 0.2), (cx + 0.05, cy - 0.4, 'c'), (cx + 0.04, cy - 0.15), (cx + 0.03, cy + 0.05)]), acc, outline_of(acc), 0.008))
        else:  # jewel
            out.append(c.ellipse(cx, cy - 0.04, 0.05, 0.06, '#A3242A', outline_of(acc), 0.012))
    return ''.join(out)


def _covered(c):
    return c.hg_type in ('crown_tall', 'crown_flame', 'crown_low', 'turban', 'helmet', 'veil', 'hood_cloth')


# ---------------------------------------------------------------- extras fallback (when special.py is absent)

def _special_fallback(c, layer):
    out = []
    ex = c.extras
    v = c.view
    hy = c.hcy - 0.5
    if layer == 'behind':
        if 'halo' in ex or 'sun_rays' in ex:
            cx = c.stoop if v == 'side' else 0
            for k, o in ((0.85, 0.18), (0.7, 0.25)):
                out.append(c.ellipse(cx, hy + 0.45, k, k, '#F7D774', op=o))
            out.append(c.ellipse(cx, hy + 0.45, 0.72, 0.72, 'none', '#D9A21B', 0.02, op=0.8))
        if 'quiver' in ex:
            if v == 'side':
                out.append(c.path(c.poly([(-0.55, c.ys - 0.1), (-0.35, c.ys - 0.2), (-0.2, c.yw + 0.2), (-0.38, c.yw + 0.3)]), c.grad('#7A4A28', 'cloth'), outline_of('#7A4A28'), 0.012))
            elif v == 'front':
                out.append(c.path(c.poly([(c.sw * 0.6, c.ys - 0.45), (c.sw * 0.9, c.ys - 0.35), (c.sw * 0.6, c.ys + 0.2), (c.sw * 0.35, c.ys + 0.1)]), c.grad('#7A4A28', 'cloth'), outline_of('#7A4A28'), 0.012))
                for k in range(4):
                    out.append(c.line(c.poly([(c.sw * 0.62 + k * 0.05, c.ys - 0.4), (c.sw * 0.65 + k * 0.05, c.ys - 0.6)], closed=False), '#E8E0C8', 0.012, 1))
        return ''.join(out)
    if 'quiver' in ex and v == 'back':
        out.append(c.path(c.poly([(-c.sw * 0.55, c.ys - 0.5), (-c.sw * 0.25, c.ys - 0.55), (c.sw * 0.3, c.yw + 0.1), (c.sw * 0.05, c.yw + 0.2)]), c.grad('#7A4A28', 'cloth'), outline_of('#7A4A28'), 0.012))
        for k in range(4):
            out.append(c.line(c.poly([(-c.sw * 0.5 + k * 0.06, c.ys - 0.5), (-c.sw * 0.55 + k * 0.06, c.ys - 0.75)], closed=False), '#E8E0C8', 0.012, 1))
    if 'blindfold' in ex:
        ey = hy + 0.5
        if v == 'side':
            out.append(c.path(c.poly([(-0.42 + c.stoop, ey - 0.08), (0.38 + c.stoop, ey - 0.08), (0.38 + c.stoop, ey + 0.05), (-0.42 + c.stoop, ey + 0.05)]), c.grad('#F2EFE6', 'cloth'), outline_of('#F2EFE6'), 0.008))
        else:
            out.append(c.path(c.smooth([(-c.hrx - 0.02, ey - 0.08, 'c'), (0, ey - 0.1), (c.hrx + 0.02, ey - 0.08, 'c'), (c.hrx + 0.02, ey + 0.06, 'c'), (0, ey + 0.05), (-c.hrx - 0.02, ey + 0.06, 'c')]), c.grad('#F2EFE6', 'cloth'), outline_of('#F2EFE6'), 0.008))
    if 'third_eye' in ex and v == 'front':
        out.append(c.path(c.smooth([(0, hy + 0.24, 'c'), (0.025, hy + 0.31), (0, hy + 0.38, 'c'), (-0.025, hy + 0.31)]), '#C8102E', outline_of('#C8102E'), 0.006))
    if 'fangs' in ex and v == 'front':
        my = hy + 0.77
        for s in (-1, 1):
            out.append(c.path(c.poly([(s * 0.04, my + 0.0), (s * 0.065, my + 0.0), (s * 0.05, my + 0.06)]), '#F8F4EA', outline_of('#F8F4EA'), 0.005))
    if 'tusks' in ex and v == 'front':
        my = hy + 0.77
        for s in (-1, 1):
            out.append(c.path(c.smooth([(s * 0.06, my + 0.01), (s * 0.09, my + 0.0), (s * 0.13, my - 0.12, 'c'), (s * 0.08, my - 0.03)]), '#F8F4EA', outline_of('#F8F4EA'), 0.006))
    if 'horns' in ex:
        for s in ((-1, 1) if v != 'side' else (1,)):
            bx = s * 0.25 if v != 'side' else 0.0
            out.append(c.path(c.smooth([(bx - 0.04, hy + 0.12), (bx + 0.04, hy + 0.1), (bx + s * 0.18, hy - 0.2, 'c'), (bx + s * 0.05, hy - 0.05)]), '#E9DFC6', outline_of('#E9DFC6'), 0.008))
    if 'ash_body' in ex and v != 'back':
        out.append(c.path(_torso_d(c), '#E8E4DC', op=0.25))
    return ''.join(out)


# =========================================================================== assembly

def _try(fn, *a, **k):
    try:
        return fn(*a, **k) or ''
    except Exception as e:  # never crash a sheet over one part
        sys.stderr.write('figure.py: %s failed: %r\n' % (getattr(fn, '__name__', fn), e))
        return ''


def _anchor_dict(c):
    v = c.view
    if v == 'side':
        hcx = c.stoop + 0.0
    else:
        hcx = 0.0
    gr, gl = _arm_geom(c, 'r'), _arm_geom(c, 'l')
    hr, hl = _hand_center(c, gr), _hand_center(c, gl)
    if v == 'side':
        neck = (0.02 + c.stoop * 0.7, c.ys - 0.1)
        hip = (0.0, c.yh)
    else:
        neck = (0.0, c.ys - 0.1)
        hip = (0.0, c.yh)
    pt = lambda q: (round(c.X(q[0]), 2), round(c.Y(q[1]), 2))
    return {
        'head_center': pt((hcx, c.hcy)),
        'head_r': round(c.L(0.5), 2),
        'neck': pt(neck),
        'shoulder_r': pt(gr['S']), 'shoulder_l': pt(gl['S']),
        'elbow_r': pt(gr['E']), 'elbow_l': pt(gl['E']),
        'wrist_r': pt(gr['W']), 'wrist_l': pt(gl['W']),
        'hand_r': pt(hr), 'hand_l': pt(hl),
        'hand_r_angle': float(gr['ang']), 'hand_l_angle': float(gl['ang']),
        'hand_r_kind': gr['kind'], 'hand_l_kind': gl['kind'],
        'hand_r_front': bool(gr['front']), 'hand_l_front': bool(gl['front']),
        'hip': pt(hip),
        'height': round(c.height, 2),
        'head_units': c.N,
        'head_h': round(c.H, 2),
        'view': v,
    }


# ---------------------------------------------------------------- true serpent form (spec "body_form": "serpent")

def _serpent_cols(spec):
    pal = [okc(x.get('hex'), None) for x in (spec.get('palette') or []) if isinstance(x, dict)]
    pal = [x for x in pal if x]
    body = okc(spec.get('skin'), pal[0] if pal else '#1B1A24')
    sheen = pal[1] if len(pal) > 1 else light_of(body, .3)
    gold = pal[2] if len(pal) > 2 else '#9C8A5A'
    eye = pal[3] if len(pal) > 3 else '#A8B83A'
    return body, sheen, gold, eye


def _serpent_anchors(spec, view):
    h = num(spec.get('height_cm'), 170)
    hc = (0.0, -h + 10) if view != 'side' else (4.0, -h + 9)
    return {'head_center': hc, 'head_r': 9.0, 'neck': (0.0, -h + 22), 'shoulder_r': (0.0, -h + 25), 'shoulder_l': (0.0, -h + 25),
            'elbow_r': hc, 'elbow_l': hc, 'wrist_r': hc, 'wrist_l': hc, 'hand_r': hc, 'hand_l': hc,
            'hand_r_angle': 0.0, 'hand_l_angle': 0.0, 'hand_r_kind': 'relaxed', 'hand_l_kind': 'relaxed',
            'hand_r_front': False, 'hand_l_front': False, 'hip': (0.0, -30.0), 'height': h, 'head_units': 1, 'head_h': 20.0,
            'view': view}


def _serpent(spec, view, uid):
    """A coiled snake with a raised neck and a wedge head; no hood, no limbs. Units cm, feet at y=0."""
    body, sheen, gold, eye = _serpent_cols(spec)
    h = num(spec.get('height_cm'), 170)
    ol = outline_of(body, .6) if lum(body) > .2 else '#05050A'
    W = 12.0
    out = ['<ellipse cx="0" cy="0" rx="70" ry="7" fill="#3A2A18" opacity="0.18"/>']

    def tube(d, w=W, cap='round'):
        return ('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="%s" stroke-linejoin="round"/>'
                '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="%s" stroke-linejoin="round"/>'
                '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" opacity="0.55" transform="translate(0 %s)"/>'
                '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" opacity="0.9" transform="translate(0 %s)"/>'
                % (d, ol, _f(w + 2.2), cap, d, body, _f(w), cap, d, sheen, _f(w * .22), _f(-w * .26), d, gold, _f(w * .1), _f(w * .3)))

    # coils: four loops, widest at the bottom; drawn bottom-up so each sits on the one below
    loops = [(0, 62, 9), (1, 52, 8), (2, 42, 7), (3, 30, 6)]
    side = view == 'side'
    for i, rx, ry in loops:
        cy = -7 - i * (W - 1.5)
        rxv = rx * (0.8 if side else 1.0)
        d = 'M%s,%s A%s,%s 0 1 1 %s,%s A%s,%s 0 1 1 %s,%s' % (_f(-rxv), _f(cy), _f(rxv), _f(ry), _f(rxv), _f(cy), _f(rxv), _f(ry), _f(-rxv), _f(cy))
        out.append(tube(d))
    # tail tapering out of the bottom coil
    tx = 58 if view != 'back' else -58
    sg = 1 if tx > 0 else -1
    out.append('<path d="M%s,-6 Q%s,-1 %s,-2 Q%s,-1 %s,-7 Z" fill="%s" stroke="%s" stroke-width="1.2"/>'
               % (_f(tx * .95), _f(tx + sg * 22), _f(tx + sg * 40), _f(tx + sg * 22), _f(tx * .95), body, ol))
    # raised neck in an S, from the top coil to the head
    top = -7 - 3 * (W - 1.5)
    hy = -h + 10
    if side:
        nd = 'M-6,%s C-26,%s 22,%s -2,%s S10,%s 4,%s' % (_f(top), _f(top - 40), _f(top - 60), _f((top + hy) / 2), _f(hy + 24), _f(hy + 6))
    else:
        nd = 'M0,%s C-30,%s 26,%s 0,%s S-8,%s 0,%s' % (_f(top), _f(top - 40), _f(top - 62), _f((top + hy) / 2), _f(hy + 26), _f(hy + 8))
    out.append(tube(nd, W * .92))
    # head
    hx = 4.0 if side else 0.0
    g = []
    crest = ''.join('<ellipse cx="%s" cy="%s" rx="2.2" ry="1.4" fill="%s" stroke="%s" stroke-width="0.4"/>'
                    % (_f(x), _f(y), gold, ol, ) for (x, y) in
                    ((-9 + hx if side else -4, hy - 4), (-11 + hx if side else 0, hy - 6), (-9 + hx if side else 4, hy - 4)))
    if side:
        hd = ('M%s,%s C%s,%s %s,%s %s,%s L%s,%s C%s,%s %s,%s %s,%s L%s,%s Z'
              % (_f(hx - 12), _f(hy - 5), _f(hx - 12), _f(hy - 12), _f(hx + 4), _f(hy - 11), _f(hx + 14), _f(hy - 6),
                 _f(hx + 22), _f(hy - 1), _f(hx + 24), _f(hy + 1), _f(hx + 22), _f(hy + 3), _f(hx + 18), _f(hy + 3), _f(hx - 10), _f(hy + 6)))
        g.append('<path d="%s" fill="%s" stroke="%s" stroke-width="1.2"/>' % (hd, body, ol))
        g.append('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="%s" stroke-width="1.6" opacity="0.6"/>'
                 % (_f(hx - 8), _f(hy - 8), _f(hx + 6), _f(hy - 11), _f(hx + 18), _f(hy - 4), sheen))
        g.append('<path d="M%s,%s L%s,%s" stroke="%s" stroke-width="1.1"/>' % (_f(hx - 9), _f(hy + 4), _f(hx + 18), _f(hy + 2), gold))
        g.append('<circle cx="%s" cy="%s" r="3" fill="%s" stroke="%s" stroke-width="0.6"/>' % (_f(hx + 7), _f(hy - 5), eye, ol))
        g.append('<ellipse cx="%s" cy="%s" rx="0.7" ry="2.3" fill="#121410"/>' % (_f(hx + 7), _f(hy - 5)))
        g.append('<circle cx="%s" cy="%s" r="0.8" fill="#FFFFFF" opacity="0.8"/>' % (_f(hx + 6), _f(hy - 6.2)))
        g.append('<path d="M%s,%s L%s,%s L%s,%s M%s,%s L%s,%s" fill="none" stroke="#5A1A22" stroke-width="0.9" stroke-linecap="round"/>'
                 % (_f(hx + 23), _f(hy + 1.5), _f(hx + 30), _f(hy + 2.5), _f(hx + 34), _f(hy + .5), _f(hx + 30), _f(hy + 2.5), _f(hx + 34), _f(hy + 5)))
        g.append(crest)
    else:
        hd = ('M0,%s C7,%s 10,%s 9,%s C8,%s 4,%s 0,%s C-4,%s -8,%s -9,%s C-10,%s -7,%s 0,%s Z'
              % (_f(hy - 12), _f(hy - 12), _f(hy - 6), _f(hy + 1), _f(hy + 7), _f(hy + 12), _f(hy + 13), _f(hy + 12), _f(hy + 7), _f(hy + 1),
                 _f(hy - 6), _f(hy - 12), _f(hy - 12)))
        g.append('<path d="%s" fill="%s" stroke="%s" stroke-width="1.2"/>' % (hd, body, ol))
        if view == 'front':
            for sx in (-1, 1):
                g.append('<circle cx="%s" cy="%s" r="2.6" fill="%s" stroke="%s" stroke-width="0.6"/>' % (_f(sx * 6), _f(hy - 3), eye, ol))
                g.append('<ellipse cx="%s" cy="%s" rx="0.6" ry="2" fill="#121410"/>' % (_f(sx * 6), _f(hy - 3)))
            g.append('<path d="M-2,%s Q0,%s 2,%s" fill="none" stroke="%s" stroke-width="0.6"/>' % (_f(hy + 10), _f(hy + 11), _f(hy + 10), ol))
            g.append('<path d="M-3,%s Q0,%s 3,%s" fill="none" stroke="%s" stroke-width="1.4" opacity="0.5"/>' % (_f(hy - 9), _f(hy - 11), _f(hy - 9), sheen))
        else:
            g.append(crest)
            g.append('<path d="M0,%s L0,%s" stroke="%s" stroke-width="1" opacity="0.6"/>' % (_f(hy - 10), _f(hy + 10), sheen))
    out.extend(g)
    return '<g>%s</g>' % ''.join(out)


def anchors(spec, view):
    if isinstance(spec, dict) and spec.get('body_form') == 'serpent':
        return _serpent_anchors(spec, view)
    try:
        c = Ctx(spec, view, 'a')
        return _anchor_dict(c)
    except Exception as e:
        sys.stderr.write('figure.anchors fallback: %r\n' % (e,))
        h = num((spec or {}).get('height_cm') if isinstance(spec, dict) else None, 172)
        H = h / 7.5
        return {'head_center': (0.0, -h + H * 0.5), 'head_r': H * 0.5, 'neck': (0.0, -h + H * 1.2),
                'shoulder_l': (H, -h + H * 1.5), 'shoulder_r': (-H, -h + H * 1.5), 'hand_l': (H * 1.1, -h + H * 4.4),
                'hand_r': (-H * 1.1, -h + H * 4.4), 'hand_l_angle': 0.0, 'hand_r_angle': 0.0, 'hip': (0.0, -h + H * 3.7), 'height': h,
                'hand_l_kind': 'relaxed', 'hand_r_kind': 'relaxed', 'hand_l_front': True, 'hand_r_front': True}


def _helpers(c, anc):
    """Optional helper modules from the other workers. Returns dict of (behind, front) svg strings."""
    res = {'hg': None, 'sp': None}
    hc = anc['head_center']
    hr = anc['head_r']
    if c.hg_type != 'none':
        try:
            import importlib
            import os
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            mod = importlib.import_module('headgear')
            hg = dict(c.hg)
            hg['type'] = c.hg_type
            r = mod.headgear(hg, c.view, hc, hr, c.uid + 'h')
            if isinstance(r, (tuple, list)) and len(r) == 2:
                res['hg'] = (str(r[0] or ''), str(r[1] or ''))
        except Exception as e:
            sys.stderr.write('figure.py: headgear helper unavailable (%r), using fallback\n' % (e,))
    if c.extras:
        try:
            import importlib
            import os
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            mod = importlib.import_module('special')
            r = mod.special_layers(c.spec, c.view, anc, c.uid + 's')
            if isinstance(r, (tuple, list)) and len(r) == 2:
                res['sp'] = (str(r[0] or ''), str(r[1] or ''))
        except Exception as e:
            sys.stderr.write('figure.py: special helper unavailable (%r), using fallback\n' % (e,))
    return res


def render_figure(spec, view, uid="f"):
    if isinstance(spec, dict) and spec.get('body_form') == 'serpent':
        return _serpent(spec, view, uid)
    try:
        return _render(spec, view, uid)
    except Exception as e:
        sys.stderr.write('figure.render_figure fallback: %r\n' % (e,))
        h = num((spec or {}).get('height_cm') if isinstance(spec, dict) else None, 172)
        H = h / 7.5
        return ('<g><ellipse cx="0" cy="%s" rx="%s" ry="%s" fill="#B07A52"/><rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="#B07A52"/></g>'
                % (_f(-h + H / 2), _f(H * 0.36), _f(H / 2), _f(-H * 0.8), _f(-h + H * 1.1), _f(H * 1.6), _f(h - H * 1.1), _f(H * 0.3)))


def _render(spec, view, uid):
    c = Ctx(spec, view, uid)
    v = c.view
    anc = _anchor_dict(c)
    helpers = _helpers(c, anc)
    gr, gl = _arm_geom(c, 'r'), _arm_geom(c, 'l')
    covered = _covered(c)
    out = []
    out.append(_try(_shadow, c))
    # ---- behind layers
    if helpers['sp']:
        out.append(helpers['sp'][0])
    else:
        out.append(_try(_special_fallback, c, 'behind'))
    if helpers['hg']:
        out.append(helpers['hg'][0])
    else:
        out.append(_try(_headgear_fallback, c, 'behind'))
    if v != 'back':
        out.append(_try(_hair_back, c))
    out.append(_try(_uttariya, c, 'behind'))
    # arms that are behind the body
    arms_after = []
    for side, g in (('l', gl), ('r', gr)):
        if g.get('behind'):
            dark = v == 'side'
            out.append(_try(_arm_upper, c, side, g, dark))
            out.append(_try(_pauldrons, c, side, g))
            out.append(_try(_arm_lower, c, side, g, dark))
        else:
            arms_after.append((side, g))
    # ---- body
    out.append(_try(_legs, c))
    out.append(_try(_neck, c))
    out.append(_try(_torso, c))
    out.append(_try(_lower, c))
    out.append(_try(_upper, c))
    out.append(_try(_girdle, c))
    out.append(_try(_jewel_torso, c))
    # upper arms (order: far side first)
    order = arms_after
    if v == 'front':
        order = sorted(arms_after, key=lambda sg: 0 if sg[0] == 'l' else 1)
    for side, g in order:
        out.append(_try(_arm_upper, c, side, g))
        out.append(_try(_pauldrons, c, side, g))
    out.append(_try(_uttariya, c, 'front'))
    # forearms & hands on top (right hand on top for folded hands)
    lo = sorted(order, key=lambda sg: 0 if sg[0] == 'l' else 1)
    for side, g in lo:
        out.append(_try(_arm_lower, c, side, g))
    # ---- head
    if v == 'back':
        out.append(_try(_ears, c))
        out.append(c.shape(_head_d(c), c.skin, 'head'))
        out.append(_try(_hair_front, c, covered))
        out.append(_try(_beard, c))
    else:
        out.append(_try(_ears, c))
        out.append(c.shape(_head_d(c), c.skin, 'head'))
        out.append(_try(_face, c))
        out.append(_try(_mark, c))
        out.append(_try(_beard, c))
        out.append(_try(_hair_front, c, covered))
        out.append(_try(_earrings, c))
    out.append(_try(_uttariya, c, 'head'))
    if helpers['hg']:
        out.append(helpers['hg'][1])
    else:
        out.append(_try(_headgear_fallback, c, 'front'))
    if helpers['sp']:
        out.append(helpers['sp'][1])
    else:
        out.append(_try(_special_fallback, c, 'front'))
    body = ''.join(out)
    return '<g class="figure" data-view="%s"><defs>%s</defs>%s</g>' % (v, ''.join(c.defs), body)
