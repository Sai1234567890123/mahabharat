"""CON-0322 Bamboo-forest blade mastery beat (Arjuna/Ekalavya pacing): sunlit sage-green bamboo clearing beside a straw
hut and wooden table; Arjuna mid-spin with a crescent blade smear and an expanding violet shockwave ring, dust puffs."""
import math
TITLE = "Bamboo clearing: Arjuna's blade spin with a violet shockwave ring"
CHECKLIST = [
    dict(item="Dense sunlit bamboo grove filling the background", src="assets / lighting", tags=["bamboo"], min=0.25),
    dict(item="Arjuna mid-action with a sword in the clearing", src="story", tags=["arjuna"], min=0.02, where="center"),
    dict(item="Expanding violet shockwave ring around him", src="vfx", tags=["ring"], min=0.01),
    dict(item="Crescent blade smear (white-crimson slash arc)", src="vfx", tags=["smear"], min=0.003),
    dict(item="Straw-thatched wooden hut and table at the clearing edge", src="description", tags=["hut"], min=0.03),
    dict(item="Dust puffs kicked up from the dirt clearing", src="vfx", tags=["dust"], min=0.003),
    dict(item="Wide eye-level shockwave lock-off", src="camera", cam=dict(lens_max=40, z_max=3.0)),
    dict(item="Bright airy bamboo-filtered daylight, sage green + straw ochre, neon violet/crimson accents, clean 2D look", src="lighting / palette / style", visual=True),
]
TARGET_CELL = (2, 4)
VISUAL = {}


def build(k):
    import random
    from mathutils import Vector
    rnd = random.Random(322)
    k.render_setup(samples=20, style="anime", exposure=-0.2)
    k.world_sky(zenith=(0.55, 0.7, 0.75), horizon=(0.85, 0.9, 0.82), ground=(0.4, 0.35, 0.25), strength=0.8)
    k.sun(azimuth=150, elevation=50, color=(1.0, 0.95, 0.8), strength=3.0)
    k.light("AREA", (0, 0, 8), (0.8, 1.0, 0.75), 2500, 12.0, target=(0, 2, 0))  # green-filtered skylight under the canopy
    dirt = k.mat_noise("dirt", (0.5, 0.38, 0.24), (0.66, 0.52, 0.36), scale=0.5, rough=0.95, bump=0.1)
    k.plane("clearing", 200, 200, (0, 20, 0), dirt)
    # bamboo grove: rings of stalks around the clearing, jointed, slightly leaning, with leaf clusters
    stalk_ms = [k.mat(f"bamboo{i}", c, 0.5) for i, c in enumerate(((0.35, 0.5, 0.28), (0.45, 0.58, 0.32), (0.28, 0.42, 0.26)))]
    node_m = k.mat("bamboo_node", (0.25, 0.33, 0.18), 0.6)
    leaf_m = k.mat("bamboo_leaf", (0.36, 0.52, 0.3), 0.7)
    stalks = []
    for i in range(320):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(6.5, 32)
        x, y = math.cos(a) * r, math.sin(a) * r + 6
        if y < -6:
            continue
        hgt = rnd.uniform(12, 20); rad = rnd.uniform(0.11, 0.24)
        s = k.cyl(f"st{i}", rad, hgt, (x, y, hgt / 2), rnd.choice(stalk_ms), seg=8,
                  rot=(rnd.uniform(-5, 5), rnd.uniform(-5, 5), 0))
        stalks.append(s)
        for j in range(1, int(hgt / 1.6)):
            stalks.append(k.cyl(f"nd{i}_{j}", rad * 1.15, 0.06, (x, y, j * 1.6), node_m, seg=8))
    canopy = k.plane("canopy", 120, 60, (0, 42, 17), leaf_m)
    canopy = k.displace(canopy, 1.5, 2.0)
    grove = k.join(stalks, "grove")
    k.tag(grove, "bamboo")
    # straw hut + wooden table on the right edge of the clearing
    wood = k.mat_noise("wood", (0.28, 0.17, 0.09), (0.4, 0.26, 0.14), scale=4, rough=0.8)
    straw = k.mat_noise("straw", (0.55, 0.42, 0.2), (0.75, 0.6, 0.32), scale=8, rough=0.9, bump=0.5)
    hut = [k.box("hut_wall", (5, 4, 2.6), (9, 9, 1.3), wood),
           k.cyl("hut_roof", 4.4, 2.2, (9, 9, 3.6), straw, seg=4, r2=0.2, rot=(0, 0, 45)),
           k.box("table", (3.2, 1.2, 0.12), (6.5, 5.5, 0.8), wood),
           k.box("bench", (3.0, 0.4, 0.08), (6.5, 4.5, 0.45), wood)]
    for lx in (-1.4, 1.4):
        for ly in (-0.5, 0.5):
            hut.append(k.box(f"tleg{lx}{ly}", (0.1, 0.1, 0.8), (6.5 + lx, 5.5 + ly, 0.4), wood))
    hut.append(k.cyl("bowl", 0.18, 0.1, (6.0, 5.5, 0.91), k.mat("bowl", (0.7, 0.75, 0.6), 0.4), seg=16, r2=0.1))
    for o in hut:
        k.tag(o, "hut")
    # Arjuna mid-spin with a sword
    h = k.hero("arjuna", (0, 2.0, 0), face=-25, pose_name="sword_draw", scale=1.0)
    k.tag(h.rig, "arjuna")
    # violet shockwave ring (tilted ellipse) + sparkles, crimson/white crescent smear
    ring = k.shock_rings((0, 2.0, 1.1), (2.3, 2.8), color=(0.75, 0.45, 1.0), strength=10, thick=0.05, squash=0.9)
    for o in ring:
        o.rotation_euler = (math.radians(8), math.radians(-6), 0)
        k.tag(o, "ring")
    sp = k.motes((0, 2.0, 1.2), (3.0, 2.8, 0.8), n=120, r=(0.015, 0.04), color=(0.85, 0.65, 1.0), strength=8, seed=5)
    k.tag(sp, "ring")
    sm = k.smear((0, 2.0, 1.4), 1.4, 200, 380, width=0.3, color=(1.0, 0.95, 1.0), strength=6, plane_rot=(78, 0, -15))
    sm2 = k.smear((0, 2.0, 1.3), 1.55, 220, 360, width=0.12, color=(1.0, 0.15, 0.25), strength=10, plane_rot=(78, 0, -15), name="smear_red")
    k.tag(sm, "smear"); k.tag(sm2, "smear")
    d = k.dust_kick((0, 2.0, 0.3), (3.0, 3.0, 0.4), n=20, color=(0.75, 0.62, 0.45), seed=2)
    for o in (d if isinstance(d, (list, tuple)) else [d]):
        k.tag(o, "dust")
    k.camera((-0.8, -5.2, 1.5), (0.5, 4.0, 1.9), lens=30)
    k.post(mist=(12, 40, (0.6, 0.74, 0.6), 0.25), bloom=0.6, bloom_threshold=0.9, posterize=10, ink=0.8, saturation=1.05, contrast=6)
