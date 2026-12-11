"""CON-0246 Yali motif reference: close portrait of a dark soapstone Sala-and-yali group (the warrior striking the
rearing lion) in the shade of a portico, shallow depth of field against warm sunlit sandstone columns."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Sala and the Yali: Soapstone Lion-Slayer in Portico Shade"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Fierce rearing yali / lion sculpture, close-up portrait", src="description", tags=["yali"], min=0.1),
    dict(item="The warrior (Sala) striking the lion, carved in the same stone", src="description", tags=["sala"], min=0.02),
    dict(item="Sunlit sandstone-ochre pillars behind, soft in the bokeh", src="camera / lighting", tags=["columns"], min=0.1),
    dict(item="Portico eave overhead shading the foreground group", src="lighting", tags=["portico"], min=0.01),
    dict(item="Eye-level tight telephoto framing with shallow depth of field", src="camera", cam=dict(lens_min=70, dof=True, z_min=1.4, z_max=2.8)),
    dict(item="Soft diffused shade on the foreground sculpture, warm sun on the background columns", src="lighting", visual=True),
    dict(item="Cool weathered granite/soapstone grey foreground vs warm sandstone beige and umber background", src="palette", visual=True),
]
VISUAL = {5: "pass: foreground group in soft portico shade, background columns in warm sun; depth of field only mild, columns stay fairly sharp",
          6: "partial: cool charcoal soapstone vs warm sandstone beige reads clearly; the yali is a chunky toy-like lion rather than a fierce finely carved Hoysala yali (no deep undercut detail)"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(6)
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    k.world_sky(zenith=(0.45, 0.6, 0.85), horizon=(0.85, 0.85, 0.82), strength=1.2)
    k.sun(azimuth=150, elevation=38, color=(1.0, 0.85, 0.62), strength=5.0, angle=2)
    k.ground(c1=(0.45, 0.33, 0.2), c2=(0.6, 0.47, 0.3), scale=1.0, rough=0.9)
    stone = a4.schist_mat("yali_schist", dark=(0.05, 0.052, 0.058), light=(0.13, 0.13, 0.135), patina=(0.28, 0.2, 0.12), rough=0.35)
    sand = k.mat_noise("sandstone", (0.55, 0.38, 0.18), (0.75, 0.56, 0.32), scale=2.0, rough=0.85, bump=0.4)
    # plinth and the sculpture group
    k.tag(k.box("plinth", (2.6, 1.4, 0.9), (0, 0.3, 0.45), stone), "portico")
    y = a4.yali(k, (0.35, 0.3, 0.9), 0.95, stone, face=-25)
    k.tag(y, "yali")
    sala = k.hero("arjuna", (-0.75, 0.15, 0.9), 70, "sword_draw", scale=1.0, tag_name="sala", silhouette=stone)
    # portico: floor, eave slab and two near pillars in shade
    k.tag(k.box("portico_floor", (12, 8, 0.2), (0, -2, -0.05), stone), "portico")
    k.tag(k.box("eave", (12, 7.5, 0.5), (0, -1.8, 4.6), stone), "portico")
    k.tag(k.box("eave_lip", (12, 0.4, 0.8), (0, 1.9, 4.3), stone), "portico")
    for x in (-1.95, 1.95):
        k.tag(k.pillar((x, 1.3, 0), h=3.4, r=0.32, m=stone, bands=6, name=f"near_pillar{x}"), "portico")
    # sunlit courtyard: rows of sandstone columns, a gopuram, palms
    cols = []
    for row, yy in enumerate((7.0, 11.5, 16.0)):
        for i in range(-4, 5):
            cols.append(k.pillar((i * 2.6 + row * 0.9, yy, 0), h=5.0, r=0.42, m=sand, bands=5, name=f"col{row}_{i}"))
        cols.append(k.box(f"beam{row}", (26, 0.8, 0.6), (0, yy, 6.0), sand))
    cols.append(k.spire((3, 42, 0), h=28, r=7, m=sand, tiers=11, name="gopuram"))
    for o in cols:
        k.tag(o, "columns")
    leaf = k.mat("palm_leaf", (0.08, 0.2, 0.06), 0.8)
    for i, x in enumerate((-9, 9, 14)):
        k.tag(a4.palm(k, (x, 24, 0), h=12, m=leaf, seed=i, name=f"palm{i}"), "columns")
    # soft cool skylight fill into the shade
    k.light("AREA", (0.5, -4.5, 2.5), color=(0.8, 0.86, 1.0), energy=180, size=4, target=(0.2, 0.3, 2.2))
    k.camera((-1.3, -5.6, 2.35), (0.0, 0.3, 2.25), lens=70, dof_target=(0.25, -0.1, 2.6), fstop=2.2)
    k.post(bloom=0.3, bloom_threshold=1.2, vignette=0.3, contrast=8, saturation=1.0)
