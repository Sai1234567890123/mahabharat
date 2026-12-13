"""CON-0322 Bamboo-grove blade mastery beat: Arjuna in a dusty clearing before a thatched wayside hut spins his
sword; an expanding violet shockwave ring and crimson crescent smear cut through soft sage-green bamboo in airy daylight.
Cel-shaded anime."""
import math
TITLE = "Bamboo clearing: Arjuna's blade spin with a violet shockwave ring"
CHECKLIST = [
    dict(item="Dense sage-green bamboo grove surrounding the clearing", src="assets / palette", tags=["bamboo"], min=0.25),
    dict(item="Thatched wooden hut with table at the edge", src="description", tags=["hut"], min=0.03),
    dict(item="Arjuna mid blade spin at the centre of the clearing", src="story", tags=["arjuna"], min=0.006, where="center"),
    dict(item="Expanding violet shockwave ring", src="vfx", tags=["ring"], min=0.04),
    dict(item="Crimson crescent blade smear", src="vfx", tags=["smear"], min=0.004),
    dict(item="Dust puffs off the clearing floor", src="vfx", tags=["dust"], min=0.01),
    dict(item="Wide eye-level shockwave lock-off", src="camera", cam=dict(lens_max=35, z_max=2.2)),
    dict(item="Bright airy daylight filtered through bamboo; sage green, straw ochre, neon violet/crimson accents; cel look", src="lighting / palette", visual=True),
]
TARGET_CELL = (2, 5)
VISUAL = {7: "partial: airy sage/straw daylight, violet ring and crimson smear read in cel look; sky haze too white, bamboo canopy thin (no leaf-filtered dappling), Arjuna small"}


def build(k):
    import random
    from mathutils import Vector
    rnd = random.Random(322)
    k.render_setup(samples=20, style="anime", exposure=0.6)
    k.world_sky(zenith=(0.55, 0.7, 0.6), horizon=(0.85, 0.9, 0.8), ground=(0.5, 0.45, 0.35), strength=1.6)
    k.sun(azimuth=200, elevation=55, color=(1.0, 0.95, 0.85), strength=3.0)
    k.ground(c1=(0.55, 0.42, 0.28), c2=(0.68, 0.55, 0.38), scale=0.4)
    # bamboo grove: green segmented culms in a ring around the clearing, denser further back
    culm = k.mat_noise("bamboo", (0.25, 0.42, 0.18), (0.42, 0.58, 0.3), scale=2, rough=0.5)
    node = k.mat("bamboo_node", (0.5, 0.55, 0.3), 0.5)
    leaf = k.mat_noise("bamboo_leaf", (0.25, 0.45, 0.2), (0.45, 0.62, 0.32), scale=8, rough=0.7)
    stalks = []; nodes = []; leaves = []
    for i in range(260):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(9, 30)
        x, y = math.cos(a) * r, math.sin(a) * r + 6
        if y < 0:           # keep the camera side open
            continue
        h = rnd.uniform(10, 16); rr = rnd.uniform(0.07, 0.14)
        lean = (rnd.uniform(-4, 4), rnd.uniform(-4, 4), 0)
        stalks.append(k.cyl(f"culm{i}", rr, h, (x, y, 0), culm, seg=8, rot=lean, smooth=False))
        for j in range(1, int(h / 1.4)):
            nodes.append(k.cyl(f"nd{i}_{j}", rr * 1.18, 0.06, (x + math.radians(lean[1]) * j * 1.4, y - math.radians(lean[0]) * j * 1.4, j * 1.4), node, seg=8, smooth=False))
        for j in range(7):
            lf = k.sphere(f"lf{i}_{j}", rnd.uniform(0.35, 0.6), (x + rnd.uniform(-1.2, 1.2), y + rnd.uniform(-1.2, 1.2), h - rnd.uniform(0, 5)),
                          leaf, seg=6, scale=(1.0, 0.25, 0.08))
            lf.rotation_euler = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 3.14))
            leaves.append(lf)
    for nm, L in (("bamboo_culms", stalks), ("bamboo_nodes", nodes), ("bamboo_leaves", leaves)):
        k.tag(k.join(L, nm), "bamboo")
    # thatched hut with table, frame right
    wood = k.mat_noise("wood", (0.35, 0.22, 0.1), (0.5, 0.33, 0.16), scale=6)
    straw = k.mat_noise("straw", (0.65, 0.5, 0.25), (0.85, 0.7, 0.4), scale=20, bump=0.8)
    hp = [k.box("hut_body", (4, 3, 2.4), (9.5, 7, 1.2), wood),
          k.cyl("hut_roof", 3.6, 1.8, (9.5, 7, 2.4), straw, seg=12, r2=0.2),
          k.box("table", (2.4, 1.0, 0.08), (7.0, 4.0, 0.8), wood),
          k.box("bench", (2.2, 0.35, 0.06), (7.0, 3.1, 0.45), wood)]
    for i, (dx, dy) in enumerate(((-1.0, -0.4), (1.0, -0.4), (-1.0, 0.4), (1.0, 0.4))):
        hp.append(k.box(f"tleg{i}", (0.08, 0.08, 0.8), (7.0 + dx, 4.0 + dy, 0.4), wood))
    for o in hp:
        k.tag(o, "hut")
    # Arjuna spinning, sword out
    h = k.hero("arjuna", (0, 6, 0), face=-30, pose_name="sword_draw")
    k.tag(h.rig, "arjuna")
    # violet shockwave ring (flat torus, glowing) + second faint ring; crimson smear crescent
    vio = k.emission("violet_ring", (0.7, 0.45, 1.0), 9.0)
    k.tag(k.torus("ring", 4.6, 0.06, (0, 6, 1.0), vio, rot=(4, 0, 0), scale=(1, 1, 0.5)), "ring")
    k.tag(k.torus("ring2", 5.4, 0.12, (0, 6, 0.9), k.glow_falloff("ring_glow", (0.6, 0.35, 1.0), 4.0, 1.5), rot=(4, 0, 0)), "ring")
    k.tag(k.motes((0, 6, 1.0), (5, 5, 0.3), n=250, r=(0.02, 0.05), color=(0.85, 0.7, 1.0), strength=12, seed=4), "ring")
    red = k.emission("crimson_smear", (1.0, 0.08, 0.12), 6.0)
    k.tag(k.smear((0, 5.6, 1.25), 1.3, 190, 350, width=0.3, color=(1.0, 0.08, 0.12), strength=6.0, plane_rot=(75, 0, 0)), "smear")
    for o in k.dust_kick((0, 6, 0.2), (5, 4, 0.6), n=30, color=(0.75, 0.62, 0.45), seed=2):
        k.tag(o, "dust")
    k.camera((0.0, -3.0, 1.5), (0.5, 6.0, 1.6), lens=26)
    k.post(mist=(12, 40, (0.75, 0.85, 0.72), 0.5), posterize=10, ink=0.8, bloom=0.5, saturation=1.1, contrast=6)
