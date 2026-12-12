"""REF-0207 Vishwaroopa darshan plate (reel 9:16, traditional painted devotional illustration): front-on, Krishna in his
universal form stands before a golden radiance, tiers upon tiers of crowned divine heads fanning out behind him into a
pitch-black cosmic void, while below a blazing hellfire maw swallows the warriors of Kurukshetra; golden embers drift.
Painterly brushwork (kuwahara). Original Mahabharata staging (Gita Ch. 11), no text overlays."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vishwaroopa: Crowned Heads and the Blazing Maw"
CHECKLIST = [
    dict(item="Krishna front-on as the iconic central figure", src="camera_angle / mahabharata_application",
         tags=["krishna"], min=0.04, where="center"),
    dict(item="Dense rows of crowned divine heads", src="camera_angle / start_beats", tags=["heads"], min=0.15),
    dict(item="Golden inner radiance behind the form", src="lighting", tags=["radiance"], min=0.04),
    dict(item="Blazing infernal mouth swallowing warriors", src="lighting / vfx_elements", tags=["maw"], min=0.05),
    dict(item="Floating golden embers", src="vfx_elements", tags=["embers"], min=0.001),
    dict(item="Golden radiance against pitch-black void and blazing orange mouth", src="lighting", visual=True),
    dict(item="Palette saffron/gold, Vishnu blue, crimson, ochre, hellfire orange over obsidian black", src="palette",
         visual=True),
]
TARGET_CELL = (1, 4)
VISUAL = {}


def build(k):
    import math
    import random
    import _s2
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.005, 0.004, 0.008), ground=(0, 0, 0), strength=1.0)
    cam = (0, -10.5, 3.9)
    rad = k.sphere("radiance", 5.0, (0, 11, 5.5), k.glow_falloff("rad_m", (1.0, 0.7, 0.25), 1.6, 1.6))
    hal = k.halo((0, 1.2, 4.3), 1.8, color=(1.0, 0.75, 0.3), strength=3, face_to=cam, rays=16, name="halo")
    _s2.tag_all(k, [rad, hal], "radiance")
    # tiers of crowned heads fanning out behind (gold, blue and ochre skins)
    rnd = random.Random(7)
    skins = [k.mat("skin_blue", (0.12, 0.25, 0.6), 0.5), k.mat("skin_ochre", (0.75, 0.45, 0.2), 0.5),
             k.mat("skin_gold", (0.85, 0.6, 0.25), 0.35, metal=0.4)]
    gold = k.mat("crown_m", (0.95, 0.65, 0.15), 0.25, metal=1.0)
    P = []
    for tier in range(6):
        R = 3.2 + tier * 1.15
        n = 9 + tier * 4
        for i in range(n):
            a = math.pi * (0.04 + 0.92 * i / (n - 1))
            x, z = math.cos(a) * R * 1.15, 4.4 + math.sin(a) * R * 0.95
            y = 4.0 + tier * 0.9
            s = 0.8 + tier * 0.08
            P.append(k.sphere(f"head{tier}_{i}", 0.42 * s, (x, y, z), skins[rnd.randint(0, 2)], seg=14,
                              scale=(1, 1, 1.15)))
            P.append(k.cyl(f"crown{tier}_{i}", 0.3 * s, 0.6 * s, (x, y, z + 0.35 * s), gold, seg=10, r2=0.05 * s))
    _s2.tag_all(k, [k.join(P, "heads")], "heads")
    # Krishna in front, larger than life
    k.hero("krishna", (0, 0, 0.6), face=0, pose_name="arms_raised", scale=2.2, tag_name="krishna")
    k.light("AREA", (0, -6, 6), color=(1.0, 0.8, 0.5), energy=1500, size=5, target=(0, 0, 3))
    # blazing maw at the bottom: fiery ring of fangs and a lava throat swallowing warrior silhouettes
    fire = k.emission("maw_fire", (1.0, 0.4, 0.05), 3.0)
    throat = k.sphere("throat", 3.2, (0, 2, -1.8), k.glow_falloff("throat_m", (1.0, 0.5, 0.08), 2.5, 1.4),
                      scale=(1.6, 1, 0.7))
    lip = k.torus("maw_lip", 4.4, 0.35, (0, 0.5, -1.2), k.mat("lip_m", (0.45, 0.04, 0.02), 0.5), rot=(80, 0, 0),
                  scale=(1.2, 1, 0.6))
    F = [throat, lip]
    for i in range(14):
        a = math.pi * (1.05 + 0.9 * i / 13)
        F.append(k.cyl(f"fang{i}", 0.22, 1.0, (math.cos(a) * 5.0, 0.2, -1.0 + math.sin(a) * -1.4), k.mat("fang_m",
                       (0.9, 0.85, 0.7), 0.4), seg=8, r2=0.0, rot=(0, 0, 0)))
    for i in range(5):
        F += _s2.flame_ribbon(k, _s2.s_curve((rnd.uniform(-4, 4), 0.0, -0.6), rnd.uniform(1.0, 1.8), 0.3,
                                             phase=rnd.uniform(0, 6)), 0.5, name=f"flame{i}", up=(0, 1, 0))
    sil = k.silhouette_mat("war_sil", (0.03, 0.01, 0.0))
    for i, x in enumerate((-2.5, -1.0, 1.2, 2.8)):
        F.append(_s2.figure(k, (x, 0.8, -1.2 + 0.2 * i), sil, face=rnd.uniform(-40, 40), h=0.9, pose="arms_up",
                            name=f"falling{i}"))
    _s2.tag_all(k, F, "maw")
    k.light("POINT", (0, -1, 0.0), color=(1.0, 0.45, 0.1), energy=800, size=2)
    em = _s2.streaks(k, (0, 2, 5), (7, 2, 6), 80, (0.2, 0, 1), 0.25, (1.0, 0.75, 0.3), 10, seed=3, name="embers",
                     width=(0.03, 0.06))
    k.tag(em, "embers")
    k.camera(cam, (0, 0, 3.6), lens=35)
    k.post(kuwahara=5, bloom=0.5, saturation=1.25, contrast=10, vignette=0.3)
