"""Build one Mahabharat city in Blender, render a check frame and export the Unreal kit.

blender -b --factory-startup -P build_city.py -- <dwaraka|indraprastha|vrindavan> <outdir> [samples] [pct]

Each world follows its top-scored concept in world/concepts/concepts_150:
  dwaraka       concept 31  (ocean citadel at noon)
  indraprastha  concept 68  (terraced hanging gardens at sunset)
  vrindavan     concept 57  (Manasi Ganga pond shrines at dawn)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worldlib as wl  # noqa: E402
from worldlib import (BARK, BLUE, FOLIAGE, GOLD, GRASS, GROUND, MALA, MARBLE, MOSS, RED, SAFF, SAND, WATER, WOOD,  # noqa: E402,F401
                      Kit, World, tree)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
WORLD = argv[0] if argv else "dwaraka"
OUT = argv[1] if len(argv) > 1 else os.path.join(os.path.expanduser("~"), "MahabharatBuild", WORLD)
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
PCT = int(argv[3]) if len(argv) > 3 else 100


def noise2(x, y, seed=0):
    return (math.sin(x * 0.013 + seed) * math.cos(y * 0.011 - seed * 0.7) + 0.5 * math.sin(x * 0.031 + y * 0.027 + seed * 1.3)
            + 0.25 * math.sin(x * 0.07 - y * 0.06 + seed * 2.1))


# ------------------------------------------------------------------ DWARAKA
def dwaraka():
    w = World("Dwaraka", 31)
    w.mats = wl.materials(haze_rgb=(0.55, 0.72, 0.9), haze_dist=3000, haze_max=0.55, haze_strength=1.0)
    r = w.rng
    IX, IY, IR = 0.0, 520.0, 300.0  # island centre and fort radius

    k = Kit()
    k.plane((0, 0, 0), 16000, 16000, WATER)
    w.piece("sea", k)
    w.put("sea")

    k = Kit()

    def isl(x, y):
        d = math.hypot(x, y)
        return max(-6.0, 5.0 * (1 - (d / (IR + 60)) ** 6)) + 0.6 * noise2(x, y, 3)
    k.terrain(2 * IR + 220, 70, isl, SAND)
    w.piece("island", k)
    w.put("island", IX, IY)

    # fortress ring: walls between round bastions
    k = Kit()
    n = 18
    pts = [(IX + IR * math.cos(2 * math.pi * i / n), IY + IR * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        k.wall((a[0] - IX, a[1] - IY), (b[0] - IX, b[1] - IY), 18, 6, SAND)
    for x, y in pts:
        k.bastion(x - IX, y - IY, 9, 24, SAND)
    w.piece("fort_ring", k)
    w.put("fort_ring", IX, IY)

    # white gopuram towers (hero skyline)
    for i, (gw, gd, gh) in enumerate(((46, 34, 110), (34, 26, 82), (30, 22, 70))):
        k = Kit()
        k.gopuram(0, 0, 0, gw, gd, gh, MARBLE, tiers=9 + i % 2)
        w.piece(f"gopuram_{i}", k)
    for name, x, y, yaw in (("gopuram_0", -40, 470, 0), ("gopuram_1", -170, 560, 8), ("gopuram_2", -250, 470, -6),
                            ("gopuram_1", 70, 640, 4), ("gopuram_2", -95, 700, 0), ("gopuram_2", -300, 640, 12)):
        w.put(name, x, y, 3, yaw, 1.3)

    # golden shikhara cluster (Krishna's palace temples)
    for i, (sw, sh) in enumerate(((18, 52), (13, 38), (10, 28))):
        k = Kit()
        k.box((0, 0, 3), (sw * 1.6, sw * 1.6, 6), MARBLE)
        k.shikhara(0, 0, 6, sw, sh, GOLD, tiers=9, cap=GOLD)
        w.piece(f"gold_shikhara_{i}", k)
    spots = [(150, 470, 0), (190, 430, 1), (205, 500, 1), (120, 520, 2), (235, 460, 2), (170, 545, 1), (245, 540, 2),
             (110, 430, 2), (270, 500, 2), (215, 590, 1), (140, 600, 2)]
    for x, y, i in spots:
        w.put(f"gold_shikhara_{i}", x, y, 3, r.uniform(0, 90), 1.6)

    # palaces and houses inside the walls
    for i in range(6):
        k = Kit()
        k.house(0, 0, r.uniform(14, 30), r.uniform(12, 24), r.uniform(14, 36), MARBLE, r, trim=GOLD)
        w.piece(f"palace_{i}", k)
    placed = 0
    while placed < 170:
        a = r.uniform(0, 2 * math.pi)
        d = IR * math.sqrt(r.uniform(0.02, 0.85))
        x, y = IX + d * math.cos(a), IY + d * math.sin(a)
        if math.hypot(x + 40, y - 470) < 45 or (100 < x < 290 and 410 < y < 620):
            continue
        w.put(f"palace_{r.randrange(6)}", x, y, 3, r.choice((0, 90, 180, 270)) + r.uniform(-4, 4))
        placed += 1

    # sea causeway with toranas to the right of camera, and harbour pier
    k = Kit()
    k.box((0, 0, 1.2), (14, 1, 2.4), SAND)
    k.balustrade((-7, -0.4), (7, -0.4), 2.4, 1.0, MARBLE)
    w.piece("causeway_seg", k)
    for j in range(36):
        w.put("causeway_seg", 70, 20 + j * 14 * 0.98, 0, 90)
    k = Kit()
    k.torana(0, 0, 2.4, 12, 16, MARBLE, 3)
    k.box((0, 0, 2.4 + 16 * 0.96), (16, 2.2, 1.0), GOLD)
    w.piece("sea_torana", k)
    for j in range(5):
        w.put("sea_torana", 70, 40 + j * 90)

    # chariot-boats and barges
    k = Kit()
    k.lathe([(0.2, 0), (2.2, 0.4), (2.6, 1.6), (2.4, 2.0)], (0, 0, -0.8), WOOD, 16)
    k.box((0, 0, 1.6), (2, 4, 0.3), GOLD)
    k.box((0, 0, 4.6), (0.2, 0.2, 6), WOOD)
    k.box((0, 0.1, 5.4), (4.5, 0.1, 4), SAFF)
    w.piece("barge", k)
    for _ in range(14):
        a = r.uniform(-2.2, -1.2)
        d = r.uniform(IR + 30, IR + 160)
        w.put("barge", IX + d * math.cos(a), IY + d * math.sin(a), 0, r.uniform(0, 360), r.uniform(0.9, 1.4))

    # foreground marble balcony with carved pillars (camera stands here)
    k = Kit()
    k.box((0, 0, 3.5), (40, 18, 7), MARBLE)
    k.box((0, -8.6, 7.05), (40, 0.1, 0.1), GOLD)
    k.balustrade((-20, 8.5), (20, 8.5), 7.0, 1.3, MARBLE)
    k.box((0, 8.5, 7.0 + 1.35), (40, 0.9, 0.35), MARBLE)
    for x in (-9.5, 9.5):
        k.column(x, 7.5, 7.0, 14, 0.9, MARBLE, GOLD)
    k.box((0, 7.5, 7 + 18.6), (40, 3, 1.2), MARBLE)
    k.box((0, 7.5, 7 + 19.4), (40, 3.2, 0.3), GOLD)
    w.piece("balcony", k)
    w.put("balcony", 0, 40)

    w.sky(50, 215, zenith=(0.06, 0.22, 0.68), horizon=(0.55, 0.72, 0.9), glow=(1.0, 0.9, 0.7), glow_power=8, glow_strength=0.3, sun_strength=3.0, sun_rgb=(1.0, 0.93, 0.84))
    w.exposure = -0.5
    w.camera((0, 37, 13.5), (-20, 520, 30), lens=24, shift_y=0.08)
    return w


# ------------------------------------------------------------------ INDRAPRASTHA
def indraprastha():
    w = World("Indraprastha", 68)
    w.mats = wl.materials(haze_rgb=(0.95, 0.55, 0.3), haze_dist=2200, haze_max=0.55, haze_strength=1.0)
    r = w.rng

    k = Kit()
    k.terrain(9000, 90, lambda x, y: (0 if y < 2400 else (y - 2400) * 0.06 * (1.4 + noise2(x, y, 5))) + 0.6 * noise2(x, y, 1), GROUND)
    w.piece("plain", k)
    w.put("plain", 0, 1800)

    # processional avenue and lawns
    k = Kit()
    k.box((0, 0, 0.15), (18, 2400, 0.3), SAND)
    for j in range(24):
        for sx in (-1, 1):
            k.box((sx * 22, 30 + j * 100, 0.12), (20, 80, 0.24), GRASS)
    w.piece("avenue", k)
    w.put("avenue", 0, 1200)
    k = Kit()
    k.torana(0, 0, 0, 22, 22, SAND, 3)
    w.piece("avenue_torana", k)
    for j in range(8):
        w.put("avenue_torana", 0, 120 + j * 240)

    # stepped sandstone temples (pyramidal shikharas on terraced plinths)
    for i, (sw, sh) in enumerate(((30, 70), (24, 54), (18, 40))):
        k = Kit()
        for t in range(4):
            s = sw * (2.6 - t * 0.35)
            k.box((0, 0, t * 2.2 + 1.1), (s, s, 2.2), SAND)
        k.stairs(0, -sw * 1.3, 0, sw * 0.5, 30, 0.29, 0.5, SAND)
        k.shikhara(0, 0, 8.8, sw, sh, SAND, tiers=12, cap=GOLD)
        w.piece(f"temple_{i}", k)
    for name, x, y in (("temple_0", -120, 380), ("temple_1", -230, 250), ("temple_2", -330, 520), ("temple_0", 170, 700),
                       ("temple_1", -80, 900), ("temple_2", 260, 420), ("temple_1", 120, 1400), ("temple_2", -260, 1200)):
        w.put(name, x, y, 0, r.uniform(-5, 5), 1.35)
    k = Kit()
    k.box((0, 0, 5), (90, 50, 10), SAND)
    k.box((0, 0, 12), (70, 36, 4), SAND)
    for i in range(9):
        k.column(-36 + i * 9, -26, 10, 9, 0.8, SAND, GOLD)
    k.dome(0, 0, 14, 10, GOLD)
    w.piece("palace_hall", k)
    w.put("palace_hall", 60, 420, 0, 0)

    # city fabric
    for i in range(8):
        k = Kit()
        k.house(0, 0, r.uniform(10, 22), r.uniform(10, 20), r.uniform(6, 16), SAND, r, roof_m=SAND, trim=GOLD)
        w.piece(f"house_{i}", k)
    for _ in range(1800):
        x, y = r.uniform(-900, 900), r.uniform(150, 2200)
        if abs(x) < 34:
            continue
        if any(math.hypot(x - tx, y - ty) < 70 for tx, ty in ((-120, 380), (-230, 250), (-330, 520), (170, 700), (-80, 900), (260, 420), (60, 420), (120, 1400), (-260, 1200))):
            continue
        w.put(f"house_{r.randrange(8)}", x, y, 0, r.choice((0, 90)) + r.uniform(-3, 3), r.uniform(0.8, 1.3))

    # trees across the city
    for i in range(4):
        k = Kit()
        tree(k, 0, 0, 0, r.uniform(9, 15), r)
        w.piece(f"tree_{i}", k)
    for _ in range(420):
        x, y = r.uniform(-1200, 1200), r.uniform(80, 2600)
        if abs(x) < 15:
            continue
        w.put(f"tree_{r.randrange(4)}", x, y, 0, r.uniform(0, 360), r.uniform(0.8, 1.4))

    # foreground garden terrace with fountains, planters, a great torana and a tree
    k = Kit()
    k.box((0, 0, 11), (70, 30, 22), SAND)
    k.box((0, 0, 22.1), (70, 30, 0.2), MARBLE)
    k.balustrade((-35, 14.6), (-8, 14.6), 22.2, 1.2, SAND)
    k.balustrade((8, 14.6), (35, 14.6), 22.2, 1.2, SAND)
    for sx in (-1, 1):
        cx = sx * 20
        k.lathe([(3.2, 0), (3.4, 0.9), (3.0, 1.0)], (cx, 6, 22.2), SAND, 32)
        k.plane((cx, 6, 23.0), 5.6, 5.6, WATER)
        k.lathe([(0.5, 0), (0.3, 1.8), (1.2, 2.2), (0.15, 2.8)], (cx, 6, 23.0), SAND, 16)
        for j in range(3):
            px = sx * (6 + j * 8)
            k.lathe([(1.0, 0), (1.4, 0.6), (1.2, 1.4), (1.5, 1.6)], (px, 12.5, 22.2), SAND, 16)
            for _ in range(5):
                k.blob((px + r.uniform(-1, 1), 12.5 + r.uniform(-1, 1), 24.4 + r.uniform(0, 1)), r.uniform(0.6, 1.1), FOLIAGE, 2, 0.3, 0.8, r)
            k.blob((px, 12.5, 25.6), 0.5, RED, 1, 0.2, 1.0, r)
    # cascade of basins down to the garden
    for j in range(4):
        k.lathe([(4.0 - j * 0.3, 0), (4.2 - j * 0.3, 1.0)], (-4, 22 + j * 9, 18 - j * 5.5), SAND, 32)
        k.plane((-4, 22 + j * 9, 19.0 - j * 5.5), 7.4 - j * 0.6, 7.4 - j * 0.6, WATER)
    k.torana(26, 8, 22.2, 14, 22, SAND, 2, 2.2)
    tree(k, -30, 4, 22.2, 16, r, 1.2)
    w.piece("terrace", k)
    w.put("terrace", 0, -40)

    w.sky(4, 15, zenith=(0.16, 0.18, 0.32), horizon=(1.0, 0.55, 0.25), glow=(1.0, 0.7, 0.35), glow_power=6, glow_strength=1.2, disc=True, disc_strength=30, sun_strength=3.5, sun_rgb=(1.0, 0.6, 0.3))
    w.camera((2, -50, 34.0), (0, 320, -30), lens=26, shift_y=0.14)
    return w


# ------------------------------------------------------------------ VRINDAVAN
def vrindavan():
    w = World("Vrindavan", 57)
    w.mats = wl.materials(haze_rgb=(0.85, 0.75, 0.6), haze_dist=170, haze_max=0.6, haze_strength=1.0, water_rgb=(0.03, 0.09, 0.07))
    r = w.rng

    k = Kit()
    k.plane((0, 0, 0), 3000, 3000, WATER)
    w.piece("pond", k)
    w.put("pond")

    def banks(x, y):
        # water channel roughly along +Y, widening; banks rise either side
        cx = 8 * math.sin(y * 0.02)
        half = 16 + max(0.0, y) * 0.12
        d = abs(x - cx) - half
        return max(-1.5, min(4.0, d * 0.25)) + 0.3 * noise2(x * 4, y * 4, 2)
    k = Kit()
    k.terrain(700, 160, lambda x, y: banks(x, y + 300), GRASS)
    w.piece("banks", k)
    w.put("banks", 0, 300)

    # small Nagara shrines, mossy, some on islets
    for i, (sw, sh) in enumerate(((5.0, 9.0), (3.6, 6.5))):
        k = Kit()
        k.box((0, 0, 0.6), (sw * 2.0, sw * 2.0, 1.2), MOSS)
        k.box((0, 0, 1.2 + 2.2), (sw * 1.3, sw * 1.3, 4.4), SAND)
        for sx in (-1, 1):
            k.box((sx * sw * 0.45, -sw * 0.75, 3.4), (0.5, 0.5, 4.4), SAND)
        k.box((0, -sw * 0.66, 3.0), (sw * 0.45, 0.2, 2.6), WOOD)
        k.box((0, -sw * 0.75, 5.8), (sw * 1.6, sw * 0.5, 0.5), SAND)
        k.stairs(0, -sw * 1.0, 0, sw * 0.7, 4, 0.3, 0.4, MOSS)
        k.shikhara(0, 0, 5.6, sw * 1.2, sh, MOSS, tiers=8, cap=MOSS)
        w.piece(f"shrine_{i}", k)
    k = Kit()
    k.blob((0, 0, -0.6), 6, GRASS, 2, 0.2, 0.25, r)
    for _ in range(6):
        k.blob((r.uniform(-4, 4), r.uniform(-4, 4), 1.0), r.uniform(1.0, 2.0), FOLIAGE, 2, 0.3, 0.8, r)
    w.piece("islet", k)
    for name, x, y, isl, yaw in (("shrine_1", -5, 40, True, 10), ("shrine_0", 6, 110, True, 0), ("shrine_0", 30, 70, False, -20),
                                 ("shrine_1", -27, 90, False, 15), ("shrine_1", 36, 150, False, -5), ("shrine_1", 4, 210, True, 0)):
        if isl:
            w.put("islet", x + 2, y + 3, 0)
        w.put(name, x, y, 0.4 if isl else 1.0, yaw)

    # trees: a great banyan in the foreground and a dense grove along both banks
    k = Kit()
    tree(k, 0, 0, 0, 22, r, 1.3, banyan=True)
    w.piece("banyan", k)
    for i in range(5):
        k = Kit()
        tree(k, 0, 0, 0, r.uniform(12, 20), r, r.uniform(0.9, 1.2))
        w.piece(f"tree_{i}", k)
    w.put("banyan", -24, 14, 0.5, 30, 0.8)
    for _ in range(230):
        y = r.uniform(20, 520)
        side = r.choice((-1, 1))
        x = side * (18 + y * 0.12 + r.uniform(3, 45)) + 8 * math.sin(y * 0.02)
        w.put(f"tree_{r.randrange(5)}", x, y, banks(x, y) - 0.3, r.uniform(0, 360), r.uniform(0.7, 1.4))
    k = Kit()
    for _ in range(8):
        k.blob((r.uniform(-3, 3), r.uniform(-3, 3), 0.4), r.uniform(0.6, 1.4), FOLIAGE, 1, 0.35, 0.7, r)
    w.piece("bush", k)
    for _ in range(140):
        y = r.uniform(-5, 300)
        side = r.choice((-1, 1))
        x = side * (16 + y * 0.12 + r.uniform(-1, 8))
        w.put("bush", x, y, 1.0, r.uniform(0, 360), r.uniform(0.6, 1.3))

    # foreground meditation rock
    k = Kit()
    k.blob((0, 0, 0), 3.2, MOSS, 2, 0.15, 0.22, r)
    k.box((0.2, 0, 0.72), (2.0, 1.4, 0.05), SAFF)
    w.piece("rock", k)
    w.put("rock", -9, -2, 0.3, 20)

    w.sky(3, 0, zenith=(0.35, 0.42, 0.55), horizon=(1.0, 0.8, 0.55), glow=(1.0, 0.75, 0.4), glow_power=10, glow_strength=1.5, disc=True, disc_strength=30, sun_strength=2.5, sun_rgb=(1.0, 0.72, 0.45))
    w.camera((0, -14, 2.4), (2, 120, 4.5), lens=30, shift_y=0.05)
    return w


BUILDERS = {"dwaraka": dwaraka, "indraprastha": indraprastha, "vrindavan": vrindavan}

if __name__ == "__main__":
    world = BUILDERS[WORLD]()
    os.makedirs(OUT, exist_ok=True)
    rows = world.export_kit(OUT)
    world.save(OUT)
    import bpy  # noqa: E402
    bpy.context.scene.render.resolution_percentage = PCT
    dev = world.render(os.path.join(OUT, f"{world.name}_check.png"), samples=SAMPLES, pct=PCT) if SAMPLES > 0 else "skipped"
    if PCT != 100:
        bpy.context.scene.render.resolution_percentage = PCT
    print("DONE", world.name, "pieces", len(rows), "instances", len(world.layout), "device", dev)
