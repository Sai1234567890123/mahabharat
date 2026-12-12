"""CON-0043 Colossal Temple-Bell Archway Fly-Through: 24 mm rear-chase rail diving beneath a giant carved bronze temple
bell hung inside a dark stone mandapa portal. Hanuman (primitives: no rig) flies flat out under the bell gripping his
golden gada at his side; through the portal a bright misty jungle valley with twin waterfalls under a slate storm sky,
one gold sunrise beam breaking through. Dark archway foreground against the bright valley."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Colossal Temple-Bell Archway Fly-Through"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Giant carved bronze temple bell hanging overhead", src="description / assets (giant bronze bell)", tags=["bell"], min=0.04, where="upper_half"),
    dict(item="Dark stone mandapa portal framing the shot", src="description / lighting_plan / assets (mandapa arch kit)", tags=["mandapa"], min=0.15),
    dict(item="Hanuman in horizontal flight under the bell, gripping a golden gada", src="animation_requirements / hero_focus", tags=["hanuman"], min=0.005, where="center"),
    dict(item="Distant waterfalls framed by the portal", src="description / assets (waterfall terrain)", tags=["waterfall"], min=0.008),
    dict(item="Bright misty jungle valley beyond", src="lighting_plan / palette", tags=["valley"], min=0.05),
    dict(item="24 mm forward fly-through rail behind the hero", src="camera_plan", cam=dict(lens_max=26)),
    dict(item="Dark archway foreground against a bright misty valley; slate, jungle green, gold, white spray", src="lighting_plan / palette", visual=True),
    dict(item="Exhilarating speed and monumental temple scale", src="story_purpose / shot_scale", visual=True),
]
VISUAL = {6: "pass: near-black pillars and bronze bell frame a pale misty green valley; slate sky, gold beam and white falls read, no fire or lightning",
          7: "partial: bell and portal feel monumental, but the primitive Hanuman sits low-right and the falls are flat bars, so speed reads weakly"}


def build(k):
    import math
    import random
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(43)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.29, 0.34), horizon=(0.72, 0.76, 0.78), ground=(0.2, 0.24, 0.2), strength=1.3,
                sun_dir=Vector((0.25, 1.0, 0.3)).normalized(), sun_color=(1.0, 0.72, 0.38), sun_glow=1.5, glow_size=0.012)
    k.sun(azimuth=160, elevation=25, color=(0.85, 0.88, 0.95), strength=2.2)

    # --- valley: jungle floor, canopy, cliffs with twin waterfalls, mist
    V = [k.ground(c1=(0.05, 0.13, 0.05), c2=(0.12, 0.24, 0.09), scale=0.06, bump=0.6, loc=(0, 0, -30))]
    canopy = k.mat_noise("canopy", (0.04, 0.13, 0.04), (0.14, 0.28, 0.09), scale=0.4, rough=0.9, bump=0.5)
    for j in range(40):
        x, y = rnd.uniform(-90, 90), rnd.uniform(40, 220)
        r = rnd.uniform(4, 9)
        V.append(k.sphere(f"canopy{j}", r, (x, y, -30 + r * 0.3), canopy, seg=12, scale=(1, 1, 0.6)))
    cliff = k.mat_noise("cliff", (0.18, 0.2, 0.18), (0.36, 0.38, 0.34), scale=0.6, rough=0.9, bump=0.6)
    moss = k.mat_noise("moss", (0.08, 0.18, 0.07), (0.2, 0.3, 0.12), scale=0.5, rough=0.9, bump=0.5)
    for j, (x, w, h) in enumerate(((-55, 40, 95), (-12, 30, 80), (30, 36, 100), (75, 40, 85))):
        c = A.boulder(k, (x, 170, -30), (w, 18, h), cliff if j % 2 else moss, seed=j, name=f"cliff{j}")
        V.append(c)
    for o in V:
        k.tag(o, "valley")
    water = k.glow_falloff("falls_m", (0.8, 0.88, 0.92), 0.9, 1.2)
    for j, (x, w) in enumerate(((-31, 6), (9, 8))):
        f = k.plane(f"falls{j}", w, 95, (x, 150, 15), water, rot=(90, 0, 0))
        f.visible_shadow = False
        k.tag(f, "waterfall")
        for i in range(3):
            s = k.sphere(f"spray{j}{i}", rnd.uniform(9, 14), (x + rnd.uniform(-6, 6), 145, -28 + i * 3),
                         k.glow_falloff(f"spray_m{j}{i}", (0.85, 0.9, 0.92), 0.3, 2.5), seg=16, scale=(1.4, 0.6, 0.5))
            s.visible_shadow = False
            k.tag(s, "waterfall")
    k.tag(A.cloud_cards(k, (0, 210, 70), (140, 20, 15), 10, r=(30, 50), c1=(0.3, 0.33, 0.37), c2=(0.5, 0.53, 0.56),
                        strength=0.35, seed=4, squash=0.4, power=2.5)[0], "clouds")
    for o in A.open_rays(k, (35, 200, 90), (10, 120, -30), n=4, length=150, spread=6, width=(3, 8), color=(1.0, 0.75, 0.35),
                         strength=0.35, seed=3, name="sun_beam"):
        k.tag(o, "beam")
    lm = k.emission("lightning_m", (0.45, 0.9, 1.0), 6.0)
    k.tag(A.bolt(k, (-70, 215, 85), (-58, 215, 40), lm, width=0.7, jag=0.12, seed=2, branches=3, name="lightning"), "lightning")

    # --- the mandapa portal (dark sandstone), camera sits just inside it
    stone = k.mat_noise("mandapa_stone", (0.07, 0.065, 0.055), (0.17, 0.15, 0.12), scale=2.0, rough=0.85, bump=0.7)
    M = []
    for sx in (-1, 1):
        for yy in (2, 12):
            M.append(k.pillar((sx * 8, yy, 0), h=16, r=1.1, m=stone, bands=6, name=f"pil{sx}{yy}"))
        M.append(k.box(f"wall{sx}", (3, 14, 22), (sx * 11, 7, 7), stone))
    M.append(k.box("plinth", (26, 16, 4), (0, 7, -2), stone))
    M.append(k.box("lintel_front", (24, 3, 3.2), (0, 12, 18.6), stone))
    M.append(k.box("lintel_back", (24, 3, 3.2), (0, 2, 18.6), stone))
    M.append(k.box("roof", (26, 16, 2.5), (0, 7, 21.4), stone))
    for i in range(9):   # carved corbel teeth under the front lintel
        M.append(k.box(f"corbel{i}", (1.2, 1.2, 1.0), (-9 + i * 2.25, 10.6, 16.6), stone))
    M.append(k.box("roof_tier", (20, 12, 2.5), (0, 7, 24.0), stone))
    for o in M:
        k.tag(o, "mandapa")

    # --- the bell (bronze, carved bands) hung from the roof on a chain
    bronze = k.mat_noise("bronze", (0.32, 0.17, 0.06), (0.62, 0.38, 0.14), scale=5, rough=0.35, metal=1.0, bump=0.3)
    patina = k.mat("patina", (0.12, 0.22, 0.17), 0.6, metal=0.5)
    by, bz = 7, 9.0
    B = [k.cyl("bell_body", 3.0, 4.8, (0, by, bz), bronze, seg=48, r2=1.9),
         k.torus("bell_lip", 3.0, 0.32, (0, by, bz), bronze, seg=64, minor=10),
         k.sphere("bell_dome", 1.9, (0, by, bz + 4.8), bronze, seg=32, scale=(1, 1, 0.6)),
         k.torus("bell_loop", 0.6, 0.18, (0, by, bz + 6.3), bronze, rot=(90, 0, 0), seg=24, minor=8)]
    for i, (z, r) in enumerate(((0.6, 2.85), (2.0, 2.5), (3.6, 2.15))):
        B.append(k.torus(f"bell_band{i}", r, 0.11, (0, by, bz + z), patina if i == 1 else bronze, seg=64, minor=6))
    for i in range(10):
        a = 2 * math.pi * i / 10
        B.append(k.sphere(f"bell_boss{i}", 0.22, (math.cos(a) * 2.35, by + math.sin(a) * 2.35, bz + 2.8), bronze, seg=10))
    B.append(k.cyl("bell_clapper", 0.12, 3.0, (0, by, bz - 0.4), bronze, seg=8))
    B.append(k.sphere("bell_clapper_ball", 0.4, (0, by, bz - 0.4), bronze, seg=12))
    for i in range(5):
        B.append(k.torus(f"chain{i}", 0.35, 0.09, (0, by, bz + 6.9 + i * 0.6), bronze, rot=(90 * (i % 2), 0, 90 * ((i + 1) % 2)),
                         seg=16, minor=6))
    for o in B:
        k.tag(o, "bell")
    k.light("POINT", (0, by - 4, bz - 1.5), color=(1.0, 0.65, 0.3), energy=900, size=1.0)   # warm bounce on the bell rim

    # --- Hanuman flying flat out under the bell, back to camera
    hb, hg = A.flying_hanuman(k, (-0.2, 4.0, 5.0), s=1.6, face=-12, pitch=-4, bank=-18)
    k.tag(hb, "hanuman"); k.tag(hg, "hanuman")
    k.light("POINT", (-1.0, 2.0, 7.5), color=(1.0, 0.8, 0.55), energy=400, size=0.6)
    # speed streaks past the camera
    sm = k.glow_falloff("streak_m", (0.85, 0.9, 1.0), 1.2, 1.0)
    for j in range(16):
        x, z = rnd.uniform(-7, 7), rnd.uniform(1, 15)
        if abs(x) < 2.5 and 3 < z < 8:
            continue
        y = rnd.uniform(-1, 14)
        k.tag(k.ribbon(f"streak{j}", [(x, y, z), (x, y + rnd.uniform(4, 9), z)], [0.05, 0.0], sm, up=(0, 0, 1)), "streaks")

    k.camera((-2.0, -4.0, 6.8), (0.4, 50, 5.2), lens=24)
    k.post(mist=(40, 260, (0.62, 0.67, 0.7), 0.35), bloom=0.5, bloom_threshold=1.0, vignette=0.3, saturation=1.05, contrast=10)
