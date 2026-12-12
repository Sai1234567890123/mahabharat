"""REF-0409 as a Mahabharata frame (9:16): Pandava Vanavasam borderlands. Elevated drone wide over a stark white
salt plain: twin monumental chalk pillars rise from the cracked flat, a cluster of jagged limestone spires beside
them, and terracotta-and-ochre striped mesas on the horizon under a clean powder-blue sky. A tiny lone hooded
exile (Arjuna on his ascetic road) walks between the pillars for scale. Crisp low golden-hour sun from the left
carves long shadows."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Vanavasam: the lone exile on the salt plain"
TARGET_CELL = None
# traveler min is tiny on purpose: the research asks for a tiny lone human figure for scale in an EWS
CHECKLIST = [
    dict(item="Twin monumental chalk rock pillars on the plain", src="middle_beats", tags=["pillars"], min=0.04),
    dict(item="Jagged pale limestone spires", src="start_beats / blender_tasks", tags=["spires"], min=0.02),
    dict(item="Striped ochre/terracotta mesas on the horizon", src="end_beats / palette", tags=["mesas"], min=0.03),
    dict(item="Stark white cracked salt flat", src="end_beats", tags=["salt"], min=0.15, where="bottom"),
    dict(item="Tiny lone hooded traveler for scale", src="animation_style / end_beats", tags=["traveler"], min=0.0002),
    dict(item="Elevated drone extreme wide", src="camera_angle / shot_scale", cam=dict(z_min=8, lens_max=40)),
    dict(item="Low golden-hour sun carving deep shadows under a pale powder-blue sky", src="lighting", visual=True),
    dict(item="Chalk white, bone, burnt ochre, terracotta stripes, slate shadow", src="palette / atmosphere", visual=True),
]
VISUAL = {
    6: "partial: low warm sun from the left gives cast shadows on the salt, but the frame reads near-neutral midday white rather than golden hour; powder-blue sky is right",
    7: "partial: chalk white, bone and ochre/terracotta striped mesas read; slate shadows are faint and the frame is mostly white",
}


def build(k):
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(409)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.22, 0.42, 0.75), horizon=(0.72, 0.8, 0.9), ground=(0.5, 0.45, 0.4), strength=1.0)
    k.sun(azimuth=290, elevation=17, color=(1.0, 0.8, 0.58), strength=4.0)
    salt = k.mat_noise("salt", (0.62, 0.6, 0.56), (0.82, 0.8, 0.76), scale=0.8, rough=0.9, bump=0.5)
    k.tag(k.plane("salt", 900, 900, (0, 200, 0.0), salt), "salt")
    chalk = A3.strata_mat("chalk", (0.74, 0.7, 0.62), (0.88, 0.85, 0.79), (0.66, 0.6, 0.52), scale=0.22, distort=12, bump=0.8)
    # twin pillars
    for i, (x, y, hgt) in enumerate(((-6.5, 34, 26), (6.0, 38, 22))):
        p = A4.rock_mass(k, f"pillar{i}", (x, y, hgt * 0.5 - 1), (3.6, 3.2, hgt * 0.5), chalk, disp=2.2, size=0.9, seed=i,
                         seg=40, flat_top=0.86)
        k.tag(p, "pillars")
    # spire cluster to the right, behind the pillars
    for i in range(9):
        x = rnd.uniform(14, 34)
        y = rnd.uniform(50, 80)
        hgt = rnd.uniform(10, 26)
        s = A4.rock_mass(k, f"spire{i}", (x, y, hgt * 0.45), (rnd.uniform(1.8, 3.5), rnd.uniform(1.8, 3.0), hgt * 0.55),
                         chalk, disp=1.6, size=0.8, seed=20 + i, seg=32)
        k.tag(s, "spires")
    for i in range(7):        # low eroded chalk mounds on the left
        x = rnd.uniform(-45, -14)
        y = rnd.uniform(55, 95)
        s = A4.rock_mass(k, f"mound{i}", (x, y, 0), (rnd.uniform(5, 9), rnd.uniform(4, 7), rnd.uniform(5, 11)), chalk,
                         disp=1.5, size=2.0, seed=40 + i, seg=32)
        k.tag(s, "spires")
    # striped mesas on the horizon
    ochre = A3.strata_mat("mesa_strata", (0.55, 0.25, 0.11), (0.82, 0.62, 0.4), (0.42, 0.33, 0.3), scale=0.12, distort=2,
                          bump=0.5)
    for i, (x, w, h) in enumerate(((-110, 70, 58), (-35, 55, 46), (45, 80, 62), (130, 60, 50))):
        m = A4.rock_mass(k, f"mesa{i}", (x, 270 + rnd.uniform(-25, 25), 0), (w, 30, h), ochre, disp=1.2, size=5,
                         seed=60 + i, seg=40, flat_top=0.5)
        k.tag(m, "mesas")
    # tiny hooded traveler walking between the pillars, with a long shadow
    robe = k.mat("hood_robe", (0.08, 0.05, 0.035), 0.8)
    t = A3.figures(k, 0.0, 0.0, 22, 22, 1, robe, seed=1, h=(1.8, 1.8), name="traveler")
    t.location.x = 0.4
    k.tag(t, "traveler")
    k.tag(k.cyl("staff", 0.03, 2.0, (0.75, 22, 0), robe), "traveler")
    k.camera((-2.0, -26, 13), (2.0, 50, 9), lens=30)
    k.post(mist=(80, 400, (0.75, 0.8, 0.88), 0.25), bloom=0.15, vignette=0.2, saturation=1.05, contrast=8)
