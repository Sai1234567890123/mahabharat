"""DVL: Dvaipayana lake and Samantapanchaka (s6e22 "The Mace") -- kilometre-scale procedural world.

Usage: python build_dvaipayana_lake.py -- <out_dir> [--no-render] [--samples N]
  (run through /home/claude/mwtools/mw_bpy.sh). <out_dir> gets renders/ and world_index.json;
  the .blend goes to /mnt/project-files/megaworlds/dvaipayana_lake/dvaipayana_lake.blend.

Layout (metres, Z up, Y north): 6 km terrain. Lake centred (-500, 700), 2.6 x 1.5 km, reed and lotus margins,
host's bank with parked chariots on its south shore. Sarasvati runs east-west near y=-400. Duel ground on its
south bank at (300, -640): firm trampled earth, ring of kings' seats, Balarama's raised blue dais at the back (south).
One great banyan on the open plain at (1500, -150). Broken chariots across the east plain. Low ridges at 2.7-3 km.
"""
import json
import math
import os
import sys
import time

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, "/home/claude/mahabharat/world/cities")
import worldlib as WL  # noqa: E402
from worldlib import (Kit, World, tree, MARBLE, SAND, GOLD, MALA, SAFF, RED, WOOD, BRONZE, WATER,  # noqa: E402
                      FOLIAGE, BARK, MOSS, GROUND, GRASS, BLUE)

SLUG = "dvaipayana_lake"
BLEND_DIR = f"/mnt/project-files/megaworlds/{SLUG}"
LAKE_C, LAKE_R = (-500.0, 700.0), (1300.0, 750.0)
DUEL = (300.0, -640.0)
BANYAN = (1500.0, -150.0)
SIZE, RES = 6000.0, 300


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lake_f(x, y):
    return math.sqrt(((x - LAKE_C[0]) / LAKE_R[0]) ** 2 + ((y - LAKE_C[1]) / LAKE_R[1]) ** 2)


def river_y(x):
    return -400.0 + 110.0 * math.sin(x / 520.0) + 35.0 * math.sin(x / 170.0 + 1.3)


def ground_z(x, y):
    z = 2.6 + 1.1 * math.sin(x * 0.004) * math.cos(y * 0.003) + 0.5 * math.sin(x * 0.011 + y * 0.007)
    # far low ridges (painted out by haze)
    r = math.hypot(x, y)
    hill = 0.6 + 0.4 * math.sin(math.atan2(y, x) * 5.0) * math.cos(r * 0.002)
    z += 160.0 * sstep(2600, 3200, r) * hill
    # lake basin
    t = sstep(0.9, 1.03, lake_f(x, y))
    z = -5.0 * (1 - t) + z * t
    # Sarasvati channel, 60 m wide
    dy = abs(y - river_y(x))
    t = sstep(26.0, 60.0, dy)
    z = min(z, -3.5 * (1 - t) + z * t)
    # duel ground: flattened firm disc
    dd = math.hypot(x - DUEL[0], y - DUEL[1])
    t = sstep(120.0, 220.0, dd)
    z = 2.7 * (1 - t) + z * t
    return z


def mat_at(x, y):
    dd = math.hypot(x - DUEL[0], y - DUEL[1])
    if dd < 130:
        return MOSS
    f = lake_f(x, y)
    if f < 1.0 or abs(y - river_y(x)) < 34:
        return GROUND
    if f < 1.12 or abs(y - river_y(x)) < 70:
        return MOSS
    if 1.12 <= f < 1.35 and y < LAKE_C[1] and -1400 < x < 300:  # the host's trodden bank
        return GROUND
    if math.hypot(x, y) > 2700:
        return GRASS
    return GRASS


# ------------------------------------------------------------------ kit
def k_terrain(W):
    k = Kit()
    k.terrain(SIZE, RES, ground_z, GRASS)
    for f in k.bm.faces:
        c = f.calc_center_median()
        f.material_index = mat_at(c.x, c.y)
    return W.piece("terrain", k)


def k_water(W):
    k = Kit()
    k.plane((0, 0, 0.0), SIZE, SIZE, WATER)
    k.open_surface = True
    return W.piece("water", k)


