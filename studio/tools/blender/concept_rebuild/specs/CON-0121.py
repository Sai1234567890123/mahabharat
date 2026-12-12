"""CON-0121 Pacing & structural transition from Dyuta Sabha (dice game) to Kurukshetra. Photoreal AI epic cinema
look (MotionCraft Films widescreen): Hastinapur sandstone palace domes & colonnade with royal lotus dais transitioning
into fiery Kurukshetra war banners, army phalanx, and golden-hour / bonfire chiaroscuro with Krishna."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hastinapur Court to Kurukshetra Escalation Montage"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna in sapphire skin and golden pitambara before the court dais", src="style palette", tags=["krishna"], min=0.03),
    dict(item="Royal carved lotus dais in court foreground", src="old_frame / story_purpose", tags=["dais"], min=0.04),
    dict(item="Hastinapur sandstone palace domes, spires, and colonnade", src="original_shot_description / lighting_plan", tags=["palace"], min=0.15),
    dict(item="Crimson battle banners and distant war phalanx", src="style palette / shot_scale", tags=["army"], min=0.015),
    dict(item="Bonfire / torch embers and battle smoke haze", src="lighting / vfx_elements", tags=["fire"], min=0.005),
    dict(item="Widescreen epic slight low heroic angle", src="camera_angle", cam=dict(lens_max=40, z_max=1.8)),
    dict(item="Warm palace torch & golden sunset contrast against charcoal shadows and crimson banners", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.06, 0.08, 0.16), horizon=(0.86, 0.48, 0.18), ground=(0.14, 0.09, 0.06), strength=1.05,
                sun_dir=(0.25, 1.0, 0.12), sun_color=(1.0, 0.62, 0.22), sun_glow=2.6, glow_size=0.18)
    k.sun(azimuth=160, elevation=12, color=(1.0, 0.68, 0.28), strength=4.5, angle=3.0)

    k.ground(size=350, c1=(0.28, 0.2, 0.12), c2=(0.42, 0.3, 0.18), scale=0.45, rough=0.82, bump=0.3)

    # Hastinapur sandstone palace colonnade & domes behind
    sand = k.mat_noise("palace_sandstone", (0.52, 0.36, 0.2), (0.68, 0.48, 0.28), scale=0.45, rough=0.72, bump=0.4)
    gold_dome = k.mat("brass_dome", (0.85, 0.6, 0.18), rough=0.28, metal=0.9)
    PL = [
        k.box("palace_plinth", (28.0, 14.0, 1.2), (0.0, 12.0, 0.6), sand),
        k.box("palace_roof", (24.0, 10.0, 1.2), (0.0, 12.5, 8.2), sand),
        k.box("palace_wall", (22.0, 1.0, 7.5), (0.0, 15.5, 4.5), sand),
        k.sphere("dome_center", 3.6, (0.0, 13.0, 9.2), gold_dome, seg=24, scale=(1.1, 1.1, 0.72)),
        k.sphere("dome_l", 2.0, (-6.8, 12.5, 8.8), gold_dome, seg=18, scale=(1.0, 1.0, 0.7)),
        k.sphere("dome_r", 2.0, (6.8, 12.5, 8.8), gold_dome, seg=18, scale=(1.0, 1.0, 0.7)),
        k.spire((-11.5, 11.0, 0.0), h=13.0, r=2.2, m=sand, tiers=7, name="towerL"),
        k.spire((11.5, 11.0, 0.0), h=13.0, r=2.2, m=sand, tiers=7, name="towerR"),
    ]
    for px in (-9.0, -6.0, -3.0, 3.0, 6.0, 9.0):
        PL.append(k.pillar((px, 8.0, 1.2), h=6.2, r=0.42, m=sand, bands=5, name=f"pcol_{px}"))
    for o in PL:
        k.tag(o, "palace")

    # Carved royal lotus dais in foreground courtyard (matching old_frame centerpiece)
    dais_m = k.mat("lotus_brass", (0.68, 0.5, 0.22), rough=0.38, metal=0.65)
    DA = [k.cyl("dais_base", 2.6, 0.75, (0.0, 2.2, 0.0), dais_m, seg=32)]
    for i in range(18):
        a = 2 * math.pi * i / 18
        DA.append(k.sphere(f"petal{i}", 0.42, (math.cos(a) * 2.55, 2.2 + math.sin(a) * 2.55, 0.55), dais_m, seg=10,
                           scale=(0.85, 0.45, 1.35)))
    dj = k.join(DA, "dais")
    k.tag(dj, "dais")

    # Krishna standing before the royal dais
    k.hero("krishna", (-0.3, -1.1, 0.0), face=14, pose_name="arms_raised", scale=1.0, tag_name="krishna")

    # Escalating Kurukshetra war banners & flanking army phalanx
    crim = k.mat("crimson_banner", (0.68, 0.05, 0.06), rough=0.7)
    AR = k.soldier_line(-14, -4, 6.5, 10, kind="krk_kaurava_soldier", m=k.silhouette_mat((0.06, 0.04, 0.03)), seed=1)
    AR += k.soldier_line(4, 14, 6.5, 10, kind="krk_pandava_archer", m=k.silhouette_mat((0.06, 0.04, 0.03)), seed=2)
    for bx in (-5.2, 5.2):
        AR.append(k.cyl(f"bpole_{bx}", 0.06, 5.5, (bx, 4.5, 0.0), dais_m, seg=8))
        AR.append(k.ribbon(f"bflag_{bx}", [(bx, 4.4, 5.2), (bx, 4.3, 3.6), (bx, 4.4, 2.2)], [0.55, 0.48, 0.18], crim, up=(0, 1, 0)))
    for o in AR:
        k.tag(o, "army")

    # Torch/bonfire flames & drifting embers
    fl1 = A.flame_ribbon([(-2.8, 1.5, 0.2), (-2.75, 1.5, 0.8), (-2.85, 1.5, 1.4)], 0.45, name="brazierL", up=(0, 1, 0))
    fl2 = A.flame_ribbon([(2.8, 1.5, 0.2), (2.85, 1.5, 0.8), (2.75, 1.5, 1.4)], 0.45, name="brazierR", up=(0, 1, 0))
    emb = A.embers((0.0, 1.5, 1.2), (4.5, 3.0, 1.4), n=140, color=(1.0, 0.5, 0.12), strength=20, seed=121, streak=0.14)
    for o in fl1 + fl2 + [emb]:
        k.tag(o, "fire")

    k.light("POINT", (-2.8, 1.3, 1.2), color=(1.0, 0.48, 0.1), energy=420, size=0.3)
    k.light("POINT", (2.8, 1.3, 1.2), color=(1.0, 0.48, 0.1), energy=420, size=0.3)
    k.light("AREA", (0.8, -4.5, 2.2), color=(1.0, 0.82, 0.55), energy=140, size=2.5, target=(-0.3, -1.1, 1.3))

    k.camera((0.0, -5.8, 1.35), (0.0, 4.0, 2.2), lens=32)
    k.post(mist=(14, 90, (0.62, 0.4, 0.24), 0.35), bloom=0.65, contrast=10, saturation=1.1, vignette=0.25)
