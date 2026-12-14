"""CON-0306 Karna's birth prologue: high-angle top-down storybook painting looking straight down at a drifting woven
wicker basket cradling newborn Karna whose golden chest-plate Kavacha glows warmly above Kunti's tearful submerged
face reflection in deep nocturnal teal-blue Ganges river ripples."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Ganges Prologue: Wicker Basket & Glowing Kavacha Over River Reflection"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Woven brown wicker basket drifting on the dark river surface", src="original_shot_description / lighting_plan", tags=["basket"], min=0.06),
    dict(item="Newborn infant in crisp white swaddling with glowing golden Kavacha chest-plate", src="lighting_plan", tags=["kavacha"], min=0.006),
    dict(item="Submerged face reflection visible beneath the dark river ripples", src="original_shot_description / story_purpose", tags=["reflection"], min=0.03),
    dict(item="Deep nocturnal teal-blue Ganges water ripples filling the frame", src="lighting_plan", tags=["water"], min=0.45),
    dict(item="High-angle top-down overhead perspective", src="camera_plan", cam=dict(z_min=2.5, pitch_max=-65)),
    dict(item="Radiant solar yellow-gold Kavacha glow against cool nocturnal teal-blue water ripples and woven brown wicker", src="lighting_plan", visual=True),
]
VISUAL = {
    5: "pass: gold Kavacha and kundala glow on the white-swaddled infant in a brown woven basket over cool teal-blue moonlit river ripples, with Kunti's tearful closed-eye face drawn as a pale reflection and her hair drifting downstream; minor: lotus pads carry black ink rims and the reflection's skin tone merges into the moon glint",
}


def _ellipse(cx, cy, rx, ry, a0, a1, n, wob=0.0, seed=0):
    import random
    rnd = random.Random(seed)
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        out.append((cx + rx * math.cos(a) + rnd.uniform(-wob, wob), cy + ry * math.sin(a) + rnd.uniform(-wob, wob)))
    return out


def build(k):
    import random
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.025, 0.06), horizon=(0.02, 0.06, 0.12), ground=(0.01, 0.03, 0.05), strength=0.8)
    k.sun(azimuth=35, elevation=84, color=(0.5, 0.72, 1.0), strength=3.0, angle=10)
    # deep nocturnal teal-blue Ganges water
    water_m = k.mat_noise("ganges_night", (0.015, 0.09, 0.13), (0.04, 0.2, 0.26), scale=2.2, rough=0.35, bump=0.25)
    k.tag(k.plane("ganges_water", 30, 30, (0, 0, 0.0), water_m), "water")
    rip_m = k.emission("ripple_line", (0.2, 0.5, 0.6), 0.5)
    rnd = random.Random(306)
    # Kunti's tearful face reflection: moonlit line drawing on the dark water, hair spreading in the current
    face_m = k.emission("kunti_reflection", (0.55, 0.72, 0.95), 0.8)
    hair_m = k.emission("kunti_hair_refl", (0.08, 0.16, 0.3), 1.0)
    fx, fy, z = 0.55, 0.15, 0.006

    def stroke(name, pts2, w, m):
        return k.ribbon(name, [(x, y, z) for x, y in pts2], [w] * len(pts2), m)

    # cheek and jaw contour only (hair covers the brow), closed tearful lids with lashes
    rf = [stroke("refl_jaw", _ellipse(fx, fy - 0.02, 0.405, 0.585, 200, 340, 40), 0.024, face_m)]
    rf.append(k.sphere("refl_skin", 0.5, (fx, fy - 0.02, -0.008), k.emission("refl_skin_m", (0.16, 0.3, 0.48), 0.55), seg=32, scale=(0.82, 1.18, 0.02)))
    rf.append(stroke("refl_brow_l", _ellipse(fx - 0.17, fy + 0.1, 0.13, 0.04, 25, 165, 12), 0.016, face_m))
    rf.append(stroke("refl_brow_r", _ellipse(fx + 0.17, fy + 0.1, 0.13, 0.04, 15, 155, 12), 0.016, face_m))
    for sx in (-1, 1):
        cx = fx + sx * 0.16
        rf.append(stroke(f"refl_lid{sx}", _ellipse(cx, fy + 0.03, 0.1, 0.035, 200, 340, 12), 0.018, face_m))
        for j in range(4):
            a = math.radians(215 + j * 32)
            p0 = (cx + 0.1 * math.cos(a), fy + 0.03 + 0.035 * math.sin(a))
            rf.append(stroke(f"refl_lash{sx}_{j}", [p0, (p0[0] + 0.01 * math.cos(a), p0[1] - 0.04)], 0.008, face_m))
    rf.append(stroke("refl_nose", [(fx - 0.01, fy - 0.02), (fx - 0.03, fy - 0.16), (fx + 0.03, fy - 0.19)], 0.014, face_m))
    rf.append(stroke("refl_lip_top", _ellipse(fx, fy - 0.29, 0.1, 0.03, 200, 340, 12), 0.016, face_m))
    rf.append(stroke("refl_lip_bot", _ellipse(fx, fy - 0.33, 0.06, 0.02, 200, 340, 8), 0.012, face_m))
    rf.append(stroke("refl_tear", [(fx + 0.2, fy - 0.03), (fx + 0.215, fy - 0.12), (fx + 0.205, fy - 0.19)], 0.016, face_m))
    rf.append(k.sphere("refl_bindi", 0.02, (fx, fy + 0.2, z), k.emission("bindi", (0.9, 0.12, 0.08), 1.2), seg=10, scale=(1, 1, 0.2)))
    # long hair: parted over the brow, then drifting downstream (+X) in loose waves
    for i in range(22):
        side = -1 if i < 11 else 1
        u = (i % 11) / 10
        a = math.radians(90 + side * (8 + 95 * u))
        pts = []
        for j in range(12):
            t = j / 11
            rr = 0.5 + 0.18 * t + rnd.uniform(-0.01, 0.01)
            x = fx + rr * math.cos(a) * 0.95 + (1.1 * t * t) * (0.6 + 0.4 * u)
            y = fy + rr * math.sin(a) * 1.15 - 0.25 * t * t * math.sin(a) + 0.07 * math.sin(t * 6 + i * 0.7) * t
            pts.append((x, y))
        rf.append(stroke(f"refl_hair{i}", pts, 0.022, hair_m))
    for o in rf:
        o.visible_shadow = False
        k.tag(o, "reflection")
    # woven brown wicker basket drifting over the reflection's cheek
    wicker_m = k.mat_noise("woven_wicker", (0.2, 0.1, 0.035), (0.5, 0.3, 0.1), scale=26.0, rough=0.8, bump=0.8)
    rim_m = k.mat_noise("wicker_rim", (0.3, 0.16, 0.05), (0.55, 0.33, 0.12), scale=40.0, rough=0.8, bump=0.8)
    bx, by = -0.45, -0.35
    hull = k.cyl("basket_hull", 0.3, 0.22, (bx, by, 0.0), wicker_m, seg=32, r2=0.37)
    hull.scale = (1.4, 0.95, 1.0)
    bas = [hull, k.torus("basket_rim", 0.37, 0.04, (bx, by, 0.22), rim_m, seg=48, minor=8, scale=(1.4, 0.95, 1.0))]
    for i in range(14):
        a = 2 * math.pi * i / 14
        bas.append(k.torus(f"weave_{i}", 0.05, 0.012, (bx + 0.36 * 1.4 * math.cos(a), by + 0.36 * 0.95 * math.sin(a), 0.21),
                           rim_m, seg=12, minor=4))
    for o in bas:
        k.tag(o, "basket")
    # newborn Karna in crisp white swaddling, golden Kavacha and kundala earrings
    swad_m = k.mat("white_swaddle", (0.9, 0.9, 0.86), rough=0.75)
    skin_m = k.mat("infant_skin", (0.5, 0.28, 0.16), rough=0.5)
    gold_m = k.mat("solar_kavacha", (1.0, 0.68, 0.12), rough=0.3, metal=0.9, emit=(1.0, 0.62, 0.08), emit_strength=2.0)
    lining = k.sphere("basket_lining", 0.3, (bx, by, 0.17), swad_m, seg=24, scale=(1.35, 0.9, 0.2))
    k.tag(lining, "basket")
    kav = [k.sphere("swaddle_body", 0.17, (bx + 0.08, by, 0.22), swad_m, seg=20, scale=(1.5, 0.85, 0.55)),
           k.sphere("infant_head", 0.085, (bx - 0.2, by, 0.27), skin_m, seg=16),
           k.sphere("infant_hair", 0.08, (bx - 0.225, by, 0.29), k.mat("infant_hair", (0.02, 0.015, 0.01), rough=0.6), seg=12, scale=(0.9, 1.0, 0.8)),
           k.sphere("kavacha_plate", 0.1, (bx - 0.04, by, 0.3), gold_m, seg=16, scale=(1.0, 0.9, 0.3)),
           k.torus("kundala_l", 0.022, 0.006, (bx - 0.2, by + 0.085, 0.27), gold_m, seg=16, minor=4),
           k.torus("kundala_r", 0.022, 0.006, (bx - 0.2, by - 0.085, 0.27), gold_m, seg=16, minor=4)]
    for o in kav:
        k.tag(o, "kavacha")
    # the Kavacha's warm golden glow lights the basket and the water around it
    L = k.light("POINT", (bx - 0.04, by, 0.8), color=(1.0, 0.72, 0.25), energy=10, size=0.15)
    L.visible_camera = False
    L.visible_glossy = False
    # thin drift ripples spreading from the basket
    rp = []
    for i, R in enumerate((0.62, 0.85, 1.12)):
        for j in range(3):
            a0 = rnd.uniform(0, 120) + j * 120
            rp.append(stroke(f"ripple{i}_{j}", _ellipse(bx, by, R * 1.3, R, a0, a0 + rnd.uniform(50, 85), 16), 0.012, rip_m))
    for o in rp:
        o.visible_shadow = False
        k.tag(o, "water")
    # a few dark lotus pads for scale
    pad_m = k.mat("lotus_pad", (0.05, 0.2, 0.08), rough=0.6)
    for i, (px, py, r) in enumerate([(-1.35, 0.62, 0.15), (1.45, -0.7, 0.17), (-1.25, -0.8, 0.12)]):
        pd = k.cyl(f"pad{i}", r, 0.01, (px, py, 0.0), pad_m, seg=20)
        pd.visible_shadow = False
        k.tag(pd, "water")
    k.camera((0.05, -0.4, 3.0), (0.05, 0.0, 0.0), lens=32)
    k.post(posterize=10, ink=0.5, ink_color=(0.01, 0.02, 0.04), bloom=0.45, bloom_threshold=1.0,
           vignette=0.35, contrast=8, saturation=1.15)
