"""CON-0246 Yali / lion motif reference: Sala slaying the lion, dark stone portrait against sunlit ochre pillars."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Sala and the Yali: Dark Stone Lion against Sunlit Pillars"
TARGET_CELL = (3, 5)
CHECKLIST = [
    dict(item="Fierce Yali / lion head with beaded mane fills the right of frame", src="description", tags=["yali"], min=0.2),
    dict(item="Warrior (Sala) striking the lion with a blade", src="description", tags=["krishna", "sword"], min=0.002),
    dict(item="Sunlit sandstone-ochre pillars behind", src="camera / lighting", tags=["pillars"], min=0.05, where="top"),
    dict(item="Eye-level tight framing, shallow depth of field", src="camera",
         cam=dict(dof=True, lens_min=45, pitch_min=-10, pitch_max=10)),
    dict(item="Soft portico shade on the foreground sculpture", src="lighting", visual=True),
    dict(item="Cool granite grey foreground vs warm beige / umber background", src="lighting palette", visual=True),
    dict(item="Richly textured heroic craftsmanship", src="vfx / story", visual=True),
]
VISUAL = {
    4: "partial: portico roof shades the sculpture softly, but the foreground is lit almost as bright as the background",
    5: "pass: cool granite grey statues against warm ochre pillars and umber wall",
    6: "fail: yali reads cartoonish (round head, button eyes, stud beads); far from the reel's dense Hoysala carving; DOF blur weak",
}


def yali(k, loc, s, m, dark, rnd, name="yali"):
    x, y, z = loc
    P = [k.sphere(name + "_body", 0.9 * s, (x + 0.2 * s, y + 0.5 * s, z - 0.9 * s), m, scale=(1.0, 1.2, 1.3)),
         k.sphere(name + "_head", 0.55 * s, (x, y, z), m, scale=(1.0, 0.85, 0.95)),
         k.sphere(name + "_muzzle", 0.32 * s, (x - 0.05 * s, y - 0.45 * s, z - 0.15 * s), m, scale=(1.2, 0.8, 0.7)),
         k.sphere(name + "_nose", 0.13 * s, (x - 0.05 * s, y - 0.68 * s, z - 0.02 * s), m, scale=(1.4, 0.8, 0.8)),
         k.box(name + "_mouth", (0.42 * s, 0.1 * s, 0.1 * s), (x - 0.05 * s, y - 0.62 * s, z - 0.32 * s), dark)]
    for sx in (-1, 1):
        P.append(k.sphere(name + f"_eye{sx}", 0.06 * s, (x + sx * 0.22 * s, y - 0.47 * s, z + 0.2 * s), m, seg=12))
        P.append(k.torus(name + f"_brow{sx}", 0.09 * s, 0.025 * s, (x + sx * 0.22 * s, y - 0.47 * s, z + 0.22 * s), m,
                         rot=(90, 0, 0), seg=20, minor=6))
        P.append(k.sphere(name + f"_ear{sx}", 0.16 * s, (x + sx * 0.5 * s, y - 0.1 * s, z + 0.35 * s), m, scale=(0.6, 0.4, 1.2)))
        P.append(k.cyl(name + f"_fang{sx}", 0.03 * s, 0.14 * s, (x + sx * 0.12 * s, y - 0.66 * s, z - 0.22 * s), m, r2=0.005,
                       rot=(180, 0, 0), seg=6))
    # spiky crest crown
    for j in range(9):
        a = math.radians(-70 + j * 17.5)
        P.append(k.cyl(name + f"_crest{j}", 0.07 * s, 0.55 * s, (x + math.sin(a) * 0.4 * s, y - 0.05 * s, z + math.cos(a) * 0.45 * s),
                       m, r2=0.01 * s, rot=(0, math.degrees(a), 0), seg=8))
    # beaded mane collars
    for j in range(7):
        r = (0.55 + j * 0.07) * s
        zz = z - (0.45 + j * 0.13) * s
        P.append(k.torus(name + f"_mane{j}", r, 0.04 * s, (x + 0.05 * s, y + 0.05 * s, zz), m, seg=48, minor=8,
                         rot=(15, 0, 0)))
        for b in range(int(14 + j * 2)):
            a = 2 * math.pi * b / (14 + j * 2)
            if math.sin(a) > 0.3:
                continue
            P.append(k.sphere(name + f"_b{j}_{b}", 0.045 * s, (x + 0.05 * s + math.cos(a) * r, y + 0.05 * s + math.sin(a) * r * 0.97,
                                                              zz + 0.06 * s), m, seg=8))
    o = k.join(P, name)
    k.displace(o, strength=0.015 * s, size=0.05 * s, seed=rnd.randint(0, 99))
    return o


def build(k):
    rnd = random.Random(246)
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    k.world_sky(zenith=(0.6, 0.65, 0.72), horizon=(0.85, 0.82, 0.75), strength=1.0)
    granite = k.mat_noise("granite", (0.05, 0.055, 0.058), (0.26, 0.27, 0.26), scale=25, rough=0.45, bump=1.6, detail=12)
    dark = k.mat("crevice", (0.01, 0.01, 0.01), rough=0.9)
    k.tag(yali(k, (0.85, 0.2, 2.05), 0.85, granite, dark, rnd), "yali")
    k.tag(k.box("plinth", (2.6, 1.6, 0.8), (0.1, 0.3, 0.2), granite), "yali")
    # Sala: warrior statue (hero in stone) lunging with blade up into the lion
    h = k.hero("krishna", (-0.55, -0.35, 0.6), 30, "sword_draw", 0.95, silhouette=granite)
    k.tag(k.sword((-0.15, -0.55, 1.55), length=1.1, m=granite, rot=(0, -55, 0)), "sword")
    # sunlit ochre portico behind
    sand = k.mat_noise("sandstone", (0.3, 0.2, 0.09), (0.62, 0.46, 0.22), scale=8, rough=0.8, bump=0.8)
    P = []
    for j, x in enumerate([-3.6, -2.0, -0.4, 1.2, 2.8]):
        P.append(k.pillar((x, 7.0, 0), h=5.0, r=0.35, m=sand, bands=6, name=f"bgp{j}"))
    P.append(k.box("bg_wall", (16, 0.6, 6), (0, 10.5, 3), k.mat_noise("umber", (0.22, 0.16, 0.09), (0.42, 0.32, 0.18), scale=5)))
    P.append(k.box("bg_eave", (16, 2.0, 0.4), (0, 7.5, 5.2), sand))
    for o in P:
        k.tag(o, "pillars")
    k.ground(80, c1=(0.35, 0.3, 0.22), c2=(0.5, 0.42, 0.3))
    k.box("portico_roof", (12, 7, 0.4), (0, -1.0, 4.2), granite)
    k.sun(azimuth=200, elevation=45, color=(1.0, 0.85, 0.6), strength=5.0, angle=2)
    k.light("AREA", (-1.5, -5, 2.0), color=(0.8, 0.85, 0.95), energy=500, size=4, target=(0.3, 0, 1.8))
    k.camera((0.0, -4.0, 1.95), (0.1, 0.0, 2.0), lens=50, dof_target=(0.6, -0.4, 2.0), fstop=1.4)
    k.post(vignette=0.25, contrast=10, saturation=0.9)
