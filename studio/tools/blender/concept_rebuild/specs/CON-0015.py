"""CON-0015 Night Camp Banner-Raise Crane (Kurukshetra). REF-0005's painted half: a figure on a crimson balcony against a
violet-blue rose window. Rebuilt as the orbit's mid point: Arjuna hoisting the Kapi-dhvaja before a circular sacred
pavilion on a ridge, fire-pots as warm key, moon rim from behind, the glowing night camp valley below."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Night Camp Banner-Raise Crane"
TARGET_CELL = (2, 3)
CHECKLIST = [
    dict(item="Hero hoisting the Kapi-dhvaja war standard overhead", src="description / assets", tags=["hero", "banner"],
         min=0.04),
    dict(item="Circular sacred pavilion behind him", src="description", tags=["pavilion"], min=0.06),
    dict(item="Glowing night camp valley with tent array", src="description / assets", tags=["camp"], min=0.03),
    dict(item="Fire-pots lighting the hero", src="lighting", tags=["firepots"], min=0.002),
    dict(item="Orbiting crane, slight high angle", src="camera", cam=dict(z_min=3, pitch_max=-3)),
    dict(item="Warm fire-pot key + moonlit rim", src="lighting", visual=True),
    dict(item="Burgundy/indigo night, rose-magenta highlight on the hero, triumphant", src="style / palette", visual=True),
]
VISUAL = {5: "pass: two fire-pots throw a hot orange key and pool on the ridge, cool moon disc and blue rim behind the dome",
          6: "partial: indigo sky + burgundy pavilion read, but the floor posterizes to saturated orange/red rings, the rose "
             "spot on Arjuna barely reads, he is small (auto fail 0.9 %) and the ape banner is off the top edge, so the "
             "hoist does not read as triumphant; camp tents sit too close to ridge level"}


def build(k):
    import math
    import random
    import _agent1 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    mdir = (-0.8, 0.6, 0.35)
    k.world_sky(zenith=(0.02, 0.02, 0.08), horizon=(0.12, 0.08, 0.25), ground=(0.04, 0.02, 0.04), strength=0.7,
                sun_dir=mdir, sun_color=(0.75, 0.8, 1.0), sun_glow=3.0, glow_size=0.006, stars=True)
    k.sun(azimuth=215, elevation=30, color=(0.6, 0.7, 1.0), strength=1.2)   # moon rim from behind
    sand = k.mat_noise("ridge_stone", (0.16, 0.05, 0.06), (0.26, 0.09, 0.09), scale=1.0, rough=0.9, bump=0.4)
    # ridge plateau the pavilion stands on; valley floor far below
    k.tag(k.cyl("ridge", 12, 14, (-1, 4, -14), sand, seg=48, r2=8.5), "pavilion")
    k.ground(c1=(0.05, 0.03, 0.05), c2=(0.1, 0.05, 0.07), scale=0.1, loc=(0, 0, -12))
    # circular pavilion: ring of pillars, entablature ring, dome
    pav = []
    C = (-4.0, 7.5, 0)
    for i in range(10):
        a = 2 * math.pi * i / 10
        pav.append(k.pillar((C[0] + math.cos(a) * 3.6, C[1] + math.sin(a) * 3.6, 0.3), h=4.2, r=0.25, m=sand, bands=3,
                            name=f"pav_p{i}"))
    pav.append(k.cyl("pav_base", 4.4, 0.3, (C[0], C[1], 0), sand, seg=48))
    pav.append(k.torus("pav_ring", 3.6, 0.35, (C[0], C[1], 5.3), sand))
    pav.append(k.sphere("pav_dome", 4.0, (C[0], C[1], 5.4), sand, seg=32, scale=(1, 1, 0.75)))
    pav.append(k.cyl("pav_finial", 0.12, 1.4, (C[0], C[1], 8.3), k.mat("gold", (0.9, 0.6, 0.2), 0.3, 1.0), seg=8))
    for o in pav:
        k.tag(o, "pavilion")
    # Arjuna hoisting the standard: pole in both raised hands, ape banner on top
    h = k.hero("arjuna", (1.2, 0.0, 0.0), face=-50, pose_name="arms_raised", scale=1.0, tag_name="hero")
    wood = k.mat("pole", (0.15, 0.07, 0.03), 0.7)
    pole = k.cyl("dhvaja_pole", 0.05, 6.5, (1.25, 0.1, 0.6), wood, seg=8, rot=(-6, 4, 0))
    k.tag(pole, "banner")
    ban = k.kit("krk_ape_banner", (1.6, 0.2, 5.0), face=-20)
    A.fit_height(ban, 2.4)
    k.tag(ban, "banner")
    cloth = k.mat("banner_cloth", (0.75, 0.12, 0.2), rough=0.6, emit=(0.8, 0.15, 0.3), emit_strength=0.3)
    k.tag(k.ribbon("pennant", [(1.4, 0.1, 6.8), (2.6, 0.3, 6.6), (3.8, 0.1, 6.9), (4.9, 0.4, 6.5)], [0.7, 0.6, 0.4, 0.05], cloth,
                   up=(0, 0, 1)), "banner")
    k.light("SPOT", (4, -6, 7), color=(1.0, 0.5, 0.75), energy=5000, size=0.4, target=(1.2, 0, 2.0), spot=14)   # rose spot
    # fire-pots: stone bowls with flames, warm key
    fp = []
    for i, (x, y) in enumerate(((-1.5, -1.0), (2.4, 2.2))):
        fp.append(k.cyl(f"firepot{i}", 0.4, 0.8, (x, y, 0), sand, seg=16, r2=0.55))
        f = k.sphere(f"fp_flame{i}", 0.22, (x, y, 1.1), k.glow_falloff("fp_flame", (1.0, 0.5, 0.12), 30, 1.4), seg=12,
                     scale=(1, 1, 1.8))
        f.visible_shadow = False
        fp.append(f)
        k.light("POINT", (x, y, 1.5), color=(1.0, 0.5, 0.15), energy=500, size=0.3)
    for o in fp:
        k.tag(o, "firepots")
    # the night camp in the valley: tent rows with campfires
    rnd = random.Random(4)
    camp = []
    src = None
    for i in range(36):
        x, y = rnd.uniform(-80, -18), rnd.uniform(5, 80)
        if src is None:
            src = k.kit("krk_war_tent", (x, y, -12), rnd.uniform(0, 360), 0.5)
            camp.append(src)
        else:
            camp.append(k.instance(src, (x, y, -12), rnd.uniform(0, 360), 0.5))
    fire_m = k.glow_falloff("camp_fire", (1.0, 0.55, 0.15), 40, 1.3)
    for i in range(70):
        f = k.sphere(f"campfire{i}", rnd.uniform(0.5, 1.0), (rnd.uniform(-90, -15), rnd.uniform(0, 90), -11.5), fire_m, seg=8)
        f.visible_shadow = False
        camp.append(f)
    k.light("AREA", (-50, 45, -6), color=(1.0, 0.5, 0.15), energy=40000, size=60, target=(-50, 45, -12))
    for o in camp:
        k.tag(o, "camp")
    k.camera((5.0, -5.2, 3.4), (0.6, 1.0, 3.0), lens=24, roll=-3)
    k.post(mist=(30, 120, (0.12, 0.06, 0.16), 0.4), bloom=0.7, bloom_threshold=0.9, posterize=10, ink=0.7, vignette=0.4,
           saturation=1.1, contrast=8)
