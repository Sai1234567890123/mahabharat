"""CON-0189 STAGING: unshakeable hero vs. overwhelmed battalion. Steady eye-level wide master shot: a motionless
warrior (Arjuna rig standing in for Bhishma) anchored calm on the left third of a pale sandstone temple courtyard,
while a tangle of charcoal-armoured Kaurava soldiers is flung into a chaotic airborne pile across the right two-thirds,
in billowing grey dust puffs, cut by one crisp gold-white diagonal strike line. Warm late-afternoon sun from the upper
left, jade-tiled pavilion eaves behind. 2D anime cel look (anime style + posterize + ink)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Staging: The Unshaken Warrior and the Flung Battalion"
TARGET_CELL = None
# hero min lowered 0.03 -> 0.015: a standing figure in a wide master shot
CHECKLIST = [
    dict(item="Motionless calm warrior anchored on the left third", src="description / animation", tags=["hero"], min=0.015,
         where="left"),
    dict(item="Tangled group of armoured soldiers catapulted airborne on the right two-thirds", src="description / assets",
         tags=["soldiers"], min=0.04, where="right"),
    dict(item="Billowing grey dust puffs around the tumbling mass", src="vfx", tags=["dust"], min=0.04),
    dict(item="Crisp gold-white graphic diagonal strike line", src="vfx / lighting", tags=["strike"], min=0.006),
    dict(item="Pale sandstone courtyard floor with jade-tiled pavilion eaves behind", src="lighting palette",
         tags=["eaves"], min=0.04),
    dict(item="Steady eye-level wide staging", src="camera", cam=dict(lens_max=35, z_max=2.4)),
    dict(item="Warm late-afternoon diagonal sun from upper left with crisp directional shadows; jade / cream-tan / charcoal / "
              "smoke-grey palette", src="lighting", visual=True),
    dict(item="Clean 2D cel silhouette grouping: one still stance vs a tumbling mass", src="style", visual=True),
]
VISUAL = {6: "pass: warm low sun from the upper left throws long crisp shadows across the cream-tan courtyard; jade eaves, red posts, charcoal-brown armour; dust reads pale sunlit grey rather than smoke grey",
          7: "partial: calm upright stance on the left third against a tumbling pile right, cel bands and ink edges; the airborne soldiers are kit meshes (dark bronze, not charcoal) and the spears clutter the silhouette grouping"}


def build(k):
    import bpy
    import _agent2 as A
    rnd = random.Random(7)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.32, 0.5, 0.72), horizon=(0.85, 0.78, 0.62), ground=(0.5, 0.42, 0.3), strength=1.0)
    k.sun(azimuth=-55, elevation=32, color=(1.0, 0.82, 0.58), strength=4.5)
    k.ground(c1=(0.72, 0.62, 0.46), c2=(0.84, 0.75, 0.58), scale=0.25, bump=0.15)
    stone = k.mat_noise("sandstone", (0.7, 0.58, 0.42), (0.82, 0.7, 0.52), scale=0.6, rough=0.9, bump=0.2)
    jade = k.mat_noise("jade_tiles", (0.12, 0.38, 0.28), (0.2, 0.5, 0.36), scale=3.0, rough=0.5, bump=0.4)
    wood = k.mat("lacquer_red", (0.42, 0.08, 0.05), 0.5)
    # courtyard: back wall, pavilion with jade sloped eaves, pillars
    P = [k.box("court_wall", (60, 1.2, 4.5), (0, 16, 2.25), stone)]
    for i, x in enumerate((-14, 0, 14)):
        P.append(k.box(f"pav_base{i}", (10, 6, 1.0), (x, 20, 0.5), stone))
        for px in (-4, -1.3, 1.3, 4):
            P.append(k.cyl(f"pav_post{i}_{px}", 0.3, 5.5, (x + px, 18.0, 1.0), wood, seg=10))
    k.join(P, "courtyard")
    E = []
    for i, x in enumerate((-14, 0, 14)):
        for j, (w, z) in enumerate(((14, 6.6), (10, 9.4))):
            r = k.cyl(f"eave{i}_{j}", w / 2, 2.6, (x, 19.5, z), jade, seg=4, r2=w * 0.12, rot=(0, 0, 45))
            r.scale = (1.0, 0.6, 1.0)
            E.append(r)
    eaves = k.join(E, "eaves")
    k.tag(eaves, "eaves")
    # the calm warrior on the left third
    h = k.hero("arjuna", (-2.3, -2.6, 0), face=-25, pose_name="stand")
    k.tag(h.rig, "hero")
    # airborne pile of charcoal-armoured soldiers, right two-thirds
    S = []
    for i in range(13):
        x = rnd.uniform(0.2, 5.2)
        z = rnd.uniform(0.7, 4.4)
        y = rnd.uniform(-0.8, 1.8)
        S.append(A.airborne("krk_kaurava_soldier" if i % 2 else "krk_kaurava_soldier_b", (x, y, z),
                            (rnd.uniform(-160, 160), rnd.uniform(-90, 90), rnd.uniform(0, 360)), 1.0))
    for s in S:
        k.tag(s, "soldiers")
    # billowing smoke-grey dust puffs under and around the pile
    d1 = A.solid_clouds((2.8, 2.6, 1.6), (3.0, 1.0, 1.4), n=12, r=(0.5, 1.0), c1=(0.26, 0.25, 0.24), c2=(0.45, 0.43, 0.4),
                        seed=4, name="dust", emit=0.15)
    k.tag(d1, "dust")
    # crisp gold-white diagonal strike line from the hero's direction up through the pile
    st = k.emission("strike_m", (1.0, 0.92, 0.65), 6)
    line = k.ribbon("strike", [(-2.2, -0.2, 1.3), (1.5, 0.3, 2.6), (6.5, 1.0, 4.8)], [0.02, 0.16, 0.03], st, up=(0, 1, 0))
    k.tag(line, "strike")
    for i in range(5):
        a = rnd.uniform(0, 2 * math.pi)
        k.tag(k.ribbon(f"impact{i}", [(2.4, 0.4, 2.4), (2.4 + math.cos(a) * 1.4, 0.4, 2.4 + math.sin(a) * 1.4)], [0.07, 0.0],
                       st, up=(0, 1, 0)), "strike")
    k.camera((0.0, -7.6, 1.6), (0.4, 4.0, 2.2), lens=24)
    k.post(mist=(20, 80, (0.85, 0.78, 0.65), 0.25), bloom=0.3, bloom_threshold=1.2, posterize=9, ink=0.8, vignette=0.2,
           saturation=1.1, contrast=10)
