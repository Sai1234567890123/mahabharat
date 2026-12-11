"""CON-0251 Vishwaroopam tableau: Krishna centred in a blazing gold halo, many arms, walls of crowned divine and mortal
heads, a tiny chariot of Arjuna in the cosmic form; gilded polychrome idol look against a smoky teal void."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Vishwaroopam: Krishna's Cosmic Form"
TARGET_CELL = (1, 4)
CHECKLIST = [
    dict(item="Krishna centred, crowned, the focus of the tableau", src="description", tags=["krishna"], min=0.03, where="center"),
    dict(item="Hundreds of crowned deity and king heads flanking him", src="description", tags=["heads"], min=0.3),
    dict(item="Shiva, Ganesha and Narasimha faces embedded in the form", src="story", tags=["deities"], min=0.02),
    dict(item="Many divine arms fanning from the central figure", src="story", tags=["arms"], min=0.01),
    dict(item="Tiny chariot of Arjuna inside the cosmic form", src="assets", tags=["chariot"], min=0.0008),
    dict(item="Golden halo key light radiating behind Krishna's crown", src="lighting", tags=["halo"], min=0.01),
    dict(item="Burnished gold, cerulean blue, vermilion, obsidian void with smoky teal", src="palette", visual=True),
    dict(item="Gilded sculptural chiaroscuro, sacred terror and splendour", src="style", visual=True),
]
VISUAL = {
    6: "partial: dark void with burnished gold crowns, blue arms, vermilion accents; Krishna himself is underlit (near silhouette against the halo) and the teal smoke is barely there",
    7: "partial: dense gilded multitude and radiating arms give scale, but heads are simple egg-and-cone busts and the great faces (Ganesha, Narasimha, Shiva) are smooth balls, so it reads toy-like, not sculptural. TARGET_CELL is a mixed strip: similarity.sheet_cells assumes 9:16 cells and mis-splits this 16:9 sheet",
}


def bust(k, loc, s, skin, gold, red, rnd, name):
    x, y, z = loc
    P = [k.sphere(name + "_h", 0.11 * s, (x, y, z), skin, seg=12, scale=(0.9, 0.9, 1.1)),
         k.cyl(name + "_cr", 0.12 * s, 0.3 * s, (x, y + 0.01 * s, z + 0.07 * s), gold, seg=8, r2=0.02 * s),
         k.sphere(name + "_sh", 0.2 * s, (x, y + 0.04 * s, z - 0.2 * s), gold if rnd.random() < 0.8 else red, seg=10,
                  scale=(1.3, 0.6, 0.6))]
    if rnd.random() < 0.5:
        P.append(k.sphere(name + "_beard", 0.07 * s, (x, y - 0.05 * s, z - 0.1 * s), k.mat("beard", (0.7, 0.68, 0.64), rough=0.7), seg=8))
    return P


def build(k):
    rnd = random.Random(251)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.004, 0.02, 0.022), horizon=(0.01, 0.035, 0.035), strength=1.0)
    gold = k.mat("temple_gold", (0.7, 0.45, 0.1), rough=0.38, metal=1.0)
    red = k.mat("vermilion", (0.5, 0.03, 0.02), rough=0.5)
    skins = [k.mat("skin_blue", (0.06, 0.12, 0.32), rough=0.4), k.mat("skin_ochre", (0.5, 0.26, 0.1), rough=0.45),
             k.mat("skin_ivory", (0.5, 0.36, 0.25), rough=0.45), k.mat("skin_grey", (0.4, 0.45, 0.5), rough=0.45)]
    kr = k.hero("krishna", (0, 0, 0), face=0, pose_name="mudra", scale=1.0)
    # walls of crowned heads, tier on tier, leaving Krishna clear
    P = []
    i = 0
    for r in range(13):
        z = 0.1 + r * 0.29
        y = 0.6 + r * 0.06
        for c in range(30):
            x = -4.4 + c * 0.3 + (0.15 if r % 2 else 0) + rnd.uniform(-0.04, 0.04)
            if abs(x) < 0.75 and z < 2.6:
                continue
            s = rnd.uniform(0.85, 1.1)
            P += bust(k, (x, y + abs(x) * 0.15, z), s, rnd.choice(skins), gold, red, rnd, f"b{i}")
            i += 1
    heads = k.join(P, "heads")
    k.tag(heads, "heads")
    # embedded great faces: Shiva (grey-blue, third eye), Ganesha (trunk), Narasimha (lion mane)
    D = []
    sx, sz = 1.35, 2.25
    D += [k.sphere("shiva_h", 0.32, (sx, 0.5, sz), skins[3], seg=24, scale=(0.9, 0.85, 1.1)),
          k.cyl("shiva_jata", 0.25, 0.45, (sx, 0.55, sz + 0.2), k.mat("jata", (0.03, 0.03, 0.04), rough=0.6), seg=12, r2=0.12),
          k.sphere("shiva_eye", 0.03, (sx, 0.22, sz + 0.12), k.emission("third_eye", (1, 0.3, 0.1), 6), seg=8),
          k.torus("shiva_moon", 0.12, 0.02, (sx + 0.12, 0.45, sz + 0.5), gold, rot=(90, 0, 30), seg=24, minor=6)]
    gx, gz = -1.4, 2.3
    D += [k.sphere("ganesha_h", 0.36, (gx, 0.5, gz), skins[1], seg=24, scale=(1.0, 0.85, 1.0)),
          k.cyl("ganesha_trunk", 0.09, 0.55, (gx + 0.05, 0.2, gz - 0.55), skins[1], seg=10, r2=0.05, rot=(-10, 10, 0)),
          k.cyl("ganesha_crown", 0.25, 0.4, (gx, 0.55, gz + 0.25), gold, seg=12, r2=0.06)]
    for e in (-1, 1):
        D.append(k.sphere(f"ganesha_ear{e}", 0.3, (gx + e * 0.38, 0.6, gz), skins[1], seg=16, scale=(0.3, 0.8, 1.0)))
    nx, nz = 2.4, 1.3
    D += [k.sphere("narasimha_mane", 0.42, (nx, 0.6, nz), k.mat("mane", (0.5, 0.3, 0.08), rough=0.6), seg=20, scale=(1.0, 0.6, 1.0)),
          k.sphere("narasimha_h", 0.24, (nx, 0.3, nz), skins[1], seg=20),
          k.sphere("narasimha_jaw", 0.12, (nx, 0.12, nz - 0.1), red, seg=12, scale=(1.3, 0.8, 0.6))]
    deities = k.join(D, "deities")
    k.tag(deities, "deities")
    # many arms fanning behind Krishna
    A = []
    for j in range(12):
        a = math.radians(-70 + j * 140 / 11)
        for side in (-1, 1):
            base = (side * 0.2, 0.25, 1.45)
            arm = k.cyl(f"arm{j}{side}", 0.045, 0.85, base, skins[0], seg=8, r2=0.035,
                        rot=(0, side * math.degrees(math.pi / 2 - abs(a)) * 0.9 + side * 20, 0))
            arm.rotation_euler[1] = side * (math.pi / 2 - a * 0.9) * 0.9
            A.append(arm)
    arms = k.join(A, "arms")
    k.tag(arms, "arms")
    # tiny chariot of Arjuna held within the form, at Krishna's heart
    ch = k.kit("krk_rank_chariot", (0.45, -0.35, 1.05), face=-30, scale=0.07)
    k.tag(ch, "chariot")
    # halo and blinding backlight behind the crown
    k.tag(k.halo((0, 0.35, 1.78), 0.7, color=(1.0, 0.62, 0.22), strength=3, face_to=(0, -5, 1.6), rings=2, rays=16), "halo")
    k.light("POINT", (0, 0.45, 1.85), color=(1.0, 0.85, 0.55), energy=60, size=0.3)
    k.light("AREA", (-3.5, -3, 4.0), color=(1.0, 0.75, 0.45), energy=110, size=2, target=(0, 0.5, 1.5))
    k.light("AREA", (3, -3, 0.5), color=(0.2, 0.6, 0.6), energy=60, size=3, target=(0, 0.5, 1.5))
    k.motes((0, -0.5, 1.8), (4, 1, 2), n=200, r=(0.005, 0.012), color=(1, 0.8, 0.4), strength=6)
    k.camera((0, -5.0, 1.3), (0, 0.4, 1.55), lens=40, dof_target=(0, 0, 1.6), fstop=4.0)
    k.post(bloom=0.3, vignette=0.45, contrast=10, saturation=1.1)
