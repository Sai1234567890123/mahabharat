"""REF-0199 Dashavatara parallax title cards in a cosmic nebula (reel 9:16): the camera glides through tilted, floating
painted cards (saffron / vermilion heritage-painting panels with gold borders, each holding a haloed avatar figure)
hung at oblique angles inside glowing violet-magenta nebula clouds with gold and white motes and a starfield.
Cards are painted procedurally (no copied art); figures are primitives."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Avatar painting cards drifting through a violet nebula"
TARGET_CELL = (4, 4)
CHECKLIST = [
    dict(item="Floating painted cards at oblique angles", src="start_beats / camera_angle", tags=["cards"], min=0.15),
    dict(item="Avatar figures with aura halos on the cards", src="middle_beats / lighting", tags=["avatars"], min=0.02),
    dict(item="Glowing violet-magenta nebula clouds", src="vfx_elements / palette", tags=["nebula"], min=0.2),
    dict(item="Golden / white light motes and starfield", src="vfx_elements", tags=["motes"], min=0.003),
    dict(item="Tilted floating camera between card planes", src="camera_angle", cam=dict(lens_max=40)),
    dict(item="Self-lit painted cards with magenta blooms and cyan-gold aura rims", src="lighting", visual=True),
    dict(item="Palette: cosmic violet, magenta, indigo, saffron, vermilion, gold", src="palette", visual=True),
]
VISUAL = {5: "pass: self-lit saffron/vermilion cards with glowing gold frames and cyan/gold aura rings against violet-magenta nebula",
          6: "partial: violet, magenta, indigo, saffron, vermilion and gold all read; the cards hold crude primitive avatars on flat noise paint rather than rich heritage paintings, and the nebula is blobby"}


def build(k):
    import math
    import random
    import _s1 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.01, 0.08), horizon=(0.12, 0.03, 0.18), ground=(0.04, 0.01, 0.08), strength=1.0, stars=0.6)
    cam = Vector((0, -6, 0))
    rnd = random.Random(7)
    N = [S.flat_clouds((0, 25, 0), (20, 10, 14), n=30, r=(4, 8), c1=(0.08, 0.02, 0.2), c2=(0.35, 0.06, 0.45), seed=1,
                       name="nebula", emit=0.5, squash=0.9)]
    for i in range(8):
        N.append(k.sphere(f"neb_glow{i}", rnd.uniform(3, 6), (rnd.uniform(-10, 10), rnd.uniform(15, 30), rnd.uniform(-12, 12)),
                          k.glow_falloff(f"neb_g{i}", (0.8, 0.2, 1.0) if i % 2 else (1.0, 0.25, 0.6), 1.5, 1.5), seg=24))
    S.tag_all(N, "nebula")
    cards, avatars = [], []
    spots = [(-1.8, 2.0, 1.8, 25, -15), (1.9, 4.5, -1.2, -35, 10), (-0.6, 8.0, -3.5, 15, 25), (2.6, 10, 3.5, -20, -20),
             (-3.2, 12, -0.5, 40, 5)]
    pal = [((0.9, 0.35, 0.05), (1.0, 0.6, 0.1)), ((0.7, 0.05, 0.03), (0.95, 0.3, 0.05)), ((0.9, 0.5, 0.05), (0.6, 0.08, 0.04))]
    gold = k.emission("gold_frame", (1.0, 0.7, 0.2), 3)
    for i, (x, y, z, rz, rx) in enumerate(spots):
        c1, c2 = pal[i % 3]
        pm = k.mat_noise(f"paint{i}", c1, c2, scale=3, rough=1.0, bump=0.2)
        b = pm.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*c2, 1); b.inputs["Emission Strength"].default_value = 0.6
        w, h = 2.4, 3.4
        P = [k.plane(f"card{i}", w, h, (0, 0, 0), pm, rot=(90, 0, 0))]
        for sx, sz, bw, bh in ((0, h / 2, w + 0.2, 0.12), (0, -h / 2, w + 0.2, 0.12), (w / 2, 0, 0.12, h), (-w / 2, 0, 0.12, h)):
            P.append(k.box(f"frame{i}_{sx}_{sz}", (bw, 0.04, bh), (sx, -0.01, sz), gold))
        card = k.join(P, f"card{i}")
        card.location = (x, y, z)
        card.rotation_euler = (math.radians(rx), math.radians(rnd.uniform(-15, 15)), math.radians(rz))
        cards.append(card)
        f = S.figure((0, -0.06, -1.5), 0, 2.2, skin=k.mat(f"av_skin{i}", (0.1, 0.25, 0.7) if i % 2 else (0.15, 0.45, 0.8), rough=0.6),
                     cloth=k.mat(f"av_cloth{i}", (1.0, 0.75, 0.1), rough=0.5), name=f"avatar{i}")
        f.parent = card
        hal = k.torus(f"aura{i}", 0.45, 0.04, (0, -0.07, 0.95), k.emission(f"aura_m{i}", (0.4, 1.0, 0.9) if i % 2 else (1.0, 0.85, 0.3), 8),
                      rot=(90, 0, 0), seg=48)
        hal.parent = card
        avatars += [f, hal]
    S.tag_all(cards, "cards")
    S.tag_all(avatars, "avatars")
    M = [k.motes((0, 8, 0), (6, 8, 7), n=300, r=(0.02, 0.06), color=(1.0, 0.85, 0.5), strength=20, seed=3, name="gold_motes"),
         k.motes((0, 15, 0), (12, 10, 12), n=300, r=(0.02, 0.05), color=(0.9, 0.9, 1.0), strength=15, seed=4, name="white_motes")]
    S.tag_all(M, "motes")
    k.light("AREA", (0, -4, 4), (1.0, 0.8, 0.9), 150, 6, target=(0, 6, 0))
    k.camera(tuple(cam), (0.2, 8, 0.3), lens=26, roll=-12)
    k.post(bloom=0.7, bloom_threshold=0.7, kuwahara=5, saturation=1.25, contrast=8, vignette=0.3)
