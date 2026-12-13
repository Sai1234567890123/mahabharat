"""CON-0303 Angaraj Karna royal close-up portrait: tight crown-to-collarbone studio portrait with ornate sunburst
gold filigree crown and crimson-gold shoulder armor against a dark espresso-bronze backdrop, lit by a warm
golden-amber beauty key from camera-left."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Angaraj Karna Portrait: Sunburst Filigree Crown & Crimson-Gold Armor"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tight crown-to-collarbone close-up portrait of Karna in crimson-gold armor", src="original_shot_description / story_purpose", tags=["karna"], min=0.22, where="center"),
    dict(item="Ornate sunburst gold filigree crown atop his head", src="story_purpose / lighting_plan", tags=["crown"], min=0.03, where="upper_half"),
    dict(item="Dark espresso-bronze studio portrait backdrop", src="style palette", tags=["backdrop"], min=0.25),
    dict(item="Tight eye-level close-up portrait lens", src="camera_plan / style", cam=dict(lens_min=60)),
    dict(item="Warm golden-amber camera-left beauty key sculpting face, sunburst crown speculars, and deep crimson inlays", src="lighting_plan / style", visual=True),
]
VISUAL = {
    4: 'partial: warm amber key, crimson inlays and bright crown speculars read, but the key looks near-frontal, not clearly camera-left, and the crown top clips',
}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=24, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.025, 0.015, 0.01), horizon=(0.06, 0.035, 0.02), ground=(0.02, 0.01, 0.008), strength=0.8)
    h = k.hero("karna", (0.0, 0.0, 0.0), -12, "stand", scale=1.0, tag_name="karna")
    face = a4.head_point(h, 0.48)
    crown_pt = a4.head_point(h, 0.92)
    # dark espresso-bronze studio portrait backdrop
    bg_m = k.mat_noise("espresso_bg", (0.025, 0.015, 0.01), (0.08, 0.045, 0.025), scale=1.5, rough=0.85)
    k.tag(k.plane("portrait_backdrop", 6.0, 4.5, (0.0, 1.4, face.z), bg_m, rot=(90, 0, 0)), "backdrop")
    # ornate sunburst gold filigree crown & crimson-gold armor inlays
    gold_m = k.mat_noise("royal_filigree", (0.72, 0.48, 0.12), (1.0, 0.78, 0.24), scale=16.0, rough=0.18, metal=0.95, bump=0.3)
    crim_m = k.mat("crimson_inlay", (0.48, 0.025, 0.03), rough=0.35, metal=0.2)
    cr = [
        k.torus("crown_band", 0.115, 0.022, (crown_pt.x, crown_pt.y + 0.01, crown_pt.z - 0.05), gold_m, rot=(10, 0, 0), seg=32, minor=8),
        k.disc("sunburst_disc", 0.19, (crown_pt.x, crown_pt.y + 0.06, crown_pt.z + 0.04), gold_m, rot=(90, 0, 0), seg=24),
    ]
    for i in range(11):
        a = math.radians(-75 + i * 15)
        cr.append(k.cyl(f"sun_ray{i}", 0.014, 0.14, (crown_pt.x + math.sin(a) * 0.14, crown_pt.y + 0.05, crown_pt.z + 0.04 + math.cos(a) * 0.14),
                        gold_m, seg=6, r2=0.002, rot=(0, math.degrees(a), 0)))
    cr.append(k.sphere("crown_ruby", 0.024, (crown_pt.x, crown_pt.y - 0.105, crown_pt.z - 0.03), crim_m, seg=12))
    for o in cr:
        k.tag(o, "crown")
    # crimson-gold shoulder plate accents
    for sx in (-1, 1):
        p = k.sphere(f"c_pauldron{sx}", 0.12, (sx * 0.22, 0.02, face.z - 0.24), crim_m, seg=14, scale=(1.2, 0.9, 0.55))
        r = k.torus(f"g_trim{sx}", 0.11, 0.015, (sx * 0.22, 0.02, face.z - 0.22), gold_m, rot=(15, 0, 0), seg=20, minor=6)
        k.tag(p, "karna"); k.tag(r, "karna")
    # warm golden-amber beauty key from camera-left + subtle eye catchlight & warm rim
    k.light("AREA", (-1.1, -1.2, face.z + 0.25), color=(1.0, 0.84, 0.58), energy=95, size=0.8, target=face)
    k.light("POINT", (0.25, -0.75, face.z + 0.08), color=(1.0, 0.92, 0.78), energy=14, size=0.05)
    k.light("AREA", (0.9, 0.8, face.z + 0.3), color=(1.0, 0.7, 0.3), energy=75, size=1.0, target=face)
    k.camera((-0.18, -1.12, face.z - 0.04), (0.0, 0.0, face.z - 0.03), lens=72, dof_target=face, fstop=2.8)
    k.post(bloom=0.35, bloom_threshold=1.2, vignette=0.4, contrast=10, saturation=1.08)
