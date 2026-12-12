"""CON-0354 Hastinapura stone temple approach (16:9 photoreal architectural reference, original scene):
a low-angle upward view from the forecourt toward a weathered sandstone temple: stone steps climb a carved, banded
plinth to a pillared entrance mandapa with square-base pillars under a heavy cornice, a seated Nandi on the platform
faces the dark garbhagriha doorway framed in white, and a stepped vimana tower rises behind against a hard cerulean
midday sky. Harsh sun from the upper right throws crisp shadows; a small flare catches the cornice corner; moss
stains the lower plinth."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Hastinapura sandstone temple: steps, carved plinth and pillared mandapa at midday"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sandstone temple: pillared entrance mandapa with square-base pillars and a stepped tower", src="description / assets",
         tags=["temple"], min=0.15),
    dict(item="Stone steps leading up to the entrance pavilion", src="description", tags=["steps"], min=0.02),
    dict(item="Carved plinth with banded relief trims", src="description / assets", tags=["plinth"], min=0.04),
    dict(item="Sculpted Nandi facing the dark garbhagriha doorway", src="description", tags=["nandi", "sanctum"], min=0.002),
    dict(item="Low-angle upward tilt along the temple front", src="camera_plan", cam=dict(z_max=1.6, pitch_min=5)),
    dict(item="Harsh midday sun with crisp shadows and a flare on the cornice edge", src="lighting / vfx", visual=True),
    dict(item="Weathered sandstone grey-ochre, bright cerulean sky, white shrine accents, charcoal sanctum shadow, mossy green",
         src="palette", visual=True),
]
VISUAL = {5: "partial: hard midday sun from the upper right gives crisp pillar and cornice shadows and a lit stepped plinth; the cornice flare is a small white glow ball rather than a real lens flare",
          6: "partial: weathered sandstone grey-ochre, bright cerulean sky, white door frame, charcoal mandapa interior and a mossy plinth foot are there; the Nandi and the garbhagriha doorway barely show from this low angle (scored present but tiny), and the forecourt reads flat grey"}


def build(k):
    import math
    import random
    import bpy
    rnd = random.Random(354)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    cam = (-3.0, -15.0, 0.9)
    k.world_sky(zenith=(0.05, 0.22, 0.75), horizon=(0.45, 0.65, 0.9), ground=(0.3, 0.25, 0.18), strength=1.0)
    k.sun(azimuth=-55, elevation=58, color=(1.0, 0.95, 0.85), strength=3.6, angle=0.6)
    sand = k.mat_noise("sandstone", (0.42, 0.34, 0.24), (0.58, 0.5, 0.38), scale=3.0, rough=0.9, bump=0.5)
    sand2 = k.mat_noise("sandstone_dark", (0.3, 0.25, 0.18), (0.46, 0.38, 0.27), scale=6.0, rough=0.9, bump=0.6)
    moss = k.mat_noise("moss_stone", (0.16, 0.2, 0.1), (0.38, 0.33, 0.22), scale=5.0, rough=0.95, bump=0.5)
    k.ground(c1=(0.2, 0.17, 0.12), c2=(0.36, 0.3, 0.2), scale=0.5, loc=(0, 0, -0.01))
    # plinth: stacked mouldings with a relief frieze band, moss at the base
    P = [k.box("plinth_core", (16, 12, 2.4), (0, 6, 1.2), sand),
         k.box("plinth_foot", (16.6, 12.6, 0.4), (0, 6, 0.2), moss),
         k.box("plinth_band1", (16.4, 12.4, 0.22), (0, 6, 0.75), sand2),
         k.box("plinth_band2", (16.3, 12.3, 0.18), (0, 6, 1.75), sand2),
         k.box("plinth_cap", (16.5, 12.5, 0.25), (0, 6, 2.3), sand)]
    for side in (-1, 1):                       # frieze panels (carved figures stand-in) either side of the steps
        for j in range(9):
            x = side * (3.4 + j * 0.52)
            P.append(k.box(f"frieze{side}_{j}", (0.36, 0.16, 0.55), (x, -0.02, 1.25), sand2))
            P.append(k.box(f"frieze_post{side}_{j}", (0.12, 0.2, 0.62), (x + 0.26, -0.03, 1.25), sand))
    for o in P:
        k.tag(o, "plinth")
    # steps up the middle, with side balustrades
    S = []
    for i in range(8):
        S.append(k.box(f"step{i}", (5.0, 0.42, 0.3 * (i + 1)), (0, -3.2 + i * 0.4, 0.15 * (i + 1)), sand))
    for side in (-1, 1):
        S.append(k.box(f"balustrade{side}", (0.5, 3.4, 1.2), (side * 2.75, -1.6, 0.6), sand2))
        S.append(k.box(f"balustrade_top{side}", (0.6, 3.4, 0.2), (side * 2.75, -1.6, 1.3), sand))
    for o in S:
        k.tag(o, "steps")
    # pillared mandapa on the platform: square-base pillars, beams, heavy sloped cornice
    T = []
    for ix in (-6, -3.6, -1.2, 1.2, 3.6, 6):
        for iy in (1.2, 4.0, 6.8):
            T.append(k.pillar((ix, iy, 2.4), h=3.2, r=0.32, m=sand, bands=3, name=f"pil{ix}_{iy}"))
    T.append(k.box("beam_front", (13.4, 0.8, 0.5), (0, 1.2, 6.25), sand2))
    T.append(k.box("roof_slab", (14.0, 7.6, 0.45), (0, 4.0, 6.7), sand))
    T.append(k.box("cornice", (15.0, 8.6, 0.22), (0, 4.0, 6.98), sand2, rot=(0, 0, 0)))
    T.append(k.box("parapet", (13.0, 7.0, 0.6), (0, 4.0, 7.35), sand))
    for j in range(13):                         # parapet kuta shrines
        T.append(k.box(f"kuta{j}", (0.5, 0.5, 0.55), (-6 + j, 0.6, 7.9), sand2))
    # sanctum block and stepped vimana tower behind
    T.append(k.box("sanctum", (7.0, 5.0, 5.2), (0, 10.0, 5.0), sand))
    T.append(k.spire((0, 10.0, 7.6), h=13.0, r=3.0, m=sand2, tiers=7, name="vimana"))
    for o in T:
        k.tag(o, "temple")
    # dark garbhagriha doorway with a white frame, the Nandi on the platform facing it
    door = k.box("garbha_door", (2.2, 0.1, 3.6), (0, 7.46, 4.2), k.emission("sanctum_dark", (0.004, 0.003, 0.003), 1.0))
    k.tag(door, "sanctum")
    white = k.mat("shrine_white", (0.85, 0.83, 0.78), 0.5)
    for nm, sz, lc in (("dj_l", (0.25, 0.14, 3.9), (-1.22, 7.42, 4.25)), ("dj_r", (0.25, 0.14, 3.9), (1.22, 7.42, 4.25)),
                       ("dj_t", (2.7, 0.14, 0.28), (0, 7.42, 6.15))):
        k.tag(k.box(nm, sz, lc, white), "temple")
    lamp = k.emission("garbha_lamp", (1.0, 0.6, 0.2), 6.0)
    k.tag(k.sphere("garbha_lamp", 0.07, (0, 7.38, 3.6), lamp, seg=8), "sanctum")
    stone = k.mat("nandi_stone", (0.06, 0.06, 0.06), 0.35, spec=0.6)
    N = [k.sphere("nandi_body", 0.55, (0, 3.6, 2.95), stone, seg=20, scale=(0.75, 1.3, 0.62)),
         k.sphere("nandi_hump", 0.28, (0, 4.1, 3.38), stone, seg=14),
         k.sphere("nandi_head", 0.26, (0, 4.45, 3.5), stone, seg=14, scale=(0.8, 1.2, 0.9)),
         k.box("nandi_plinth", (1.5, 2.3, 0.8), (0, 3.7, 2.8), sand2)]
    for side in (-1, 1):
        N.append(k.cyl(f"nandi_horn{side}", 0.04, 0.25, (side * 0.13, 4.45, 3.68), stone, seg=6, r2=0.01))
    for o in N[:3] + N[4:]:
        o.location.z += 0.45
        o.scale = [v * 1.3 for v in o.scale]
    for o in N:
        k.tag(o, "nandi")
    # a small sun flare on the cornice corner
    fl = k.sphere("flare", 0.35, (6.95, -0.32, 6.98), k.glow_falloff("flare_m", (1.0, 0.93, 0.78), 1.4, 3.0), seg=16)
    fl.visible_shadow = False
    k.tag(fl, "flare")
    k.camera(cam, (0.5, 4.0, 5.2), lens=24)
    k.post(bloom=0.35, bloom_threshold=1.3, vignette=0.2, contrast=12, saturation=1.1)