def k_floor(W):
    k = Kit()
    k.cyl((0, 0, 0.0), 116.0, 116.0, 0.3, GROUND, 48)
    return W.piece("duel_floor", k)


def k_seat(W):
    k = Kit()
    k.box((0, 0, 0.5), (6.0, 3.4, 1.0), WOOD)
    k.box((0, 0.6, 1.3), (5.6, 2.0, 0.6), WOOD)
    k.box((0, 0.6, 1.7), (5.2, 1.6, 0.2), RED)
    for sx in (-2.9, 2.9):
        for sy in (-1.5, 1.5):
            k.box((sx, sy, 2.6), (0.18, 0.18, 4.2), WOOD)
    k.box((0, 0, 4.75), (6.6, 3.8, 0.12), SAFF)
    k.box((0, -1.9, 4.4), (6.6, 0.05, 0.6), RED)
    return W.piece("king_seat", k)


def k_dais(W):
    k = Kit()
    for i, (w, d, h) in enumerate(((18, 13, 1.2), (14, 10, 1.2), (10, 7, 1.2))):
        k.box((0, i * 0.8, h * i + h / 2), (w, d, h), WOOD if i != 1 else SAND)
    k.stairs(0, -6.5, 0, 4.0, 8, 0.45, 0.5, WOOD)
    k.box((0, 1.6, 4.0), (2.6, 2.0, 0.6), BLUE)
    k.box((0, 2.5, 5.2), (2.6, 0.3, 2.2), BLUE)
    k.box((0, 2.5, 6.4), (2.0, 0.3, 0.3), GOLD)
    for sx in (-4.6, 4.6):
        for sy in (-2.8, 4.4):
            k.cyl((sx, sy, 7.6), 0.22, 0.18, 8.0, WOOD, 10)
    k.box((0, 0.8, 11.7), (10.6, 8.6, 0.25), BLUE)
    k.box((0, -3.5, 11.1), (10.6, 0.06, 1.0), GOLD)
    # Balarama's palmyra (tala) banner
    k.cyl((7.5, 4.0, 13.0), 0.18, 0.12, 26.0, WOOD, 8)
    for i in range(9):
        a = 2 * math.pi * i / 9
        k.limb((7.5, 4.0, 26.0), (7.5 + 2.8 * math.cos(a), 4.0 + 2.8 * math.sin(a), 25.3), 0.12, 0.02, MALA, 4)
    k.lathe([(0.5, 0), (0.6, 0.4), (0.3, 0.9), (0.02, 1.2)], (7.5, 4.0, 26.0), GOLD, 12)
    return W.piece("balarama_dais", k)


def k_reeds(W, rng):
    k = Kit()
    for i in range(16):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0, 1.2)
        h = rng.uniform(1.8, 3.4)
        bx, by = r * math.cos(a), r * math.sin(a)
        k.limb((bx, by, -0.6), (bx + rng.uniform(-0.5, 0.5), by + rng.uniform(-0.5, 0.5), h), 0.05, 0.008, MOSS, 4)
        if i % 4 == 0:
            k.blob((bx, by, h - 0.2), 0.18, SAND, 1, 0.2, 2.2, rng)
    return W.piece("reed_clump", k)


def k_lotus(W, rng):
    k = Kit()
    for i in range(7):
        x, y = rng.uniform(-2.5, 2.5), rng.uniform(-2.5, 2.5)
        r = rng.uniform(0.35, 0.75)
        k.cyl((x, y, 0.03), r, r, 0.03, MALA, 10)
    for i in range(2):
        x, y = rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5)
        k.lathe([(0.05, 0), (0.22, 0.1), (0.3, 0.25), (0.18, 0.35), (0.02, 0.38)], (x, y, 0.05), MARBLE, 10, 0.25, 5)
    return W.piece("lotus_cluster", k)


def _wheel(k, x, y, z, r, flat=False):
    rot = Matrix.Rotation(math.pi / 2, 4, "Y") if not flat else Matrix.Identity(4)
    k.cyl((x, y, z), r, r, 0.12, WOOD, 16, rot)
    k.cyl((x, y, z), r * 0.18, r * 0.18, 0.3, BRONZE, 8, rot)


