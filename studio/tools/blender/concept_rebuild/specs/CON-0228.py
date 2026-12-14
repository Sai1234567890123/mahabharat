"""CON-0228 Golden-hour Himalayan cliff ledge: crimson-robed traveler & dog overlooking cloud sea and hilltop monastery."""
import math
import pathlib
import sys
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Himalayan Cliff Traveler, Dog & Hilltop Monastery"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crimson-robed traveler anchored on foreground grassy cliff ledge", src="description / lighting_plan", tags=["traveler"], min=0.03, where="left"),
    dict(item="Loyal dog standing beside the traveler on the cliff", src="description", tags=["dog"], min=0.005),
    dict(item="Grassy rocky cliff ledge and fluttering prayer flags", src="description / lighting_plan", tags=["cliff"], min=0.10, where="bottom"),
    dict(item="Hilltop ivory monastery perched on right-third mountain ridge", src="camera_plan / lighting_plan", tags=["monastery"], min=0.012, where="right"),
    dict(item="Cobalt-indigo Himalayan peaks and sunlit cloud sea below", src="lighting_plan / style", tags=["valley"], min=0.25),
    dict(item="Slight high-angle cliffside POV looking outward over clouds", src="camera_plan", cam=dict(lens_max=34)),
    dict(item="Low-angle golden-hour raking sunset from screen left sculpting grass & clouds", src="lighting_plan", visual=True),
]
VISUAL = {6: "partial: low warm sun from screen left rakes the golden grass, the traveller's left side and the monastery spur, with an amber horizon over a blue zenith; the snow peaks and cloud sea stay cool lilac-white rather than gold-lit, and the grass shadows are short"}


def _dog(k, loc, m):
    parts = [
        k.sphere("dg_body", 0.16, (0, 0, 0.34), m, seg=12, scale=(0.8, 1.8, 0.85)),
        k.sphere("dg_head", 0.11, (0, -0.30, 0.48), m, seg=12, scale=(0.85, 1.25, 0.9)),
        k.cyl("dg_earL", 0.025, 0.09, (-0.06, -0.30, 0.56), m, seg=6, r2=0.005),
        k.cyl("dg_earR", 0.025, 0.09, (0.06, -0.30, 0.56), m, seg=6, r2=0.005),
        k.cyl("dg_tail", 0.02, 0.24, (0, 0.28, 0.40), m, seg=6, r2=0.008, rot=(-45, 0, 0)),
    ]
    for sx in (-0.08, 0.08):
        for sy in (-0.18, 0.18):
            parts.append(k.cyl(f"dg_leg_{sx}_{sy}", 0.03, 0.30, (sx, sy, 0.0), m, seg=6))
    d = k.join(parts, "dog")
    d.location = loc
    d.rotation_euler = (0, 0, math.radians(-145))
    return d


def _sink(o, z):
    """k.mountains ignores the centre z: drop the joined mesh so its base hides under the cloud sea"""
    o.location.z = z
    return o


