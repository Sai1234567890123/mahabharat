"""CON-0238 Rajasuya / Swayamvara assembly: painterly frieze of prayerful sages gazing upward (Hastinapur)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Painterly Frieze of Prayerful Sages in Golden Sanctuary Light"
CHECKLIST = [
    dict(item="Prayerful rishikumaras with folded palms, faces lifted (foreground)", src="description / camera", tags=["rishikumaras"], min=0.08),
    dict(item="Crowded rows of bearded sages gazing upward behind them", src="camera", tags=["sages"], min=0.15),
    dict(item="Sacred lamp flame with painted golden glow", src="style vfx", tags=["lamp"], min=0.002),
    dict(item="Warm temple court backdrop (ochre wood, vermilion and olive drapes)", src="style atmosphere", tags=["court"], min=0.05),
    dict(item="Eye-level medium-close frieze camera across the assembly", src="camera / style", cam=dict(lens_min=40, z_min=0.8, z_max=1.8)),
    dict(item="Warm golden-amber directional light from upper right, soft olive shadows", src="lighting", visual=True),
    dict(item="Ochre, turmeric gold, terracotta skin, off-white cotton, vermilion tilak, forest olive", src="lighting palette", visual=True),
    dict(item="Ravi Varma-like soft oil brushwork", src="style", visual=True),
]
TARGET_CELL = (8, 8)
# after preview 3: sage torso / dhoti / lamp stem were floating (kit cyl grows from its base), fixed; not re-previewed
# lamp halo shrunk 0.35 -> 0.14 after preview 3 (it covered the lower left); not re-previewed
VISUAL = {5: "partial: warm amber key from upper right reads on figures, but shadows go brown-black rather than soft olive",
          6: "partial: ochre, gold, vermilion and olive drapes, off-white dhotis present; skin reads orange plastic, not terracotta",
          7: "fail: kuwahara softens edges but primitive sage figures (cone torsos, heads tilted away) read as toys, not Ravi Varma portraits"}


def build(k):
    import bpy
    import _agent4 as a4
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=-0.3)
    k.world_sky(zenith=(0.35, 0.25, 0.12), horizon=(0.6, 0.38, 0.16), strength=0.25)
    # court backdrop: carved ochre wood wall, vermilion and olive drapes, floor
    wood = k.mat_noise("teak", (0.35, 0.17, 0.06), (0.6, 0.36, 0.12), scale=6, rough=0.6, bump=0.4)
    court = [k.box("wall", (14, 0.4, 6), (0, 4.2, 3.0), wood), k.box("floor", (14, 8, 0.1), (0, 1.0, -0.05), wood)]
    for i, x in enumerate([-4.5, -2.2, 0.4, 2.8, 5.0]):
        court.append(k.pillar((x, 3.6, 0), h=5.5, r=0.22, m=k.mat("gold_pillar", (0.8, 0.5, 0.15), rough=0.35, metal=0.8), name=f"pil{i}"))
    red = k.mat("vermilion", (0.7, 0.06, 0.03), rough=0.8)
    olive = k.mat("olive", (0.16, 0.2, 0.05), rough=0.85)
    for i, x in enumerate([-3.4, -1.0, 1.6, 3.9]):
        court.append(k.box(f"drape{i}", (1.4, 0.05, 4.5), (x, 3.9, 3.2), red if i % 2 == 0 else olive))
    for o in court:
        k.tag(o, "court")
    # back rows of sages (bearded elders and young rishikumaras), palms joined, faces lifted
    rnd = random.Random(11)
    whites = [k.mat(f"cotton{i}", c, rough=0.8) for i, c in enumerate([(0.85, 0.8, 0.68), (0.8, 0.55, 0.15), (0.75, 0.35, 0.08)])]
    sages = []
    for row, (y, n, seated) in enumerate([(0.9, 7, True), (1.8, 8, False), (2.7, 9, False)]):
        for i in range(n):
            x = -3.2 + 6.4 * i / (n - 1) + rnd.uniform(-0.2, 0.2) + (0.3 if row % 2 else 0)
            sages.append(a4.sage(k, (x, y + rnd.uniform(-0.15, 0.15), 0), face=rnd.uniform(-35, -10), seated=seated,
                                 cloth=whites[0] if rnd.random() < 0.6 else rnd.choice(whites[1:]),
                                 beard=rnd.random() < 0.6, look_up=rnd.uniform(18, 35), scale=rnd.uniform(0.95, 1.1),
                                 name=f"sage{row}_{i}", seed=row * 20 + i))
    for o in sages:
        k.tag(o, "sages")
    # foreground: one rigged figure kneeling in pranam (RAM: the container is shared), plus young rishikumaras
    h = k.hero("krishna", (0.15, 0.15, 0), -30, "kneel", tag_name="rishikumaras")
    h.turn("head", "X", -30)
    h.key_all(bpy.context.scene.frame_current)
    for i, (x, y, f) in enumerate([(-1.2, -0.3, -20), (1.4, -0.45, -28), (-0.5, -0.9, -15), (2.2, 0.1, -30)]):
        k.tag(a4.sage(k, (x, y, 0), face=f, seated=True, beard=False, look_up=32, scale=1.25, name=f"kumara{i}",
                      seed=90 + i), "rishikumaras")
    # sacred lamp with golden glow at lower left
    brass = k.mat("brass", (0.85, 0.55, 0.18), rough=0.3, metal=1.0)
    lamp = [k.cyl("lamp_stem", 0.04, 0.7, (-0.6, -1.8, 0.0), brass), k.cyl("lamp_dish", 0.16, 0.05, (-0.6, -1.8, 0.72), brass, r2=0.08)]
    flame = k.sphere("flame", 0.035, (-0.6, -1.8, 0.8), k.emission("flame", (1.0, 0.6, 0.2), 40), scale=(1, 1, 2.2))
    glow = k.halo((-0.6, -1.8, 0.82), 0.14, color=(1.0, 0.65, 0.25), strength=3, face_to=(0.6, -4.6, 1.15), rings=0)
    for o in lamp + [flame, glow]:
        k.tag(o, "lamp")
    k.light("POINT", (-0.6, -1.8, 0.85), color=(1.0, 0.6, 0.25), energy=40, size=0.05)
    # warm sanctuary key from upper right, olive-tinted fill from left
    k.light("AREA", (5.0, -3.5, 5.5), color=(1.0, 0.68, 0.32), energy=900, size=2, target=(0, 0.8, 1.0))
    k.sun(azimuth=-55, elevation=50, color=(1.0, 0.75, 0.4), strength=1.0)
    k.light("AREA", (-5, -3, 2), color=(0.55, 0.6, 0.3), energy=90, size=5, target=(0, 0.5, 1.0))
    k.camera((0.9, -4.6, 1.15), (-0.2, 1.0, 1.05), lens=45, dof_target=(0.15, 0.15, 1.1), fstop=5.6)
    k.post(kuwahara=6, bloom=0.4, bloom_threshold=0.9, vignette=0.25, saturation=1.15, contrast=6,
           tint=(1.0, 0.82, 0.55, 0.15))
