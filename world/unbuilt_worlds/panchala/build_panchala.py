"""Panchala blockout: Kampilya, Drupada's capital, and Draupadi's swayamvara amphitheatre (headless bpy).

    python3 build_panchala.py <out_dir> [--samples N] [--pct P] [--only wide,under_fish,city] [--no-render] [--blend]
    blender -b --factory-startup -P build_panchala.py -- <out_dir> [same options]

The amphitheatre follows the Adi Parva description: raised on a level plain north-east of the capital,
enclosed by high walls and a moat with arched doorways, ringed by tiered platforms, shaded by canopies of
many colours, garlanded, surrounded by spotless white mansions with golden lattice windows. In the court:
a pool, the tall pole with the revolving wheel ("machine") and the fish mark above it, and the bow on its stand.

Shared helpers come from ../mathura/mlib.py (which reuses world/cities/worldlib.py read-only).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mathura"))
import mlib  # noqa: E402
from mlib import (BARK, BRONZE, EARTH, ENAMEL, FOLIAGE, GOLD, GRASS, GROUND, KADAMBA, MARBLE, MARI, PLASTER, POOL,  # noqa: E402,F401
                  REED, RED, SAND, SAFF, SBLUE, SGREEN, SHADOW, SPINK, SRED, SSAFF, SWHITE, TERRA, THATCH, WATER, WOOD,
                  Kit, WB, arch_void, barrel, chhatri, ellip, flag, garland, kadamba, pyramid, reeds, revolve, tree)
import build_mathura as bm  # noqa: E402  (tree / house / palm / temple kit functions)

# ---------------------------------------------------------------- site
COURT = 110.0          # open court, side length
TIERS, RISE, RUN = 8, 0.8, 1.6
D = TIERS * RUN        # stand depth
GAL = 6.0              # roofed royal gallery depth on top of the stands
HALF = COURT / 2
GAP = 8.0              # half-width of the central gap in each side (gates / Drupada's pavilion)
OUTER = HALF + D + GAL  # outer face of the galleries
WALL = OUTER + 14.0     # enclosure wall line
MOAT = WALL + 10.0      # moat centre line
POLE_H = 26.0
CITY = (-500.0, -480.0)  # Drupada's palace at the centre of Kampilya (the city lies south-west of the swayamvara grounds)
CITY_HALF = 290.0        # half-size of Kampilya's walled square
RIVER_Y0, RIVER_Y1 = 560.0, 800.0   # the Ganga, north of the plain


def ground(x, y):
    h = 0.0
    if RIVER_Y0 - 40 < y < RIVER_Y1 + 40:
        t = min(y - (RIVER_Y0 - 40), (RIVER_Y1 + 40) - y)
        h = -min(3.0, t * 0.12)
    elif y > RIVER_Y1 + 40:
        h = min(140.0, (y - RIVER_Y1 - 200) * 0.06) if y > RIVER_Y1 + 200 else 0.0
    rr = math.hypot(x - CITY[0], y - CITY[1])
    if rr > 1700:                     # low blue hills ringing the plain (far haze layers)
        h += min(160.0, (rr - 1700) * 0.07) * (0.7 + 0.3 * mlib.noise2(x * 0.4, y * 0.4, 9))
    if y < -1400 or x < -1600 or x > 1600:
        h += 0.0
    if math.hypot(x, y) < 20:
        return -1.3                   # ground falls away under the mirror pool basin
    flat = max(0.0, min(1.0, (max(abs(x), abs(y)) - (MOAT + 12.0)) / 40.0))   # amphitheatre precinct is levelled
    return h + 0.12 * flat * mlib.noise2(x * 2, y * 2, 4) - 0.08 * (1 - flat)


def quad(k, p0, p1, p2, p3, m):
    vs = [k.bm.verts.new(p) for p in (p0, p1, p2, p3)]
    k.bm.faces.new(vs).material_index = m


# ---------------------------------------------------------------- kit
def k_land():
    k = Kit()
    k.terrain(10000, 220, ground, GRASS)
    return k


def k_water():
    k = Kit()
    k.plane((0, 0, -0.6), 9000, 9000, WATER)
    k.open_surface = True
    return k


def k_court():
    """Paved court: sandstone field with a marble inlay grid and rosettes, an opening for the pool ringed in marble and gold, four axial paths."""
    k = Kit()
    E, Hh = COURT / 2 + 1, 12.2          # slab half-size; square opening for the pool (rings cover its corners)
    for sx in (-1, 1):
        k.box((sx * (Hh + E) / 2, 0, -0.4), (E - Hh, 2 * E, 0.9), SAND)
        k.box((0, sx * (Hh + E) / 2, -0.4), (2 * Hh, E - Hh, 0.9), SAND)
    n = 10
    s = COURT / n
    RC = 17.4
    for i in range(n + 1):        # marble inlay grid on sandstone (an 11 m module), interrupted by the pool rings
        c = -HALF + i * s
        if abs(c) < RC:
            g = math.sqrt(RC * RC - c * c)
            for sg in (-1, 1):
                L = HALF - g
                k.box((c, sg * (g + L / 2), 0.07), (0.7, L, 0.04), MARBLE)
                k.box((sg * (g + L / 2), c, 0.07), (L, 0.7, 0.04), MARBLE)
        else:
            k.box((c, 0, 0.07), (0.7, COURT, 0.04), MARBLE)
            k.box((0, c, 0.07), (COURT, 0.7, 0.04), MARBLE)
    for i in range(n):
        for j in range(n):
            x, y = -HALF + (i + 0.5) * s, -HALF + (j + 0.5) * s
            if math.hypot(x, y) < 20:
                continue
            k.box((x, y, 0.075), (1.6, 1.6, 0.04), GOLD if (i + j) % 2 else MARBLE, math.pi / 4)   # rosette stones
    for a in range(4):
        rz = a * math.pi / 2
        c0, L0 = (17.4 + HALF) / 2, HALF - 17.4
        k.box((math.cos(rz) * c0, math.sin(rz) * c0, 0.08), (L0 if a % 2 == 0 else 4, 4 if a % 2 == 0 else L0, 0.05), SAND)
    revolve(k, [(12.0, 0.1), (16.5, 0.1)], (0, 0, 0), MARBLE, 64)
    revolve(k, [(16.5, 0.1), (17.3, 0.1)], (0, 0, 0), GOLD, 64)
    return k


def k_pool():
    """Mirror pool: two marble steps down to still water, gold coping, lotus pedestal for the pole."""
    k = Kit()
    R = 9.0
    revolve(k, [(R + 3.0, 0.11), (R + 3.0, 0.5), (R + 1.6, 0.5), (R + 1.6, 0.15), (R + 0.8, 0.15), (R + 0.8, -0.2),
                (R, -0.2), (R, -0.75)], (0, 0, 0), MARBLE, 64)
    revolve(k, [(R + 3.0, 0.5), (R + 3.05, 0.55), (R + 1.55, 0.55), (R + 1.6, 0.5)], (0, 0, 0), GOLD, 64)
    revolve(k, [(0.0, -0.45), (R + 0.05, -0.45)], (0, 0, 0), POOL, 64)
    # lotus pedestal for the pole (petals as flattened ellipsoids)
    k.lathe([(1.5, -0.6), (1.7, -0.2), (1.3, 0.15), (0.7, 0.35), (0.6, 0.6)], (0, 0, 0), MARBLE, 24)
    for i in range(12):
        a = 2 * math.pi * i / 12
        ellip(k, (math.cos(a) * 1.55, math.sin(a) * 1.55, -0.25), (0.75, 0.35, 0.18), SPINK, 1, a)
    for i in range(10):
        a = 2 * math.pi * (i + 0.3) / 10
        rr = 5.5 + 1.5 * math.sin(i * 1.7)
        ellip(k, (math.cos(a) * rr, math.sin(a) * rr, -0.43), (0.55, 0.55, 0.03), FOLIAGE, 1)   # lotus pads
        if i % 3 == 0:
            ellip(k, (math.cos(a) * rr + 0.2, math.sin(a) * rr, -0.3), (0.16, 0.16, 0.14), SPINK, 1)
    return k


def k_pole():
    """The tall mast of the machine: banded shaft with gold rings, rising from the lotus pedestal."""
    k = Kit()
    k.lathe([(0.42, 0), (0.36, 2.0), (0.3, POLE_H * 0.5), (0.22, POLE_H - 0.5), (0.2, POLE_H)], (0, 0, 0.5), RED, 16)
    for z in (1.0, 2.2, 6.0, 10.0, 14.0, 18.0, 22.0, POLE_H - 0.6):
        r = 0.44 - 0.009 * z
        revolve(k, [(r, z - 0.18), (r + 0.06, z - 0.1), (r + 0.06, z + 0.1), (r, z + 0.18)], (0, 0, 0.5), GOLD, 16)
    # spiral garland down the upper shaft
    for i in range(60):
        t = i / 60
        z = 6 + t * (POLE_H - 8)
        a = t * 2 * math.pi * 6
        r = 0.42 - 0.009 * z
        ellip(k, (math.cos(a) * r, math.sin(a) * r, z), (0.1, 0.1, 0.12), MARI, 1)
    k.box((0, 0, POLE_H + 0.75), (0.5, 0.5, 0.5), GOLD)       # bearing block for the wheel
    return k


def k_wheel():
    """The revolving machine: a horizontal chakra with spokes and a gold rim (pivot at its hub)."""
    k = Kit()
    R = 2.6
    revolve(k, [(R - 0.18, -0.1), (R, -0.12), (R + 0.05, 0.0), (R, 0.12), (R - 0.18, 0.1)], (0, 0, 0), GOLD, 48)
    revolve(k, [(R - 0.22, -0.08), (R - 0.18, -0.1), (R - 0.18, 0.1), (R - 0.22, 0.08)], (0, 0, 0), GOLD, 48, close_ends=False)
    k.lathe([(0.35, -0.22), (0.42, 0.0), (0.35, 0.22)], (0, 0, 0), GOLD, 16)
    for i in range(12):
        a = 2 * math.pi * i / 12
        k.limb((math.cos(a) * 0.35, math.sin(a) * 0.35, 0), (math.cos(a) * (R - 0.15), math.sin(a) * (R - 0.15), 0), 0.05, 0.035, RED, 6)
        k.blob((math.cos(a) * (R + 0.18), math.sin(a) * (R + 0.18), 0), 0.1, GOLD, 1, 0.0)
    k.lathe([(0.12, 0.2), (0.06, 0.9), (0.14, 0.95), (0.03, 1.2)], (0, 0, 0), GOLD, 12)    # hub finial
    k.lathe([(0.1, 0.0), (0.07, 0.75), (0.16, 0.8), (0.12, 0.9)], (R, 0, 0.05), GOLD, 10)  # post for the fish on the rim (+X)
    return k


def k_fish():
    """The mark: a gilded fish with black-enamel scale bands and red fins; body along X, pivot under its belly."""
    k = Kit()
    ellip(k, (0, 0, 0.36), (0.66, 0.13, 0.27), GOLD, 2)
    ellip(k, (0.58, 0, 0.37), (0.17, 0.11, 0.17), GOLD, 2)
    for j, x in enumerate((-0.3, -0.05, 0.2, 0.42)):              # enamel scale bands
        f = 1 - (abs(x) / 0.7) ** 2
        ellip(k, (x, 0, 0.36), (0.035, 0.135 * f ** 0.5 + 0.004, 0.275 * f ** 0.5 + 0.004), ENAMEL, 1)
    for sy in (-1, 1):
        ellip(k, (0.68, sy * 0.085, 0.42), (0.045, 0.03, 0.045), ENAMEL, 1)
    # forked tail and fins in red lacquer
    for s in (-1, 1):
        k.box((-0.86, 0, 0.36 + s * 0.2), (0.42, 0.025, 0.3), RED, 0.0)
    k.box((-0.64, 0, 0.36), (0.2, 0.035, 0.2), GOLD)
    k.box((0.05, 0, 0.68), (0.6, 0.02, 0.18), RED)               # dorsal fin
    k.box((0.1, 0, 0.1), (0.3, 0.02, 0.1), RED)                 # belly fin
    k.box((0.0, 0, 0.05), (0.05, 0.05, 0.14), GOLD)              # mount
    return k


def k_bow_stand():
    """The great bow on its stand: marble dais with steps, a carved stand with forked uprights, the bow laid
    across, a quiver of arrows beside it."""
    k = Kit()
    k.box((0, 0, 0.35), (7.0, 4.6, 0.7), MARBLE)
    k.box((0, 0, 0.72), (7.2, 4.8, 0.05), GOLD)
    k.stairs(0, -2.3, 0, 3.0, 2, 0.35, 0.45, MARBLE, -1)
    k.box((0, 0.3, 1.05), (3.6, 0.9, 0.6), RED)               # carved stand base (lacquer)
    k.box((0, 0.3, 1.38), (3.8, 1.0, 0.06), GOLD)
    for sx in (-1, 1):
        x = sx * 1.4
        k.lathe([(0.12, 0), (0.08, 0.15), (0.06, 1.0), (0.1, 1.05)], (x, 0.3, 1.4), GOLD, 12)
        k.limb((x, 0.3, 2.45), (x - 0.12, 0.3, 2.75), 0.035, 0.02, GOLD, 6)
        k.limb((x, 0.3, 2.45), (x + 0.12, 0.3, 2.75), 0.035, 0.02, GOLD, 6)
    # the bow: recurved stave from many short limbs (2.6 m), laid horizontally in the forks
    pts = []
    L = 2.6
    for i in range(17):
        t = i / 16
        u = t * 2 - 1
        x = u * L / 2
        y = 0.3 - 0.32 * (1 - u * u) + 0.06 * (u ** 4) * 3
        pts.append((x, y, 2.6))
    for a, b in zip(pts, pts[1:]):
        k.limb(a, b, 0.045, 0.04, ENAMEL, 6)
    k.limb(pts[0], pts[-1], 0.008, 0.008, SWHITE, 4)          # string
    k.box((0, 0.0, 2.6), (0.18, 0.1, 0.12), GOLD)              # grip
    for e in (pts[0], pts[-1]):
        k.blob(e, 0.05, GOLD, 1, 0.0)
    # quiver with five arrows
    k.limb((2.6, 0.4, 0.72), (2.6, 0.4, 1.7), 0.14, 0.16, RED, 10)
    for j in range(5):
        a = 2 * math.pi * j / 5
        k.limb((2.6 + 0.06 * math.cos(a), 0.4 + 0.06 * math.sin(a), 1.2), (2.6 + 0.1 * math.cos(a), 0.4 + 0.1 * math.sin(a), 2.5), 0.012, 0.012, WOOD, 4)
        k.box((2.6 + 0.1 * math.cos(a), 0.4 + 0.1 * math.sin(a), 2.42), (0.02, 0.1, 0.16), SWHITE)
    return k


def k_garland_ring():
    """Sixteen posts round the pool with kalash tops, marigold garlands swagged between them, small flags."""
    k = Kit()
    n, R = 16, 13.4
    pts = []
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        x, y = math.cos(a) * R, math.sin(a) * R
        k.lathe([(0.25, 0), (0.18, 0.3), (0.12, 3.2), (0.2, 3.4)], (x, y, 0.5), MARBLE, 12)
        k.kalash(x, y, 3.9, 0.22, GOLD)
        pts.append((x, y, 3.7))
        if i % 2 == 0:
            flag(k, x, y, 4.4, 2.2, (SSAFF, SRED, SGREEN, SPINK)[(i // 2) % 4], GOLD, 0.6, a + math.pi / 2)
    for i in range(n):
        if i in (11, 12):      # leave the south opening (towards the bow stand) free of garlands
            continue
        garland(k, pts[i], pts[(i + 1) % n], 0.9, MARI, 18, 0.11, alt=SWHITE if i % 2 else SRED)
    return k


def k_gallery_half(length):
    """Half of one side of the stands: tiered platforms rising outward (+Y), a roofed royal gallery on top
    with pillars, a white back wall with golden lattice windows, a parapet with small chhatris and flags,
    and a striped canopy sloping over the tiers. Local X spans [0, length]; court edge at y=0."""
    k = Kit()
    x0, x1 = 0.0, length
    cx = (x0 + x1) / 2
    for t in range(TIERS):
        y0 = t * RUN
        k.box((cx, (y0 + D) / 2, (t + 1) * RISE / 2), (length, D - y0, (t + 1) * RISE), SAND if t % 2 else PLASTER)
        k.box((cx, y0 + 0.05, (t + 1) * RISE - 0.04), (length, 0.12, 0.08), GOLD if t == TIERS - 1 else SAND)
    # cushions / cloth runners on alternate tiers
    for t, cm in ((1, SRED), (3, SSAFF), (5, SRED), (7, SGREEN)):
        k.box((cx, t * RUN + 0.55, (t + 1) * RISE + 0.06), (length - 0.6, 0.9, 0.12), cm)
        k.box((cx, t * RUN + 0.08, (t + 1) * RISE - 0.15), (length - 0.6, 0.05, 0.4), cm)
    zt = TIERS * RISE
    # royal gallery
    k.box((cx, D + GAL / 2, zt / 2), (length, GAL, zt), PLASTER)
    k.box((cx, D + GAL / 2, zt + 0.1), (length, GAL, 0.2), MARBLE)
    gh = 5.0
    npil = max(2, int(length / 4.5))
    for i in range(npil + 1):
        x = x0 + 0.5 + i * (length - 1.0) / npil
        k.column(x, D + 0.6, zt + 0.2, gh - 2.6, 0.24, MARBLE, GOLD)
    k.box((cx, D + GAL - 0.4, zt + gh / 2), (length, 0.8, gh), PLASTER)
    k.box((cx, D + GAL / 2, zt + gh + 0.3), (length + 0.4, GAL + 0.8, 0.6), PLASTER)
    k.box((cx, D + 0.05, zt + gh - 0.1), (length + 0.4, 0.12, 0.25), GOLD)
    k.box((cx, D + 0.1, zt + gh - 0.6), (length, 0.06, 0.6), SRED)                    # valance
    # parapet, chhatris, flags on the gallery roof
    k.box((cx, D + 0.1, zt + gh + 1.0), (length + 0.4, 0.4, 0.8), PLASTER)
    k.box((cx, D + GAL + 0.3, zt + gh + 1.0), (length + 0.4, 0.4, 0.8), PLASTER)
    nch = max(1, int(length / 16))
    for i in range(nch):
        x = x0 + (i + 0.5) * length / nch
        chhatri(k, x, D + GAL / 2, zt + gh + 0.6, 0.85, MARBLE, GOLD, GOLD)
    nf = max(2, int(length / 7))
    for i in range(nf + 1):
        x = x0 + 0.3 + i * (length - 0.6) / nf
        flag(k, x, D + 0.1, zt + gh + 1.4, 4.0, (SSAFF, SRED, SGREEN, SBLUE, SPINK)[i % 5], WOOD, 0.9, math.pi / 2 + 0.4)
    # outer face: golden lattice windows on white
    for i in range(int(length / 3.0)):
        x = x0 + 1.5 + i * 3.0
        for z in (2.2, zt + 2.2):
            k.box((x, D + GAL + 0.02, z), (1.4, 0.1, 1.8), GOLD)
            k.box((x, D + GAL + 0.05, z), (1.0, 0.1, 1.4), SHADOW)
    # striped canopy over the tiers on light poles (the "canopy of various colours")
    cols = (SRED, SSAFF)      # shamiana silk: saffron and deep red bands under a gold valance
    stripe = 2.0
    ns = int(length / stripe)
    zf, zb = zt + 1.8, zt + gh + 0.05
    for i in range(ns):
        xa, xb = x0 + i * stripe, x0 + (i + 1) * stripe
        quad(k, (xa, 1.2, zf), (xb, 1.2, zf), (xb, D, zb), (xa, D, zb), cols[i % len(cols)])
    for i in range(0, ns + 1, 3):
        x = x0 + i * stripe
        k.box((x, 1.2, (RISE + zf) / 2), (0.14, 0.14, zf - RISE), WOOD)
        k.kalash(x, 1.2, zf, 0.12, GOLD)
    k.box((cx, 1.2, zf - 0.25), (length, 0.05, 0.5), SRED)                           # canopy valance
    for i in range(0, ns, 3):
        x = x0 + i * stripe
        garland(k, (x, 1.1, zf - 0.5), (x + 3 * stripe, 1.1, zf - 0.5), 0.7, MARI, 16, 0.09, alt=SWHITE)
    return k


def k_corner():
    """Corner tower of the stands: square white block, gallery storey, ribbed gold dome."""
    k = Kit()
    s = D + GAL
    h = TIERS * RISE + 5.0
    k.box((s / 2, s / 2, h / 2), (s, s, h), PLASTER)
    k.box((s / 2, s / 2, h + 0.3), (s + 0.6, s + 0.6, 0.6), MARBLE)
    k.box((s / 2, s / 2, h + 3.0), (s * 0.7, s * 0.7, 4.8), PLASTER)
    for a in range(4):
        for j in range(3):
            off = -s * 0.22 + j * s * 0.22
            rz = a * math.pi / 2
            c, sn = math.cos(rz), math.sin(rz)
            px, py = s / 2 + c * s * 0.351 - sn * off, s / 2 + sn * s * 0.351 + c * off
            k.box((px, py, h + 2.8), (0.12 if c else 1.2, 1.2 if c else 0.12, 2.4), GOLD, 0)
    k.box((s / 2, s / 2, h + 5.55), (s * 0.76, s * 0.76, 0.3), GOLD)
    k.dome(s / 2, s / 2, h + 5.7, s * 0.3, GOLD, 12)
    for dx in (0.12, 0.88):
        for dy in (0.12, 0.88):
            k.lathe([(0.5, 0), (0.4, 1.6), (0.05, 2.4)], (s * dx, s * dy, h + 0.6), MARBLE, 8)
    return k


def k_gate():
    """Arched gateway through the stands (E, S, W): twin piers, a deep arched passage, an upper pavilion
    with a barrel vault, gold finials and a garland across the arch."""
    k = Kit()
    w = GAP * 2
    h = TIERS * RISE + 5.0
    dpt = D + GAL
    for sx in (-1, 1):
        k.box((sx * (w / 2 - 1.4), dpt / 2, h / 2), (2.8, dpt, h), PLASTER)
    k.box((0, dpt / 2, h - 1.6), (w, dpt, 3.2), PLASTER)
    arch_void(k, (0, -0.05, 0), w - 5.6, h - 2.2, 0.3, "Y")
    arch_void(k, (0, dpt + 0.05, 0), w - 5.6, h - 2.2, 0.3, "Y")
    k.box((0, -0.12, h - 2.6), (w - 4.8, 0.2, 0.3), GOLD)
    k.box((0, dpt / 2, h + 0.3), (w + 1, dpt + 1, 0.6), MARBLE)
    k.box((0, dpt / 2, h + 2.8), (w * 0.8, dpt * 0.6, 4.4), PLASTER)
    barrel(k, (0, dpt / 2, h + 5.0), w * 0.82, dpt * 0.3, GOLD, "X", 20)
    for j in range(5):
        k.kalash(-w * 0.32 + j * w * 0.16, dpt / 2, h + 5.0 + dpt * 0.29, 0.4, GOLD)
    for sx in (-1, 1):
        for zz in (h + 1.6,):
            arch_void(k, (sx * w * 0.2, dpt * 0.2 - 0.05, zz), 1.6, 2.6, 0.2, "Y")
    garland(k, (-(w / 2 - 2.8), -0.4, h - 3.0), ((w / 2 - 2.8), -0.4, h - 3.0), 2.6, MARI, 30, 0.14, alt=SRED)
    k.box((0, dpt * 0.5, -0.05), (w - 5.6, dpt, 0.1), SAND)
    return k


def k_king_pavilion(variant):
    """Pavilion (mancha) for a visiting king at the court edge: plinth, steps, four pillars, a silk canopy
    (pyramidal, domed or barrel), a cushioned throne."""
    k = Kit()
    cm = (SRED, SSAFF, SGREEN, SBLUE, SPINK, SRED)[variant % 6]
    k.box((0, 0, 0.5), (5.6, 5.6, 1.0), MARBLE)
    k.box((0, 0, 1.02), (5.8, 5.8, 0.05), GOLD)
    k.stairs(0, -2.8, 0, 2.2, 3, 0.33, 0.4, MARBLE, -1)
    for dx in (-1, 1):
        for dy in (-1, 1):
            k.lathe([(0.16, 0), (0.12, 0.3), (0.11, 3.4), (0.2, 3.7)], (dx * 2.3, dy * 2.3, 1.0), GOLD if variant % 2 else MARBLE, 10)
    k.box((0, 0, 4.85), (5.6, 5.6, 0.3), GOLD)
    style = variant % 3
    if style == 0:
        pyramid(k, (0, 0, 5.0), 6.4, 6.4, 2.6, cm)
        k.kalash(0, 0, 7.4, 0.3, GOLD)
    elif style == 1:
        k.dome(0, 0, 5.0, 2.4, cm, 8)
    else:
        barrel(k, (0, 0, 5.0), 6.0, 2.4, cm, "X", 16)
        for j in range(3):
            k.kalash(-2 + 2 * j, 0, 7.3, 0.25, GOLD)
    for dy in (-1, 1):
        k.box((0, dy * 2.75, 4.4), (5.6, 0.05, 0.7), cm)
    k.box((0, 0.6, 1.5), (1.8, 1.4, 1.0), RED)          # throne
    k.box((0, 1.25, 2.3), (1.8, 0.25, 1.6), GOLD)
    k.box((0, 0.5, 2.05), (1.6, 1.1, 0.15), SSAFF)
    return k


def k_drupada_pavilion():
    """Drupada's royal pavilion in the north gap: high plinth, columned hall, white storey, great gold dome,
    flanking chhatris, red drapes, throne and Draupadi's seat beside it."""
    k = Kit()
    w, d = 18.0, 14.0
    zp = 3.2
    k.box((0, d / 2 - 2, zp / 2), (w, d, zp), MARBLE)
    k.box((0, -2.05, zp - 0.2), (w + 0.2, 0.1, 0.3), GOLD)
    k.stairs(0, -2, 0, 7, 8, zp / 8, 0.45, MARBLE, -1)
    for i in range(6):
        x = -7.5 + i * 3.0
        k.column(x, -1.2, zp, 4.6, 0.32, MARBLE, GOLD)
    k.box((0, d / 2 - 2, zp + 7.6), (w + 0.6, d + 0.6, 0.8), MARBLE)
    k.box((0, -1.6, zp + 6.6), (w, 0.08, 1.0), SRED)
    k.box((0, d - 2.5, zp + 3.8), (w, 0.8, 7.6), PLASTER)
    k.box((0, d - 3.2, zp + 3.8), (w - 2, 0.1, 7.0), SRED)
    k.box((0, d / 2 - 1, zp + 10.0), (w * 0.62, d * 0.62, 4.0), PLASTER)
    k.box((0, d / 2 - 1, zp + 12.1), (w * 0.66, d * 0.66, 0.3), GOLD)
    k.dome(0, d / 2 - 1, zp + 12.2, w * 0.24, GOLD, 16)
    for sx in (-1, 1):
        chhatri(k, sx * (w / 2 - 1.5), -0.5, zp + 8.0, 0.9, MARBLE, GOLD, GOLD, base=False)
        chhatri(k, sx * (w / 2 - 1.5), d - 3.5, zp + 8.0, 0.9, MARBLE, GOLD, GOLD, base=False)
        flag(k, sx * 4.0, d / 2 - 1, zp + 12.1, 6.0, SSAFF, GOLD, 1.3, math.pi / 2)
    k.box((0, 6.0, zp + 0.7), (3.0, 2.2, 1.4), GOLD)                   # Drupada's throne
    k.box((0, 7.0, zp + 2.0), (3.0, 0.4, 2.6), RED)
    k.box((4.0, 5.0, zp + 0.5), (2.0, 1.6, 1.0), MARBLE)               # Draupadi's seat
    k.box((4.0, 5.7, zp + 1.4), (2.0, 0.3, 1.6), SPINK)
    garland(k, (-w / 2 + 0.6, -1.5, zp + 6.0), (0, -1.5, zp + 6.0), 1.4, MARI, 22, 0.13, alt=SWHITE)
    garland(k, (0, -1.5, zp + 6.0), (w / 2 - 0.6, -1.5, zp + 6.0), 1.4, MARI, 22, 0.13, alt=SWHITE)
    return k


