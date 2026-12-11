"""Mathura blockout: Kamsa's Yadava capital on the Yamuna (headless bpy).

    python3 build_mathura.py <out_dir> [--samples N] [--pct P] [--only dawn,arena] [--no-render] [--blend]
    blender -b --factory-startup -P build_mathura.py -- <out_dir> [same options]

Kit pieces are functions (one shared mesh each); the city is laid out as linked duplicates.
Writes layout.json, world_index.json and beauty JPGs (renders/) into <out_dir>.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib  # noqa: E402
from mlib import (BARK, BRONZE, EARTH, ENAMEL, FOLIAGE, GOLD, GRASS, GROUND, KADAMBA, MARBLE, MARI, PLASTER, REED, RED,  # noqa: E402,F401
                  SAND, SAFF, SBLUE, SGREEN, SHADOW, SPINK, SRED, SSAFF, SWHITE, TERRA, THATCH, WATER, WOOD,
                  Kit, WB, arch_void, barrel, boat, chhatri, ellip, flag, garland, kadamba, pyramid, reeds, revolve, tree)

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- site
RIVER_Y, RIVER_HALF = -125.0, 100.0
CITY_Z = 5.0
HILL = (-170.0, 340.0)      # Kamsa's palace-fortress height
HILL_H = 36.0
ARENA = (185.0, 330.0)      # malla-ranga
FG_CAM = (110.0, -262.0)    # dawn camera on the south bank (stands in the foreground pavilion)
FG_FLOOR = 13.0             # pavilion floor height above the bank
FG_EYE = 1.7
GATE_X = 0.0
FRONT_Y = 42.0              # riverside rampart line
WALL_X = 430.0
BACK_Y = 660.0


def ground(x, y):
    d = abs(y - RIVER_Y) - RIVER_HALF
    h = max(-3.0, min(CITY_Z, d * 0.42 - 1.6))
    if d > 14:
        h += 0.15 * mlib.noise2(x * 3, y * 3, 2)
    if y > FRONT_Y - 10:
        h += min(1.0, (y - FRONT_Y + 10) / 40.0) * 2.0 + max(0.0, y - FRONT_Y - 30) * 0.018
    dh = math.hypot(x - HILL[0], y - HILL[1])
    f = max(0.0, min(1.0, (165.0 - dh) / 90.0))
    h += HILL_H * f * f * (3 - 2 * f)
    if y > 900:
        h += min(120.0, (y - 900) * 0.07) * (0.75 + 0.25 * mlib.noise2(x * 0.5, y * 0.5, 5))
    if y < RIVER_Y - RIVER_HALF - 60:
        h += (RIVER_Y - RIVER_HALF - 60 - y) * 0.03
    return h


# ---------------------------------------------------------------- kit pieces
def terrain_h(x, y):
    """Terrain surface: ground() with a basin under the malla-ranga so the sunken wrestling pit stays open."""
    d = math.hypot(x - ARENA[0], y - ARENA[1])
    dip = 3.0 * max(0.0, min(1.0, (34.0 - d) / 14.0))
    return ground(x, y) - dip


def k_land():
    k = Kit()
    k.terrain(3200, 150, terrain_h, GROUND)
    return k


def k_river():
    k = Kit()
    k.plane((0, 0, 0), 9000, 9000, WATER)
    k.open_surface = True
    return k


def k_ghat_seg(rng, burj=True):
    """40 m of stepped riverfront: steps from the water up to the city terrace (front -Y)."""
    k = Kit()
    n, rise = 26, 0.26
    y_top, run = -4.0, 0.78
    for i in range(n):
        zt = CITY_Z - i * rise
        y = y_top - i * run
        k.box((0, y - run / 2, (zt - 3.0) / 2), (40, run, zt + 3.0), SAND)
    k.box((0, 2.0, (CITY_Z - 3) / 2 + 0.05), (40, 12, CITY_Z + 3), SAND)          # terrace slab
    k.box((0, y_top - 9 * run, CITY_Z - 9 * rise + 0.05), (40, 2.6, 0.12), MARBLE)  # mid landing band
    if burj:
        for sx in (-1, 1):
            # projecting buttress platform (burj) into the river
            x = sx * 20
            yb = y_top - n * run * 0.62
            k.box((x, yb, (CITY_Z - 3.0) / 2 + 0.6), (6.5, n * run * 1.3, CITY_Z + 4.2), SAND)
            k.box((x, yb - n * run * 0.65, (CITY_Z - 3.0) / 2 + 0.6), (7.5, 1.0, CITY_Z + 4.2), SAND)
            k.box((x, yb, CITY_Z + 1.9), (6.9, n * run * 1.3 + 0.4, 0.3), SAND)
            for j in range(3):
                arch_void(k, (x, yb - n * run * 0.65 - 0.5, CITY_Z - 2.5), 1.2, 2.2, 0.2, "Y")
    return k


def k_ghat_chhatri():
    k = Kit()
    chhatri(k, 0, 0, 0, 1.3, SAND, SAND, GOLD)
    return k


def k_rampart_seg(length=40.0):
    k = Kit()
    h = length / 2 + 0.2
    k.wall((-h, 0), (h, 0), 14, 6, SAND, 2.2)
    k.box((0, 0, -2), (2 * h, 7.5, 4), SAND)  # footing (sinks into grade)
    for x in ((-12, 0, 12) if length > 30 else (0,)):
        k.box((x, -3.05, 7.5), (1.2, 0.2, 2.0), SHADOW)  # arrow slits
    return k


def k_bastion():
    k = Kit()
    k.bastion(0, 0, 7.5, 18, SAND)
    k.box((0, 0, -1.5), (16, 16, 3), SAND)
    chhatri(k, 0, 0, 18, 0.9, SAND, SAND, GOLD)
    return k


def k_great_gate():
    """Mathura's great river gate: two towers, an arched passage, a bridging hall with a chaitya vault."""
    k = Kit()
    for sx in (-1, 1):
        x = sx * 13.5
        k.box((x, 0, 9), (13, 15, 18 + 4), SAND)          # tower (base sunk 2 m)
        k.box((x, 0, 18.4), (14, 16, 0.8), SAND)
        k.box((x, 0, 19.0), (14.4, 16.4, 0.3), GOLD)
        k.box((x, 0, 22.5), (10, 12, 6.5), SAND)
        k.box((x, 0, 25.9), (11, 13, 0.5), SAND)
        barrel(k, (x, 0, 26.1), 9.0, 4.2, TERRA, "Y", 20)
        for j in range(3):
            k.kalash(x, -4 + 4 * j, 30.1, 0.5, GOLD)
        for zz in (6, 12):
            arch_void(k, (x, -7.6, zz), 2.0, 3.4, 0.4, "Y")
        arch_void(k, (x, -6.1, 20.0), 1.6, 3.6, 0.4, "Y")
        for dx in (-3.6, 3.6):
            arch_void(k, (x + dx, -6.1, 20.0), 1.2, 3.0, 0.4, "Y")
        k.box((x, -7.55, 3.2), (13.4, 0.3, 0.4), GOLD)
    # central passage wall with the arch
    k.box((0, 0, 7), (14, 13, 18), SAND)
    arch_void(k, (0, -6.6, -0.5), 8.0, 12.5, 0.6, "Y")
    arch_void(k, (0, 6.6, -0.5), 8.0, 12.5, 0.6, "Y")
    k.box((0, 0, 5.0), (7.8, 13.4, 11.0), SHADOW)
    k.box((0, -6.95, 4.6), (7.0, 0.2, 9.6), WOOD)       # great doors
    for j in range(5):
        k.box((-2.6 + 1.3 * j, -7.08, 4.6), (0.18, 0.1, 9.2), GOLD)
    k.box((0, -6.6, 13.2), (9.6, 0.4, 0.6), GOLD)
    # bridging gallery with balcony and chaitya vault
    k.box((0, 0, 17.0), (14, 11, 2.0), SAND)
    k.box((0, -6.2, 16.2), (13, 2.6, 0.4), SAND)        # balcony slab
    for j in range(7):
        k.box((-6 + 2 * j, -7.3, 17.0), (0.3, 0.3, 1.6), WOOD)
    k.box((0, -7.3, 17.9), (13, 0.3, 0.2), WOOD)
    k.box((0, 0, 19.5), (12, 9, 3.0), SAND)
    barrel(k, (0, 0, 21.0), 12.4, 4.4, TERRA, "X", 20)
    for j in range(5):
        k.kalash(-5 + 2.5 * j, 0, 25.3, 0.55, GOLD)
    arch_void(k, (0, -4.6, 18.4), 2.4, 3.8, 0.4, "Y")
    for sx in (-1, 1):
        flag(k, sx * 13.5, 0, 30.1, 6, SSAFF, WOOD, 1.6, math.pi)
    # carving read by mouldings: string courses with black-enamel fillets, corner pilasters, eaves (chhajja)
    for sx in (-1, 1):
        x = sx * 13.5
        for zz in (3.9, 9.2, 14.6):
            k.box((x, -7.62, zz), (13.3, 0.45, 0.4), SAND)
            k.box((x, -7.86, zz - 0.28), (13.1, 0.06, 0.1), ENAMEL)
        for px in (-6.1, 6.1):
            k.box((x + px, -7.7, 8.5), (0.9, 0.5, 17.0), SAND)
            k.box((x + px, -7.96, 16.9), (1.1, 0.2, 0.5), GOLD)
        k.box((x, -6.9, 23.9), (11.4, 2.0, 0.25), SAND)               # eave over the upper arches
        k.box((x, -7.88, 23.75), (11.4, 0.08, 0.12), GOLD)
        for j in range(5):                                              # brackets under the eave
            k.box((x - 4.4 + 2.2 * j, -6.4, 23.3), (0.3, 1.2, 0.6), SAND)
    k.box((0, -6.75, 15.6), (13.6, 0.3, 0.9), RED)                      # painted frieze under the balcony
    for j in range(9):
        k.box((-5.6 + 1.4 * j, -6.95, 15.6), (0.5, 0.1, 0.5), GOLD)
    for i in range(5):                                                  # gold studs on the great doors
        for j in range(6):
            k.box((-2.6 + 1.3 * i, -7.16, 1.4 + 1.5 * j), (0.22, 0.08, 0.22), GOLD)
    k.torana(0, -13.0, 2.2, 9.5, 9.0, SAND, 3, 0.9)                     # stone torana before the passage
    for sx in (-1, 1):
        k.kalash(sx * 4.75, -13.0, 11.3, 0.4, GOLD)
    garland(k, (-4.3, -13.6, 9.2), (4.3, -13.6, 9.2), 1.2, MARI, 22, 0.15, alt=SRED)
    return k


