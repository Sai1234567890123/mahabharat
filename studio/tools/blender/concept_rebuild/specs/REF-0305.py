"""REF-0305 Royal Draupadi Swayamvara / Rajasuya Sabha assembly (9:16 vertical adaptation of REF-0305): Raja Ravi
Varma-inspired warm golden palace assembly with silk-draped royals, golden mukut crowns, white-bearded rishi,
sacred lamp, hibiscus garlands, and colonnade pillars."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Rajasuya Sabha Assembly: Silk-Draped Royals & Sage in Temple Glow"
TARGET_CELL = (1, 4)
CHECKLIST = [
    dict(item="Central royal couple/heroes in saffron-gold and vermilion silk with golden mukuts", src="start_beats / palette", tags=["royals"], min=0.14, where="center"),
    dict(item="White-bearded rishi/sage and seated court musicians flanking the assembly", src="middle_beats / end_beats", tags=["sages"], min=0.06),
    dict(item="Golden palace hall pillars, arches, and floral hibiscus garlands", src="blender_tasks / lighting", tags=["palace"], min=0.22),
    dict(item="Glowing brass sacred oil lamp in the foreground", src="vfx_elements", tags=["lamp"], min=0.004),
    dict(item="Eye-level royal assembly frieze framing", src="camera_angle", cam=dict(z_max=2.0)),
    dict(item="Warm golden temple ambient glow over saffron gold, vermilion red, emerald green, and ivory silk folds", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=20, style="painterly", exposure=0.15)
    k.world_sky(zenith=(0.24, 0.14, 0.08), horizon=(0.82, 0.56, 0.24), ground=(0.24, 0.15, 0.08), strength=1.2)
    k.sun(azimuth=35, elevation=32, color=(1.0, 0.84, 0.48), strength=3.4, angle=8)
    # ornate golden sandstone palace pavilion behind
    sand_m = k.mat_noise("sabha_sand", (0.48, 0.34, 0.18), (0.68, 0.5, 0.28), scale=1.5, rough=0.55, bump=0.3)
    gold_m = k.mat("sabha_gold", (0.95, 0.72, 0.2), rough=0.25, metal=0.92)
    hib_m = k.mat("hibiscus_red", (0.85, 0.06, 0.08), rough=0.5)
    pal = [
        k.plane("sabha_floor", 30, 30, (0, 4, 0), sand_m),
        k.box("sabha_back_wall", (16.0, 0.6, 9.0), (0, 5.2, 4.5), sand_m),
        k.pillar((-1.8, 3.6, 0), h=5.5, r=0.34, m=sand_m, bands=5, name="r_pil_l"),
        k.pillar((1.8, 3.6, 0), h=5.5, r=0.34, m=sand_m, bands=5, name="r_pil_r"),
        k.arch((-1.8, 3.6, 5.8), (1.8, 3.6, 5.8), 1.4, 0.42, gold_m, name="r_arch", pointed=1.0),
    ]
    for i in range(-5, 6):
        pal.append(k.sphere(f"garland{i}", 0.12, (i * 0.32, 3.4, 5.2 - abs(i) * 0.06), hib_m, seg=10))
    for o in pal:
        k.tag(o, "palace")
    # central royal hero + saffron/vermilion/emerald silk court figures
    k.hero("krishna", (-0.35, 0.8, 0.0), -10, "mudra", scale=1.02, tag_name="royals")
    verm_m = k.mat("vermilion_silk", (0.82, 0.08, 0.06), rough=0.45)
    em_m = k.mat("emerald_silk", (0.06, 0.48, 0.22), rough=0.45)
    ivory_m = k.mat("ivory_silk", (0.92, 0.88, 0.78), rough=0.55)
    r2 = a4.sage(k, (0.55, 0.95, 0.0), face=15, seated=False, cloth=verm_m, beard=False, look_up=0, palms=True, scale=1.0, name="queen_court")
    cr2 = k.cyl("queen_mukut", 0.1, 0.28, (0.55, 0.95, 1.72), gold_m, seg=12, r2=0.03)
    drp = a4.drape(k, 0.28, 0.82, 1.48, 1.15, 0.82, verm_m, folds=4, depth=0.05, name="queen_saree")
    for o in (r2, cr2, drp):
        k.tag(o, "royals")
    # flanking white-bearded sage & seated musician
    sg1 = a4.sage(k, (-1.15, 1.4, 0.0), face=-25, seated=True, cloth=ivory_m, beard=True, look_up=10, palms=True, scale=1.02, name="court_rishi")
    sg2 = a4.sage(k, (1.15, 1.6, 0.0), face=25, seated=True, cloth=em_m, beard=False, look_up=5, palms=False, scale=0.98, name="court_musician")
    for o in (sg1, sg2):
        k.tag(o, "sages")
    # foreground glowing sacred brass lamp
    flame_m = k.emission("sacred_flame", (1.0, 0.68, 0.16), 14.0)
    lp = [
        k.cyl("lamp_pillar", 0.08, 0.85, (0.05, -0.35, 0.0), gold_m, seg=12, r2=0.04),
        k.cyl("lamp_dish", 0.22, 0.08, (0.05, -0.35, 0.85), gold_m, seg=16, r2=0.28),
        k.sphere("lamp_wick", 0.06, (0.05, -0.35, 0.98), flame_m, seg=10, scale=(0.7, 0.7, 1.5)),
    ]
    for o in lp:
        k.tag(o, "lamp")
    k.light("POINT", (0.05, -0.35, 1.08), color=(1.0, 0.72, 0.24), energy=180, size=0.25)
    k.light("AREA", (-1.5, -2.5, 2.5), color=(1.0, 0.86, 0.58), energy=260, size=2.5, target=(0.0, 0.8, 1.4))
    k.camera((0.0, -3.5, 1.38), (0.05, 1.0, 1.45), lens=32)
    k.post(kuwahara=4, mist=(10, 45, (0.85, 0.62, 0.3), 0.28), bloom=0.45, bloom_threshold=1.1, vignette=0.25, contrast=8, saturation=1.18)
