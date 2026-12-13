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
    dict(item="Newborn infant in crisp white swaddling with glowing golden Kavacha chest-plate", src="lighting_plan", tags=["kavacha"], min=0.008),
    dict(item="Submerged face reflection visible beneath the dark river ripples", src="original_shot_description / story_purpose", tags=["reflection"], min=0.03),
    dict(item="Deep nocturnal teal-blue Ganges water ripples filling the frame", src="lighting_plan", tags=["water"], min=0.45),
    dict(item="High-angle top-down overhead perspective", src="camera_plan", cam=dict(z_min=2.5, pitch_max=-65)),
    dict(item="Radiant solar yellow-gold Kavacha glow against cool nocturnal teal-blue water ripples and woven brown wicker", src="lighting_plan", visual=True),
]
VISUAL = {
    5: 'fail: abstract frame of a face-on gold halo disc with spikes and blue rings on black; no readable wicker basket, Kavacha or teal river ripples',
}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=20, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.015, 0.04, 0.09), horizon=(0.04, 0.12, 0.22), ground=(0.01, 0.03, 0.06), strength=1.0)
    k.sun(azimuth=35, elevation=55, color=(0.45, 0.72, 1.0), strength=1.6, angle=15)
    # deep nocturnal teal-blue Ganges river surface with gentle concentric ripples
    water_m = k.mat_noise("ganges_night", (0.012, 0.055, 0.11), (0.03, 0.14, 0.24), scale=1.8, rough=0.12, bump=0.35)
    k.tag(k.plane("ganges_water", 30, 30, (0, 0, 0.0), water_m), "water")
    # Kunti's submerged face reflection beneath the ripples (soft glowing indigo-silver relief below z=0)
    refl_m = k.glow_falloff("kunti_reflection", (0.45, 0.72, 0.95), 2.2, 1.4)
    eye_r = k.emission("refl_eye", (0.75, 0.92, 1.0), 4.0)
    rf = [
        k.sphere("refl_face", 0.72, (0.55, 0.35, -0.04), refl_m, seg=24, scale=(0.82, 1.15, 0.06)),
        k.sphere("refl_brow", 0.55, (0.55, 0.65, -0.03), refl_m, seg=18, scale=(1.1, 0.4, 0.05)),
        k.sphere("refl_eye_l", 0.06, (0.38, 0.45, -0.02), eye_r, seg=10, scale=(1.6, 0.7, 0.2)),
        k.sphere("refl_eye_r", 0.06, (0.72, 0.45, -0.02), eye_r, seg=10, scale=(1.6, 0.7, 0.2)),
        k.torus("water_rip1", 1.15, 0.025, (-0.35, -0.1, 0.01), refl_m, seg=64, minor=6, scale=(1.2, 1.0, 0.2)),
        k.torus("water_rip2", 1.65, 0.02, (-0.35, -0.1, 0.01), refl_m, seg=64, minor=6, scale=(1.2, 1.0, 0.2)),
    ]
    for o in rf:
        o.visible_shadow = False
        k.tag(o, "reflection")
    # woven brown wicker basket drifting on the water at (-0.35, -0.1, 0.06)
    wicker_m = k.mat_noise("woven_wicker", (0.24, 0.12, 0.04), (0.46, 0.26, 0.09), scale=18.0, rough=0.78, bump=0.65)
    bx, by = -0.35, -0.1
    bas = [
        k.cyl("basket_hull", 0.52, 0.24, (bx, by, 0.02), wicker_m, seg=24, r2=0.64),
        k.torus("basket_rim", 0.64, 0.055, (bx, by, 0.26), wicker_m, seg=48, minor=8, scale=(1.25, 0.9, 1.0)),
    ]
    bas[0].scale = (1.25, 0.9, 1.0)
    for o in bas:
        k.tag(o, "basket")
    # newborn Karna in crisp white swaddling + radiant golden Kavacha chest-plate
    swad_m = k.mat("white_swaddle", (0.94, 0.94, 0.92), rough=0.7)
    skin_m = k.mat("infant_skin", (0.55, 0.3, 0.18), rough=0.45)
    kav_m = k.emission("solar_kavacha", (1.0, 0.78, 0.18), 16.0)
    kav = [
        k.sphere("swaddle_body", 0.34, (bx, by, 0.18), swad_m, seg=20, scale=(1.45, 0.72, 0.45)),
        k.sphere("infant_head", 0.14, (bx - 0.32, by, 0.28), skin_m, seg=16),
        k.sphere("kavacha_plate", 0.16, (bx + 0.04, by, 0.28), kav_m, seg=16, scale=(1.1, 0.85, 0.35)),
        k.halo((bx + 0.04, by, 0.32), 0.75, color=(1.0, 0.78, 0.2), strength=6.0, face_to=(0, 0, 4.2), rings=2, rays=10, name="kav_halo"),
    ]
    kav[-1].visible_shadow = False
    for o in kav:
        k.tag(o, "kavacha")
    k.light("POINT", (bx + 0.04, by, 0.48), color=(1.0, 0.78, 0.22), energy=220, size=0.3)
    k.camera((0.0, -0.35, 4.2), (0.0, 0.05, 0.0), lens=34)
    k.post(posterize=10, ink=0.55, ink_color=(0.015, 0.025, 0.05), bloom=0.65, bloom_threshold=1.0,
           vignette=0.35, contrast=10, saturation=1.15)