def k_kamsa_palace(rng):
    """Kamsa's palace-fortress on the height: walled citadel, terraced plinths, columned hall,
    chaitya-vaulted upper halls, twin watch towers; red-buff sandstone with black enamel and gold."""
    k = Kit()
    W, D = 120.0, 104.0
    # citadel wall + corner bastions
    for a, b in (((-W / 2, -D / 2), (W / 2, -D / 2)), ((W / 2, -D / 2), (W / 2, D / 2)),
                 ((W / 2, D / 2), (-W / 2, D / 2)), ((-W / 2, D / 2), (-W / 2, -D / 2))):
        k.wall(a, b, 10, 4.5, SAND, 2.0)
    k.box((0, 0, -3), (W + 6, D + 6, 6), SAND)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.bastion(sx * W / 2, sy * D / 2, 6, 14, SAND)
            chhatri(k, sx * W / 2, sy * D / 2, 14, 0.8, SAND, ENAMEL, GOLD)
    # citadel gate (south, facing the city)
    for sx in (-1, 1):
        k.box((sx * 7, -D / 2, 8), (6, 8, 16), SAND)
        barrel(k, (sx * 7, -D / 2, 16.2), 6.4, 2.6, ENAMEL, "Y", 14)
    k.box((0, -D / 2, 12.5), (8, 7, 3), SAND)
    arch_void(k, (0, -D / 2 - 3.6, 0), 5, 9, 0.5, "Y")
    # terraced plinths
    for t, (pw, pd) in enumerate(((84, 64), (70, 52), (58, 42))):
        k.box((0, 6, 1.6 + t * 3.2), (pw, pd, 3.2), SAND)
        k.box((0, 6, 3.15 + t * 3.2), (pw + 0.6, pd + 0.6, 0.3), ENAMEL if t == 2 else SAND)
    k.stairs(0, -15, 0, 12, 26, 0.37, 0.6, SAND)
    zb = 9.6
    # great columned hall
    k.box((0, 12, zb + 7), (50, 26, 14), SAND)
    for i in range(11):
        x = -22.5 + i * 4.5
        k.column(x, -3, zb, 10.2, 0.55, SAND, GOLD)
    k.box((0, -3, zb + 13.6), (51, 3.6, 1.2), SAND)
    k.box((0, -4.9, zb + 13.0), (51, 0.25, 0.35), GOLD)
    k.box((0, -1.1, zb + 6.0), (46, 0.4, 10), SHADOW)
    k.box((0, 12, zb + 14.3), (52, 28, 0.6), ENAMEL)
    # upper storey with chaitya vault, black enamel bands, gold finials
    zu = zb + 14.6
    k.box((0, 14, zu + 4), (38, 18, 8), SAND)
    for i in range(7):
        arch_void(k, (-15 + 5 * i, 4.9, zu + 1.2), 1.8, 4.6, 0.3, "Y")
    k.box((0, 14, zu + 8.2), (39, 19, 0.5), ENAMEL)
    barrel(k, (0, 14, zu + 8.4), 39.5, 7.6, TERRA, "X", 24)
    for i in range(9):
        k.kalash(-16 + 4 * i, 14, zu + 15.8, 0.7, GOLD)
    for sx in (-1, 1):
        # chaitya gable faces
        k.box((sx * 19.9, 14, zu + 11), (0.6, 12, 6), SAND)
        arch_void(k, (sx * 20.25, 14, zu + 8.6), 5.0, 6.0, 0.3, "X")
    # side wings with smaller vaults
    for sx in (-1, 1):
        x = sx * 31
        k.box((x, 18, zb + 5), (14, 22, 10), SAND)
        k.box((x, 18, zb + 10.2), (15, 23, 0.4), ENAMEL)
        barrel(k, (x, 18, zb + 10.4), 14, 5.0, TERRA, "Y", 16)
        for j in range(3):
            arch_void(k, (x - 4 + 4 * j, 6.85, zb + 2), 1.6, 3.6, 0.3, "Y")
    # twin watch towers behind
    for sx in (-1, 1):
        x, y = sx * 24, 30
        k.box((x, y, zb + 13), (9, 9, 26), SAND)
        for zz in (zb + 8, zb + 16, zb + 24):
            k.box((x, y, zz), (9.6, 9.6, 0.5), ENAMEL)
            arch_void(k, (x, y - 4.65, zz + 0.8), 1.4, 3.0, 0.3, "Y")
        k.box((x, y, zb + 26.4), (11, 11, 0.8), SAND)
        chhatri(k, x, y, zb + 26.8, 1.6, SAND, ENAMEL, GOLD)
    # tall flag mast on the hall
    flag(k, 0, 24, zu + 16.5, 12, SRED, WOOD, 2.6, 0.0)
    # inner courtyard trees left to the world (layout) so the piece stays architectural
    return k


