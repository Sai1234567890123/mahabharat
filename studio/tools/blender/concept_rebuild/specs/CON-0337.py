"""CON-0337 Maya Sabha illusion corridor to a firelit Shiva sanctum (Hastinapur, mystical vision): a dead-centre eye-level
push down a mirror-symmetrical tunnel of nested vermilion Kerala-style arches standing in a mossy green pond, glowing
concentric gold arch rings repeating into deep sanctum black, crimson steps rising to a fire-lit linga alcove wreathed in
incense smoke; a lone warrior (Ashwatthama stand-in, our Arjuna rig) walks the causeway toward the fire."""
import math
TITLE = "Maya Sabha kaleidoscope corridor to the firelit sanctum"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Mirror-symmetrical corridor of nested vermilion temple arches", src="description / required_assets", tags=["corridor"], min=0.2),
    dict(item="Glowing concentric cosmic arch rings", src="vfx", tags=["rings"], min=0.01),
    dict(item="Green pond water with crimson steps / causeway", src="description / palette", tags=["pond"], min=0.08, where="lower_third"),
    dict(item="Sanctum fire and idol alcove at the end of the axis", src="vfx / required_assets", tags=["sanctum"], min=0.004, where="center"),
    dict(item="Lone ritual figure on the causeway", src="hero_focus / animation", tags=["arjuna"], min=0.004),
    dict(item="Eye-level symmetrical central axis", src="camera", cam=dict(lens_max=30, z_max=2.0, pitch_min=-4, pitch_max=6)),
    dict(item="Fiery crimson/amber sanctum bounce vs deep black arches; vermilion, moss green, sandstone, gold", src="lighting / palette", visual=True),
    dict(item="Hypnotic kaleidoscopic symmetry with rising incense smoke", src="vfx / atmosphere", visual=True),
]
VISUAL = {6: "pass: vermilion and mossy green posts over emerald-teal pond water, gold rings, crimson-amber glow from the sanctum, black voids behind the arcade",
          7: "partial: dead-centre symmetry and concentric gold rings give the tunnel trance; no radial zoom blur or true mirror-fold warp (single frame), incense smoke barely reads and the fire alcove is a small bright point at the vanishing point"}


def build(k):
    import random
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.005), horizon=(0.02, 0.01, 0.01), ground=(0.0, 0.0, 0.0), strength=1.0, stars=0.8)
    verm = k.mat_noise("vermilion", (0.55, 0.05, 0.03), (0.32, 0.03, 0.02), scale=4, rough=0.6, bump=0.3)
    moss = k.mat_noise("moss_stone", (0.12, 0.2, 0.05), (0.4, 0.33, 0.22), scale=3, rough=0.85, bump=0.5)
    gold = k.emission("ring_gold", (1.0, 0.62, 0.15), 5)
    water = k.mat("pond", (0.03, 0.22, 0.09), 0.12, spec=0.6)
    P = k.plane("pond_water", 60, 120, (0, 50, 0), water)
    k.tag(P, "pond")
    cw = k.box("causeway", (2.2, 60, 0.25), (0, 30, 0.12), verm)
    k.tag(cw, "pond")
    rnd = random.Random(7)
    C = []
    for i in range(11):
        y = 4 + i * 5
        w = 7.0
        hh = 6.5
        for sx in (-1, 1):
            C.append(k.box(f"post{i}{sx}", (0.7, 0.7, hh), (sx * w / 2, y, hh / 2), verm if i % 2 else moss))
            C.append(k.box(f"plinth{i}{sx}", (1.0, 1.0, 0.5), (sx * w / 2, y, 0.25), moss))
            # tiered sloping roof eaves (Kerala style), mirrored
            C.append(k.box(f"eave{i}{sx}", (w * 0.45, 1.6, 0.25), (sx * w * 0.3, y, hh + 0.9), verm, rot=(0, sx * 28, 0)))
        C.append(k.box(f"lintel{i}", (w + 0.8, 0.8, 0.6), (0, y, hh + 0.3), moss if i % 2 else verm))
        C.append(k.arch((-w / 2 + 0.35, y, hh * 0.72), (w / 2 - 0.35, y, hh * 0.72), 1.4, 0.35, verm, name=f"arch{i}", pointed=0.6))
    for o in C:
        k.tag(o, "corridor")
    # concentric glowing arch rings (half tori) repeating down the axis
    R = []
    for i in range(10):
        y = 6.5 + i * 5
        r = 2.4 - i * 0.06
        t = k.torus(f"ring{i}", r, 0.04, (0, y, 3.2), gold, rot=(90, 0, 0), seg=64, minor=6)
        t.visible_shadow = False
        R.append(t)
    for o in R:
        k.tag(o, "rings")
    # crimson steps up to the sanctum alcove with fire and linga
    S = []
    for j in range(6):
        S.append(k.box(f"step{j}", (4, 0.6, 0.3 * (j + 1)), (0, 58 + j * 0.6, 0.15 * (j + 1)), verm))
    S.append(k.box("alcove_back", (6, 0.6, 7), (0, 63, 3.5), k.mat("sanctum_black", (0.01, 0.005, 0.005), 0.9)))
    stone = k.mat("linga_stone", (0.05, 0.05, 0.05), 0.3)
    S.append(k.cyl("yoni", 0.9, 0.25, (0, 62, 1.95), stone, seg=24))
    S.append(k.cyl("linga", 0.35, 1.0, (0, 62, 2.6), stone, seg=24))
    S.append(k.sphere("linga_top", 0.35, (0, 62, 3.1), stone, seg=16))
    fire = k.emission("sanctum_fire", (1.0, 0.4, 0.06), 25)
    for sx in (-1.5, 1.5):
        S.append(k.cyl(f"lamp{sx}", 0.4, 0.2, (sx, 61.6, 2.0), k.mat("brass", (0.8, 0.55, 0.2), 0.3, metal=1.0), seg=12))
        S.append(k.cyl(f"flame{sx}", 0.22, 0.7, (sx, 61.6, 2.45), fire, seg=10, r2=0.0))
        k.light("POINT", (sx, 61.0, 2.8), (1.0, 0.4, 0.1), 1500, 0.3)
    for o in S:
        k.tag(o, "sanctum")
    k.light("AREA", (0, 56, 6), (1.0, 0.25, 0.08), 4000, 6, target=(0, 30, 0))     # crimson bounce down the corridor
    k.light("AREA", (0, 0, 10), (0.7, 0.8, 0.7), 2500, 10, target=(0, 14, 0))       # faint overcast fill at the mouth
    # incense smoke: soft rising ribbons in the sanctum light
    smoke = k.glow_falloff("incense", (0.9, 0.45, 0.25), 1.2, 2.0)
    for i in range(6):
        x0 = rnd.uniform(-2.5, 2.5)
        pts = [Vector((x0 + 0.5 * math.sin(t * 0.9 + i), 60.5 - t * 0.3, 2.2 + t * 0.8)) for t in range(8)]
        o = k.ribbon(f"smoke{i}", pts, [0.1, 0.3, 0.5, 0.7, 0.9, 1.0, 1.1, 1.2], smoke, up=(0, 1, 0))
        o.visible_shadow = False
    k.hero("arjuna", (0, 9.5, 0.25), face=180, pose_name="stand")
    k.camera((0, -2.0, 1.6), (0, 40, 2.4), lens=26)
    k.post(bloom=0.8, bloom_threshold=0.8, contrast=12, saturation=1.15, vignette=0.4, grain=0.02)
