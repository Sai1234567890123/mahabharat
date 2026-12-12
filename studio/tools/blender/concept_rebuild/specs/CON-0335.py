"""CON-0335 Sunlit overgrown arcade of the forest ruins (UE5 lookdev reference): a symmetrical low eye-level glide down a
corridor of ruined limestone arches swallowed by moss, creepers and trees, crisp blue sky above, the sun blooming through
the far arch, dust motes in the shafts; bare-chested Arjuna walks the nave past an abandoned wooden cart and crates."""
TITLE = "Sunlit overgrown limestone arcade in the forest ruins"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Symmetrical corridor of ruined limestone arches", src="description / camera / assets", tags=["arches"], min=0.2),
    dict(item="Overgrowth: moss, creepers, trees and undergrowth", src="description / atmosphere", tags=["foliage"], min=0.05),
    dict(item="Arjuna walking the nave (small human scale)", src="hero_focus", tags=["arjuna"], min=0.006, where="center"),
    dict(item="Warm wooden cart, barrels and crates", src="required_assets / palette", tags=["cart"], min=0.004),
    dict(item="Low-to-eye-level symmetrical framing", src="camera", cam=dict(lens_max=32, z_max=1.8, pitch_min=-3, pitch_max=12)),
    dict(item="Crisp sunlit Lumen sky, sun bloom in the arches, dust motes", src="lighting / vfx", visual=True),
    dict(item="Palette: sunlit limestone beige, sky blue, moss green, warm wood brown", src="palette", visual=True),
]
VISUAL = {5: "partial: crisp sunlit pillars, warm light shaft and dust motes in the nave, bloom at the far arch; the sky reads pale blue-white rather than a crisp saturated blue",
          6: "partial: limestone beige, moss/leaf green and warm wood brown read; sky blue is weak and the overgrowth is stylised (blob canopies, sparse creepers) rather than photoreal UE5"}


def build(k):
    import math, random
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.3, 0.75), horizon=(0.6, 0.75, 0.95), ground=(0.25, 0.22, 0.15), strength=1.2,
                sun_dir=Vector((0.15, 0.9, 0.35)).normalized(), sun_color=(1.0, 0.9, 0.7), sun_glow=6.0, glow_size=0.06)
    k.sun(azimuth=170, elevation=35, color=(1.0, 0.92, 0.75), strength=5.0, angle=1.0)
    k.ground(c1=(0.3, 0.33, 0.16), c2=(0.5, 0.45, 0.3), scale=0.5, bump=0.4)
    lime = k.mat_noise("limestone", (0.72, 0.64, 0.5), (0.55, 0.5, 0.4), scale=3, rough=0.85, bump=0.5)
    H = k.hall(length=40, width=9, h=7, spacing=5, m=lime, wall_m=lime, arches=True, back_wall=False, roof=False, name="arcade")
    rnd = random.Random(3)
    for o in H:
        k.tag(o, "arches")
    # ruined: drop a few broken blocks along the nave edges
    for i in range(10):
        b = k.box(f"rubble{i}", (rnd.uniform(0.5, 1.4), rnd.uniform(0.5, 1.2), rnd.uniform(0.3, 0.8)),
                  (rnd.choice((-1, 1)) * rnd.uniform(3, 4.3), rnd.uniform(3, 35), 0.3), lime, rot=(0, 0, rnd.uniform(0, 90)))
        k.tag(b, "arches")
    # overgrowth: trees behind the arcade, grass, hanging creepers
    bark = k.mat("bark", (0.18, 0.13, 0.08), 0.9)
    leaf = k.mat_noise("leaf", (0.12, 0.3, 0.06), (0.25, 0.45, 0.1), scale=6, rough=0.7)
    F = []
    for i, (x, y) in enumerate(((-11, 8), (11, 12), (-10, 22), (12, 28), (-3, 52), (5, 48))):
        F += [o for o in k.tree((x, y, 0), h=rnd.uniform(12, 16), trunk_r=0.7, canopy_r=6, bark=bark, leaf=leaf, seed=i) or []]
    g = k.grass((0, 26), (12, 22), n=7000, h=(0.15, 0.45), m=leaf, seed=1)
    F.append(g)
    vine = k.mat_noise("creeper", (0.08, 0.22, 0.04), (0.18, 0.35, 0.08), scale=8, rough=0.7)
    for i in range(16):
        side = -1 if i % 2 else 1
        y = (i // 2) * 5 + rnd.uniform(-0.6, 0.6)
        z0 = 7.0
        pts = [Vector((side * (4.5 - 0.1 * t), y + 0.2 * math.sin(t), z0 - t * rnd.uniform(0.6, 0.9))) for t in range(6)]
        F.append(k.ribbon(f"creeper{i}", pts, [0.5, 0.45, 0.4, 0.3, 0.2, 0.05], vine, up=(0, 0, 1)))
    for o in F:
        if o is not None:
            k.tag(o, "foliage")
    # wooden cart, barrels and crates by the left pillars
    wood = k.mat_noise("wood", (0.35, 0.2, 0.09), (0.5, 0.3, 0.14), scale=10, rough=0.75)
    C = [k.box("cart_bed", (1.4, 2.4, 0.25), (-2.6, 7.5, 0.85), wood),
         k.box("cart_side", (0.08, 2.4, 0.5), (-3.3, 7.5, 1.15), wood),
         k.box("cart_shaft", (0.1, 2.6, 0.1), (-2.3, 5.4, 0.55), wood, rot=(12, 0, 0))]
    for sx in (-1, 1):
        C.append(k.cyl(f"cart_wheel{sx}", 0.6, 0.1, (-2.6 + sx * 0.8, 7.5, 0.6), wood, seg=16, rot=(0, 90, 0)))
    C += [k.cyl("barrel1", 0.35, 0.9, (2.8, 9.0, 0.45), wood, seg=14), k.cyl("barrel2", 0.35, 0.9, (3.3, 9.7, 0.45), wood, seg=14),
          k.box("crate1", (0.8, 0.8, 0.8), (2.9, 6.6, 0.4), wood, rot=(0, 0, 20)), k.box("crate2", (0.6, 0.6, 0.6), (3.0, 6.7, 1.1), wood)]
    for o in C:
        k.tag(o, "cart")
    # bare-chested Arjuna walking toward the far sunlit arch
    k.hero("arjuna", (0.4, 5.5, 0), face=180, pose_name="stand")
    # sun bloom through the far end + motes in the shafts
    k.light("AREA", (0, 44, 6), (1.0, 0.85, 0.6), 4000, 6, target=(0, 10, 1))
    k.motes((0, 14, 2.5), (6, 20, 3), n=250, r=(0.01, 0.025), color=(1.0, 0.9, 0.6), strength=6, seed=4)
    k.light_rays((-4, 30, 14), (1, 12, 0), n=6, length=30, spread=4, width=(0.3, 1.0), color=(1.0, 0.9, 0.65), strength=0.3, seed=2)
    k.camera((0, -3.0, 1.3), (0, 30, 2.8), lens=24)
    k.post(mist=(25, 70, (0.7, 0.8, 0.95), 0.25), bloom=0.6, bloom_threshold=0.9, contrast=8, saturation=1.05, vignette=0.2)