def k_enclosure_seg():
    """40 m of the amphitheatre's high wall (white over sandstone), with a moat kerb, water and an arched doorway."""
    k = Kit()
    k.box((0, 0, 4.5), (40.2, 3.0, 9.0), PLASTER)
    k.box((0, 0, 0.8), (40.6, 3.6, 1.6), SAND)
    k.box((0, 0, 9.2), (40.6, 3.4, 0.4), MARBLE)
    for i in range(10):
        k.box((-18 + 4 * i, 0, 10.2), (1.8, 3.0, 1.6), PLASTER)
    arch_void(k, (0, -1.55, 0), 4.0, 6.5, 0.2, "Y")
    arch_void(k, (0, 1.55, 0), 4.0, 6.5, 0.2, "Y")
    k.box((0, -1.62, 5.9), (5.2, 0.12, 0.3), GOLD)
    # moat outside (+Y): stone kerbs and water
    k.box((0, 6.0, 0.25), (40.2, 1.0, 0.7), SAND)
    k.box((0, 16.0, 0.25), (40.2, 1.0, 0.7), SAND)
    k.plane((0, 11.0, 0.12), 40.2, 9.0, WATER)
    k.box((0, 11.0, 0.3), (5.0, 9.4, 0.4), SAND)        # bridge to the doorway
    for sx in (-1, 1):
        k.box((sx * 2.3, 11.0, 0.9), (0.3, 9.4, 0.8), SAND)
    return k