def k_chariot(W, broken=False):
    k = Kit()
    if not broken:
        k.box((0, 0, 1.3), (1.8, 1.5, 0.15), WOOD)
        k.box((0, 0.7, 1.8), (1.8, 0.1, 0.9), WOOD)
        for sx in (-0.9, 0.9):
            k.box((sx, 0, 1.8), (0.1, 1.5, 0.9), WOOD)
            _wheel(k, sx * 1.25, 0.2, 0.9, 0.9)
        k.limb((0, -0.7, 1.2), (0, -4.2, 0.9), 0.08, 0.06, WOOD, 6)
        k.cyl((0.7, 0.6, 4.2), 0.05, 0.04, 6.0, WOOD, 6)
        k.box((0.7, 0.15, 6.6), (0.04, 0.9, 0.55), SAFF)
    else:
        k.box((0.3, 0, 0.7), (1.8, 1.5, 0.15), WOOD, 0.2)
        k.box((0.5, 0.7, 1.0), (1.6, 0.1, 0.7), WOOD, 0.2)
        _wheel(k, -1.1, 0.2, 0.9, 0.9)
        _wheel(k, 2.2, -1.0, 0.08, 0.9, flat=True)
        k.limb((0, -0.7, 0.6), (0.6, -3.6, 0.1), 0.08, 0.06, WOOD, 6)
    return W.piece("chariot_broken" if broken else "chariot", k)


def k_pennant(W):
    k = Kit()
    k.cyl((0, 0, 4.5), 0.09, 0.06, 9.0, WOOD, 6)
    k.box((0, 0.7, 8.3), (0.04, 1.4, 0.9), SAFF)
    return W.piece("pennant", k)


def k_tuft(W, rng):
    k = Kit()
    for i in range(8):
        a = rng.uniform(0, 6.28)
        r = rng.uniform(0, 0.35)
        bx, by = r * math.cos(a), r * math.sin(a)
        k.limb((bx, by, -0.1), (bx * 2.2, by * 2.2, rng.uniform(0.4, 0.9)), 0.05, 0.005, GRASS if i % 3 else MOSS, 3)
    return W.piece("grass_tuft", k)


def k_tree(W, name, h, spread, rng, banyan=False):
    k = Kit()
    tree(k, 0, 0, 0, h, rng, spread, FOLIAGE, banyan)
    return W.piece(name, k)


# ------------------------------------------------------------------ layout
def free_plain(x, y, margin=1.0):
    if lake_f(x, y) < 1.12 * margin:
        return False
    if abs(y - river_y(x)) < 75:
        return False
    if math.hypot(x - DUEL[0], y - DUEL[1]) < 260:
        return False
    if math.hypot(x - BANYAN[0], y - BANYAN[1]) < 230:
        return False
    if lake_f(x, y) < 1.4 and y < LAKE_C[1] and -1400 < x < 300:
        return False
    return True


