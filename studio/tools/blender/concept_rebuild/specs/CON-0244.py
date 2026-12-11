"""CON-0244 Hero relief-carving lookdev: dark polished chloritic-schist Ganesha with attendants above a scrolled
hamsa frieze on a star-shaped temple plinth (Dwaraka / Hastinapura shrine reference), grazing daylight."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Soapstone Ganesha and Attendants above the Hamsa Frieze (Relief Lookdev)"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Carved soapstone Ganesha, the hero sculpture, close and readable", src="description", tags=["ganesha"], min=0.04),
    dict(item="Attendant figures flanking him in the relief niches", src="description", tags=["attendants"], min=0.015),
    dict(item="Scrolled hamsa (swan) frieze running below the deity panel", src="description", tags=["hamsa"], min=0.02),
    dict(item="Star-shaped temple plinth with stacked moulding bands (elephants, scrolls)", src="camera / assets", tags=["plinth"], min=0.08),
    dict(item="Three-quarter eye-level framing along the plinth", src="camera", cam=dict(z_min=1.2, z_max=2.4, lens_min=40)),
    dict(item="Directional grazing daylight on polished schist, silver-grey speculars, soft overcast fill", src="lighting", visual=True),
    dict(item="Gunmetal soapstone grey, silver-slate highlights, warm ochre patina in deep recesses", src="palette", visual=True),
]
VISUAL = {5: "pass: low raking daylight from the right grazes the relief, silver-grey speculars on the polished schist, soft cool fill; frame is all wall (no sky wedge)",
          6: "partial: gunmetal-to-silver schist reads well; ochre patina in recesses is faint brown, attendants and hamsa are simplified blocky carvings"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(2)
    k.render_setup(samples=20, style="photoreal", exposure=0.4)
    k.world_sky(zenith=(0.55, 0.58, 0.62), horizon=(0.78, 0.78, 0.76), ground=(0.3, 0.3, 0.3), strength=1.3)
    k.sun(azimuth=70, elevation=22, color=(1.0, 0.92, 0.8), strength=3.2, angle=4)
    k.ground(c1=(0.32, 0.31, 0.29), c2=(0.45, 0.43, 0.4), scale=1.5, rough=0.8, bump=0.2)
    m = a4.schist_mat("schist")
    # star-shaped plinth: projecting 45-degree prisms, then stacked mouldings
    plinth = []
    for i in range(-5, 7):
        plinth.append(k.box(f"star{i}", (1.2, 1.2, 0.7), (i * 1.7, 0.4, 0.35), m, rot=(0, 0, 45)))
    plinth.append(k.box("plinth_core", (22, 1.4, 0.7), (1, 1.0, 0.35), m))
    # elephant band
    el = [k.box("eleph_band", (22, 0.4, 0.55), (1, 0.0, 0.95), m)]
    x = -9.5
    j = 0
    while x < 11:
        el.append(k.sphere(f"el_b{j}", 0.24, (x, -0.22, 0.93), m, seg=12, scale=(1.4, 0.6, 0.9)))
        el.append(k.sphere(f"el_h{j}", 0.14, (x - 0.32, -0.26, 0.99), m, seg=10))
        el.append(a4.tube(k, [(x - 0.42, -0.32, 0.97), (x - 0.47, -0.34, 0.82), (x - 0.42, -0.34, 0.72)], 0.04, 0.02, m,
                          name=f"el_t{j}", seg=6))
        x += 0.85
        j += 1
    plinth.append(k.join(el, "elephants"))
    plinth.append(a4.scroll_band(k, -10, 12, -0.15, 1.23, 0.9, m, name="scroll_lo"))
    plinth.append(k.box("upper_wall", (22, 0.8, 3.4), (1, 0.75, 3.1), m))
    plinth.append(k.box("cornice", (22.5, 1.9, 0.28), (1, 0.15, 4.75), m))
    plinth.append(k.box("cornice2", (22.5, 1.5, 0.2), (1, 0.35, 5.0), m))
    plinth.append(a4.scroll_band(k, -10, 12, -0.15, 4.3, 0.8, m, name="scroll_hi"))
    for o in plinth:
        k.tag(o, "plinth")
    k.tag(a4.hamsa_frieze(k, -10, 12, -0.2, 1.6, 0.9, m, name="hamsa"), "hamsa")
    # deity register: niches with pilasters, Ganesha centred, attendants either side
    for x in (-3.2, -1.2, 1.2, 3.2, 5.2, -5.2):
        k.tag(k.join([k.cyl(f"pilaster{x}", 0.09, 2.1, (x, 0.05, 2.0), m, seg=12),
                      k.box(f"pcap{x}", (0.35, 0.3, 0.12), (x, 0.05, 4.15), m)] +
                     [k.torus(f"pring{x}{i}", 0.1, 0.025, (x, 0.05, 2.25 + i * 0.5), m, seg=16, minor=5) for i in range(4)],
                     f"pil{x}"), "plinth")
    g = a4.ganesha(k, (0, -0.05, 2.0), 1.65, m)
    k.tag(g, "ganesha")
    att = []
    for i, x in enumerate((-2.2, 2.2, -4.2, 4.2, 6.2, -6.2)):
        att += [k.join(a4.figurine(k, (x, -0.05, 2.0), 1.75, m, rnd, name=f"att{i}"), f"att{i}")]
    for o in att:
        k.tag(o, "attendants")
    # receding second wing of the shrine and distant mandapa to give the courtyard depth
    k.tag(k.box("wing", (1.0, 16, 5.8), (12.5, 8.5, 2.9), m), "plinth")
    k.tag(k.spire((4, 22, 0), h=16, r=4.5, m=m, tiers=9), "plinth")
    k.light("AREA", (-6, -6, 3), color=(0.75, 0.8, 0.9), energy=250, size=6, target=(0, 0, 3))
    k.camera((-3.8, -5.6, 2.1), (0.7, 0.0, 2.55), lens=40, dof_target=(0, -0.2, 2.8), fstop=5.6)
    k.post(bloom=0.15, bloom_threshold=1.5, vignette=0.3, saturation=0.85, contrast=10)
