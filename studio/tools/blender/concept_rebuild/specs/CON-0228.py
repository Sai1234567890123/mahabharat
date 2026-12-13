"""CON-0228 Golden-hour Himalayan cliff ledge: crimson-robed traveler & dog overlooking cloud sea and hilltop monastery."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Himalayan Cliff Traveler, Dog & Hilltop Monastery"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crimson-robed traveler anchored on foreground grassy cliff ledge", src="description / lighting_plan", tags=["traveler"], min=0.03, where="left"),
    dict(item="Loyal dog standing beside the traveler on the cliff", src="description", tags=["dog"], min=0.005),
    dict(item="Grassy rocky cliff ledge and fluttering prayer flags", src="description / lighting_plan", tags=["cliff"], min=0.14, where="bottom"),
    dict(item="Hilltop ivory monastery perched on right-third mountain ridge", src="camera_plan / lighting_plan", tags=["monastery"], min=0.015, where="right"),
    dict(item="Cobalt-indigo Himalayan peaks and sunlit cloud sea below", src="lighting_plan / style", tags=["valley"], min=0.25),
    dict(item="Slight high-angle cliffside POV looking outward over clouds", src="camera_plan", cam=dict(lens_max=34)),
    dict(item="Low-angle golden-hour raking sunset from screen left sculpting grass & clouds", src="lighting_plan", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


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


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="painterly", exposure=-0.1)
    k.world_sky(zenith=(0.14, 0.24, 0.52), horizon=(0.86, 0.62, 0.38), ground=(0.06, 0.08, 0.12),
                strength=0.9, sun_dir=(-0.75, 0.65, 0.15), sun_color=(1.0, 0.78, 0.42), sun_glow=1.4, glow_size=0.22)

    # Grassy rocky cliff ledge foreground + prayer flags
    grass_m = k.mat_noise("alpine_grass", (0.12, 0.16, 0.06), (0.38, 0.32, 0.10), scale=2.2, rough=0.85, bump=0.4)
    rock_m = k.mat_noise("cliff_rock", (0.10, 0.11, 0.14), (0.20, 0.20, 0.22), scale=1.2, rough=0.9, bump=0.6)
    ledge = k.box("cliff_ledge", (10.0, 6.5, 3.0), (-1.2, 0.8, -1.5), rock_m)
    k.displace(ledge, 0.3, 1.5, 4)
    top_grass = k.plane("cliff_grass", 9.6, 6.2, (-1.2, 0.8, 0.02), grass_m)
    k.tag(ledge, "cliff"); k.tag(top_grass, "cliff")
    pole = k.cyl("flag_pole", 0.03, 2.2, (-3.1, 2.2, 0.0), rock_m, seg=8)
    k.tag(pole, "cliff")
    for i, col in enumerate(((0.85, 0.15, 0.12), (0.95, 0.75, 0.15), (0.15, 0.45, 0.85))):
        fl = k.plane(f"pflag_{i}", 0.42, 0.24, (-2.6 + i * 0.48, 2.25, 1.85 - i * 0.05), k.mat(f"pf_{i}", col, 0.8), rot=(85, 5, 0))
        k.tag(fl, "cliff")

    # Crimson-robed traveler & loyal dog on left-foreground ledge
    crim_robe = k.mat("traveler_crimson", (0.58, 0.06, 0.05), rough=0.72)
    trav = k.hero("karna", (-2.0, 1.2, 0.02), face=-145, pose_name="stand", tag_name="traveler")
    cape = k.ribbon("trav_robe", [(-2.05, 1.25, 1.45), (-2.15, 1.45, 0.85), (-2.25, 1.65, 0.2)],
                    [0.32, 0.45, 0.52], crim_robe, up=(0, -1, 0))
    k.tag(cape, "traveler")
    trav.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    k.tag(_dog(k, (-1.35, 1.55, 0.02), k.mat("dog_coat", (0.24, 0.18, 0.12), rough=0.8)), "dog")

    # Vast Himalayan valley cloud sea & cobalt-indigo peaks
    peak_m = k.mat_noise("cobalt_peaks", (0.06, 0.10, 0.24), (0.16, 0.22, 0.42), scale=0.06, rough=0.88, bump=0.45)
    cloud_m = k.mat("cumulus_sun", (0.96, 0.86, 0.72), rough=0.9, emit=(0.9, 0.75, 0.55), emit_strength=0.25)
    k.tag(k.mountains((0, 95, -18), 260, 48, depth=40, m=peak_m, seed=8, peaks=9), "valley")
    k.tag(k.plane("cloud_sea", 280, 200, (0, 65, -8.5), cloud_m), "valley")

    # Distant ivory hilltop monastery on right-third ridge
    ridge_r = k.box("mon_ridge", (18, 16, 20), (14, 42, -6), peak_m)
    ivory = k.mat("monastery_ivory", (0.88, 0.84, 0.76), rough=0.65)
    mon_spire = k.spire((13.0, 40.0, 4.0), h=9.5, r=2.2, m=ivory, tiers=6, name="monastery_spire")
    mon_walls = k.city_blocks((13.0, 40.0, 4.0), (5.0, 4.0), n=12, h=(2.0, 4.2), m=ivory, seed=3)
    for o in (ridge_r, mon_spire, mon_walls):
        k.tag(o, "monastery")

    # Low-angle golden-hour raking sun from screen left
    k.sun(azimuth=-72, elevation=14, color=(1.0, 0.76, 0.38), strength=4.8, angle=3.0)
    k.light("AREA", (4.0, -2.0, 5.0), color=(0.45, 0.62, 0.92), energy=350, size=5.0, target=(-1.5, 1.2, 1.0))

    k.camera((-1.0, -3.8, 2.2), (2.0, 14.0, 1.2), lens=26)
    k.post(mist=(22, 140, (0.78, 0.68, 0.56), 0.45), bloom=0.45, bloom_threshold=0.88, kuwahara=4, ink=0.55, contrast=8, vignette=0.2)