def build(W):
    rng = W.rng
    k_terrain(W); W.put("terrain")
    k_water(W); W.put("water")
    for p in (lambda: k_floor(W), lambda: k_seat(W), lambda: k_dais(W), lambda: k_reeds(W, rng), lambda: k_lotus(W, rng),
              lambda: k_chariot(W), lambda: k_chariot(W, True), lambda: k_pennant(W), lambda: k_tuft(W, rng),
              lambda: k_tree(W, "tree_sal", 24, 0.7, rng), lambda: k_tree(W, "tree_kadamba", 15, 1.1, rng),
              lambda: k_tree(W, "tree_small", 9, 1.0, rng), lambda: k_tree(W, "banyan", 30, 2.0, rng, True)):
        p()

    # Samantapanchaka duel ground: ring of seats, open to the river (north), dais at the back (south)
    cx, cy = DUEL
    zg = 2.7
    W.put("duel_floor", cx, cy, 2.72)
    for ring, R in enumerate((88.0, 97.0)):
        n = 36 if ring == 0 else 40
        for i in range(n):
            a = math.radians(-90 + 360.0 * i / n)
            deg = math.degrees(a) % 360
            if 55 < deg < 125:   # gap toward the river behind
                continue
            if 250 < deg < 290:  # space for the dais
                continue
            W.put("king_seat", cx + R * math.cos(a), cy + R * math.sin(a), zg + ring * 0.9, math.degrees(a) - 90)
    W.put("balarama_dais", cx, cy - 102.0, zg, 180)  # front (-Y) faces the arena

    # the host's bank: parked chariots in rows and pennants along the lake's south shore
    nchar = 0
    for row in range(4):
        for i in range(42):
            ang = math.radians(212 + i * 2.6)
            fr = 1.09 + row * 0.035
            x = LAKE_C[0] + LAKE_R[0] * fr * math.cos(ang) + rng.uniform(-4, 4)
            y = LAKE_C[1] + LAKE_R[1] * fr * math.sin(ang) + rng.uniform(-4, 4)
            if x > 250 or x < -1450:
                continue
            W.put("chariot", x, y, ground_z(x, y), rng.uniform(-15, 15) + math.degrees(ang) + 90)
            nchar += 1
    for i in range(70):
        ang = math.radians(205 + i * 1.9)
        x = LAKE_C[0] + LAKE_R[0] * 1.075 * math.cos(ang)
        y = LAKE_C[1] + LAKE_R[1] * 1.075 * math.sin(ang)
        if -1500 < x < 300:
            W.put("pennant", x, y, ground_z(x, y), rng.uniform(0, 360))

    # reed and lotus margins of the lake, reeds on the river banks
    for i in range(1900):
        ang = rng.uniform(0, 2 * math.pi)
        fr = rng.uniform(0.95, 1.02)
        x = LAKE_C[0] + LAKE_R[0] * fr * math.cos(ang)
        y = LAKE_C[1] + LAKE_R[1] * fr * math.sin(ang)
        W.put("reed_clump", x, y, 0.0, rng.uniform(0, 360), rng.uniform(0.8, 1.4))
    for i in range(650):
        ang = rng.uniform(0, 2 * math.pi)
        fr = rng.uniform(0.80, 0.95)
        W.put("lotus_cluster", LAKE_C[0] + LAKE_R[0] * fr * math.cos(ang), LAKE_C[1] + LAKE_R[1] * fr * math.sin(ang),
              0.0, rng.uniform(0, 360), rng.uniform(0.8, 1.6))
    for i in range(500):
        x = rng.uniform(-2600, 2600)
        side = rng.choice((-1, 1))
        y = river_y(x) + side * rng.uniform(24, 34)
        if math.hypot(x - DUEL[0], y - DUEL[1]) < 140:
            continue
        W.put("reed_clump", x, y, 0.0, rng.uniform(0, 360), rng.uniform(0.7, 1.2))

    # the great banyan alone on the open plain
    W.put("banyan", BANYAN[0], BANYAN[1], ground_z(*BANYAN), 30)

    # forest belts and groves (riparian belt along the river, groves around the far lake shore)
    nt, tries = 0, 0
    names = ("tree_sal", "tree_kadamba", "tree_small")
    while nt < 2800 and tries < 120000:
        tries += 1
        mode = rng.random()
        if mode < 0.45:
            x = rng.uniform(-2700, 2700)
            y = river_y(x) + rng.choice((-1, 1)) * rng.uniform(80, 260)
        elif mode < 0.8:
            ang = rng.uniform(0, 2 * math.pi)
            if math.sin(ang) < -0.3:
                continue  # keep the host's bank and the near shore open
            fr = rng.uniform(1.15, 1.7)
            x = LAKE_C[0] + LAKE_R[0] * fr * math.cos(ang)
            y = LAKE_C[1] + LAKE_R[1] * fr * math.sin(ang)
        else:
            x, y = rng.uniform(-2700, 2700), rng.uniform(-2700, 2700)
            if 900 < x < 2200 and -900 < y < 400:
                continue  # open plain around the banyan
        if math.hypot(x, y) > 2750 or not free_plain(x, y):
            continue
        W.put(rng.choice(names), x, y, ground_z(x, y) - 0.3, rng.uniform(0, 360), rng.uniform(0.75, 1.25))
        nt += 1

    # broken chariots strewn on the eighteenth-day field (east plain)
    nb = 0
    while nb < 140:
        x, y = rng.uniform(600, 2600), rng.uniform(-2400, -500)
        if not free_plain(x, y):
            continue
        W.put("chariot_broken", x, y, ground_z(x, y), rng.uniform(0, 360))
        nb += 1

    # grass tufts across the near plain and around the duel ground
    ng = 0
    while ng < 1500:
        x, y = DUEL[0] + rng.uniform(-700, 700), DUEL[1] + rng.uniform(-800, 250)
        dd = math.hypot(x - DUEL[0], y - DUEL[1])
        if dd < 115 or abs(y - river_y(x)) < 36 or lake_f(x, y) < 1.05:
            continue
        W.put("grass_tuft", x, y, ground_z(x, y), rng.uniform(0, 360), rng.uniform(0.8, 1.8))
        ng += 1


