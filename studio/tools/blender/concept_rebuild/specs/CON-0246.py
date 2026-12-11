"""CON-0246 Yali / lion motif reference: Sala slaying the lion, dark stone portrait against sunlit ochre pillars."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Sala and the Yali: Dark Stone Lion against Sunlit Pillars"
CHECKLIST = [
    dict(item="Fierce Yali / lion head with beaded mane fills the right of frame", src="description", tags=["yali"], min=0.2),
    dict(item="Warrior (Sala) striking the lion with a blade", src="description", tags=["krishna", "sword"], min=0.002),
    dict(item="Sunlit sandstone-ochre pillars behind", src="camera / lighting", tags=["pillars"], min=0.05, where="top"),
    dict(item="Eye-level tight framing, shallow depth of field", src="camera", cam=dict(dof=True, lens_min=45, pitch_min=-10, pitch_max=10)),
    dict(item="Soft portico shade on the foreground sculpture", src="lighting", visual=True),
    dict(item="Cool granite grey foreground vs warm beige / umber background", src="lighting palette", visual=True),
    dict(item="Richly textured heroic craftsmanship", src="vfx / story", visual=True),
]
TARGET_CELL = (3, 5)
VISUAL = {}


def yali(k, loc, s, m, dark, eye_m, name="yali"):
    x, y, z = loc
    P = [k.sphere(name + "_body", 0.6 * s, (x + 0.1 * s, y + 0.4 * s, z - 0.9 * s), m, seg=24, scale=(1.0, 1.2, 1.4)),
         k.sphere(name + "_head", 0.5 * s, (x, y, z), m, seg=32, scale=(1.0, 0.85, 1.0)),
         k.sphere(name + "_muzzle", 0.3 * s, (x, y - 0.38 * s, z - 0.12 * s), m, seg=24, scale=(1.2, 0.8, 0.7)),
         k.sphere(name + "_nose", 0.12 * s, (x, y - 0.6 * s, z + 0.02 * s), m, seg=16, scale=(1.4, 0.8, 0.8)),
         k.torus(name + "_mouth", 0.2 * s, 0.05 * s, (x, y - 0.5 * s, z - 0.3 * s), dark, rot=(70, 0, 0), seg=32, minor=8, scale=(1.4, 1, 0.6)),
         k.cyl(name + "_crest", 0.32 * s, 0.35 * s, (x, y + 0.05 * s, z + 0.4 * s), m, seg=12, r2=0.2 * s)]
    for sx in (-1, 1):
        P.append(k.sphere(name + f"_eye{sx}", 0.1 * s, (x + sx * 0.2 * s, y - 0.4 * s, z + 0.16 * s), eye_m, seg=16))
        P.append(k.torus(name + f"_brow{sx}", 0.12 * s, 0.04 * s, (x + sx * 0.2 * s, y - 0.42 * s, z + 0.2 * s), m, rot=(90, 0, 0), seg=24, minor=6))
        P.append(k.sphere(name + f"_ear{sx}", 0.14 * s, (x + sx * 0.5 * s, y - 0.05 * s, z + 0.25 * s), m, seg=12, scale=(0.6, 0.4, 1.2)))
        P.append(k.cyl(name + f"_fang{sx}", 0.03 * s, 0.14 * s, (x + sx * 0.12 * s, y - 0.55 * s, z - 0.22 * s), m, seg=6, r2=0.0, rot=(180, 0, 0)))
    for i in range(5):   # crest spikes
        a = (i - 2) * 0.35
        P.append(k.cyl(name + f"_sp{i}", 0.07 * s, 0.35 * s, (x + math.sin(a) * 0.25 * s, y + 0.05 * s, z + 0.7 * s), m, seg=6, r2=0.01 * s,
                       rot=(0, math.degrees(a) * 0.8, 0)))
    for r in range(6):   # beaded mane collars under the face
        rr = (0.42 + r * 0.07) * s
        zz = z - (0.42 + r * 0.13) * s
        for j in range(36):
            a = math.pi * (0.15 + 0.7 * j / 35)
            P.append(k.sphere(f"{name}_b{r}_{j}", 0.045 * s, (x - math.cos(a) * rr, y - math.sin(a) * rr * 0.7 + 0.1 * s, zz), m, seg=8))
    o = k.join(P, name)
    k.displace(o, 0.01 * s, 0.03, seed=3)
    return o


def build(k):
    rnd = random.Random(246)
    k.render_setup(samples=20, style="photoreal", exposure=0.4)
    k.world_sky(zenith=(0.6, 0.65, 0.72), horizon=(0.85, 0.82, 0.75), strength=1.0)
    granite = k.mat_noise("granite", (0.07, 0.072, 0.075), (0.3, 0.3, 0.29), scale=18, rough=0.55, bump=1.0, detail=12)
    dark = k.mat("crevice", (0.01, 0.01, 0.01), rough=0.9)
    eye = k.mat("stone_eye", (0.22, 0.22, 0.21), rough=0.35)
    sand = k.mat_noise("sandstone", (0.42, 0.3, 0.16), (0.7, 0.55, 0.32), scale=6, rough=0.8, bump=0.6)
    k.tag(yali(k, (0.55, 0.0, 2.15), 1.0, granite, dark, eye), "yali")
    k.tag(k.box("plinth", (2.6, 1.6, 0.8), (0.1, 0.3, 0.2), granite), "yali")
    h = k.hero("krishna", (-0.55, -0.35, 0.6), face=-40, pose_name="sword_draw", scale=0.85, silhouette=granite)
    sw = k.sword((-0.15, -0.55, 1.55), length=1.0, m=granite, rot=(0, -55, 0))
    k.tag(sw, "sword")
    # background: sunlit sandstone pillars and eaves of the mandapa
    pil = []
    for i in range(6):
        px = -4.5 + i * 1.9
        pil.append(k.pillar((px, 7.0 + (i % 2) * 1.5, 0), h=5.0, r=0.4, m=sand, bands=6, name=f"bgp{i}"))
    pil.append(k.box("bg_wall", (16, 0.6, 6), (0, 10.5, 3), sand))
    pil.append(k.box("bg_eave", (16, 2.0, 0.4), (0, 7.5, 5.2), sand))
    for o in pil:
        k.tag(o, "pillars")
    k.ground(size=60, c1=(0.35, 0.3, 0.22), c2=(0.5, 0.42, 0.3))
    # portico roof shading the foreground; hard sun on the background only
    roof = k.box("portico_roof", (12, 7, 0.4), (0, -1.0, 4.2), granite)
    k.sun(azimuth=150, elevation=45, color=(1.0, 0.85, 0.6), strength=5.0, angle=1.0)
    k.light("AREA", (-1.5, -5, 2.0), color=(0.8, 0.85, 0.95), energy=250, size=4, target=(0.3, 0, 1.8))
    k.camera((0.0, -3.3, 1.95), (0.05, 0.0, 1.9), lens=50, dof_target=(0.4, -0.4, 2.0), fstop=2.0)
    k.post(vignette=0.25, contrast=10, saturation=0.95)