def build(k):
    import bpy
    import random
    import _agent1 as a1
    import _agent2
    import _agent3
    import _agent4 as B
    rnd = random.Random(228)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    sun_az, sun_el = -100.0, 9.0
    az, el = math.radians(sun_az), math.radians(sun_el)
    sdir = (math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))
    k.world_sky(zenith=(0.10, 0.24, 0.60), horizon=(1.0, 0.62, 0.30), ground=(0.55, 0.42, 0.32), strength=1.0,
                sun_dir=sdir, sun_color=(1.0, 0.78, 0.45), sun_glow=1.0, glow_size=0.012)

    # grassy cliff ledge (foreground left), its lip dropping away to the cloud sea
    rock_m = a1.streaked_stone(k, "ledge_rock", (0.20, 0.17, 0.14), (0.34, 0.29, 0.22)) if hasattr(a1, "streaked_stone") else \
        k.mat_noise("ledge_rock", (0.18, 0.15, 0.12), (0.32, 0.27, 0.2), scale=1.5, bump=0.5)
    ledge = B.rock_mass(k, "ledge", (-5.0, 1.0, -9.6), (8.0, 6.5, 10.0), rock_m, disp=0.7, size=1.6, seed=3, flat_top=0.97)
    k.tag(ledge, "cliff")
    turf = k.mat_noise("turf", (0.20, 0.22, 0.05), (0.55, 0.42, 0.10), scale=1.4, rough=0.9, bump=0.3)
    top = B.rock_mass(k, "turf", (-5.2, 0.6, -0.55), (7.0, 5.4, 0.9), turf, disp=0.12, size=1.5, seed=4)
    k.tag(top, "cliff")
    gm = k.mat_noise("gold_grass", (0.42, 0.34, 0.08), (0.85, 0.62, 0.18), scale=3.0, rough=0.8, bump=0.0)
    g = k.grass((-5.0, 0.6), (5.6, 4.0), n=9000, h=(0.06, 0.26), m=gm, seed=2, lean=0.35)
    g.location.z = 0.25
    k.tag(g, "cliff")
    for r in _agent3.rocks(k, (-3.5, 3.6, 0.2), (2.5, 0.8, 0.1), 5, r=(0.2, 0.55), m=rock_m, seed=5):
        k.tag(r, "cliff")
    pole_m = k.mat("pole_wood", (0.18, 0.12, 0.07), rough=0.9)
    k.tag(k.cyl("pole_a", 0.04, 3.0, (-11.0, 4.6, 0.1), pole_m, seg=8), "cliff")
    k.tag(k.cyl("pole_b", 0.04, 2.6, (-2.6, 6.6, 0.1), pole_m, seg=8), "cliff")
    for f in a1.prayer_flags(k, (-11.0, 4.6, 3.05), (-2.6, 6.6, 2.65), n=22, sag=0.55, seed=1):
        k.tag(f, "cliff")

    # Yudhishthira-style crimson-robed traveller seen from behind, and his dog, at the lip looking out
    trav = k.hero("karna", (-6.4, 2.6, 0.32), face=168, pose_name="stand", tag_name="traveler")
    trav.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    a1.tint_hero(trav, (0.62, 0.05, 0.04), fac=0.55)
    crim = k.mat("robe_crimson", (0.50, 0.04, 0.03), rough=0.75)
    sh = a1.bone_pt(trav, ["neck", "head"])
    cape = k.ribbon("shawl", [sh + Vector((0.0, 0.10, -0.05)), sh + Vector((0.04, 0.20, -0.6)), sh + Vector((0.06, 0.26, -1.15))],
                    [0.46, 0.56, 0.6], crim, up=(1, 0, 0))
    k.tag(cape, "traveler")
    k.tag(_dog(k, (-5.6, 2.7, 0.40), k.mat("dog_coat", (0.72, 0.58, 0.40), rough=0.85)), "dog")

    # sea of sunlit cumulus far below, and the cobalt Himalaya rising out of it
    cloud_m = k.mat("cumulus", (0.95, 0.88, 0.80), rough=1.0, emit=(0.30, 0.36, 0.55), emit_strength=0.25)
    k.tag(k.plane("cloud_floor", 1600, 1200, (0, 600, -44), cloud_m), "valley")
    for j, (cy, sp, n, r) in enumerate([(70, (60, 25, 2), 18, (7, 16)), (170, (140, 50, 3), 22, (14, 30)),
                                        (330, (260, 80, 4), 20, (25, 50))]):
        k.tag(_agent2.cloud_bank((25, cy, -44), sp, n=n, r=r, m=cloud_m, seed=10 + j, squash=0.38, disp=r[0] * 0.25), "valley")
    peak_m = a1.snow_peak_mat("himal", rock=(0.05, 0.08, 0.22), rock2=(0.10, 0.14, 0.30), line=0.5)
    far_m = a1.snow_peak_mat("himal_far", rock=(0.12, 0.17, 0.34), rock2=(0.17, 0.22, 0.40), snow=(0.85, 0.88, 1.0), line=0.42)
    for i, (x, y, r, h, m) in enumerate([(-150, 480, 110, 120, far_m), (-40, 560, 130, 150, far_m), (110, 520, 120, 135, far_m),
                                         (240, 470, 100, 110, far_m), (-90, 330, 70, 82, peak_m), (30, 380, 80, 96, peak_m),
                                         (160, 300, 60, 70, peak_m)]):
        k.tag(B.crag_peak(k, (x, y, -48), r, h, m, seed=i + 2, name=f"himal{i}", jag=0.16), "valley")

    # monastery on a cliff spur at the right third, ivory walls, red-and-gold roofs catching the sun
    spur_m = a1.snow_peak_mat("spur", rock=(0.07, 0.08, 0.14), rock2=(0.20, 0.16, 0.13), snow=(0.8, 0.82, 0.9), line=0.97)
    spur = B.rock_mass(k, "spur", (66, 150, -52), (22, 16, 60), spur_m, disp=3.5, size=6.0, seed=7, flat_top=0.985)
    k.tag(spur, "monastery")
    k.tag(B.rock_mass(k, "spur_shoulder", (92, 165, -52), (30, 22, 46), spur_m, disp=4.0, size=7.0, seed=8), "monastery")
    ivory = k.mat("mon_ivory", (0.92, 0.86, 0.74), rough=0.7)
    roof = k.mat("mon_roof", (0.55, 0.10, 0.06), rough=0.6)
    gold = k.mat("mon_gold", (0.85, 0.6, 0.2), rough=0.35, metal=1.0)
    zt = 7.5
    for i, (dx, dy, w, d, h) in enumerate([(0, 0, 10, 7, 7), (-7, 2, 6, 5, 4.5), (6.5, -1, 5, 5, 5.5), (1, 5, 7, 4, 9)]):
        x, y = 66 + dx, 148 + dy
        k.tag(k.box(f"mon_wall{i}", (w, d, h), (x, y, zt + h / 2), ivory), "monastery")
        k.tag(k.box(f"mon_band{i}", (w + 0.2, d + 0.2, 0.7), (x, y, zt + h - 0.35), roof), "monastery")
        k.tag(k.cyl(f"mon_roof{i}", max(w, d) * 0.62, 1.6, (x, y, zt + h), gold, seg=4, r2=0.2,
                    rot=(0, 0, 45)), "monastery")
    k.tag(k.spire((67, 153, zt + 9), h=6.0, r=1.6, m=gold, tiers=5, name="mon_spire"), "monastery")

    # low golden-hour sun raking from screen left; cool sky fill from above-right
    k.sun(azimuth=sun_az, elevation=sun_el, color=(1.0, 0.58, 0.24), strength=5.5, angle=1.5)
    k.sun(azimuth=40, elevation=50, color=(0.45, 0.58, 0.95), strength=0.5, angle=10)

    k.camera((-6.0, -1.8, 2.7), (8.0, 60.0, -5.0), lens=28)
    k.post(mist=(80, 480, (1.0, 0.72, 0.45), 0.25), bloom=0.3, bloom_threshold=0.95, kuwahara=4, contrast=8,
           saturation=1.1, vignette=0.2)
