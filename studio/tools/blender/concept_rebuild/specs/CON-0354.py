"""CON-0354 Kakatiya/Hastinapura stone temple mandapa & sanctum: sunlit weathered sandstone entrance colonnade under
cerulean sky leading past a sculpted stone Nandi into a dim garbhagriha sanctum lit by a warm hanging brass lamp
on a garlanded Shiva Lingam and vivid crimson mandapa uplighting."""
import math

TITLE = "Carved sandstone mandapa, Nandi, hanging brass lamp & crimson sanctum uplight"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sunlit carved sandstone mandapa pillars and stepped lotus ceiling coffers", src="description / required_assets", tags=["mandapa"], min=0.25),
    dict(item="Sculpted stone Nandi bull on pedestal facing the sanctum", src="description", tags=["nandi"], min=0.025),
    dict(item="Dim garbhagriha sanctum walls flooded with vivid crimson mandapa uplight", src="lighting / palette", tags=["sanctum"], min=0.08),
    dict(item="Garlanded Shiva Lingam in the inner sanctum", src="description", tags=["lingam"], min=0.015, where="center"),
    dict(item="Warm hanging brass oil lamp illuminating the Lingam", src="lighting / description", tags=["brass_lamp"], min=0.004),
    dict(item="Eye-level temple corridor walk framing", src="camera", cam=dict(z_min=1.0, z_max=2.2, pitch_min=-5, pitch_max=8)),
    dict(item="Crisp sunlit sandstone exterior contrasting with dark sanctum, warm brass spotlight, and crimson uplight", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.14, 0.44, 0.85), horizon=(0.64, 0.80, 0.92), ground=(0.24, 0.20, 0.14), strength=1.0)
    k.sun(azimuth=-50, elevation=48, color=(1.0, 0.94, 0.82), strength=4.2)

    sand = k.mat_noise("kakatiya_sand", (0.42, 0.35, 0.25), (0.58, 0.49, 0.36), scale=2.0, rough=0.85, bump=0.55)
    dark_granite = k.mat_noise("garbha_granite", (0.10, 0.09, 0.09), (0.18, 0.16, 0.15), scale=2.5, rough=0.65, bump=0.4)
    moss_sand = k.mat_noise("moss_plinth", (0.20, 0.28, 0.14), (0.42, 0.38, 0.24), scale=2.2, rough=0.85, bump=0.5)
    brass_m = k.mat("hanging_brass", (0.88, 0.65, 0.18), rough=0.22, metal=0.92)
    marigold = k.mat("lingam_garland", (0.96, 0.56, 0.06), rough=0.55)

    # Outer courtyard & sunlit carved sandstone mandapa colonnade
    k.ground(160, c1=(0.35, 0.29, 0.20), c2=(0.50, 0.42, 0.30), scale=1.2)
    floor = k.box("mandapa_floor", (12.0, 26.0, 0.4), (0.0, 7.0, 0.2), sand)
    k.tag(floor, "mandapa")
    for i in range(4):
        y = -2.0 + i * 3.4
        for sx in (-1, 1):
            p = k.pillar((sx * 3.4, y, 0.4), h=4.6, r=0.38, m=sand, bands=6, name=f"mp{sx}_{i}")
            plinth = k.box(f"plinth{sx}_{i}", (1.2, 3.4, 0.8), (sx * 4.4, y, 0.8), moss_sand)
            k.tag(p, "mandapa")
            k.tag(plinth, "mandapa")
        beam = k.box(f"cbeam{i}", (8.6, 0.55, 0.45), (0.0, y, 5.5), sand)
        k.tag(beam, "mandapa")
    # Stepped lotus ceiling coffer over the mandapa
    for ci in range(3):
        sz = 6.2 - ci * 1.4
        cof = k.box(f"coffer{ci}", (sz, sz, 0.25), (0.0, 3.5, 5.75 + ci * 0.22), sand, rot=(0, 0, ci * 45))
        k.tag(cof, "mandapa")

    # Inner dark garbhagriha sanctum enclosure (y = 9.0 .. 17.5)
    s_walls = [
        k.box("s_wall_l", (1.2, 9.5, 6.0), (-3.8, 13.5, 3.0), dark_granite),
        k.box("s_wall_r", (1.2, 9.5, 6.0), (3.8, 13.5, 3.0), dark_granite),
        k.box("s_wall_back", (8.8, 1.0, 6.0), (0.0, 17.8, 3.0), dark_granite),
        k.box("s_roof", (8.8, 9.5, 0.8), (0.0, 13.5, 5.9), dark_granite),
        k.box("s_door_l", (1.8, 0.9, 5.2), (-2.3, 9.2, 2.6), dark_granite),
        k.box("s_door_r", (1.8, 0.9, 5.2), (2.3, 9.2, 2.6), dark_granite),
        k.box("s_lintel", (6.4, 1.0, 1.4), (0.0, 9.2, 5.1), dark_granite),
    ]
    for o in s_walls:
        k.tag(o, "sanctum")

    # Sculpted stone Nandi facing the Lingam (y = 5.2)
    ny = 5.2
    nandi = k.join([
        k.box("n_ped", (1.3, 1.8, 0.55), (0.0, ny, 0.68), sand),
        k.sphere("n_body", 0.52, (0.0, ny, 1.25), dark_granite, seg=14, scale=(0.85, 1.45, 0.85)),
        k.sphere("n_hump", 0.30, (0.0, ny + 0.35, 1.62), dark_granite, seg=12),
        k.sphere("n_head", 0.26, (0.0, ny + 0.72, 1.52), dark_granite, seg=12, scale=(0.8, 1.2, 0.9)),
        k.cyl("n_horn_l", 0.04, 0.32, (-0.16, ny + 0.72, 1.68), dark_granite, seg=8, r2=0.01, rot=(25, -25, 0)),
        k.cyl("n_horn_r", 0.04, 0.32, (0.16, ny + 0.72, 1.68), dark_granite, seg=8, r2=0.01, rot=(25, 25, 0)),
    ], "nandi")
    k.tag(nandi, "nandi")

    # Garlanded Shiva Lingam in center of garbhagriha (y = 14.5)
    ly = 14.5
    lingam = k.join([
        k.cyl("yoni_base", 0.95, 0.45, (0.0, ly, 0.42), dark_granite, seg=24),
        k.cyl("linga_shaft", 0.34, 0.95, (0.0, ly, 0.85), dark_granite, seg=24),
        k.sphere("linga_top", 0.34, (0.0, ly, 1.80), dark_granite, seg=20),
        k.torus("garland", 0.38, 0.08, (0.0, ly, 1.45), marigold, seg=28, minor=8),
    ], "shiva_lingam")
    k.tag(lingam, "lingam")

    # Hanging brass lamp over the Lingam + warm spot & vivid crimson mandapa uplights
    lamp = k.join([
        k.cyl("lamp_chain", 0.02, 2.2, (0.0, ly - 0.6, 3.1), brass_m, seg=8),
        k.cyl("lamp_bowl", 0.24, 0.14, (0.0, ly - 0.6, 2.95), brass_m, seg=16, r2=0.10),
        k.sphere("lamp_glow", 0.08, (0.0, ly - 0.6, 3.12), k.emission("brass_fl", (1.0, 0.72, 0.22), 14.0), seg=10),
    ], "brass_lamp")
    k.tag(lamp, "brass_lamp")

    k.light("SPOT", (0.0, ly - 0.6, 2.85), (1.0, 0.72, 0.25), 900, 0.25, target=(0.0, ly, 1.2), spot=52.0)
    k.light("POINT", (-2.2, 11.5, 0.8), (1.0, 0.06, 0.12), 450, 0.5)
    k.light("POINT", (2.2, 11.5, 0.8), (1.0, 0.06, 0.12), 450, 0.5)

    k.camera((-0.4, -6.2, 1.5), (0.0, 12.0, 1.8), lens=28)
    k.post(mist=(12, 48, (0.28, 0.22, 0.20), 0.22), bloom=0.45, contrast=8, saturation=1.1, vignette=0.22)