def k_enclosure_corner():
    k = Kit()
    k.box((0, 0, 6.5), (9, 9, 13), PLASTER)
    k.box((0, 0, 0.8), (10, 10, 1.6), SAND)
    k.box((0, 0, 13.2), (10, 10, 0.4), MARBLE)
    chhatri(k, 0, 0, 13.4, 1.3, MARBLE, GOLD, GOLD)
    return k


def k_city_wall_seg():
    """40 m of Kampilya's rampart: sandstone footing, white lime-plastered curtain, gold band, merlons."""
    k = Kit()
    k.box((0, 0, 1.0), (40.6, 9.0, 2.0), SAND)
    k.wall((-20.2, 0), (20.2, 0), 12, 6.0, PLASTER, 2.2)
    k.box((0, -3.08, 9.6), (40.4, 0.15, 0.35), GOLD)
    for x in (-13, 0, 13):
        k.box((x, -3.06, 6.0), (0.9, 0.2, 1.8), SHADOW)
    return k


def k_city_bastion():
    k = Kit()
    k.box((0, 0, 1.0), (15, 15, 2.0), SAND)
    k.bastion(0, 0, 7.0, 15, PLASTER)
    chhatri(k, 0, 0, 15, 0.9, MARBLE, GOLD, GOLD)
    return k