# ------------------------------------------------------------------ render
def setup_render(samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 1
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 4
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.resolution_percentage = 100
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = 0.0
    try:
        sc.render.image_settings.media_type = "IMAGE"
    except (AttributeError, TypeError):
        pass
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 85


CAMS = {
    "wide": ((820.0, -1320.0, 85.0), (-420.0, 380.0, -10.0), 24),
    "hero": ((335.0, -880.0, 24.0), (295.0, -520.0, 0.0), 30),
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = argv[0] if argv and not argv[0].startswith("--") else os.path.dirname(os.path.abspath(__file__))
    no_render = "--no-render" in argv
    samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 16
    t0 = time.time()
    W = World(SLUG, seed=22)
    WL.materials(haze_rgb=(0.96, 0.72, 0.52), haze_dist=3600.0, haze_max=0.75, haze_strength=0.45,
                 water_rgb=(0.06, 0.12, 0.17))
    build(W)
    W.sky(9.0, 255.0, zenith=(0.16, 0.22, 0.48), horizon=(1.0, 0.66, 0.42), glow=(1.0, 0.55, 0.25), glow_power=9.0,
          glow_strength=1.6, disc=True, disc_strength=30.0, ground=(0.3, 0.22, 0.16), sun_strength=4.5,
          sun_rgb=(1.0, 0.6, 0.32), curve=0.5)
    build_s = round(time.time() - t0, 1)
    os.makedirs(BLEND_DIR, exist_ok=True)
    cams = {}
    for name, (loc, tgt, lens) in CAMS.items():
        co = W.camera(loc, tgt, lens)
        co.name = f"CAM_{name}"
        cams[name] = co
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, f"{SLUG}.blend"), compress=True)
    tris = {n: sum(len(p.vertices) - 2 for p in me.polygons) for n, me in W.meshes.items()}
    counts = {}
    for r in W.layout:
        counts[r["piece"]] = counts.get(r["piece"], 0) + 1
    renders = []
    if not no_render:
        setup_render(samples)
        os.makedirs(os.path.join(out, "renders"), exist_ok=True)
        for name, co in cams.items():
            bpy.context.scene.camera = co
            path = os.path.join(out, "renders", f"DVL_{name}.jpg")
            bpy.context.scene.render.filepath = path
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            renders.append({"view": name, "file": f"renders/DVL_{name}.jpg", "seconds": round(time.time() - t1, 1)})
            print("rendered", name, renders[-1]["seconds"])
    idx = {
        "world": "DVL: Dvaipayana lake and Samantapanchaka", "slug": SLUG, "episode": "s6e22_the_mace",
        "pieces": [{"name": n, "tris": tris[n], "count": counts.get(n, 0)} for n in W.meshes],
        "instance_count": len(W.layout),
        "unique_tris": sum(tris.values()),
        "instanced_tris": sum(tris[r["piece"]] for r in W.layout),
        "terrain_size_m": SIZE, "terrain_res": RES,
        "cameras": {n: {"loc": list(v[0]), "target": list(v[1]), "lens": v[2]} for n, v in CAMS.items()},
        "build_seconds": build_s, "renders": renders, "samples": samples,
        "blend": os.path.join(BLEND_DIR, f"{SLUG}.blend"),
    }
    with open(os.path.join(out, "world_index.json"), "w") as fh:
        json.dump(idx, fh, indent=1)
    print("instances", idx["instance_count"], "unique", idx["unique_tris"], "instanced", idx["instanced_tris"], "build", build_s)


if __name__ == "__main__":
    main()
