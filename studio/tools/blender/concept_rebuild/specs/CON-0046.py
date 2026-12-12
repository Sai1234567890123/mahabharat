"""CON-0046 Himalayan Fort Roof & Banner Vista: high-angle 24 mm shot from behind two sabha figures on a fort roof
ridge, framed by big fluttering crimson war-banners, overlooking a tiered Himalayan stone town stepping down into a
golden autumn valley haze. Low warm late-afternoon sun backlights the misty ridges, cool slate shadows on the tiles,
drifting autumn leaves. Anime cel look (posterize + ink); the second-half neon glitch is not this frame."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Himalayan Fort Roof & Banner Vista"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Fluttering crimson war-banners in the foreground", src="description / required_assets (wind-sim banners)", tags=["banners"], min=0.04),
    dict(item="Slate/sandstone fort roof tiles under the camera", src="description / required_assets (roof tiles)", tags=["roof"], min=0.08, where="bottom"),
    dict(item="Tiered Himalayan stone town below", src="description", tags=["town"], min=0.12),
    dict(item="Golden autumn valley and misty ridges", src="description / required_assets (terrain valley)", tags=["valley"], min=0.06),
    dict(item="Figures on the roof ridge seen from behind", src="style camera_angle (behind characters on roof ridge)", tags=["figures"], min=0.004),
    dict(item="Drifting autumn leaves", src="animation_requirements / vfx_elements", tags=["leaves"], min=0.001),
    dict(item="High-angle wide 24 mm panoramic", src="camera_plan", cam=dict(lens_max=26, pitch_max=-5)),
    dict(item="Low warm backlit golden-hour sun, cool slate shadows; amber-gold, slate, autumn crimson", src="lighting_plan / palette", visual=True),
]
VISUAL = {7: "partial: low warm sun backlights a gold valley haze with cool slate town roofs and crimson banners; the far ridges read as faceted dome tents rather than Himalayan mountains, and the anime posterize is muddy on the fort roof"}


def build(k):
    import math
    import random
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(46)
    k.render_setup(samples=20, style="anime", exposure=0.1)
    sd = Vector((0.25, 1.0, 0.1)).normalized()
    k.world_sky(zenith=(0.32, 0.36, 0.48), horizon=(1.0, 0.7, 0.35), ground=(0.3, 0.2, 0.1), strength=1.1, sun_dir=sd,
                sun_color=(1.0, 0.8, 0.45), sun_glow=4.0, glow_size=0.012)
    k.sun(azimuth=166, elevation=12, color=(1.0, 0.7, 0.38), strength=3.5)
    k.light("SUN", (0, 0, 10), color=(0.45, 0.55, 0.8), energy=0.7, target=(0, 10, 0))
    k.tag(k.ground(size=1200, loc=(0, 0, -60), c1=(0.35, 0.2, 0.05), c2=(0.6, 0.38, 0.1), scale=0.05, bump=0.3), "valley")

    tile = k.mat("slate_tiles", (0.3, 0.31, 0.34), 0.7)
    rooftile = k.mat("fort_tiles", (0.5, 0.3, 0.18), 0.75)
    stone = k.mat("town_stone", (0.55, 0.47, 0.38), 0.85)
    wallm = k.mat("terrace_wall", (0.3, 0.26, 0.22), 0.9)
    # fort roof under the camera: a pitched tiled roof with its ridge running away from camera (+Y)
    for sx in (-1, 1):
        r = k.box(f"fort_roof{sx}", (9.5, 12, 0.4), (sx * 4.2, 0, -0.2), rooftile, rot=(0, sx * 25, 0))
        k.tag(r, "roof")
    k.tag(k.box("ridge_beam", (0.5, 12, 0.4), (0, 0, 2.0), k.mat("ridge_wood", (0.2, 0.1, 0.05), 0.6)), "roof")

    # tiered town stepping down the slope toward the valley (+Y, -Z)
    T = []
    for tier in range(7):
        y = 14 + tier * 20
        z = -4 - tier * 6
        T.append(k.box(f"terrace{tier}", (200 - tier * 10, 20, 8), (0, y, z - 4), wallm))
        for j in range(24):
            x = -90 + j * 7.6 + rnd.uniform(-1.5, 1.5)
            w, d = rnd.uniform(5, 7), rnd.uniform(5, 7)
            T.append(A.hip_roof(k, (x, y + rnd.uniform(-4, 4), z), w, d, rnd.uniform(3, 5), rnd.uniform(2.5, 3.5), stone, tile,
                                face=rnd.choice((0, 90)), name=f"house{tier}_{j}"))
    for o in T:
        k.tag(o, "town")
    autumn = [k.mat_noise(f"autumn{i}", c1, c2, scale=2, rough=0.9, bump=0.4) for i, (c1, c2) in enumerate(
        (((0.45, 0.06, 0.02), (0.7, 0.18, 0.04)), ((0.55, 0.28, 0.03), (0.85, 0.55, 0.1)), ((0.5, 0.38, 0.05), (0.9, 0.7, 0.15))))]
    for j in range(60):
        tier = rnd.randint(0, 9)
        x, y = rnd.uniform(-110, 110), 14 + tier * 20 + rnd.uniform(-8, 8)
        r = rnd.uniform(2.5, 4.5)
        k.tag(k.sphere(f"tree{j}", r, (x, y, -4 - min(tier, 6) * 6 + r * 0.6), rnd.choice(autumn), seg=10), "valley")
    mm = [k.mat(f"ridge{i}", c, 0.9) for i, c in enumerate(((0.5, 0.4, 0.42), (0.62, 0.5, 0.48), (0.78, 0.62, 0.5)))]
    for j, (yy, hh) in enumerate(((420, 90), (560, 140), (720, 200))):
        mo = k.mountains((0, yy), 1200, hh, depth=20, m=mm[j], seed=j + 7, peaks=9, name=f"ridges{j}")
        mo.location.z -= 60      # k.mountains ignores centre z: sink the ridges onto the valley floor
        k.tag(mo, "valley")
    for j in range(5):
        hz = k.sphere(f"valley_haze{j}", 1.0, (rnd.uniform(-150, 150), rnd.uniform(240, 400), -55),
                      k.glow_falloff(f"vhaze_m{j}", (1.0, 0.75, 0.4), 0.5, 2.2), seg=16, scale=(120, 50, 18))
        hz.visible_shadow = False
        k.tag(hz, "haze")

    # two sabha figures on the ridge, backs to camera
    for x in (-0.8, 0.8):
        k.tag(k.kit("krk_pandava_archer", (x, 1.5, 2.2), face=180 + (10 if x < 0 else -10)), "figures")

    # big crimson war-banners on poles framing the shot, streaming to the right
    crimson = k.mat("banner_crimson", (0.62, 0.03, 0.03), 0.7)
    gold = k.mat("banner_gold", (0.9, 0.6, 0.15), 0.3, metal=1.0)
    pole = k.mat("pole", (0.12, 0.08, 0.05), 0.7)
    for j, (x, y, hgt) in enumerate(((-3.4, 0.0, 6.5), (3.2, 2.0, 6.0), (-2.4, 5.0, 5.5))):
        k.tag(k.cyl(f"pole{j}", 0.08, hgt, (x, y, -1.5), pole, seg=8), "poles")
        k.tag(k.sphere(f"finial{j}", 0.2, (x, y, hgt - 1.4), gold, seg=10), "poles")
        top = Vector((x, y, hgt - 1.8))
        for row, dz in enumerate((0.0,)):
            pts = [top + Vector((0.4 * i, 0.3 * math.sin(i * 1.1 + j), -0.03 * i * i + dz)) for i in range(9)]
            ws = [1.3, 1.3, 1.25, 1.2, 1.1, 1.0, 0.9, 0.7, 0.45]
            fl = k.ribbon(f"banner{j}", [p - Vector((0, 0, w / 2)) for p, w in zip(pts, ws)], ws, crimson, up=(0, 1, 0))
            k.tag(fl, "banners")
    k.tag(A.leaves(k, (0, 4, 4), (9, 8, 4), n=70, size=0.14, seed=6), "leaves")
    k.tag(k.motes((0, 20, 2), (20, 20, 6), n=60, r=(0.03, 0.06), color=(1, 0.8, 0.45), strength=4, seed=2), "motes")

    k.camera((0.6, -6.0, 6.5), (0, 80, -12), lens=24)
    k.post(mist=(50, 500, (1.0, 0.72, 0.42), 0.55), bloom=0.5, bloom_threshold=1.0, posterize=12, ink=0.6, vignette=0.3,
           saturation=1.0, contrast=8)
