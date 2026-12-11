"""CON-0118 Ganga/Matsya River Deity Lookdev: Hand-drawn 2D painterly South Asian mythic animation framing.
Radiant river deity (built from sculpted primitives since no female rig exists) rising from a giant glowing lotus
over bioluminescent cyan night waters under a magenta-gold watercolor dusk sky with swirling 2D energy curls."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Bioluminescent River Deity and Mythic Night Waters Lookdev"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Heroic river deity figure with crown and flowing drapes above the water", src="original_shot_description / story_purpose", tags=["deity"], min=0.05, where="center"),
    dict(item="Glowing cyan spirit aura, energy curls, and cyan orb", src="lighting_plan / vfx_elements", tags=["aura"], min=0.025),
    dict(item="Lotus blossoms and glowing lotus pedestal on water", src="palette", tags=["lotus"], min=0.025),
    dict(item="Bioluminescent cyan-lit dark indigo river surface", src="lighting_plan / required_assets", tags=["river"], min=0.12, where="lower_third"),
    dict(item="Distant South Asian shoreline temple/palm silhouettes", src="style atmosphere", tags=["shore"], min=0.01),
    dict(item="Low-angle heroic deity framing over river horizon", src="camera_angle", cam=dict(lens_min=28, z_max=1.3, pitch_min=2)),
    dict(item="Bioluminescent cyan-blue glow against deep indigo shadows and magenta-gold dusk sky", src="lighting / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render (deity built from sculpted primitives; no female rig exists)",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="painterly", exposure=0.05)
    k.world_sky(zenith=(0.025, 0.035, 0.16), horizon=(0.56, 0.18, 0.42), ground=(0.015, 0.03, 0.1), strength=1.1,
                sun_dir=(0.0, 1.0, 0.06), sun_color=(1.0, 0.45, 0.55), sun_glow=2.2, glow_size=0.22, stars=0.45)
    k.sun(azimuth=180, elevation=8, color=(1.0, 0.48, 0.65), strength=3.5, angle=4.0)

    # Bioluminescent night river surface
    water_m = k.mat_noise("night_river", (0.015, 0.04, 0.14), (0.04, 0.14, 0.3), scale=0.8, rough=0.1, bump=0.22)
    rv = k.plane("river_plane", 300, 300, (0, 20, 0), water_m)
    bio_em = k.emission("bio_ripples", (0.12, 0.92, 1.0), 8.0)
    RV = [rv]
    for r in (1.6, 2.6, 3.8):
        t = k.torus(f"rip{r}", r, 0.03, (0, 0.5, 0.03), bio_em, seg=64, minor=4)
        t.visible_shadow = False
        RV.append(t)
    for o in RV:
        k.tag(o, "river")

    # Giant lotus pedestal & floating foreground lotus blossoms
    lotus_pink = k.mat("lotus_pink", (0.92, 0.34, 0.64), rough=0.4, emit=(0.85, 0.25, 0.55), emit_strength=1.2)
    lotus_gold = k.mat("lotus_gold", (1.0, 0.78, 0.25), rough=0.3, metal=0.6)
    LT = []
    for i in range(10):
        a = 2 * math.pi * i / 10
        LT.append(k.sphere(f"ped_petal{i}", 0.45, (math.cos(a) * 0.62, 0.5 + math.sin(a) * 0.62, 0.18), lotus_pink,
                           seg=12, scale=(1.1, 0.45, 0.55)))
        LT[-1].rotation_euler = (math.radians(22), 0, a + math.pi / 2)
    LT.append(k.cyl("ped_core", 0.52, 0.22, (0, 0.5, 0.05), lotus_gold, seg=24))
    for lx, ly, sc in [(-1.8, -1.6, 0.5), (1.7, -1.4, 0.45), (-2.6, -0.4, 0.4), (2.5, -0.6, 0.42)]:
        for j in range(6):
            a = 2 * math.pi * j / 6
            LT.append(k.sphere(f"fl_lot_{lx}_{j}", 0.22 * sc, (lx + math.cos(a) * 0.28 * sc, ly + math.sin(a) * 0.28 * sc, 0.08),
                               lotus_pink, seg=8, scale=(1.1, 0.5, 0.5)))
    lj = k.join(LT, "lotus")
    k.tag(lj, "lotus")

    # River Deity (Ganga/Matsya mythic silhouette) sculpted from smooth primitives
    skin = k.mat("deity_cyan", (0.42, 0.85, 0.96), rough=0.32, emit=(0.15, 0.7, 0.9), emit_strength=0.9)
    silk = k.mat("deity_indigo", (0.08, 0.14, 0.46), rough=0.45, emit=(0.06, 0.18, 0.55), emit_strength=0.5)
    gold = k.mat("deity_gold", (1.0, 0.76, 0.22), rough=0.22, metal=0.9)
    D = [
        k.cyl("skirt", 0.36, 0.95, (0, 0.5, 0.25), silk, seg=24, r2=0.16),
        k.cyl("waist", 0.14, 0.34, (0, 0.5, 1.15), skin, seg=20, r2=0.18),
        k.sphere("chest", 0.19, (0, 0.48, 1.48), skin, seg=20, scale=(1.05, 0.78, 1.05)),
        k.sphere("head", 0.125, (0, 0.46, 1.82), skin, seg=20, scale=(0.95, 1.0, 1.12)),
        k.cyl("crown1", 0.11, 0.22, (0, 0.46, 1.92), gold, seg=18, r2=0.05),
        k.sphere("crown_top", 0.035, (0, 0.46, 2.17), gold, seg=12),
        # Graceful raised arms holding glowing cyan orb
        k.cyl("arm_l", 0.045, 0.42, (-0.22, 0.45, 1.56), skin, seg=12, r2=0.036, rot=(-35, -35, 0)),
        k.cyl("arm_r", 0.045, 0.42, (0.22, 0.45, 1.56), skin, seg=12, r2=0.036, rot=(-35, 35, 0)),
        k.ribbon("drape_l", [(-0.24, 0.45, 1.55), (-0.7, 0.55, 1.25), (-1.1, 0.75, 0.65), (-0.95, 0.9, 0.2)],
                 [0.14, 0.22, 0.18, 0.06], silk, up=(0, 1, 0)),
        k.ribbon("drape_r", [(0.24, 0.45, 1.55), (0.7, 0.55, 1.25), (1.1, 0.75, 0.65), (0.95, 0.9, 0.2)],
                 [0.14, 0.22, 0.18, 0.06], silk, up=(0, 1, 0)),
    ]
    dj = k.join(D, "deity")
    k.tag(dj, "deity")

    # Bioluminescent cyan halo, glowing orb, and 2D swirling energy curls
    cam = (0.0, -4.5, 0.95)
    orb_em = k.emission("cyan_orb", (0.45, 0.98, 1.0), 22.0)
    curl_cyan = k.glow_falloff("curl_cyan", (0.15, 0.92, 1.0), 10.0, 0.9)
    curl_pink = k.glow_falloff("curl_pink", (1.0, 0.38, 0.78), 8.0, 1.0)
    AU = [
        k.sphere("divine_orb", 0.14, (0.0, 0.18, 1.62), orb_em, seg=18),
        k.halo((0.0, 0.65, 1.82), 0.75, color=(0.15, 0.9, 1.0), strength=12, face_to=cam, rings=2, rays=12, name="deity_halo"),
    ]
    for sgn in (-1, 1):
        pts = [(sgn * (0.4 + 0.5 * math.sin(t * 2.5)), 0.4 + 0.2 * math.cos(t), 0.35 + t * 0.42) for t in [i * 0.45 for i in range(9)]]
        AU.append(k.ribbon(f"curl_c{sgn}", pts, [0.06 * math.sin(math.pi * j / 8) + 0.015 for j in range(9)], curl_cyan, up=(0, 1, 0)))
        pts2 = [(sgn * (0.65 + 0.45 * math.cos(t * 2.0)), 0.55, 0.25 + t * 0.38) for t in [i * 0.45 for i in range(9)]]
        AU.append(k.ribbon(f"curl_p{sgn}", pts2, [0.05 * math.sin(math.pi * j / 8) + 0.01 for j in range(9)], curl_pink, up=(0, 1, 0)))
    for o in AU:
        o.visible_shadow = False
        k.tag(o, "aura")

    # Distant South Asian shoreline silhouettes (temple spire + riverside trees)
    sil = k.silhouette_mat((0.02, 0.02, 0.06))
    SH = [
        k.box("shore_bank", (80.0, 6.0, 1.8), (0, 36.0, 0.8), sil),
        k.spire((-10.0, 35.0, 1.5), h=11.0, r=2.2, m=sil, tiers=6, name="shore_temple"),
        k.spire((11.5, 36.0, 1.5), h=9.0, r=1.8, m=sil, tiers=5, name="shore_templeR"),
    ]
    _, can1 = k.tree((-17.0, 34.0, 1.4), h=9.0, trunk_r=0.5, canopy_r=4.0, bark=sil, leaf=sil, seed=1, name="palmL")
    _, can2 = k.tree((17.5, 34.0, 1.4), h=8.5, trunk_r=0.5, canopy_r=3.8, bark=sil, leaf=sil, seed=2, name="palmR")
    SH += [can1, can2]
    for o in SH:
        k.tag(o, "shore")

    # Bioluminescent cyan orb light + magenta-gold dusk rim
    k.light("POINT", (0.0, -0.35, 1.62), color=(0.18, 0.92, 1.0), energy=260, size=0.25)
    k.light("SPOT", (1.8, 5.5, 2.8), color=(1.0, 0.42, 0.72), energy=1400, size=0.5, target=(0, 0.5, 1.4), spot=45)

    k.camera(cam, (0.0, 0.5, 1.65), lens=35)
    k.post(mist=(14, 105, (0.06, 0.14, 0.3), 0.38), bloom=0.8, kuwahara=5, saturation=1.2, contrast=10, vignette=0.25)
