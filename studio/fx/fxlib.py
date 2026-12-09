#!/usr/bin/env python3
"""Teaser FX library: hand-drawn-style 2D energy effects, free, no model call.

Every effect is a function  effect(canvas, t, **params)  that draws one frame of the effect into a Layer. A Layer holds
two premultiplied RGBA images:

  ink    flat, hard-edged shapes (the drawn line and fill), composited with "over"
  light  the glow that the energy throws, composited with "add" (screen-like), so it lights the plate

Rules from studio/bible.md that the library follows:
  - energy is drawn in 2D, on twos: shapes re-draw ("boil") every 2 frames, motion still moves on ones
  - two-colour astra glow: Karna sun-gold core #FFF1C2 with orange rim #FF8A1E; Arjuna white core #F2FAFF with
    lightning-blue rim #3FA9FF; glow only on energy, sun and fire
  - every impact gets 1 to 3 flat-colour frames (impact_card)

Resolution independent: positions are in 0..1 of the frame (x right, y down); sizes are in fractions of frame height.
Times are in frames at 24 fps. Usage as a library:

  from fxlib import Layer, arrow_streak, KARNA
  lay = Layer(w, h); arrow_streak(lay, t, p0=(0.1, 0.5), p1=(0.9, 0.4), dur=12, astra=KARNA)
  out = lay.over(plate)            # plate: float32 HxWx3, 0..1

See studio/fx/README.md for every effect and its parameters; studio/fx/fx_reel.py renders the test reel and shot A01.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FPS = 24
SS = 2                                     # supersampling for clean drawn edges


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


# astra palettes from the bible: core, rim, plus the flat impact-card colours (ink, paper, energy)
KARNA = {"core": hexc("#FFF1C2"), "rim": hexc("#FF8A1E"), "ink": hexc("#140C06"), "paper": hexc("#FFF6E0"), "energy": hexc("#FF8A1E")}
ARJUNA = {"core": hexc("#F2FAFF"), "rim": hexc("#3FA9FF"), "ink": hexc("#060A14"), "paper": hexc("#F2FAFF"), "energy": hexc("#3FA9FF")}
DUST = {"light": hexc("#C9A27A"), "mid": hexc("#8A6A4A"), "dark": hexc("#4A3626")}


def boil(t, hold=2):
    """the drawing index: changes every `hold` frames, so shapes re-draw on twos"""
    return int(t) // hold


def ease_out(u):
    u = min(max(u, 0.0), 1.0)
    return 1 - (1 - u) ** 3


def ease_in(u):
    u = min(max(u, 0.0), 1.0)
    return u ** 2


class Layer:
    """one frame of FX. Draw shapes with the helpers; read back with over() or rgba()."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.ink = np.zeros((h, w, 4), np.float32)      # premultiplied
        self.light = np.zeros((h, w, 3), np.float32)

    # ---- coordinate helpers
    def px(self, p):
        return (p[0] * self.w, p[1] * self.h)

    def size(self, s):
        return s * self.h

    # ---- drawing: each call draws a mask with PIL at SS x, then adds it in one colour
    def _mask(self, draw_fn):
        m = Image.new("L", (self.w * SS, self.h * SS))
        draw_fn(ImageDraw.Draw(m), SS)
        return np.asarray(m.resize((self.w, self.h), Image.LANCZOS), np.float32) / 255

    def paint(self, draw_fn, color, alpha=1.0):
        """flat ink shape, composited over what the layer already holds"""
        m = self._mask(draw_fn)[..., None] * alpha
        c = np.concatenate([np.asarray(color, np.float32), [1.0]])
        self.ink = c * m + self.ink * (1 - m)
        return m[..., 0]

    def glow(self, mask, color, radius, strength=1.0):
        """add light from a mask: blurred by radius (fraction of frame height)"""
        r = max(0.5, radius * self.h)
        small = max(1, int(r / 6))
        im = Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8))
        im = im.resize((max(1, self.w // small), max(1, self.h // small)), Image.BILINEAR)
        im = im.filter(ImageFilter.GaussianBlur(r / small)).resize((self.w, self.h), Image.BILINEAR)
        self.light += np.asarray(im, np.float32)[..., None] / 255 * np.asarray(color, np.float32) * strength

    def astra_glow(self, mask, astra, scale=1.0, strength=1.0):
        """two-colour glow: tight core, wide rim (bible rule)"""
        self.glow(mask, astra["core"], 0.006 * scale, 0.9 * strength)
        self.glow(mask, astra["rim"], 0.03 * scale, 1.3 * strength)
        self.glow(mask, astra["rim"], 0.09 * scale, 0.6 * strength)

    # ---- output
    def over(self, plate):
        """composite onto a float32 HxWx3 plate in 0..1"""
        a = self.ink[..., 3:4]
        out = plate * (1 - a) + self.ink[..., :3]
        return np.clip(out + self.light * (1 - 0.5 * a), 0, 1)

    def rgba(self):
        """straight-alpha RGBA uint8 for a PNG sequence (light folded in as extra alpha)"""
        lum = np.clip(self.light.max(-1, keepdims=True), 0, 1)
        a = np.clip(self.ink[..., 3:4] + lum * (1 - self.ink[..., 3:4]), 0, 1)
        rgb = np.clip(self.ink[..., :3] + self.light, 0, None) / np.maximum(a, 1e-4)
        return (np.concatenate([np.clip(rgb, 0, 1), a], -1) * 255 + 0.5).astype(np.uint8)


# ============================================================================ effects

def _jag(rnd, p0, p1, depth, spread):
    """midpoint-displacement polyline between p0 and p1 (pixel coords)"""
    pts = [p0, p1]
    for _ in range(depth):
        nxt = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            off = rnd.uniform(-1, 1) * spread * L
            nxt += [((a[0] + b[0]) / 2 - dy / L * off, (a[1] + b[1]) / 2 + dx / L * off), b]
        pts = nxt
        spread *= 0.55
    return pts


def lightning(lay, t, p0, p1, astra=ARJUNA, width=0.006, branches=3, seed=0, intensity=1.0):
    """a jagged bolt from p0 to p1 with side branches; re-drawn on twos, flickers.
    width: core stroke width (fraction of height). intensity 0..1 fades it."""
    if intensity <= 0:
        return
    k = boil(t)
    rnd = random.Random(seed * 1000 + k)
    A, B = lay.px(p0), lay.px(p1)
    main = _jag(rnd, A, B, 6, 0.22)
    paths = [(main, 1.0)]
    for _ in range(branches):
        i = rnd.randrange(len(main) // 5, max(len(main) // 5 + 1, len(main) * 4 // 5))
        a = main[i]
        L = math.hypot(B[0] - A[0], B[1] - A[1]) * rnd.uniform(0.15, 0.35)
        ang = math.atan2(B[1] - A[1], B[0] - A[0]) + rnd.choice((-1, 1)) * rnd.uniform(0.4, 1.0)
        paths.append((_jag(rnd, a, (a[0] + math.cos(ang) * L, a[1] + math.sin(ang) * L), 4, 0.3), 0.5))
    flick = intensity * (0.75 + 0.25 * rnd.random())
    wpx = lay.size(width)

    def rim(d, s):
        for pts, wf in paths:
            d.line([(x * s, y * s) for x, y in pts], fill=255, width=max(1, int(wpx * 2.6 * wf * s)), joint="curve")

    def core(d, s):
        for pts, wf in paths:
            d.line([(x * s, y * s) for x, y in pts], fill=255, width=max(1, int(wpx * wf * s)), joint="curve")

    m = lay.paint(rim, astra["rim"], alpha=flick)
    m2 = lay.paint(core, astra["core"], alpha=flick)
    lay.astra_glow(np.maximum(m * 0.6, m2), astra, scale=1.0, strength=flick)


def lightning_wrap(lay, t, center, radius, astra=ARJUNA, n=4, seed=0, intensity=1.0):
    """short crawling arcs around a point (an arrowhead, a bow grip): 'static crawls up the bow'"""
    k = boil(t)
    rnd = random.Random(seed * 7919 + k)
    cx, cy = center
    for i in range(n):
        a0 = rnd.uniform(0, 2 * math.pi)
        a1 = a0 + rnd.uniform(0.8, 2.0)
        r0, r1 = radius * rnd.uniform(0.5, 1.1), radius * rnd.uniform(0.5, 1.1)
        p0 = (cx + math.cos(a0) * r0 * lay.h / lay.w, cy + math.sin(a0) * r0)
        p1 = (cx + math.cos(a1) * r1 * lay.h / lay.w, cy + math.sin(a1) * r1)
        lightning(lay, t, p0, p1, astra, width=0.0025, branches=0, seed=seed * 31 + i, intensity=intensity)


def _flame_poly(rnd, cx, cy, r, n, direction, length):
    """one flame tongue silhouette: a teardrop pulled toward direction, edge wobbling"""
    pts = []
    dx, dy = math.cos(direction), math.sin(direction)
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = math.cos(a), math.sin(a)
        along = x * dx + y * dy
        stretch = 1 + max(0.0, along) ** 2.2 * length
        wob = 1 + rnd.uniform(-0.18, 0.18)
        pts.append((cx + x * r * stretch * wob, cy + y * r * stretch * wob))
    return pts


def sun_fire(lay, t, center, radius=0.05, astra=KARNA, direction=-math.pi / 2, length=2.2, tongues=7, seed=0,
             intensity=1.0, embers=True):
    """gold sun-fire around a point (Karna's arrowhead, the sun-face on his cuirass). direction: where the flames
    stream (radians, 0 = screen right, -pi/2 = up). Drawn as three nested flat tongues, rim / mid / core."""
    if intensity <= 0:
        return
    k = boil(t)
    rnd = random.Random(seed * 104729 + k)
    cx, cy = lay.px(center)
    R = lay.size(radius)
    shapes = []
    for i in range(tongues):
        a = direction + rnd.uniform(-0.9, 0.9)
        off = R * rnd.uniform(0.0, 0.45)
        shapes.append((cx + math.cos(a + math.pi) * off * 0.3, cy + math.sin(a + math.pi) * off * 0.3,
                       R * rnd.uniform(0.45, 0.8), a, length * rnd.uniform(0.6, 1.3)))
    mid = (astra["rim"] + astra["core"]) / 2

    def layer_fn(scale, lenf):
        def fn(d, s):
            for x, y, r, a, L in shapes:
                d.polygon([(px * s, py * s) for px, py in _flame_poly(random.Random(int(x + y) + k), x, y, r * scale, 28, a, L * lenf)], fill=255)
        return fn

    m1 = lay.paint(layer_fn(1.0, 1.0), astra["rim"], alpha=intensity)
    lay.paint(layer_fn(0.72, 0.8), mid, alpha=intensity)
    m3 = lay.paint(layer_fn(0.45, 0.6), astra["core"], alpha=intensity)
    lay.astra_glow(np.maximum(m1 * 0.5, m3), astra, scale=1.4, strength=intensity)
    if embers:
        _embers(lay, t, center, radius * 3, direction, astra, seed, intensity)


def _embers(lay, t, center, spread, direction, astra, seed, intensity):
    rnd = random.Random(seed * 17)
    cx, cy = lay.px(center)
    S = lay.size(spread)
    dots = []
    for i in range(26):
        life = rnd.uniform(10, 30)
        born = rnd.uniform(-30, 30)
        age = (t - born) % life
        u = age / life
        a = direction + rnd.uniform(-0.7, 0.7)
        dist = S * u * rnd.uniform(0.6, 1.2)
        x = cx + math.cos(a) * dist + math.sin(t * 0.3 + i) * S * 0.04
        y = cy + math.sin(a) * dist
        dots.append((x, y, max(1.0, lay.h * 0.004 * (1 - u)), 1 - u))

    def fn(d, s):
        for x, y, r, f in dots:
            if f > 0.15:
                d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=int(255 * f))

    m = lay.paint(fn, astra["core"], alpha=intensity)
    lay.glow(m, astra["rim"], 0.012, 1.5 * intensity)


def arrow_streak(lay, t, p0, p1, dur, astra=KARNA, start=0, trail=0.35, width=0.004, head=True, seed=0,
                 hairlines=4):
    """an arrow flying p0 -> p1 over dur frames starting at frame `start`: a tapered light trail behind the head,
    plus thin parallel speed hairlines that re-draw on twos. trail: trail length as a fraction of the path."""
    u = (t - start) / max(dur, 1)
    if u < 0 or u > 1 + trail:
        return
    A, B = np.array(lay.px(p0)), np.array(lay.px(p1))
    hu = min(u, 1.0)
    tu = max(0.0, u - trail)
    H, T = A + (B - A) * hu, A + (B - A) * tu
    if np.allclose(H, T):
        return
    d = (H - T) / (np.linalg.norm(H - T) + 1e-6)
    n = np.array([-d[1], d[0]])
    wpx = lay.size(width)
    rnd = random.Random(seed * 13 + boil(t))

    def trail_fn(scale):
        def fn(dr, s):
            pts = [H + n * wpx * scale, H - n * wpx * scale, T]
            dr.polygon([(x * s, y * s) for x, y in pts], fill=255)
        return fn

    m = lay.paint(trail_fn(2.2), astra["rim"])
    m2 = lay.paint(trail_fn(0.9), astra["core"])
    if head:
        L = wpx * 7

        def head_fn(dr, s):
            tip = H + d * L * 0.6
            pts = [tip, H - d * L * 0.4 + n * wpx * 1.8, H - d * L * 0.15, H - d * L * 0.4 - n * wpx * 1.8]
            dr.polygon([(x * s, y * s) for x, y in pts], fill=255)
            sh0, sh1 = H - d * L * 0.15, H - d * L * 5
            dr.line([tuple(sh0 * s), tuple(sh1 * s)], fill=255, width=max(1, int(wpx * 0.7 * s)))

        lay.paint(head_fn, astra["ink"])

    def hair_fn(dr, s):
        for i in range(hairlines):
            off = rnd.uniform(-1, 1) * wpx * 9
            a0, a1 = rnd.uniform(0.05, 0.5), rnd.uniform(0.6, 1.0)
            q0, q1 = T + (H - T) * a0 + n * off, T + (H - T) * a1 + n * off
            dr.line([tuple(q0 * s), tuple(q1 * s)], fill=200, width=max(1, int(s * 1.2)))

    mh = lay.paint(hair_fn, astra["core"], alpha=0.7)
    lay.astra_glow(np.maximum(m * 0.5, np.maximum(m2, mh * 0.4)), astra, scale=0.7)


def shockwave(lay, t, center, start=0, dur=10, radius=0.6, astra=KARNA, squash=0.55, spikes=14, seed=0):
    """an expanding ring from an impact: a thick drawn ring that thins as it grows, a thin ink ring just inside it,
    and radial spikes in the first frames. squash < 1 flattens it into a ground ring."""
    u = (t - start) / max(dur, 1)
    if u < 0 or u > 1:
        return
    cx, cy = lay.px(center)
    R = lay.size(radius) * ease_out(u)
    th = lay.size(0.035) * (1 - u) ** 1.2 + 1
    rnd = random.Random(seed * 3 + boil(t))

    def ring(scale_r, width):
        def fn(d, s):
            rx, ry = R * scale_r, R * scale_r * squash
            # broken ring: several arcs with small gaps, drawn on twos
            a = rnd.uniform(0, 30)
            while a < 360:
                span = rnd.uniform(40, 110)
                d.arc([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], a, a + span, fill=255, width=max(1, int(width * s)))
                a += span + rnd.uniform(3, 12)
        return fn

    m = lay.paint(ring(1.0, th), astra["core"], alpha=1 - u ** 2)
    lay.paint(ring(0.9, max(1.0, th * 0.25)), astra["ink"], alpha=(1 - u) * 0.7)
    lay.astra_glow(m, astra, scale=1.2, strength=(1 - u))
    if u < 0.35:
        def sp(d, s):
            for i in range(spikes):
                a = 2 * math.pi * i / spikes + rnd.uniform(-0.1, 0.1)
                r0, r1 = R * 0.3, R * rnd.uniform(0.9, 1.4)
                w = lay.size(0.006) * (1 - u / 0.35)
                x0, y0 = cx + math.cos(a) * r0, cy + math.sin(a) * r0 * squash
                x1, y1 = cx + math.cos(a) * r1, cy + math.sin(a) * r1 * squash
                nx, ny = -math.sin(a) * w, math.cos(a) * w * squash
                d.polygon([((x0 + nx) * s, (y0 + ny) * s), ((x0 - nx) * s, (y0 - ny) * s), (x1 * s, y1 * s)], fill=255)
        ms = lay.paint(sp, astra["core"], alpha=1 - u / 0.35)
        lay.astra_glow(ms, astra, scale=0.8, strength=1 - u / 0.35)


def dust_burst(lay, t, center, start=0, dur=30, size=0.25, puffs=14, direction=-math.pi / 2, seed=0, ground=True):
    """cel-shaded dust: puffs that billow out along the ground (or up, by direction), each in three flat tones (lit
    top, mid, dark underside), boiling on twos and thinning out. No glow: dust is not energy."""
    u = (t - start) / max(dur, 1)
    if u < 0 or u > 1:
        return
    rnd0 = random.Random(seed)
    cx, cy = lay.px(center)
    S = lay.size(size)
    k = boil(t)
    puffs_data = []
    for i in range(puffs):
        if ground:
            a = rnd0.choice((0, math.pi)) + rnd0.uniform(-0.5, 0.5)
            a = a if math.sin(a) <= 0 else -a
        else:
            a = direction + rnd0.uniform(-0.8, 0.8)
        speed = rnd0.uniform(0.4, 1.0)
        r0 = rnd0.uniform(0.15, 0.3)
        dist = S * speed * ease_out(u)
        x = cx + math.cos(a) * dist * (1.6 if ground else 1.0)
        y = cy + math.sin(a) * dist * (0.35 if ground else 1.0) - S * 0.25 * ease_out(u) * rnd0.uniform(0.2, 1)
        r = S * r0 * (0.5 + ease_out(u) * 0.9)
        puffs_data.append((x, y, r, i))
    fade = 1 - ease_in(max(0.0, (u - 0.45) / 0.55))

    def blob(dx, dy, scale):
        def fn(d, s):
            for x, y, r, i in puffs_data:
                rnd = random.Random(i * 101 + k)
                rr = r * scale
                for j in range(5):
                    ox, oy = rnd.uniform(-0.5, 0.5) * rr, rnd.uniform(-0.4, 0.3) * rr
                    q = rr * rnd.uniform(0.55, 0.8)
                    d.ellipse([(x + ox + dx * rr - q) * s, (y + oy + dy * rr - q) * s, (x + ox + dx * rr + q) * s, (y + oy + dy * rr + q) * s], fill=255)
        return fn

    lay.paint(blob(0, 0, 1.0), DUST["dark"], alpha=0.85 * fade)
    lay.paint(blob(-0.08, -0.12, 0.85), DUST["mid"], alpha=0.9 * fade)
    lay.paint(blob(-0.15, -0.25, 0.55), DUST["light"], alpha=0.9 * fade)


def sacred_ring(lay, t, center, radius=0.22, astra=KARNA, petals=12, start=0, dur=24, spin=0.4, seed=0, intensity=1.0):
    """a halo / yantra ring behind a hero at an astra moment: two circles, a petal band, an inscribed pair of
    triangles; opens in the first third of dur, holds, rotates slowly (spin: turns per second)."""
    u = (t - start) / max(dur, 1)
    if u < 0:
        return
    grow = ease_out(min(1.0, u * 3))
    if grow <= 0:
        return
    cx, cy = lay.px(center)
    R = lay.size(radius) * grow
    rot = spin * 2 * math.pi * (t - start) / FPS
    w = max(1.0, lay.size(0.004))

    def fn(d, s):
        for rr in (R, R * 0.86):
            d.ellipse([(cx - rr) * s, (cy - rr) * s, (cx + rr) * s, (cy + rr) * s], outline=255, width=max(1, int(w * s)))
        for i in range(petals):
            a = rot + 2 * math.pi * i / petals
            b = 2 * math.pi / petals * 0.5
            p0 = (cx + math.cos(a - b) * R * 0.86, cy + math.sin(a - b) * R * 0.86)
            p1 = (cx + math.cos(a) * R * 1.12, cy + math.sin(a) * R * 1.12)
            p2 = (cx + math.cos(a + b) * R * 0.86, cy + math.sin(a + b) * R * 0.86)
            d.line([(p0[0] * s, p0[1] * s), (p1[0] * s, p1[1] * s), (p2[0] * s, p2[1] * s)], fill=255, width=max(1, int(w * s)))
        for off in (0, math.pi):
            tri = [(cx + math.cos(-rot * 0.5 + off + math.pi / 2 + 2 * math.pi * j / 3) * R * 0.78,
                    cy + math.sin(-rot * 0.5 + off + math.pi / 2 + 2 * math.pi * j / 3) * R * 0.78) for j in range(3)]
            d.polygon([(x * s, y * s) for x, y in tri], outline=255, width=max(1, int(w * 0.7 * s)))

    m = lay.paint(fn, astra["core"], alpha=intensity * grow)
    lay.astra_glow(m, astra, scale=0.9, strength=intensity * grow)


def impact_card(plate, k, astra=KARNA, invert=False):
    """a flat-colour impact frame built from the plate's own shapes: paper / energy / ink in three value bands.
    k picks the variant for the 1 to 3 card frames (0: paper ground, 1: inverted, 2: energy ground)."""
    g = plate @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    out = np.empty_like(plate)
    order = [("paper", "energy", "ink"), ("energy", "ink", "paper"), ("energy", "paper", "ink")][k % 3]
    if invert:
        order = order[::-1]
    out[...] = astra[order[0]]
    out[g < 0.55] = astra[order[1]]
    out[g < 0.28] = astra[order[2]]
    return out


def flash(plate, strength, astra=KARNA):
    """white-gold (or white-blue) flash that dies off after an impact"""
    return np.clip(plate + astra["core"] * strength * 0.6, 0, 1)
