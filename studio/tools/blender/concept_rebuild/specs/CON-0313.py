"""CON-0313 Matsya-Yantra Swayamvara eyeline study: slight low-angle medium close-up (chest-to-crown) looking up at
poised Karna locking his upward gaze on the overhead target, wearing heavy layered gold-coil necklaces and a
pale-gold sunburst crown inside a terracotta-saffron palace pavilion."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Swayamvara Eyeline: Low-Angle Upward Gaze & Gold Jewelry Study"
TARGET_CELL = None
# karna min 0.15: the separately tagged necklaces and crown sit on top of him (karna + jewelry cover ~0.31)
CHECKLIST = [
    dict(item="Poised Karna chest-to-crown close-up gazing intently upward", src="original_shot_description / story_purpose", tags=["karna"], min=0.15, where="center"),
    dict(item="Heavy layered gold-coil necklaces and pale-gold sunburst crown", src="lighting_plan", tags=["jewelry"], min=0.025),
    dict(item="Terracotta-saffron palace pavilion arches in daylight behind", src="lighting_plan", tags=["pavilion"], min=0.22),
    dict(item="Slight low-angle upward eyeline framing", src="camera_plan", cam=dict(lens_min=45, pitch_min=6)),
    dict(item="Warm golden-daylight palace pavilion lighting on antique gold jewelry, terracotta arches, and bronze skin", src="lighting_plan", visual=True),
]
VISUAL = {4: "partial: warm golden light on pale-gold crown rays, coil necklaces and bronze skin against terracotta pillars; the gold armour reads pale mint-gold and the gaze is only slightly lifted, not locked upward"}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=24, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.24, 0.45, 0.72), horizon=(0.82, 0.74, 0.62), ground=(0.4, 0.25, 0.16), strength=1.35)
    k.sun(azimuth=42, elevation=38, color=(1.0, 0.9, 0.72), strength=3.6, angle=6)
    # terracotta-saffron palace pavilion arches behind
    terr_m = k.mat_noise("terracotta_pav", (0.48, 0.22, 0.12), (0.68, 0.36, 0.18), scale=1.5, rough=0.65, bump=0.3)
    ivory_m = k.mat("pav_ivory", (0.86, 0.8, 0.7), rough=0.4)
    pav = [
        k.plane("pav_floor", 24, 24, (0, 4, 0), ivory_m),
        k.box("pav_wall", (16.0, 0.6, 8.0), (0, 6.2, 4.0), terr_m),
        k.pillar((-1.6, 4.2, 0), h=4.8, r=0.32, m=terr_m, bands=4, name="pv_pil_l"),
        k.pillar((1.6, 4.2, 0), h=4.8, r=0.32, m=terr_m, bands=4, name="pv_pil_r"),
        k.arch((-1.6, 4.2, 5.2), (1.6, 4.2, 5.2), 1.35, 0.4, terr_m, name="pv_arch", pointed=1.0),
    ]
    for o in pav:
        k.tag(o, "pavilion")
    # Karna tilted slightly upward (arms_raised tilts head up -14 deg!)
    h = k.hero("karna", (0.0, 0.0, 0.0), -8, "arms_raised", scale=1.0, tag_name="karna")
    face = a4.head_point(h, 0.5)
    crown_pt = a4.head_point(h, 0.92)
    # heavy layered gold-coil necklaces & pale-gold sunburst crown
    gold_m = k.mat_noise("pale_gold_coil", (0.78, 0.6, 0.22), (1.0, 0.85, 0.42), scale=14.0, rough=0.18, metal=0.95, bump=0.25)
    jew = [
        k.torus("coil_neck_1", 0.15, 0.024, (0.0, -0.02, face.z - 0.24), gold_m, rot=(68, 0, -8), seg=32, minor=8),
        k.torus("coil_neck_2", 0.19, 0.022, (0.0, -0.04, face.z - 0.3), gold_m, rot=(66, 0, -8), seg=32, minor=8),
        k.torus("coil_neck_3", 0.23, 0.02, (0.0, -0.05, face.z - 0.36), gold_m, rot=(64, 0, -8), seg=32, minor=8),
        k.torus("sun_crown_band", 0.115, 0.022, (crown_pt.x, crown_pt.y, crown_pt.z - 0.04), gold_m, rot=(-10, 0, 0), seg=32, minor=8),
    ]
    # pale-gold sunburst rays fanning up behind the crown (a flat disc read as a giant pale plate)
    for i in range(11):
        a = math.radians(-75 + 15 * i)
        jew.append(k.cyl(f"sun_ray{i}", 0.018, 0.13, (crown_pt.x + math.sin(a) * 0.07, crown_pt.y + 0.03,
                                                      crown_pt.z - 0.02 + math.cos(a) * 0.05),
                         gold_m, seg=8, r2=0.002, rot=(0, math.degrees(a), 0)))
    for o in jew:
        k.tag(o, "jewelry")
    k.light("AREA", (-1.1, -1.4, face.z + 0.25), color=(1.0, 0.88, 0.68), energy=120, size=1.2, target=face)
    k.light("AREA", (1.2, -1.1, face.z + 0.15), color=(0.95, 0.82, 0.62), energy=75, size=1.4, target=face)
    k.camera((0.11, -1.2, face.z - 0.33), (0.0, 0.0, face.z - 0.04), lens=55, dof_target=face, fstop=3.2)
    k.post(mist=(6, 32, (0.86, 0.72, 0.56), 0.25), bloom=0.35, bloom_threshold=1.2, vignette=0.28, contrast=8, saturation=1.08)
