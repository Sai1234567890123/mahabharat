"""REF-0147 Rudra fierce-form dance in the jungle shrine: a dancer in a huge red concentric headdress and red-gold
costume whirls on a stone platform under a teal-misted forest temple, fire uplight and rising embers (photoreal
Cycles; Theyyam-style ritual costume reimagined as a Rudra/Durga fierce transformation)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Rudra Ritual Dance: Red Crown in the Jungle Shrine"
TARGET_CELL = (6, 2)
CHECKLIST = [
    dict(item="Fierce red-crowned dancer mid-dance, full body", src="middle_beats", tags=["dancer"], min=0.06, where="center"),
    dict(item="Huge red concentric halo headdress", src="middle_beats / palette", tags=["crown"], min=0.04, where="upper_half"),
    dict(item="Misty teal jungle temple: trunks, roots, carved stone", src="start_beats / atmosphere", tags=["forest"], min=0.15),
    dict(item="Rising fire embers and shrine flame glow", src="vfx", tags=["embers"], min=0.002),
    dict(item="Medium-wide low-ish angle on the shrine", src="camera_angle", cam=dict(z_max=1.8, lens_max=50)),
    dict(item="Intense red-orange fire uplight against teal forest shadow", src="lighting", visual=True),
    dict(item="Infernal crimson-orange vs emerald-teal palette", src="palette", visual=True),
]
VISUAL = {5: "partial: red-orange fire uplight on the dancer and platform vs a teal forest, but the back is a flat teal wall and the red crown reads pink under AgX", 6: "partial: crimson crown + emerald teal present; the reel cell is darker and redder overall (vs_target_cell dropped from 44.7 to 38.5 when the teal back was raised); skirt reads pale cream not green-gold"}


def build(k):
    import _s4 as s
    rnd = random.Random(147)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.08, 0.08), horizon=(0.08, 0.16, 0.14), strength=0.6)
    k.ground(size=80, c1=(0.05, 0.05, 0.04), c2=(0.12, 0.1, 0.07), scale=1.0)
    stone = s.mossy_stone(k, stone=(0.22, 0.18, 0.15), moss=(0.06, 0.12, 0.06))
    plat = k.box("platform", (5, 3.5, 0.6), (0, 0.3, 0.3), stone)
    step = k.box("step", (5.5, 1.0, 0.3), (0, -1.8, 0.15), stone)
    for o in (plat, step):
        k.tag(o, "shrine")
    # dancer: rigged hero in a mudra / dance pose + primitive ritual costume
    h = k.hero("arjuna", (0, 0.3, 0.6), 8, "mudra", tag_name="dancer")
    head = s.bone(h, "head")
    red = k.mat("crown_red", (0.6, 0.015, 0.008), rough=0.5, emit=(1.0, 0.04, 0.01), emit_strength=0.15)
    gold = k.mat("crown_gold", (0.9, 0.6, 0.15), rough=0.3, metal=0.8, emit=(1.0, 0.55, 0.1), emit_strength=0.3)
    C = [k.cyl("crown_back", 0.95, 0.08, (0, 0, 0), red, seg=48, rot=(90, 0, 0))]
    for i, r in enumerate((0.92, 0.75, 0.58, 0.42)):
        C.append(k.torus(f"crown_ring{i}", r, 0.035, (0, -0.06, 0), gold if i % 2 == 0 else red, rot=(90, 0, 0), seg=64, minor=8))
    crown = k.join(C, "crown")
    crown.location = (head.x, head.y + 0.25, head.z + 0.25)
    k.tag(crown, "crown")
    skirt = k.cyl("skirt", 0.22, 0.75, (head.x, head.y, 0.6 + 0.35), k.mat_noise("skirt_m", (0.12, 0.3, 0.02), (0.55, 0.45, 0.05),
                  scale=30, rough=0.7), seg=24, r2=0.45, rot=(180, 0, 0))
    skirt.location.z = 0.6 + 1.1
    k.tag(skirt, "dancer")
    # forest temple behind: trunks, carved pillars, hanging roots
    bark = k.mat_noise("bark", (0.04, 0.05, 0.04), (0.12, 0.13, 0.1), scale=5, rough=0.9, bump=0.6)
    F = []
    for i in range(14):
        x = rnd.choice([-1, 1]) * rnd.uniform(2.6, 9)
        F.append(k.cyl(f"trunk{i}", rnd.uniform(0.2, 0.55), 18, (x, rnd.uniform(3, 14), 0), bark, seg=10, r2=0.15))
    for i, x in enumerate((-2.2, 2.2)):
        F.append(k.pillar((x, 2.5, 0), h=5, r=0.35, m=stone, name=f"shrine_p{i}"))
    F.append(k.arch((-2.2, 2.5, 5.0), (2.2, 2.5, 5.0), 1.2, 0.5, stone, name="shrine_arch", pointed=1.0))
    F.append(k.box("back_wall", (12, 1, 8), (0, 9, 4), bark))
    for i in range(30):
        F.append(k.cyl(f"root{i}", 0.02, rnd.uniform(2, 6), (rnd.uniform(-5, 5), rnd.uniform(2, 8), 9), bark, seg=5, rot=(180, 0, 0)))
    leaf = k.mat_noise("leaf", (0.02, 0.07, 0.04), (0.06, 0.2, 0.1), scale=6, rough=0.7, bump=0.5)
    F.append(s.blobs(k, "bush_l", (-3.2, -1.0, 0.5), (1.0, 1.0, 0.6), 16, (0.25, 0.5), leaf, seed=2))
    F.append(s.blobs(k, "bush_r", (3.0, -0.6, 0.6), (1.0, 1.0, 0.7), 16, (0.25, 0.5), leaf, seed=3))
    for o in F:
        k.tag(o, "forest")
    # fire: two lamp bowls with flames + embers
    for i, x in enumerate((-1.6, 1.6)):
        k.tag(k.cyl(f"lamp{i}", 0.25, 0.25, (x, -0.9, 0.6), gold, seg=16, r2=0.12), "shrine")
        k.tag(k.sphere(f"flame{i}", 0.12, (x, -0.9, 0.98), k.emission(f"flame_m{i}", (1.0, 0.45, 0.08), 30), seg=12, scale=(1, 1, 2.0)), "embers")
        k.light("POINT", (x, -1.0, 1.1), (1.0, 0.35, 0.08), 600, size=0.3)
    em = s.embers(k, (0, -0.5, 2.5), (2.2, 1.2, 2.0), n=40, color=(1.0, 0.4, 0.08), strength=10, seed=5, length=(0.06, 0.2), width=(0.01, 0.025))
    k.tag(em, "embers")
    k.light("SPOT", (0, -3, 0.4), (1.0, 0.2, 0.04), 1200, size=0.5, target=(0, 0.3, 2.0), spot=50)    # red uplight
    k.light("AREA", (0, 8, 10), (0.15, 0.75, 0.65), 4000, size=8, target=(0, 0, 0))                     # teal moon back
    k.camera((0.2, -6.0, 1.4), (0, 0.3, 1.8), lens=46)
    k.post(mist=(4, 18, (0.05, 0.25, 0.22), 0.5), bloom=0.6, bloom_threshold=0.9, vignette=0.35, contrast=8, saturation=1.15)
