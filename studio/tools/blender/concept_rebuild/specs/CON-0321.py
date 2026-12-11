"""CON-0321 Hastinapura palace courtyard establishing shot: elevated three-quarter view diagonally down a sandstone
colonnade, an armoured warrior anchoring the foreground, guards patrolling the walkway, gilded lions, crimson-and-ivory
banners, warm afternoon sun with crisp colonnade shadows and dust shafts."""
import math
import random
TITLE = "Hastinapura courtyard colonnade with patrolling guards and gilded lions"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Grand sandstone colonnade with arches receding diagonally", src="camera / assets", tags=["colonnade"], min=0.15),
    dict(item="Armoured warrior anchoring the foreground", src="description", tags=["arjuna"], min=0.03),
    dict(item="Guards patrolling along the walkway", src="description / assets", tags=["guards"], min=0.01),
    dict(item="Gilded lion statues", src="description / assets", tags=["lions"], min=0.008),
    dict(item="Crimson and ivory hanging banners", src="description / palette", tags=["banners"], min=0.015),
    dict(item="Elevated three-quarter angle looking down the colonnade", src="camera", cam=dict(z_min=3.0, pitch_min=-35, pitch_max=-6)),
    dict(item="Warm directional afternoon sun, crisp colonnade shadows, dust shafts and motes", src="lighting / vfx", visual=True),
    dict(item="Palette: sandstone ochre, crimson/ivory banners, bronze-gold accents, cool slate shadows", src="palette", visual=True),
]
VISUAL = {6: "partial: warm directional sun, colonnade shadows and gold motes read; no real dust shafts (fake rays dropped: they crossed the lens)",
          7: "pass: sandstone ochre, crimson/ivory banners, bronze-gold lions, cooler shadowed walkway"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.2, 0.38, 0.75), horizon=(0.75, 0.72, 0.62), ground=(0.4, 0.3, 0.2), strength=0.9)
    k.sun(azimuth=-120, elevation=32, color=(1.0, 0.82, 0.58), strength=5.0, angle=0.6)
    sand = k.mat_noise("sandstone", (0.55, 0.36, 0.17), (0.75, 0.53, 0.28), scale=4, rough=0.85, bump=0.3)
    pave = k.mat_noise("paving", (0.5, 0.36, 0.2), (0.68, 0.5, 0.3), scale=1.2, rough=0.8, bump=0.2)
    k.plane("court", 80, 80, (0, 20, 0), pave)
    cols = []
    # colonnade on the right (x=+5) with walkway and a back wall; a second, lower range across the far end
    for side, x in ((1, 5.0), (-1, -9.0)):
        prev = None
        for i in range(8):
            y = -2 + i * 4.5
            p = k.pillar((x, y, 0.5), h=6.0, r=0.42, m=sand, name=f"col{side}_{i}")
            cols.append(p)
            top = (x, y, 7.5)
            if prev is not None:
                cols.append(k.arch(prev, top, 1.6, 0.5, sand, name=f"arc{side}_{i}", pointed=1.0))
            prev = top
        cols.append(k.box(f"plinth{side}", (3.5, 36, 0.5), (x + side * 1.2, 14, 0.25), sand))
        cols.append(k.box(f"wall{side}", (0.6, 38, 11), (x + side * 3.2, 14, 5.5), sand))
        cols.append(k.box(f"cornice{side}", (4.2, 38, 0.8), (x + side * 1.6, 14, 9.8), sand))
    cols.append(k.box("endwall", (30, 1.0, 12), (-2, 33.5, 6), sand))
    for i in range(5):
        cols.append(k.pillar((-6.5 + i * 3.2, 31.5, 0), h=7.0, r=0.4, m=sand, name=f"endcol{i}"))
    for o in cols:
        k.tag(o, "colonnade")
    # gilded lions flanking the walkway steps
    gold = k.mat("gilt", (0.85, 0.58, 0.18), 0.3, metal=1.0)
    for i, y in enumerate((1.0, 15.0, 28.0)):
        k.tag(A.lion_statue(k, (2.6, y, 0), -90, gold, plinth_m=sand, s=1.35, name=f"lion{i}"), "lions")
    # banners hanging between the arches (crimson / ivory stripes)
    bm = A.stripe_mat("banner_m", (0.55, 0.02, 0.03), (0.92, 0.88, 0.78), n=1.5, lo=-0.6, hi=0.5)
    for i in range(7):
        y = 0.25 + i * 4.5
        b = A.drape(k, f"banner{i}", 1.2, 3.8, (4.6, y, 2.9), 90 + random.Random(i).uniform(-6, 6), bm, folds=2, depth=0.05)
        k.tag(b, "banners")
    # guards patrolling the walkway (kit soldiers), plus a pair at the far gate
    k.soldier_line(6.0, 6.2, 4.0, 1, "krk_kaurava_soldier", seed=1, face=180, tag_name="guards")
    k.soldier_line(6.1, 6.1, 11.0, 1, "krk_kaurava_soldier_b", seed=2, face=0, tag_name="guards")
    k.soldier_line(5.9, 6.0, 19.5, 1, "krk_kaurava_soldier", seed=3, face=180, tag_name="guards")
    k.soldier_line(0.5, 3.2, -0.5, 3, "krk_kaurava_soldier_b", seed=6, face=150, jitter=0.3, tag_name="guards")
    k.soldier_line(-1.0, 1.5, 7.0, 2, "krk_kaurava_soldier", seed=7, face=10, jitter=0.3, tag_name="guards")
    k.soldier_line(-3.0, 1.0, 30.0, 3, "krk_kaurava_soldier_b", seed=4, face=0, jitter=0.2, tag_name="guards")
    # foreground armoured warrior (Arjuna) seen three-quarter from behind, facing the court
    # he stands on a raised sandstone terrace in the foreground, overlooking the court
    k.tag(k.box("terrace", (5.0, 3.6, 2.0), (-7.6, -5.4, 1.0), sand), "colonnade")
    k.tag(k.box("terrace_rail", (5.0, 0.25, 0.5), (-7.6, -3.7, 2.25), sand), "colonnade")
    ar = k.hero("arjuna", (-7.0, -5.5, 2.0), 200, "stand", scale=1.0)
    A.slim(ar, 1)
    k.light("AREA", (-10, -9, 5.5), (1.0, 0.85, 0.65), 600, 4.0, target=(-7.0, -5.5, 3.2))
    # dust shafts slanting through the colonnade, motes, a torch ember accent
    k.motes((1, 8, 3), (8, 12, 3), 220, (0.008, 0.02), (1.0, 0.85, 0.55), 5.0, seed=4)
    cam = (-7.0, -10.5, 3.6)
    k.camera(cam, (1.5, 10.0, 0.9), lens=28)
    k.post(mist=(25, 60, (0.85, 0.72, 0.55), 0.25), bloom=0.35, bloom_threshold=1.0, contrast=8, saturation=1.08, vignette=0.2)