def k_house(rng, variant):
    """Early-historic town house (relief-carving style): plinth, 1-3 storeys, balconies, barrel-vault or terrace roof."""
    k = Kit()
    w = rng.uniform(9, 15)
    d = rng.uniform(8, 12)
    floors = 1 + variant % 3
    wall_m = (PLASTER, SAND, PLASTER, TERRA)[variant % 4]
    roof_m = (TERRA, THATCH, TERRA, WOOD)[(variant // 2) % 4]
    fh = 3.4
    k.box((0, 0, -1.5), (w + 0.8, d + 0.8, 3.6), SAND)  # plinth (also bridges slopes)
    for f in range(floors):
        sw = w * (1 - 0.1 * f)
        sd = d * (1 - 0.12 * f)
        z0 = 0.3 + f * fh
        k.box((0, 0, z0 + fh / 2), (sw, sd, fh), wall_m)
        k.box((0, 0, z0 + fh - 0.1), (sw + 0.6, sd + 0.6, 0.25), WOOD if f else SAND)
        nwin = max(1, int(sw / 3.2))
        for j in range(nwin):
            px = -sw / 2 + (j + 0.5) * sw / nwin
            if f == 0 and j == nwin // 2:
                arch_void(k, (px, -sd / 2 - 0.02, z0), 1.3, 2.5, 0.2, "Y")
            else:
                arch_void(k, (px, -sd / 2 - 0.02, z0 + 0.9), 0.8, 1.6, 0.15, "Y")
            arch_void(k, (px, sd / 2 + 0.02, z0 + 0.9), 0.8, 1.6, 0.15, "Y")
        if f >= 1:
            # wooden balcony on the front
            k.box((0, -sd / 2 - 0.6, z0 + 0.05), (sw * 0.7, 1.2, 0.15), WOOD)
            k.box((0, -sd / 2 - 1.15, z0 + 0.6), (sw * 0.7, 0.1, 0.9), WOOD)
    top = 0.3 + floors * fh
    sw, sd = w * (1 - 0.1 * (floors - 1)), d * (1 - 0.12 * (floors - 1))
    style = variant % 3
    if style == 0:
        barrel(k, (0, 0, top), sw * 0.96, sd * 0.42, roof_m, "X", 14)
        for j in range(3):
            k.kalash(-sw * 0.3 + j * sw * 0.3, 0, top + sd * 0.4, 0.28, GOLD)
    elif style == 1:
        k.box((0, 0, top + 0.5), (sw + 0.2, sd + 0.2, 1.0), wall_m)
        k.box((0, 0, top + 0.3), (sw - 0.6, sd - 0.6, 0.8), wall_m)
        k.box((sw * 0.25, sd * 0.15, top + 1.6), (sw * 0.4, sd * 0.5, 2.2), wall_m)
        barrel(k, (sw * 0.25, sd * 0.15, top + 2.7), sw * 0.42, sd * 0.24, roof_m, "X", 12)
    else:
        pyramid(k, (0, 0, top), sw + 0.8, sd + 0.8, min(sw, sd) * 0.45, roof_m)
        k.kalash(0, 0, top + min(sw, sd) * 0.42, 0.3, GOLD)
    return k


def k_temple(rng, big):
    k = Kit()
    sw = 7.0 if big else 4.5
    sh = 20.0 if big else 12.0
    k.box((0, 0, -1), (sw * 2.4, sw * 2.4, 3.2), SAND)
    k.box((0, 0, 0.6 + 2.4), (sw * 1.35, sw * 1.35, 4.8), SAND)
    k.box((0, -sw * 0.95, 2.8), (sw * 0.9, sw * 0.7, 4.4), SAND)   # porch
    for sx in (-1, 1):
        k.box((sx * sw * 0.38, -sw * 1.28, 2.8), (0.5, 0.5, 4.4), SAND)
    k.box((0, -sw * 0.95, 5.15), (sw * 1.0, sw * 0.8, 0.4), SAND)
    arch_void(k, (0, -sw * 0.68, 0.6), sw * 0.32, sw * 0.55, 0.2, "Y")
    k.shikhara(0, 0, 5.4, sw * 1.2, sh, SAND, tiers=10, cap=GOLD)
    k.stairs(0, -sw * 1.3, -0.4, sw * 0.6, 3, 0.33, 0.45, SAND)
    flag(k, 0, 0.4, 5.4 + sh + 1.6, 4.0, SSAFF, WOOD, 0.9, 0.3)
    return k


def k_arena(rng):
    """Malla-ranga: sunken earth ring, parapet, tiered stands in four arcs, outer arcaded wall,
    four torana entries, flag masts with garlands, Kamsa's royal mancha on the north and a musicians' stage south."""
    k = Kit()
    R_PIT, R_IN, R_OUT, TIERS = 13.0, 16.0, 34.0, 12
    rise = 0.6
    run = (R_OUT - R_IN) / TIERS
    # pit: earth floor sunk 1.4 m, stone parapet ring
    revolve(k, [(0.0, -1.4), (R_PIT, -1.4)], (0, 0, 0), EARTH, 48)
    revolve(k, [(R_PIT, -1.45), (R_PIT, 0.55), (R_PIT + 0.7, 0.55), (R_PIT + 0.7, -0.05)], (0, 0, 0), SAND, 48)
    revolve(k, [(R_PIT + 0.7, -0.02), (R_IN, -0.02)], (0, 0, 0), EARTH, 48)
    k.stairs(0, -(R_PIT - 1.1), -1.4, 2.4, 3, 0.47, 0.5, SAND, 1)
    k.stairs(0, R_PIT - 1.1, -1.4, 2.4, 3, 0.47, 0.5, SAND, -1)
    # stands: 4 arcs with 4 entry gaps (N gap filled by the mancha)
    gap = math.radians(9)
    prof = [(R_IN, -0.1), (R_IN, rise)]
    for t in range(1, TIERS):
        prof += [(R_IN + t * run, rise * t), (R_IN + t * run, rise * (t + 1))]
    prof += [(R_OUT, rise * TIERS), (R_OUT, -0.1)]
    for q in range(4):
        a0 = q * math.pi / 2 + gap
        a1 = (q + 1) * math.pi / 2 - gap
        revolve(k, prof, (0, 0, 0), SAND, 22, a0, a1)
    # festive cloth runners draped over a few tier edges
    for t, cm in ((2, SRED), (5, SSAFF), (8, SRED), (10, SGREEN)):
        rr = R_IN + t * run
        for q in range(4):
            a0 = q * math.pi / 2 + gap + 0.02
            a1 = (q + 1) * math.pi / 2 - gap - 0.02
            revolve(k, [(rr - 0.9, rise * t + 0.03), (rr + 0.02, rise * t + 0.03), (rr + 0.02, rise * t - 0.45)], (0, 0, 0), cm, 22, a0, a1, False)
    # outer arcaded wall
    H = rise * TIERS + 3.2
    for q in range(4):
        a0 = q * math.pi / 2 + gap
        a1 = (q + 1) * math.pi / 2 - gap
        revolve(k, [(R_OUT, -0.5), (R_OUT + 1.2, -0.5), (R_OUT + 1.2, H), (R_OUT + 1.5, H), (R_OUT + 1.5, H + 0.4),
                    (R_OUT - 0.2, H + 0.4), (R_OUT - 0.2, rise * TIERS)], (0, 0, 0), SAND, 22, a0, a1)
        n = 9
        for i in range(n):
            a = a0 + (a1 - a0) * (i + 0.5) / n
            x, y = math.cos(a) * (R_OUT + 1.25), math.sin(a) * (R_OUT + 1.25)
            k.box((x, y, 2.4), (0.25, 2.4, 3.6), SHADOW, a)        # outer arcade niches
            k.cyl((x, y, 4.2), 1.2, 1.2, 0.25, SHADOW, 10, mlib.Matrix.Rotation(a, 4, "Z") @ mlib.Matrix.Rotation(math.pi / 2, 4, "Y"))
        # flag masts on the wall crown, garlands between them
        n = 6
        pts = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            x, y = math.cos(a) * (R_OUT + 0.6), math.sin(a) * (R_OUT + 0.6)
            flag(k, x, y, H + 0.4, 5.5, (SSAFF, SRED, SSAFF, SGREEN)[(i + q) % 4], WOOD, 1.0, a + math.pi / 2)
            pts.append((x, y, H + 3.9))
        for p0, p1 in zip(pts, pts[1:]):
            garland(k, p0, p1, 1.0, MARI, 16, 0.17, alt=SRED)
    # torana entries at E, S, W (N is the royal mancha)
    for q, a in enumerate((0.0, -math.pi / 2, math.pi)):
        x, y = math.cos(a) * (R_OUT + 1.5), math.sin(a) * (R_OUT + 1.5)
        yaw = a + math.pi / 2
        for s in (-1, 1):
            px, py = x + math.cos(yaw) * s * 3.6, y + math.sin(yaw) * s * 3.6
            k.box((px, py, H / 2 + 1), (1.4, 1.4, H + 2), SAND, yaw)
            k.kalash(px, py, H + 2, 0.45, GOLD)
        for j, zz in enumerate((H - 0.4, H + 0.8)):
            k.box((x, y, zz), (9.6 - j, 1.0, 0.5), SAND, yaw)
        k.box((x, y, H - 1.2), (7.0, 0.2, 0.25), GOLD, yaw)
        garland(k, (x + math.cos(yaw) * -3.2, y + math.sin(yaw) * -3.2, H - 1.4), (x + math.cos(yaw) * 3.2, y + math.sin(yaw) * 3.2, H - 1.4), 1.3, MARI, 14, 0.18, alt=SRED)
    # royal mancha (north): raised dais on pillars over the stands, canopy, gold dome
    my = R_IN + 4.5
    zt = rise * 7
    k.box((0, my + 6, zt / 2), (16, 14, zt), SAND)
    k.box((0, my + 6, zt + 0.25), (17, 15, 0.5), MARBLE)
    k.box((0, my - 1.0, zt + 0.25), (17.2, 0.3, 0.55), GOLD)
    k.stairs(0, my - 1, 0, 5, 7, rise, 0.55, SAND)
    for sx in (-6.5, -2.2, 2.2, 6.5):
        for sy in (my + 0.3, my + 11):
            k.column(sx, sy, zt + 0.5, 4.0, 0.32, SAND, GOLD)
    k.box((0, my + 6, zt + 0.5 + 7.2), (17, 13, 0.8), SAND)
    k.box((0, my + 6, zt + 0.5 + 7.75), (17.6, 13.6, 0.3), ENAMEL)
    k.box((0, my - 0.5, zt + 0.5 + 6.2), (16, 0.15, 1.2), SRED)                    # hanging valance
    k.dome(0, my + 6, zt + 8.4, 4.6, GOLD, 12)
    for sx in (-1, 1):
        chhatri(k, sx * 7.5, my + 6, zt + 8.4, 0.8, SAND, GOLD, GOLD, base=False)
    k.box((0, my + 8, zt + 1.4), (3.2, 2.2, 1.8), GOLD)                            # throne block
    k.box((0, my + 9.0, zt + 3.0), (3.2, 0.4, 2.2), RED)
    k.box((0, my + 12.4, zt + 3.4), (16, 0.3, 5.6), SRED)                           # back drape
    # musicians' stage (south), lower, with a cloth canopy
    sy = -(R_IN + 3)
    k.box((0, sy - 2, 1.2), (10, 6, 2.4), SAND)
    for sx in (-4.5, 4.5):
        for yy in (sy - 4.6, sy + 0.6):
            k.box((sx, yy, 4.6), (0.25, 0.25, 4.4), WOOD)
    pyramid(k, (0, sy - 2, 6.8), 10.6, 6.6, 2.2, SSAFF)
    # cloth awnings over parts of the stands (E and W arcs)
    for a in (math.radians(35), math.radians(145), math.radians(215), math.radians(250)):
        for j in range(3):
            aa = a + math.radians(-11 + 11 * j)
            x, y = math.cos(aa) * (R_OUT - 3), math.sin(aa) * (R_OUT - 3)
            k.box((x, y, rise * TIERS + 2.0), (0.2, 0.2, 6.0), WOOD)
            x, y = math.cos(aa) * (R_OUT - 9), math.sin(aa) * (R_OUT - 9)
            k.box((x, y, 7.9), (0.2, 0.2, 8.6), WOOD)
        x, y = math.cos(a) * (R_OUT - 6), math.sin(a) * (R_OUT - 6)
        k.box((x, y, 12.25), (9, 14, 0.12), (SRED, SSAFF, SGREEN, SSAFF)[int(a * 3) % 4], a)
    # inner face of the crown wall: red and gold string courses, arched niches between pilasters
    zt = rise * TIERS
    for q in range(4):
        a0 = q * math.pi / 2 + gap
        a1 = (q + 1) * math.pi / 2 - gap
        revolve(k, [(R_OUT - 0.05, zt + 0.35), (R_OUT - 0.05, zt + 0.75)], (0, 0, 0), RED, 22, a0, a1, False)
        revolve(k, [(R_OUT - 0.06, H - 0.55), (R_OUT - 0.06, H - 0.3)], (0, 0, 0), GOLD, 22, a0, a1, False)
        n = 10
        for i in range(n):
            a = a0 + (a1 - a0) * (i + 0.5) / n
            x, y = math.cos(a) * (R_OUT - 0.02), math.sin(a) * (R_OUT - 0.02)
            m = mlib.Matrix.Translation((x, y, 0)) @ mlib.Matrix.Rotation(a, 4, "Z")
            k.box((x, y, zt + 1.75), (0.12, 1.1, 1.3), SHADOW, a)
            k.cyl((x, y, zt + 2.4), 0.55, 0.55, 0.12, SHADOW, 10, mlib.Matrix.Rotation(a, 4, "Z") @ mlib.Matrix.Rotation(math.pi / 2, 4, "Y"))
            aa = a + (a1 - a0) / n / 2
            k.box((math.cos(aa) * (R_OUT - 0.15), math.sin(aa) * (R_OUT - 0.15), zt + 1.6), (0.3, 0.5, 3.2), SAND, aa)
    # marigold rope round the pit on short posts, lamp pillars at the four pit stairs
    n = 16
    pts = []
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        x, y = math.cos(a) * (R_PIT + 0.35), math.sin(a) * (R_PIT + 0.35)
        k.cyl((x, y, 1.0), 0.09, 0.07, 0.9, WOOD, 8)
        k.kalash(x, y, 1.45, 0.14, GOLD)
        pts.append((x, y, 1.35))
    for i in range(n):
        if i in (3, 4, 11, 12):        # leave the N and S stair openings free
            continue
        garland(k, pts[i], pts[(i + 1) % n], 0.35, MARI, 14, 0.08, alt=SRED)
    for a in (0.0, math.pi / 2, math.pi, -math.pi / 2):
        for s in (-1, 1):
            aa = a + s * 0.16
            x, y = math.cos(aa) * (R_PIT + 2.0), math.sin(aa) * (R_PIT + 2.0)
            k.lathe([(0.35, 0), (0.3, 0.3), (0.16, 0.5), (0.13, 2.6), (0.42, 2.8), (0.38, 2.95), (0.1, 3.05)], (x, y, 0.0), SAND, 12)
            k.lathe([(0.3, 0), (0.18, 0.12), (0.06, 0.3)], (x, y, 3.0), GOLD, 10)
    # racks of wrestling maces (gada) and clubs at the east and west of the pit
    for a in (0.18, math.pi - 0.18):
        cx, cy = math.cos(a) * (R_PIT + 2.2), math.sin(a) * (R_PIT + 2.2)
        yaw = a + math.pi / 2
        ca, sa = math.cos(yaw), math.sin(yaw)
        for sgn in (-1, 1):
            k.box((cx + ca * sgn * 1.3, cy + sa * sgn * 1.3, 0.8), (0.12, 0.12, 1.6), WOOD)
        k.box((cx, cy, 1.45), (2.8, 0.12, 0.1), WOOD, yaw)
        for j in range(5):
            t = -1.0 + 0.5 * j
            px, py = cx + ca * t, cy + sa * t
            k.limb((px, py, 0.05), (px + math.cos(a) * 0.25, py + math.sin(a) * 0.25, 1.45), 0.035, 0.03, WOOD, 6)
            k.blob((px + math.cos(a) * 0.3, py + math.sin(a) * 0.3, 1.62), 0.2 if j % 2 else 0.15, GOLD if j % 2 else BARK, 1, 0.0)
    # pair of kettle drums (nagara) on the musicians' stage
    for sx in (-1.6, 1.6):
        k.lathe([(0.05, 0), (0.55, 0.15), (0.7, 0.55), (0.68, 0.85), (0.0, 0.86)], (sx, sy - 2, 2.4), BRONZE, 16)
    return k


def k_fg_pavilion(rng):
    """Dawn-camera foreground: a carved riverside kiosk on the south bank. Local +Y is the view direction and
    the camera stands at (0, 0, FG_FLOOR + FG_EYE). Two carved pillars frame the left and right edges and two
    marigold swags dip into the top of frame; a brass lamp and a heap of flowers sit at the lower left."""
    k = Kit()
    fz = FG_FLOOR
    k.box((0, 0.0, fz / 2 - 1.0), (8, 10.4, fz + 2.0), SAND)                 # kiosk plinth (edge at y=5.2)
    k.box((0, 0.0, fz + 0.1), (8.4, 10.8, 0.2), SAND)
    k.box((0, 5.35, fz - 0.6), (8.6, 0.3, 0.5), GOLD)
    for i in range(3):
        arch_void(k, (-2.4 + 2.4 * i, 5.35, fz - 6.0), 1.4, 3.6, 0.2, "Y")
    # one carved pillar entering the left edge of frame, a lintel corner above it, a garland down the pillar
    PX, PY, LZ = -1.72, 3.4, 3.6
    k.box((PX, PY, fz + 0.45), (0.8, 0.8, 0.7), SAND)
    k.lathe([(0.3, 0), (0.28, 0.25), (0.22, 0.4), (0.26, 0.6), (0.2, 0.8), (0.21, 2.0), (0.27, 2.15), (0.18, 2.3),
             (0.31, 2.5), (0.4, LZ - 0.8 - 0.25)], (PX, PY, fz + 0.8), SAND, 16, 0.05, 8)
    k.box((PX, PY, fz + LZ - 0.13), (0.95, 0.95, 0.26), SAND)
    k.box((PX - 1.5, PY, fz + LZ + 0.35), (3.6, 0.9, 0.7), SAND)
    k.box((PX - 1.5, PY - 0.47, fz + LZ + 0.08), (3.6, 0.08, 0.08), GOLD)
    for sx in (-1, 1):
        k.box((sx * 2.9, -3.2, fz + LZ / 2 + 0.2), (0.6, 0.6, LZ), SAND)
    k.box((0, -1.0, fz + LZ + 0.95), (6.6, 6.0, 0.4), SAND)                   # roof slab behind the camera
    garland(k, (PX + 0.3, PY - 0.28, fz + LZ - 0.1), (PX + 0.3, PY - 0.28, fz + 0.9), 0.0, MARI, 64, 0.03, alt=SSAFF, sub=2, alt_every=6)
    # heap of marigolds and a brass lamp at the lower left
    for _ in range(22):
        ellip(k, (-1.9 + rng.uniform(-0.4, 0.4), 3.3 + rng.uniform(-0.35, 0.35), fz + 0.25 + rng.uniform(0, 0.22)),
              (0.09, 0.09, 0.075), MARI if rng.random() < 0.8 else SRED, 1)
    k.lathe([(0.2, 0), (0.07, 0.12), (0.05, 0.42), (0.24, 0.5), (0.04, 0.56)], (-1.35, 3.6, fz + 0.2), GOLD, 12)
    return k


def k_mannequin():
    k = Kit()
    for sx in (-1, 1):
        k.limb((sx * 0.13, 0, 0.0), (sx * 0.15, 0.05, 0.92), 0.085, 0.07, TERRA, 8)
        k.limb((sx * 0.22, 0, 1.42), (sx * 0.45, -0.25, 1.1), 0.065, 0.05, TERRA, 8)
        k.limb((sx * 0.45, -0.25, 1.1), (sx * 0.38, -0.45, 1.35), 0.05, 0.045, TERRA, 8)
    ellip(k, (0, 0, 1.18), (0.2, 0.14, 0.33), TERRA, 2)
    ellip(k, (0, 0, 0.95), (0.19, 0.14, 0.12), SRED, 1)
    ellip(k, (0, 0, 1.68), (0.11, 0.12, 0.14), TERRA, 2)
    return k


def k_banyan(rng, h):
    k = Kit()
    tree(k, 0, 0, 0, h, rng, 1.3, FOLIAGE, banyan=True)
    return k


def k_kadamba(rng, h):
    k = Kit()
    kadamba(k, 0, 0, 0, h, rng)
    return k


def k_tree(rng, h):
    k = Kit()
    tree(k, 0, 0, 0, h, rng, rng.uniform(0.9, 1.15))
    return k


def k_palm(rng, h):
    k = Kit()
    lean = rng.uniform(0.6, 1.4)
    pts = [mlib.Vector((0, 0, -0.3))]
    for i in range(1, 6):
        t = i / 5
        pts.append(mlib.Vector((lean * t * t, 0, h * t)))
    for a, b in zip(pts, pts[1:]):
        k.limb(a, b, 0.26, 0.2, BARK, 8)
    top = pts[-1]
    for i in range(11):
        a = 2 * math.pi * i / 11
        tip = top + mlib.Vector((math.cos(a) * 3.4, math.sin(a) * 3.4, rng.uniform(-1.6, 0.6)))
        mid = top + (tip - top) * 0.5 + mlib.Vector((0, 0, 0.5))
        k.limb(top, mid, 0.35, 0.25, FOLIAGE, 4)
        k.limb(mid, tip, 0.25, 0.02, FOLIAGE, 4)
    return k


def k_reeds(rng):
    k = Kit()
    for i in range(5):
        reeds(k, rng.uniform(-4, 4), rng.uniform(-2, 2), 0, rng, 12, 1.8)
    return k


def k_boat(rng, i):
    k = Kit()
    boat(k, 0, 0, 0, (9.0, 12.0, 7.0)[i], i != 2, rng, (SRED, SSAFF, SRED)[i])
    if i == 1:
        k.box((0, 0, 3.2), (0.18, 0.18, 6.0), WOOD)          # mast
        k.box((0.3, 0, 4.4), (0.05, 3.4, 3.4), SWHITE)       # furled-sail cloth
    return k


def k_mooring():
    k = Kit()
    for j in range(3):
        k.cyl((j * 1.6, 0, 0.6), 0.14, 0.12, 2.4, WOOD, 8)
    k.box((1.6, -1.0, 0.18), (6, 2.2, 0.3), WOOD)
    return k


def k_cow():
    """Faceless cow silhouette for scale (body, legs, hump, horns)."""
    k = Kit()
    ellip(k, (0, 0, 1.15), (1.05, 0.42, 0.45), MARBLE, 2)
    ellip(k, (-0.55, 0, 1.55), (0.25, 0.22, 0.22), MARBLE, 1)
    ellip(k, (1.25, 0, 1.25), (0.32, 0.2, 0.22), MARBLE, 1)
    for dx in (-0.7, 0.7):
        for dy in (-0.22, 0.22):
            k.limb((dx, dy, 1.0), (dx, dy, 0.0), 0.08, 0.06, MARBLE, 6)
    for dy in (-0.12, 0.12):
        k.limb((1.3, dy, 1.42), (1.3, dy * 2.4, 1.75), 0.04, 0.01, BARK, 5)
    return k


# ---------------------------------------------------------------- layout
def build():
    w = WB("Mathura", 108)
    r = w.rng
    mlib.LOOK["MAT_Water"] = ((0.012, 0.045, 0.06), 0.04, 0.0, 0.0, 0.0)   # the dark Yamuna (Kalindi) mirrors the dawn sky
    mlib.materials(haze_rgb=(0.95, 0.80, 0.65), haze_dist=900, haze_max=0.75, haze_strength=1.0)

    w.piece("land", k_land(), "3.2 km river plain, palace height and far hills")
    w.put("land")
    w.piece("yamuna", k_river(), "Yamuna water plane")
    w.put("yamuna")

    # ghats along the north bank
    w.piece("ghat_seg", k_ghat_seg(r), "40 m stepped riverfront with burj buttresses")
    w.piece("ghat_chhatri", k_ghat_chhatri(), "open pavilion for ghat buttresses")
    bank_y = RIVER_Y + RIVER_HALF + 3.0
    for i in range(-9, 10):
        x = i * 40.0
        w.put("ghat_seg", x, bank_y + 3.0, 0, 0)
        if i % 2 == 0 and i != 0:
            w.put("ghat_chhatri", x + 20, bank_y + 3.0 - 13.0, CITY_Z + 2.05, r.uniform(-3, 3))

    # ramparts
    w.piece("rampart_seg", k_rampart_seg(), "40 m sandstone curtain wall with merlons")
    w.piece("bastion", k_bastion(), "round bastion with a chhatri")
    w.piece("great_gate", k_great_gate(), "the great river gate")

    def wall_line(a, b, skip_gate=False):
        ax, ay = a
        bx, by = b
        L = math.hypot(bx - ax, by - ay)
        n = int(round(L / 40.0))
        yaw = math.degrees(math.atan2(by - ay, bx - ax))
        for j in range(n):
            t = (j + 0.5) / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if skip_gate and abs(x - GATE_X) < 22:
                continue
            w.put("rampart_seg", x, y, ground(x, y) - 0.3, yaw, L / n / 40.0)
        for j in range(0, n + 1, 2):
            t = j / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if skip_gate and abs(x - GATE_X) < 25:
                continue
            w.put("bastion", x, y, ground(x, y) - 0.3)

    wall_line((-WALL_X + 30, FRONT_Y), (WALL_X - 30, FRONT_Y), True)
    wall_line((WALL_X - 30, FRONT_Y), (WALL_X, BACK_Y - 30))
    wall_line((WALL_X, BACK_Y - 30), (-WALL_X, BACK_Y - 30))
    wall_line((-WALL_X, BACK_Y - 30), (-WALL_X + 30, FRONT_Y))
    w.put("great_gate", GATE_X, FRONT_Y, CITY_Z - 2.0, 0)
    w.piece("rampart_short", k_rampart_seg(20.0), "20 m curtain wall closing the rampart to the gate towers")
    for sx in (-1, 1):
        x = GATE_X + sx * 30.0
        w.put("rampart_short", x, FRONT_Y, ground(x, FRONT_Y) - 0.3, 0)
    # grand stair in front of the gate (marble landing)
    k = Kit()
    k.box((0, 0, CITY_Z - 2.8), (30, 22, 5.6), SAND)
    k.box((0, 0, CITY_Z + 0.12), (30, 22, 0.25), MARBLE)
    for sx in (-1, 1):
        k.column(sx * 13, -10, CITY_Z + 0.2, 7, 0.45, SAND, GOLD)
        k.kalash(sx * 13, -10, CITY_Z + 0.2 + 9.6, 0.5, GOLD)
    w.piece("gate_forecourt", k, "marble forecourt with lamp columns before the river gate")
    w.put("gate_forecourt", GATE_X, FRONT_Y - 18, 0)
    gate_trees = [(-21.0, FRONT_Y - 9.0), (21.0, FRONT_Y - 9.0)]

    # Kamsa's palace-fortress on the height
    w.piece("kamsa_palace", k_kamsa_palace(r), "citadel walls, terraced plinths, columned hall, chaitya vaults, twin towers")
    hz = ground(*HILL)
    w.put("kamsa_palace", HILL[0], HILL[1], hz - 0.2, 0)

    # malla-ranga
    w.piece("malla_ranga", k_arena(r), "wrestling arena: sunken pit, tiered stands, royal mancha, toranas, flags, garlands")
    w.put("malla_ranga", ARENA[0], ARENA[1], ground(*ARENA), 0)
    w.piece("mannequin", k_mannequin(), "faceless scale figure (wrestler stand-in)")
    az = ground(*ARENA) - 1.4
    w.put("mannequin", ARENA[0] - 2.0, ARENA[1] + 1.0, az, 70, 1.05)
    w.put("mannequin", ARENA[0] + 1.6, ARENA[1] - 0.5, az, 250, 1.25)

    # temples
    w.piece("temple_big", k_temple(r, True), "nagara shrine, large")
    w.piece("temple_small", k_temple(r, False), "nagara shrine, small")
    temples = [(-60, 120, "temple_big"), (90, 150, "temple_small"), (-300, 110, "temple_small"),
               (320, 140, "temple_big"), (40, 470, "temple_big"), (-330, 560, "temple_small"), (300, 560, "temple_small"),
               (-150, 175, "temple_small")]
    for x, y, nm in temples:
        w.put(nm, x, y, ground(x, y) - 0.2, r.uniform(-4, 4))
    # small shrines on the ghats
    for x in (-250, -90, 130, 290):
        w.put("temple_small", x, bank_y + 3.0 + 1.5, CITY_Z - 0.1, 0, 0.8)

    # houses
    NH = 10
    for i in range(NH):
        w.piece(f"house_{i}", k_house(r, i), "town house variant")
    keep_out = [(HILL[0], HILL[1], 82), (ARENA[0], ARENA[1], 48)] + [(x, y, 16) for x, y, _ in temples]
    placed = 0
    tries = 0
    while placed < 520 and tries < 8000:
        tries += 1
        x = r.uniform(-WALL_X + 14, WALL_X - 14)
        y = r.uniform(FRONT_Y + 14, BACK_Y - 44)
        if abs(x - GATE_X) < 10 or abs(y - 230) < 6:           # main avenue and cross street
            continue
        if any(math.hypot(x - a, y - b) < rad for a, b, rad in keep_out):
            continue
        if abs(x - GATE_X) < 24 and y < FRONT_Y + 30:
            continue
        hx = math.hypot(x - HILL[0], y - HILL[1])
        if 82 <= hx < 150 and r.random() < 0.5:
            continue
        yaw = r.choice((0, 0, 0, 90, 180, 270)) + r.uniform(-3, 3)
        w.put(f"house_{r.randrange(NH)}", x, y, ground(x, y) - 0.15, yaw, r.uniform(0.9, 1.15))
        placed += 1
    # suburbs outside the walls (east and west along the river terrace)
    for _ in range(140):
        side = r.choice((-1, 1))
        x = side * r.uniform(WALL_X + 30, 900)
        y = r.uniform(20, 380)
        w.put(f"house_{r.randrange(NH)}", x, y, ground(x, y) - 0.2, r.uniform(0, 360), r.uniform(0.8, 1.0))

    # trees
    w.piece("banyan_a", k_banyan(r, 18), "banyan with aerial roots")
    w.piece("banyan_b", k_banyan(r, 24), "great banyan")
    for i in range(3):
        w.piece(f"kadamba_{i}", k_kadamba(r, r.uniform(10, 15)), "kadamba with orange ball flowers")
    for i in range(3):
        w.piece(f"tree_{i}", k_tree(r, r.uniform(9, 14)), "broadleaf (neem/ashoka stand-in)")
    for i in range(2):
        w.piece(f"palm_{i}", k_palm(r, r.uniform(10, 14)), "tal palm")
    w.piece("reeds", k_reeds(r), "river reeds clump")
    trees = ["kadamba_0", "kadamba_1", "kadamba_2", "tree_0", "tree_1", "tree_2", "palm_0", "palm_1"]
    for _ in range(330):
        x = r.uniform(-1100, 1100)
        y = r.uniform(-20, 1100)
        inside = -WALL_X < x < WALL_X and FRONT_Y < y < BACK_Y
        if inside and r.random() < 0.55:
            continue
        if math.hypot(x - ARENA[0], y - ARENA[1]) < 45 or abs(x - GATE_X) < 18:
            continue
        if ground(x, y) < 1.0:
            continue
        w.put(r.choice(trees), x, y, ground(x, y) - 0.3, r.uniform(0, 360), r.uniform(0.85, 1.3))
    for (x, y), nm in zip(gate_trees, ("kadamba_0", "kadamba_2")):
        w.put(nm, x, y, CITY_Z - 0.2, r.uniform(0, 360), 1.1)
    # banyans and kadambas along the river terrace between ghats and rampart
    for i in range(-8, 9):
        x = i * 46 + r.uniform(-8, 8)
        if abs(x - GATE_X) < 26:
            continue
        nm = "banyan_a" if i % 3 == 0 else r.choice(["kadamba_0", "kadamba_1", "kadamba_2"])
        w.put(nm, x, FRONT_Y - 14 + r.uniform(-3, 3), CITY_Z - 0.2, r.uniform(0, 360), r.uniform(0.9, 1.1))
    # palace hill gardens
    for _ in range(26):
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(70, 120)
        x, y = HILL[0] + math.cos(a) * d, HILL[1] + math.sin(a) * d
        w.put(r.choice(trees[:6]), x, y, ground(x, y) - 0.3, r.uniform(0, 360), r.uniform(0.9, 1.2))
    # south bank (camera side) vegetation
    sb = RIVER_Y - RIVER_HALF
    for _ in range(140):
        x = r.uniform(-900, 1100)
        y = r.uniform(sb - 260, sb - 14)
        if ground(x, y) < 0.8:
            continue
        w.put(r.choice(trees + ["banyan_a"]), x, y, ground(x, y) - 0.3, r.uniform(0, 360), r.uniform(0.9, 1.3))
    for _ in range(160):
        x = r.uniform(-700, 900)
        side = r.choice((-1, 1))
        y = RIVER_Y + side * (RIVER_HALF + r.uniform(1, 6))
        if side > 0 and -390 < x < 390:
            continue
        w.put("reeds", x, y, 0.0, r.uniform(0, 360), r.uniform(0.8, 1.3))

    # boats
    for i in range(3):
        w.piece(f"boat_{i}", k_boat(r, i), "river boat variant")
    w.piece("mooring", k_mooring(), "mooring posts and plank jetty")
    for _ in range(26):
        x = r.uniform(-500, 600)
        y = r.uniform(RIVER_Y - 80, RIVER_Y + 95)
        w.put(f"boat_{r.randrange(3)}", x, y, -0.05, r.uniform(-25, 25) + r.choice((0, 180)), r.uniform(0.9, 1.1))
    for x in (-200, -40, 60, 220):
        w.put("boat_0", x + 6, bank_y - 22, -0.05, 90 + r.uniform(-10, 10))

    # cows for scale on the far terrace and south bank
    w.piece("cow", k_cow(), "faceless cow silhouette for scale")
    for _ in range(10):
        x = r.uniform(-300, 300)
        w.put("cow", x, FRONT_Y - 10 + r.uniform(-4, 4), CITY_Z, r.uniform(0, 360))

    # foreground pavilion and bank dressing for the dawn camera on the south bank
    (cx, cy, cz), (tx, ty, _) = SHOTS["dawn"]["cam"][0], SHOTS["dawn"]["cam"][1]
    L = math.hypot(tx - cx, ty - cy)
    fx, fy = (tx - cx) / L, (ty - cy) / L
    lx, ly = -fy, fx
    yaw = math.degrees(math.atan2(fy, fx)) - 90.0
    gz = ground(cx, cy)
    w.piece("fg_pavilion", k_fg_pavilion(r), "south-bank camera kiosk: carved pillars, marigold swags, lamp")
    w.put("fg_pavilion", cx, cy, gz, yaw)
    sbank = RIVER_Y - RIVER_HALF
    w.piece("ghat_plain", k_ghat_seg(r, False), "40 m stepped riverfront without buttresses")
    for dx in (-40, 0, 40):
        w.put("ghat_plain", cx + dx, sbank - 6.0, 0, 180)   # south-bank ghat below the kiosk
    for fwd, side, nm, s in ((10, 24, "banyan_b", 0.9), (16, -22, "kadamba_1", 1.2), (26, 14, "reeds", 1.0), (30, -8, "reeds", 1.2),
                             (24, -16, "reeds", 1.0), (34, 4, "reeds", 1.3)):
        x, y = cx + fx * fwd + lx * side, cy + fy * fwd + ly * side
        w.put(nm, x, y, ground(x, y) - 0.3, r.uniform(0, 360), s)
    wy = RIVER_Y - RIVER_HALF - 4.0
    w.put("mooring", cx - 40, wy - 2, -0.2, 90)
    for fwd, side, nm in ((70, -14, "boat_1"), (95, 26, "boat_0"), (130, -40, "boat_0"), (160, 8, "boat_2"), (190, -70, "boat_1"),
                          (210, 55, "boat_0"), (120, 60, "boat_2")):
        x, y = cx + fx * fwd + lx * side, cy + fy * fwd + ly * side
        w.put(nm, x, y, -0.05, r.uniform(-30, 30) + r.choice((0, 180)), 1.1)
    return w


SHOTS = {
    # name: camera, sky/sun, haze, post
    "dawn": dict(cam=((FG_CAM[0], FG_CAM[1], None), (-20.0, 330.0, 14.0), 38, -0.05, 0.0),
                 sun=dict(sun_elev=6, sun_azim=84, zenith=(0.16, 0.32, 0.62), horizon=(1.0, 0.68, 0.38), glow=(1.0, 0.58, 0.26),
                          glow_power=2.5, glow_strength=1.1, sun_strength=6.5, sun_rgb=(1.0, 0.54, 0.22), sky_strength=0.75, curve=0.9),
                 haze=((1.0, 0.76, 0.55), 1000, 0.55, 1.0), exposure=0.0,
                 post=dict(bloom=0.22, haze=(0.04, (1.0, 0.86, 0.70)), warm=0.05, vignette=0.25,
                           mist=(0.32, 0.575, 0.06, (1.0, 0.86, 0.70)),
                           sky=dict(top=(0.42, 0.55, 0.74), bottom=(1.0, 0.80, 0.56), horizon=0.5, gamma=0.8, clouds=0.55,
                                    cloud_col=(1.0, 0.86, 0.66), cloud_shade=(0.62, 0.55, 0.66), band=(0.02, 0.42), seed=11))),
    "pit": dict(cam=((ARENA[0] + 5.5, ARENA[1] - 10.5, None), (ARENA[0] - 1.0, ARENA[1] + 22.0, 6.5), 26, 0.0, 0.0),
                sun=dict(sun_elev=30, sun_azim=120, zenith=(0.12, 0.26, 0.60), horizon=(0.95, 0.78, 0.60), glow=(1.0, 0.75, 0.45),
                         glow_power=6.0, glow_strength=0.6, sun_strength=5.0, sun_rgb=(1.0, 0.64, 0.34), sky_strength=1.0),
                haze=((0.98, 0.82, 0.66), 600, 0.6, 1.0), exposure=-0.1,
                post=dict(bloom=0.2, haze=(0.03, (1.0, 0.88, 0.74)), warm=0.05, vignette=0.28,
                          sky=dict(top=(0.30, 0.48, 0.75), bottom=(0.98, 0.86, 0.68), horizon=0.55, gamma=0.9, clouds=0.5,
                                   cloud_col=(1.0, 0.95, 0.86), cloud_shade=(0.66, 0.66, 0.76), band=(0.0, 0.45), seed=9))),
    "gate": dict(cam=((10.0, -13.0, 6.9), (-1.0, 42.0, 18.5), 24, 0.0, 0.0),
                 sun=dict(sun_elev=7, sun_azim=95, zenith=(0.16, 0.32, 0.62), horizon=(1.0, 0.68, 0.38), glow=(1.0, 0.58, 0.26),
                          glow_power=2.5, glow_strength=1.1, sun_strength=6.5, sun_rgb=(1.0, 0.56, 0.24), sky_strength=0.75, curve=0.9),
                 haze=((1.0, 0.76, 0.55), 800, 0.55, 1.0), exposure=0.0,
                 post=dict(bloom=0.22, haze=(0.04, (1.0, 0.86, 0.70)), warm=0.05, vignette=0.25,
                           sky=dict(top=(0.40, 0.54, 0.74), bottom=(1.0, 0.80, 0.56), horizon=0.75, gamma=0.8, clouds=0.5,
                                    cloud_col=(1.0, 0.86, 0.66), cloud_shade=(0.62, 0.55, 0.66), band=(0.02, 0.5), seed=17))),
    "arena": dict(cam=((ARENA[0] + 29.1, ARENA[1] - 10.6, None), (ARENA[0] - 30.0, ARENA[1] + 4.0, 5.0), 22, -0.03, 0.0),
                  sun=dict(sun_elev=34, sun_azim=150, zenith=(0.12, 0.26, 0.60), horizon=(0.95, 0.78, 0.60), glow=(1.0, 0.75, 0.45),
                           glow_power=6.0, glow_strength=0.6, sun_strength=5.0, sun_rgb=(1.0, 0.66, 0.36), sky_strength=1.0),
                  haze=((0.98, 0.82, 0.66), 600, 0.65, 1.0), exposure=-0.1,
                  post=dict(bloom=0.18, haze=(0.04, (1.0, 0.88, 0.74)), warm=0.05, vignette=0.22,
                            sky=dict(top=(0.30, 0.48, 0.75), bottom=(0.98, 0.86, 0.68), horizon=0.6, gamma=0.9, clouds=0.5,
                                     cloud_col=(1.0, 0.95, 0.86), cloud_shade=(0.66, 0.66, 0.76), band=(0.0, 0.45), seed=5))),
}


def main():
    opts = mlib.cli_args(os.path.join(HERE))
    out = opts["out"]
    w = build()
    renders = []
    if opts["render"]:
        for name, s in SHOTS.items():
            if opts["only"] and name not in opts["only"]:
                continue
            loc, tgt, lens, sy, sx = s["cam"]
            if loc[2] is None and name == "dawn":
                loc = (loc[0], loc[1], ground(loc[0], loc[1]) + FG_FLOOR + FG_EYE + 0.2)
            elif loc[2] is None and name == "pit":   # crouched eye height on the pit floor
                loc = (loc[0], loc[1], ground(*ARENA) - 1.4 + 1.0)
                tgt = (tgt[0], tgt[1], ground(*ARENA) + tgt[2])
            elif loc[2] is None:   # arena: seated eye height on tier 8
                loc = (loc[0], loc[1], ground(*ARENA) + 0.6 * 10 + 1.3)
                tgt = (tgt[0], tgt[1], ground(*ARENA) + tgt[2])
            w.sky(**s["sun"])
            mlib.set_haze(*s["haze"])
            w.camera(loc, tgt, lens, sy, sx, name="Cam_" + name)
            jpg = os.path.join(out, "renders", f"Mathura_{name}.jpg")
            dt = w.render(jpg, 1280, 720, opts["samples"], opts["pct"], s["exposure"], s["post"])
            renders.append({"name": name, "file": os.path.relpath(jpg, out), "seconds": dt, "samples": opts["samples"],
                            "res": [1280 * opts["pct"] // 100, 720 * opts["pct"] // 100]})
            print("RENDER", name, dt, "s", flush=True)
    if opts["blend"]:
        w.save_blend("/home/user/work/mathura_panchala/Mathura.blend")
    idx = w.write_outputs(out, renders, {"cameras": {k: {"loc": [c if c is not None else "pavilion eye" for c in v["cam"][0]], "target": v["cam"][1], "lens": v["cam"][2]} for k, v in SHOTS.items()}})
    print("DONE Mathura pieces", idx["kit_pieces"], "instances", idx["instances"], "scene_tris", idx["scene_tris"])


if __name__ == "__main__":
    main()
