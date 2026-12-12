"""REF-0338 end beat as a Mahabharata frame (9:16): an inked isometric diorama of the secret tunnel vaults under the
house of lac at Varanavata. Low-poly stone corridors with ink outlines, warm amber braziers, crimson banners, a
narrow plank over a teal-glowing chasm, and beyond it the mossy forest ruins where the tunnel comes out. The five
Pandavas and Kunti, tiny, file through with a torch. Fixed high-angle isometric (orthographic) camera, depth fog."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "The Lac-House Tunnel, Inked Diorama"
TARGET_CELL = None
# fire min lowered to 0.0015: the flames are a few pixels each in the 180x320 ID pass at this ortho scale
CHECKLIST = [
    dict(item="Inked low-poly stone dungeon corridors", src="art_style / end_beats", tags=["dungeon"], min=0.15),
    dict(item="Warm amber brazier fires", src="lighting / vfx_elements", tags=["fire"], min=0.0015),
    dict(item="Teal abyssal chasm glow", src="lighting / palette", tags=["chasm"], min=0.01),
    dict(item="Deep crimson banners on the walls", src="palette", tags=["banners"], min=0.004),
    dict(item="Mossy forest ruins beyond", src="end_beats", tags=["forest"], min=0.05),
    dict(item="Tiny Pandava figures filing through the tunnel", src="mahabharata_application", tags=["pandavas"], min=0.002),
    dict(item="Fixed high-angle isometric camera", src="camera_angle", cam=dict(pitch_max=-25)),
    dict(item="Charcoal ink lines, muted stone greys, amber torchlight pools, teal mist, crimson, mossy olive greens", src="palette / lighting", visual=True),
]
VISUAL = {7: "partial: charcoal ink outlines, warm amber fire pools, crimson banners, teal chasm glow and mossy olive forest all read as an inked diorama; the stone goes ochre-brown under the fire light rather than muted grey, the block sides fall to black, and the tiny figures (one kit soldier repeated, Kunti included) are not individually readable"}


def build(k):
    import bpy
    rnd = random.Random(338)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.005, 0.02, 0.025), horizon=(0.01, 0.04, 0.045), strength=1.0)
    stone = k.mat_noise("stone", (0.2, 0.2, 0.21), (0.34, 0.33, 0.32), scale=1.5, rough=0.9, bump=0.5)
    flag = k.mat_noise("flag", (0.16, 0.16, 0.17), (0.28, 0.27, 0.26), scale=0.6, rough=0.9, bump=0.6)
    earth = k.mat_noise("earth", (0.16, 0.11, 0.07), (0.26, 0.18, 0.11), scale=2, rough=0.9, bump=0.5)
    moss = k.mat_noise("moss", (0.12, 0.16, 0.04), (0.3, 0.32, 0.1), scale=3, rough=0.9, bump=0.4)
    D = []
    # dungeon block (near) and forest block (far) with the chasm between them
    D.append(k.box("floor_near", (14, 12, 3), (0, -2, -1.5), flag))
    D.append(k.box("earth_near", (13.6, 11.6, 3), (0, -2, -4.5), earth))
    F = [k.box("floor_far", (14, 12, 3), (0, 15, -1.5), moss), k.box("earth_far", (13.6, 11.6, 3), (0, 15, -4.5), earth)]
    # corridor walls (tunnel vault, open top like a cutaway diorama)
    for nm, size, loc in (("w_left", (1, 12, 2.4), (-6.5, -2, 1.2)), ("w_back", (14, 0.6, 0.6), (0, -7.7, 0.3)),
                          ("w_mid1", (6, 1, 2.4), (-3.5, -2, 1.2)), ("w_mid2", (1, 4, 2.4), (0.5, -5.5, 1.2)),
                          ("w_right", (1, 12, 2.4), (6.5, -2, 1.2)), ("w_stub", (3, 1, 2.4), (5.5, 2.5, 1.2))):
        D.append(k.box(nm, size, loc, stone))
    for i in range(10):
        x, y = rnd.uniform(-6, 6), rnd.uniform(-7, 3)
        D.append(k.box(f"rubble{i}", [rnd.uniform(0.3, 0.7)] * 3, (x, y, 0.2), stone, rot=(0, 0, rnd.uniform(0, 90))))
    for o in D:
        k.tag(o, "dungeon")
    # plank bridge over the chasm (also dungeon) and the teal glow in the gap
    wood = k.mat("plank", (0.25, 0.16, 0.08), 0.8)
    k.tag(k.box("plank", (1.4, 6, 0.15), (3.5, 6.5, -0.05), wood), "dungeon")
    teal = k.emission("chasm_m", (0.1, 0.8, 0.75), 3.0)
    ch = k.box("chasm_glow", (14, 5, 0.2), (0, 6.5, -9), teal)
    k.tag(ch, "chasm")
    for i in range(3):
        g = k.box(f"chasm_mist{i}", (14, 5, 0.05), (0, 6.5, -6 + i * 1.8), k.glow_falloff(f"cm{i}", (0.1, 0.7, 0.7), 0.5, 1.0))
        g.visible_shadow = False
        k.tag(g, "chasm")
    k.light("POINT", (0, 6.5, -3), color=(0.1, 0.8, 0.75), energy=3000, size=3)
    # braziers: bowl on a stand, flame cone, amber point light
    iron = k.mat("iron", (0.05, 0.045, 0.04), 0.5, metal=0.8)
    fl = k.emission("flame", (1.0, 0.55, 0.12), 8)
    for i, (x, y) in enumerate(((-5.4, -6.4), (1.6, -6.4), (5.4, -6.4), (-5.4, 0.6), (2.0, 2.4))):
        k.tag(k.cyl(f"stand{i}", 0.08, 0.9, (x, y, 0), iron, seg=8), "dungeon")
        k.tag(k.cyl(f"bowl{i}", 0.35, 0.25, (x, y, 0.9), iron, seg=12, r2=0.2), "dungeon")
        f = k.cyl(f"fire{i}", 0.45, 1.3, (x, y, 1.0), fl, seg=10, r2=0.0)
        f.visible_shadow = False
        k.tag(f, "fire")
        k.light("POINT", (x, y, 1.8), color=(1.0, 0.55, 0.2), energy=250, size=0.3)
    # crimson banners hanging on the walls
    red = k.mat("banner", (0.45, 0.02, 0.03), 0.8)
    for i, (x, y, rz) in enumerate(((-5.95, -4.5, 90), (-5.95, -0.2, 90), (-4.8, -2.55, 0), (-2.2, -2.55, 0), (5.5, 1.95, 0), (5.95, -4.0, 90))):
        b = k.box(f"banner{i}", (1.3, 0.05, 2.0), (x, y, 1.3), red, rot=(0, 0, rz))
        k.tag(b, "banners")
    # forest ruins beyond: broken pillars, moss, trees
    for o in F:
        k.tag(o, "forest")
    leaf = k.mat_noise("leaf", (0.12, 0.17, 0.04), (0.3, 0.3, 0.08), scale=2, rough=0.9, bump=0.3)
    bark = k.mat("bark", (0.12, 0.08, 0.05), 0.9)
    for i, (x, y, hh) in enumerate(((-4.5, 14, 6), (4.5, 18, 7), (-1.0, 19.5, 5), (5.0, 11.5, 4.5))):
        t = k.tree((x, y, 0), h=hh, trunk_r=0.3, canopy_r=2.4, bark=bark, leaf=leaf, seed=i, name=f"tree{i}")
        for e in (t if isinstance(t, (list, tuple)) else [t]):
            k.tag(e, "forest")
    for i, (x, y, hh) in enumerate(((-2, 11, 2.5), (1, 11, 1.4), (-5.5, 18.5, 3.0), (1.8, 15.5, 2.0))):
        k.tag(k.pillar((x, y, 0), h=hh, r=0.35, m=stone, bands=2, name=f"rpillar{i}"), "forest")
    k.tag(k.box("ruin_lintel", (4, 0.6, 0.5), (-0.5, 11, 2.6), stone, rot=(0, 8, 0)), "forest")
    # the Pandavas + Kunti, tiny, filing towards the plank, lead one with a torch
    root = k.kit("krk_pandava_archer", (3.5, 1.0, 0), 180, 0.8)
    k.tag(root, "pandavas")
    for i, (x, y) in enumerate(((3.3, -0.4), (3.7, -1.7), (3.2, -3.0), (2.6, -4.2), (1.6, -5.0))):
        k.tag(k.instance(root, (x, y, 0), 170 + 20 * (i % 2), 0.8 if i != 2 else 0.7), "pandavas")
    tf = k.sphere("torch_fire", 0.12, (3.85, 0.9, 1.5), fl, seg=10)
    k.tag(tf, "fire")
    k.light("POINT", (3.85, 0.9, 1.7), color=(1.0, 0.55, 0.2), energy=150, size=0.2)
    k.light("POINT", (-2, 14, 7), color=(1.0, 0.8, 0.45), energy=4000, size=2)
    k.light("POINT", (4, 17, 6), color=(0.6, 0.9, 0.6), energy=2500, size=2)
    k.light("POINT", (8, -10, 2), color=(0.6, 0.7, 0.75), energy=2500, size=3)
    # dim cool fill so the inked stone still reads outside the fire pools
    k.sun(azimuth=210, elevation=50, color=(0.5, 0.65, 0.7), strength=1.6)
    cam = k.camera((12, -30, 30), (0, 4, -1), lens=50)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 29
    k.post(mist=(30, 40, (0.05, 0.2, 0.2), 0.3), bloom=0.4, posterize=12, ink=1.0, vignette=0.35, contrast=10, saturation=1.1)