def k_city_gate():
    """City gate: two tall white towers with gold domes, an arched passage, an upper hall with a gold barrel vault."""
    k = Kit()
    for sx in (-1, 1):
        x = sx * 12
        k.box((x, 0, 1.0), (12, 14, 2.0), SAND)
        k.box((x, 0, 10), (10, 12, 20), PLASTER)
        k.box((x, 0, 20.3), (11, 13, 0.6), MARBLE)
        k.box((x, 0, 20.7), (11.2, 13.2, 0.2), GOLD)
        k.box((x, 0, 23.5), (7, 9, 5.4), PLASTER)
        k.dome(x, 0, 26.2, 3.4, GOLD, 12)
        for zz in (8, 14):
            arch_void(k, (x, -6.05, zz), 1.6, 3.0, 0.2, "Y")
        flag(k, x, 0, 29.4, 5, SSAFF, GOLD, 1.3, math.pi)
    k.box((0, 0, 8), (14, 12, 16), PLASTER)
    arch_void(k, (0, -6.05, -0.3), 7.0, 11.5, 0.3, "Y")
    arch_void(k, (0, 6.05, -0.3), 7.0, 11.5, 0.3, "Y")
    k.box((0, 0, 5.2), (6.8, 12.2, 11.0), SHADOW)
    k.box((0, -6.2, 12.0), (8.6, 0.3, 0.5), GOLD)
    k.box((0, 0, 17.6), (16, 11, 3.2), PLASTER)
    barrel(k, (0, 0, 19.2), 14, 3.6, GOLD, "X", 18)
    for j in range(5):
        k.kalash(-5 + 2.5 * j, 0, 22.7, 0.45, GOLD)
    garland(k, (-3.4, -6.5, 10.6), (3.4, -6.5, 10.6), 1.4, MARI, 18, 0.18, alt=SRED)
    return k


