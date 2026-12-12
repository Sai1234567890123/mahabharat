"""CON-0338 Submerged Dwaraka lookdev study (multi-biome benchmark, underwater vignette): an extreme-wide, symmetrical
low-angle view down a drowned processional avenue of colossal architectural ribs toward a giant guardian statue, cold
cyan god-rays falling from the surface, drifting particulates, magenta coral on the fallen stones, and a tiny Krishna
figure on the avenue for monumental scale."""
TITLE = "Submerged Dwaraka: colossal ribs and guardian in cyan god-rays"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal drowned guardian statue at the end of the avenue", src="required_assets / shot_scale", tags=["statue"], min=0.04),
    dict(item="Monumental architectural ribs / arches", src="required_assets", tags=["ribs"], min=0.15),
    dict(item="Tiny Krishna figure for human scale", src="hero_focus / style", tags=["krishna"], min=0.0015),
    dict(item="Volumetric-looking god-rays from the surface", src="vfx / lighting", tags=["rays"], min=0.01),
    dict(item="Coral scatter (magenta) on the ruins", src="required_assets / palette", tags=["coral"], min=0.004),
    dict(item="Underwater particulates", src="vfx", tags=["particles"], min=0.0005),
    dict(item="Wide symmetrical monumental low angle", src="camera", cam=dict(lens_max=28, z_max=3.0, pitch_min=3)),
    dict(item="Deep ocean cyan with cold top shafts and coral magenta accents; solitude and scale", src="lighting / palette / atmosphere", visual=True),
]
VISUAL = {7: "partial: deep ocean cyan, pale cold shafts from the surface, drifting particulates and magenta coral read with real solitude and scale; one biome only (the underwater Dwaraka vignette of the multi-biome reel), no caustic pattern, and the guardian statue is half lost behind the ribs and in the haze"}


def build(k):
    import random
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.05, 0.4, 0.5), horizon=(0.0, 0.1, 0.14), ground=(0.0, 0.03, 0.04), strength=1.0)
    k.sun(azimuth=20, elevation=75, color=(0.5, 0.95, 1.0), strength=3.0, angle=4.0)
    k.ground(c1=(0.12, 0.2, 0.18), c2=(0.25, 0.3, 0.25), scale=0.3, bump=0.6)
    stone = k.mat_noise("drowned_stone", (0.16, 0.24, 0.24), (0.3, 0.36, 0.32), scale=2, rough=0.8, bump=0.5)
    st = k.guardian_statue((0, 76, 0), h=52, m=stone, face=0, weapon="gada")
    k.tag(st, "statue")
    ribs = []
    for i in range(7):
        y = 12 + i * 11
        ribs.append(k.arch((-14, y, 0), (14, y, 0), 26, 2.2, stone, name=f"rib{i}", pointed=1.0))
        for sx in (-1, 1):
            ribs.append(k.pillar((sx * 14, y, 0), h=4, r=2.0, m=stone, name=f"ribfoot{i}{sx}"))
    for o in ribs:
        k.tag(o, "ribs")
    rnd = random.Random(4)
    coral = k.mat_noise("coral", (0.85, 0.05, 0.4), (1.0, 0.25, 0.55), scale=6, rough=0.6)
    C = []
    for i in range(40):
        sx = rnd.choice((-1, 1))
        p = (sx * rnd.uniform(5, 13), rnd.uniform(4, 70), 0)
        blk = k.box(f"fallen{i}", (rnd.uniform(1, 3), rnd.uniform(1, 3), rnd.uniform(0.6, 1.8)), p, stone,
                    rot=(rnd.uniform(-10, 10), rnd.uniform(-10, 10), rnd.uniform(0, 90)))
        k.tag(blk, "ribs")
        for j in range(3):
            C.append(k.sphere(f"coral{i}_{j}", rnd.uniform(0.25, 0.6), (p[0] + rnd.uniform(-0.8, 0.8), p[1] + rnd.uniform(-0.8, 0.8),
                                                                     rnd.uniform(0.8, 1.6)), coral, seg=10, scale=(1, 1, 0.6)))
    for o in C:
        k.tag(o, "coral")
    k.hero("krishna", (0, 9, 0), face=180, pose_name="stand")
    for o in k.light_rays((0, 60, 80), (0, 40, 0), n=10, length=90, spread=14, width=(0.8, 3.0), color=(0.4, 0.95, 1.0),
                          strength=0.5, seed=3) or []:
        k.tag(o, "rays")
    p = k.motes((0, 25, 6), (16, 25, 8), n=500, r=(0.02, 0.05), color=(0.7, 1.0, 1.0), strength=3, seed=1, name="particles")
    k.tag(p, "particles")
    k.light("SPOT", (0, 8, 3), (0.8, 0.95, 1.0), 6000, 0.3, target=(0, 9, 1), spot=22)     # submersible spotlight cone
    k.light("AREA", (0, 60, 50), (0.3, 0.9, 1.0), 40000, 30, target=(0, 50, 0))
    k.camera((0, -6, 1.6), (0, 60, 14), lens=22)
    k.post(mist=(20, 150, (0.02, 0.25, 0.3), 0.6), bloom=0.6, bloom_threshold=0.8, contrast=8, saturation=1.1, vignette=0.4)