def k_city_moat_seg():
    """40 m of the city moat: still water between dressed sandstone kerbs (local -Y faces the wall)."""
    k = Kit()
    k.box((0, -7.0, 0.2), (40.4, 1.2, 0.8), SAND)
    k.box((0, 7.0, 0.2), (40.4, 1.2, 0.8), SAND)
    k.plane((0, 0, 0.3), 40.4, 12.9, WATER)
    return k


def k_city_moat_corner():
    """Moat corner: a square of water with kerbs on its two outer sides (inner corner at local -X/-Y)."""
    k = Kit()
    k.plane((0, 0, 0.3), 14.2, 14.2, WATER)
    k.box((0, 7.0, 0.2), (15.4, 1.2, 0.8), SAND)
    k.box((7.0, 0, 0.2), (1.2, 15.4, 0.8), SAND)
    return k


def k_field(rng, variant):
    """A 60 x 36 m cultivated plot: crop strips (young green, ripening gold, fallow earth) with raised bunds."""
    k = Kit()
    W, D = 60.0, 36.0
    cols = ((REED, THATCH, REED, GRASS), (THATCH, REED, THATCH, EARTH), (EARTH, REED, GRASS, REED))[variant % 3]
    n = 6
    for i in range(n):
        y = -D / 2 + (i + 0.5) * D / n
        k.box((0, y, 0.12), (W - 1.0, D / n - 0.7, 0.3 + 0.1 * (i % 2)), cols[i % len(cols)])
    for i in range(n + 1):
        y = -D / 2 + i * D / n
        k.box((0, y, 0.18), (W, 0.6, 0.36), EARTH)
    for sx in (-1, 1):
        k.box((sx * W / 2, 0, 0.18), (0.6, D, 0.36), EARTH)
    return k


def k_mansion(rng, variant):
    """White mansion 'like the peaks of Kailasa': stepped storeys, golden lattice windows, balconies,
    and a crown of white curvilinear towers or gold domes."""
    k = Kit()
    w = rng.uniform(14, 22)
    d = rng.uniform(12, 18)
    floors = 2 + variant % 3
    fh = 4.0
    k.box((0, 0, -0.5), (w + 1.2, d + 1.2, 1.6), SAND)
    z = 0.3
    sw, sd = w, d
    for f in range(floors):
        k.box((0, 0, z + fh / 2), (sw, sd, fh), PLASTER)
        k.box((0, 0, z + fh - 0.1), (sw + 0.5, sd + 0.5, 0.25), MARBLE)
        n = max(1, int(sw / 3.2))
        for j in range(n):
            px = -sw / 2 + (j + 0.5) * sw / n
            for sy in (-1, 1):
                k.box((px, sy * (sd / 2 + 0.03), z + 1.9), (1.2, 0.1, 1.9), GOLD)
                k.box((px, sy * (sd / 2 + 0.06), z + 1.9), (0.8, 0.1, 1.4), SHADOW)
        if f == 0:
            arch_void(k, (0, -sd / 2 - 0.05, z), 2.0, 3.2, 0.2, "Y")
        elif f % 2:
            k.box((0, -sd / 2 - 0.8, z + 0.05), (sw * 0.6, 1.6, 0.15), MARBLE)
            k.box((0, -sd / 2 - 1.55, z + 0.6), (sw * 0.6, 0.1, 0.9), GOLD)
        z += fh
        sw *= 0.82
        sd *= 0.82
    style = variant % 3
    if style == 0:
        k.shikhara(0, 0, z, min(sw, sd) * 0.9, min(sw, sd) * 1.6, PLASTER, tiers=8, cap=GOLD, minis=False)
    elif style == 1:
        k.dome(0, 0, z, min(sw, sd) * 0.38, GOLD, 12)
        for dx in (-1, 1):
            for dy in (-1, 1):
                k.lathe([(0.6, 0), (0.6, 1.6), (0.8, 1.8), (0.05, 3.0)], (dx * sw * 0.42, dy * sd * 0.42, z), MARBLE, 10)
    else:
        k.box((0, 0, z + 0.5), (sw + 0.3, sd + 0.3, 1.0), PLASTER)
        for dx in (-1, 1):
            chhatri(k, dx * sw * 0.25, 0, z + 1.0, 0.9, MARBLE, MARBLE, GOLD)
    flag(k, 0, 0, z + (min(sw, sd) * 1.6 if style == 0 else 4.0), 3.0, SSAFF, WOOD, 0.8, 0.0)
    return k


def k_palace():
    """Drupada's palace: walled white complex on a sandstone terrace, a great hall with a gold dome,
    four white towers with gold crowns, courtyards with gold-roofed pavilions."""
    k = Kit()
    W = 150.0
    k.box((0, 0, 1.5), (W, W, 3.0), SAND)
    for a, b in (((-W / 2, -W / 2), (W / 2, -W / 2)), ((W / 2, -W / 2), (W / 2, W / 2)),
                 ((W / 2, W / 2), (-W / 2, W / 2)), ((-W / 2, W / 2), (-W / 2, -W / 2))):
        k.wall(a, b, 11, 3.0, PLASTER, 2.4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.bastion(sx * W / 2, sy * W / 2, 6, 15, PLASTER)
            chhatri(k, sx * W / 2, sy * W / 2, 15, 1.0, MARBLE, GOLD, GOLD)
    # main hall
    k.box((0, 10, 3 + 8), (60, 40, 16), PLASTER)
    for i in range(13):
        k.column(-27 + 4.5 * i, -12, 3, 8.5, 0.5, MARBLE, GOLD)
    k.box((0, -12, 3 + 12.6), (62, 3.6, 1.2), MARBLE)
    k.box((0, 10, 3 + 16.3), (62, 42, 0.6), GOLD)
    k.box((0, 10, 3 + 20), (40, 26, 7.4), PLASTER)
    k.box((0, 10, 3 + 23.9), (42, 28, 0.5), MARBLE)
    k.dome(0, 10, 3 + 24.1, 11, GOLD, 16)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 26, 10 + sy * 17
            k.box((x, y, 3 + 14), (8, 8, 28), PLASTER)
            k.box((x, y, 3 + 28.3), (9, 9, 0.6), GOLD)
            k.shikhara(x, y, 3 + 28.6, 6.5, 13, PLASTER, tiers=8, cap=GOLD, minis=False)
    for i in range(7):
        arch_void(k, (-21 + 7 * i, -10.1, 3), 2.2, 4.0, 0.2, "Y")
    # forecourt pavilions with gold roofs
    for sx in (-1, 1):
        for j in range(2):
            x, y = sx * (20 + j * 28), -45
            k.box((x, y, 3.5), (12, 12, 1.0), MARBLE)
            for dx in (-1, 1):
                for dy in (-1, 1):
                    k.box((x + dx * 5, y + dy * 5, 6.0), (0.6, 0.6, 4.0), MARBLE)
            k.box((x, y, 8.2), (12.4, 12.4, 0.4), MARBLE)
            pyramid(k, (x, y, 8.4), 12.4, 12.4, 4.5, GOLD)
    # gate
    for sx in (-1, 1):
        k.box((sx * 8, -W / 2, 9), (7, 8, 18), PLASTER)
        k.dome(sx * 8, -W / 2, 18, 3.0, GOLD, 8)
    k.box((0, -W / 2, 14.5), (10, 7, 4), PLASTER)
    arch_void(k, (0, -W / 2 - 4.1, 0), 5.5, 10, 0.3, "Y")
    return k


# ---------------------------------------------------------------- layout
def build():
    w = WB("Panchala", 214)
    r = w.rng
    mlib.LOOK["MAT_Water"] = ((0.03, 0.12, 0.12), 0.05, 0.0, 0.0, 0.0)     # muted green-grey river and moat water
    mlib.LOOK["MAT_Pool"] = ((0.30, 0.40, 0.42), 0.0, 0.85, 0.0, 0.0)       # the still mirror pool (stylised: near-perfect reflection)
    mlib.materials(haze_rgb=(0.88, 0.86, 0.84), haze_dist=1100, haze_max=0.7, haze_strength=1.0)

    w.piece("land", k_land(), "4 km plain with the Ganga to the north and hills beyond")
    w.put("land")
    w.piece("water", k_water(), "river / moat water plane")
    w.put("water")

    # ---- amphitheatre
    w.piece("court", k_court(), "paved court 110 m, marble chequer")
    w.put("court")
    w.piece("mirror_pool", k_pool(), "stepped marble pool with mirror water, lotus pedestal")
    w.put("mirror_pool")
    w.piece("target_pole", k_pole(), "26 m mast of the machine")
    w.put("target_pole", 0, 0, 0)
    w.piece("target_wheel", k_wheel(), "revolving wheel (pivot at hub; rotate about Z), fish post on the rim at local +X")
    WYAW = 20.0
    w.put("target_wheel", 0, 0, POLE_H + 1.15, WYAW)
    w.piece("target_fish", k_fish(), "golden fish mark (pivot under belly), mounted on the wheel rim so it circles as the wheel turns")
    w.put("target_fish", 2.6 * math.cos(math.radians(WYAW)), 2.6 * math.sin(math.radians(WYAW)), POLE_H + 1.15 + 0.92, WYAW, 2.0)   # rides the rim
    w.piece("bow_stand", k_bow_stand(), "the great bow on its stand, dais and quiver")
    w.put("bow_stand", 0, -19.5, 0.0, 0)
    w.piece("garland_ring", k_garland_ring(), "posts, garlands and flags round the pool")
    w.put("garland_ring")

    half_len = HALF - GAP
    w.piece("gallery_half", k_gallery_half(half_len), "tiered stands + roofed royal gallery + striped canopy (half side)")
    w.piece("gallery_corner", k_corner(), "corner tower with gold dome")
    w.piece("gate_arch", k_gate(), "arched gateway through the stands")
    w.piece("drupada_pavilion", k_drupada_pavilion(), "Drupada's royal pavilion, north gap")
    for side in range(4):
        yaw = (0, -90, 180, 90)[side]           # N, E, S, W
        a = math.radians(yaw)
        ux, uy = math.cos(a), math.sin(a)      # local +X
        vx, vy = -math.sin(a), math.cos(a)     # local +Y (outward)
        ox, oy = vx * HALF, vy * HALF
        w.put("gallery_half", ox + ux * GAP, oy + uy * GAP, 0, yaw)
        w.put("gallery_half", ox - ux * HALF, oy - uy * HALF, 0, yaw)
        # corner tower at the local (+HALF, +HALF) corner
        w.put("gallery_corner", ox + ux * HALF, oy + uy * HALF, 0, yaw)
        w.put("gate_arch", ox, oy, 0, yaw)
        if side == 0:
            w.put("drupada_pavilion", ox, oy - 14.0, 0, yaw)
        # kings' pavilions along the court edge
        for i, off in enumerate((-46, -36, -26, -16, 16, 26, 36, 46)):
            if side == 0 and abs(off) < 20:
                continue
            px = ox + ux * off - vx * 4.2
            py = oy + uy * off - vy * 4.2
            w.put(f"king_pavilion_{(i + side * 3) % 6}" if f"king_pavilion_{(i + side * 3) % 6}" in w.meshes else
                  _mk_pav(w, (i + side * 3) % 6), px, py, 0, yaw)

    # enclosure wall, moat, corner towers
    w.piece("enclosure_seg", k_enclosure_seg(), "40 m high wall + moat with an arched doorway")
    w.piece("enclosure_corner", k_enclosure_corner(), "enclosure corner tower")
    nseg = int(round(2 * WALL / 40))
    for side in range(4):
        yaw = (0, -90, 180, 90)[side]
        a = math.radians(yaw)
        ux, uy = math.cos(a), math.sin(a)
        vx, vy = -math.sin(a), math.cos(a)
        for j in range(nseg):
            off = -WALL + (j + 0.5) * 2 * WALL / nseg
            w.put("enclosure_seg", vx * WALL + ux * off, vy * WALL + uy * off, 0, yaw, 2 * WALL / nseg / 40.2)
        w.put("enclosure_corner", vx * WALL + ux * WALL, vy * WALL + uy * WALL, 0, yaw)

    w.piece("temple", bm.k_temple(r, True), "nagara temple (shared Mathura generator)")
    for i in range(3):
        w.piece(f"kadamba_{i}", bm.k_kadamba(r, r.uniform(10, 14)), "kadamba")
        w.piece(f"tree_{i}", bm.k_tree(r, r.uniform(10, 15)), "broadleaf")
    # ---- white mansions of the visiting kings around the swayamvara grounds
    for i in range(6):
        w.piece(f"mansion_{i}", k_mansion(r, i), "white mansion variant")
    placed = 0
    while placed < 70:
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(WALL + 40, WALL + 150)
        x, y = math.cos(a) * d, math.sin(a) * d
        if y > RIVER_Y0 - 60:
            continue
        w.put(f"mansion_{r.randrange(6)}", x, y, ground(x, y) - 0.2, math.degrees(a) + 90 + r.choice((0, 180)), r.uniform(0.9, 1.2))
        placed += 1
    # ---- Kampilya: walled square city, grid of streets, Drupada's palace at the centre
    w.piece("palace", k_palace(), "Drupada's palace complex")
    w.put("palace", CITY[0], CITY[1], 0, 0)
    w.piece("city_wall_seg", k_city_wall_seg(), "40 m white rampart on a sandstone base, merlons, gold band")
    w.piece("city_bastion", k_city_bastion(), "round rampart bastion with a chhatri")
    w.piece("city_gate", k_city_gate(), "Kampilya city gate: twin towers, arch, gold-vaulted upper hall")
    H = CITY_HALF
    nseg = int(round(2 * H / 40))
    for side in range(4):
        yaw = (0, -90, 180, 90)[side]
        a = math.radians(yaw)
        ux, uy = math.cos(a), math.sin(a)
        vx, vy = -math.sin(a), math.cos(a)
        for j in range(nseg):
            off = -H + (j + 0.5) * 2 * H / nseg
            if abs(off) < 20:
                continue
            w.put("city_wall_seg", CITY[0] + vx * H + ux * off, CITY[1] + vy * H + uy * off, 0, yaw, 2 * H / nseg / 40.2)
        for j in range(0, nseg + 1, 3):
            off = -H + j * 2 * H / nseg
            if abs(off) < 30:
                continue
            w.put("city_bastion", CITY[0] + vx * H + ux * off, CITY[1] + vy * H + uy * off, 0, yaw)
        w.put("city_gate", CITY[0] + vx * H, CITY[1] + vy * H, 0, yaw)
    for i in range(6):
        w.piece(f"house_{i}", bm.k_house(r, i), "town house variant (shared Mathura generator)")
    BLK, ST = 52.0, 9.0          # block size and street width
    nb = int((2 * H - 20) // (BLK + ST))
    org = -(nb * (BLK + ST) - ST) / 2
    for bi in range(nb):
        for bj in range(nb):
            bx = CITY[0] + org + bi * (BLK + ST) + BLK / 2
            by = CITY[1] + org + bj * (BLK + ST) + BLK / 2
            if abs(bx - CITY[0]) < 95 and abs(by - CITY[1]) < 95:
                continue                                   # palace precinct
            if abs(bx - CITY[0]) < 16 or abs(by - CITY[1]) < 16:
                continue                                   # royal avenues to the gates
            if r.random() < 0.06:
                w.put("temple", bx, by, 0, r.choice((0, 90, 180, 270)), 1.0)
                continue
            # houses round the block edge facing the streets, a garden court in the middle
            for edge in range(4):
                eyaw = (0, 90, 180, 270)[edge]
                ea = math.radians(eyaw)
                fx, fy = math.sin(ea), -math.cos(ea)       # outward (street) direction of this edge
                tx, ty = math.cos(ea), math.sin(ea)
                for q in range(3):
                    t = (q - 1) * BLK / 3.1
                    x = bx + fx * (BLK / 2 - 7) + tx * t + r.uniform(-0.8, 0.8)
                    y = by + fy * (BLK / 2 - 7) + ty * t + r.uniform(-0.8, 0.8)
                    nm = f"mansion_{r.randrange(6)}" if r.random() < 0.08 else f"house_{r.randrange(6)}"
                    sc = r.uniform(0.62, 0.72) if nm.startswith("mansion") else r.uniform(0.85, 1.05)
                    w.put(nm, x, y, ground(x, y) - 0.2, eyaw, sc)
            if r.random() < 0.8:
                w.put(f"kadamba_{r.randrange(3)}" if r.random() < 0.5 else f"tree_{r.randrange(3)}", bx + r.uniform(-4, 4), by + r.uniform(-4, 4), 0, r.uniform(0, 360), r.uniform(0.9, 1.2))
    # city moat, fields and groves outside the walls
    w.piece("city_moat_seg", k_city_moat_seg(), "40 m of city moat with sandstone kerbs")
    w.piece("city_moat_corner", k_city_moat_corner(), "moat corner square")
    MO = H + 22.0
    nm_ = int(round(2 * MO / 40))
    for side in range(4):
        yaw = (0, -90, 180, 90)[side]
        a = math.radians(yaw)
        ux, uy = math.cos(a), math.sin(a)
        vx, vy = -math.sin(a), math.cos(a)
        for j in range(nm_):
            off = -MO + (j + 0.5) * 2 * MO / nm_
            w.put("city_moat_seg", CITY[0] + vx * MO + ux * off, CITY[1] + vy * MO + uy * off, -0.2, yaw, 2 * MO / nm_ / 40.4)
        w.put("city_moat_corner", CITY[0] + vx * MO + ux * MO, CITY[1] + vy * MO + uy * MO, -0.2, yaw)
    for i in range(3):
        w.piece(f"field_{i}", k_field(r, i), "cultivated plot: crop strips and bunds")
    for gi in range(-14, 9):
        for gj in range(-20, 13):
            gx, gy = CITY[0] + gi * 64.0, CITY[1] + gj * 40.0
            if abs(gx - CITY[0]) < H + 64 and abs(gy - CITY[1]) < H + 52:
                continue
            if math.hypot(gx, gy) < WALL + 230 or gy > RIVER_Y0 - 60:
                continue
            if abs(gx - CITY[0]) < 40 or abs(gy - CITY[1]) < 40 or r.random() < 0.35:
                continue                                   # roads to the gates, scattered fallow and groves
            w.put(f"field_{r.randrange(3)}", gx, gy, ground(gx, gy) - 0.05, 0)
    # village houses and groves along the south and west approach roads
    for _ in range(70):
        along = r.uniform(H + 60, H + 520)
        off = r.choice((-1, 1)) * r.uniform(22, 45)
        if r.random() < 0.5:
            x, y = CITY[0] + off, CITY[1] - along
        else:
            x, y = CITY[0] - along, CITY[1] + off
        w.put(f"house_{r.randrange(6)}", x, y, ground(x, y) - 0.2, r.choice((0, 90, 180, 270)), r.uniform(0.75, 0.95))
    tnames = ["kadamba_0", "kadamba_1", "kadamba_2", "tree_0", "tree_1", "tree_2"]
    for _ in range(260):
        x = CITY[0] + r.uniform(-H - 520, H + 300)
        y = CITY[1] + r.uniform(-H - 520, H + 300)
        if abs(x - CITY[0]) < H + 40 and abs(y - CITY[1]) < H + 40:
            continue
        if math.hypot(x, y) < WALL + 140:
            continue
        w.put(r.choice(tnames), x, y, ground(x, y) - 0.3, r.uniform(0, 360), r.uniform(0.9, 1.4))
    # avenue trees along the royal avenues
    for side in range(4):
        for j in range(14):
            d = 100 + j * 13.5
            for sgn in (-1, 1):
                a = side * math.pi / 2
                x = CITY[0] + math.cos(a) * d - math.sin(a) * sgn * 11
                y = CITY[1] + math.sin(a) * d + math.cos(a) * sgn * 11
                w.put(f"kadamba_{(j + side) % 3}", x, y, 0, r.uniform(0, 360), 0.8)
    # temples just outside the walls
    for x, y in ((CITY[0] - H - 60, CITY[1] + 120), (CITY[0] + 80, CITY[1] - H - 70), (CITY[0] + H + 70, CITY[1] - 150)):
        w.put("temple", x, y, 0, r.uniform(0, 30), 1.4)

    # ---- trees: groves round the enclosure and along the Ganga
    w.piece("palm", bm.k_palm(r, 13), "tal palm")
    w.piece("banyan", bm.k_banyan(r, 20), "banyan")
    w.piece("reeds", bm.k_reeds(r), "reeds")
    names = ["kadamba_0", "kadamba_1", "kadamba_2", "tree_0", "tree_1", "tree_2", "palm", "banyan"]
    for _ in range(420):
        x, y = r.uniform(-1500, 1500), r.uniform(-1300, RIVER_Y0 - 30)
        dd = max(abs(x), abs(y))
        if dd < MOAT + 12:
            continue
        if abs(x - CITY[0]) < CITY_HALF + 12 and abs(y - CITY[1]) < CITY_HALF + 12:
            continue
        w.put(r.choice(names), x, y, ground(x, y) - 0.3, r.uniform(0, 360), r.uniform(0.85, 1.3))
    for _ in range(90):
        x = r.uniform(-1500, 1500)
        y = r.choice((RIVER_Y0 - 20, RIVER_Y1 + 20)) + r.uniform(-8, 8)
        w.put("reeds", x, y, -0.6, r.uniform(0, 360), r.uniform(0.9, 1.4))
    for _ in range(60):
        x = r.uniform(-1500, 1500)
        y = RIVER_Y1 + r.uniform(60, 400)
        w.put(r.choice(names), x, y, ground(x, y) - 0.3, r.uniform(0, 360), r.uniform(0.9, 1.3))
    # garden trees between enclosure and galleries (inside the walls)
    for _ in range(36):
        side = r.randrange(4)
        t = r.uniform(-WALL + 8, WALL - 8)
        m = r.uniform(OUTER + 4, WALL - 4)
        x, y = [(t, m), (m, t), (t, -m), (-m, t)][side]
        if abs(t) < 14:
            continue
        w.put(r.choice(names[:6]), x, y, 0, r.uniform(0, 360), r.uniform(0.8, 1.0))
    # foreground framing trees for the city establishing shot
    (cx, cy, cz), (tx, ty, _) = SHOTS["city"]["cam"][0], SHOTS["city"]["cam"][1]
    L = math.hypot(tx - cx, ty - cy)
    fx, fy = (tx - cx) / L, (ty - cy) / L
    lx, ly = -fy, fx
    for fwd, side, nm, sc in ((150, 88, "banyan", 1.7), (175, -92, "kadamba_1", 1.8), (210, 70, "tree_2", 1.6), (230, -60, "palm", 1.4)):
        w.put(nm, cx + fx * fwd + lx * side, cy + fy * fwd + ly * side, -0.3, r.uniform(0, 360), sc)
    w.piece("mannequin", bm.k_mannequin(), "faceless scale figure")
    for x, y, yaw in ((0.6, -18.6, 180), (-2.5, -24.0, 20), (3.0, -25.0, -30)):
        w.put("mannequin", x, y, 0.7 if y > -21 else 0.05, yaw)
    return w


def _mk_pav(w, v):
    name = f"king_pavilion_{v}"
    w.piece(name, k_king_pavilion(v), "visiting king's pavilion with silk canopy")
    return name


SHOTS = {
    "wide": dict(cam=((78.0, -152.0, 44.0), (-4.0, -2.0, 4.0), 26, 0.0, 0.0),
                 sun=dict(sun_elev=42, sun_azim=225, zenith=(0.12, 0.30, 0.68), horizon=(0.80, 0.82, 0.86), glow=(1.0, 0.85, 0.6),
                          glow_power=6.0, glow_strength=0.5, sun_strength=5.0, sun_rgb=(1.0, 0.80, 0.56), sky_strength=1.0, curve=0.6),
                 haze=((0.92, 0.88, 0.82), 900, 0.6, 1.0), exposure=-0.2,
                 post=dict(bloom=0.16, haze=(0.03, (1.0, 0.95, 0.88)), warm=0.05, vignette=0.2,
                           sky=dict(top=(0.30, 0.52, 0.85), bottom=(0.92, 0.92, 0.90), horizon=0.55, gamma=0.8, clouds=0.55,
                                    cloud_col=(1.0, 0.98, 0.94), cloud_shade=(0.72, 0.74, 0.82), band=(0.0, 0.5), seed=21))),
    "under_fish": dict(cam=((1.6, -22.8, 1.5), (0.0, 0.0, 16.0), 20, 0.0, 0.0),
                       sun=dict(sun_elev=40, sun_azim=240, zenith=(0.10, 0.28, 0.70), horizon=(0.80, 0.82, 0.86), glow=(1.0, 0.85, 0.6),
                                glow_power=6.0, glow_strength=0.5, sun_strength=5.0, sun_rgb=(1.0, 0.80, 0.56), sky_strength=1.0, curve=0.6),
                       haze=((0.92, 0.88, 0.82), 900, 0.5, 1.0), exposure=-0.2,
                       post=dict(bloom=0.2, haze=(0.0, (1.0, 0.95, 0.88)), warm=0.05, vignette=0.25,
                                 sky=dict(top=(0.20, 0.42, 0.80), bottom=(0.78, 0.86, 0.94), horizon=1.0, gamma=1.2, clouds=0.6,
                                          cloud_col=(1.0, 0.98, 0.94), cloud_shade=(0.70, 0.72, 0.82), band=(0.0, 0.9), seed=8))),
    "city": dict(cam=((-930.0, -900.0, 62.0), (-380.0, -360.0, 0.0), 30, -0.02, 0.0),
                 sun=dict(sun_elev=30, sun_azim=200, zenith=(0.12, 0.30, 0.68), horizon=(0.85, 0.84, 0.82), glow=(1.0, 0.85, 0.6),
                          glow_power=6.0, glow_strength=0.5, sun_strength=5.0, sun_rgb=(1.0, 0.76, 0.50), sky_strength=1.0, curve=0.6),
                 haze=((0.95, 0.88, 0.80), 1400, 0.65, 1.0), exposure=-0.2,
                 post=dict(bloom=0.16, haze=(0.04, (1.0, 0.94, 0.86)), warm=0.05, vignette=0.22,
                           sky=dict(top=(0.34, 0.54, 0.82), bottom=(0.96, 0.90, 0.82), horizon=0.46, gamma=0.9, clouds=0.45,
                                    cloud_col=(1.0, 0.97, 0.92), cloud_shade=(0.72, 0.72, 0.80), band=(0.02, 0.36), seed=4))),
}


def main():
    opts = mlib.cli_args(HERE)
    out = opts["out"]
    w = build()
    renders = []
    if opts["render"]:
        for name, s in SHOTS.items():
            if opts["only"] and name not in opts["only"]:
                continue
            loc, tgt, lens, sy, sx = s["cam"]
            w.sky(**s["sun"])
            mlib.set_haze(*s["haze"])
            w.camera(loc, tgt, lens, sy, sx, name="Cam_" + name)
            jpg = os.path.join(out, "renders", f"Panchala_{name}.jpg")
            dt = w.render(jpg, 1280, 720, opts["samples"], opts["pct"], s["exposure"], s["post"])
            renders.append({"name": name, "file": os.path.relpath(jpg, out), "seconds": dt, "samples": opts["samples"],
                            "res": [1280 * opts["pct"] // 100, 720 * opts["pct"] // 100]})
            print("RENDER", name, dt, "s", flush=True)
    if opts["blend"]:
        w.save_blend("/home/user/work/mathura_panchala/Panchala.blend")
    idx = w.write_outputs(out, renders, {"cameras": {k: {"loc": v["cam"][0], "target": v["cam"][1], "lens": v["cam"][2]} for k, v in SHOTS.items()}})
    print("DONE Panchala pieces", idx["kit_pieces"], "instances", idx["instances"], "scene_tris", idx["scene_tris"])


if __name__ == "__main__":
    main()
