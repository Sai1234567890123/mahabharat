"""REF-0288 as a Mahabharata frame (9:16): a divyastra burst rendered as the reel's final composite pass. Arjuna (rig)
leaps sword-first through a coiled white-violet celestial vortex out of a pitch-black void; shattered stone blocks
fly outward and an orange-gold fireball dome erupts below. Extreme low, perspective-warped Dutch angle, cel paint,
ink and bloom."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Arjuna leaps through the divyastra vortex"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Swordsman leaping through the vortex", src="start_beats", tags=["arjuna"], min=0.04),
    dict(item="Coiled white-violet spiral energy vortex", src="start_beats / vfx_elements", tags=["vortex"], min=0.08),
    dict(item="Shattering stone block debris", src="middle_beats / vfx_elements", tags=["debris"], min=0.02),
    dict(item="Orange-gold fireball explosion dome", src="middle_beats / vfx_elements", tags=["fireball"], min=0.06,
         where="bottom"),
    dict(item="Extreme perspective-warped action angle", src="camera_angle", cam=dict(lens_max=28)),
    dict(item="Pitch-black void bursting into purple, crimson and blinding orange-gold", src="atmosphere / palette",
         visual=True),
    dict(item="Final composite look: cel paint, bloom, rim glow", src="art_style / lighting", visual=True),
]
VISUAL = {
    5: "pass: black void, white-violet coil, orange-gold fire below; crimson is weak (fireball skews orange, no crimson dome)",
    6: "partial: inked cel paint with bloom and violet/orange rim on Arjuna (leaping away from camera, sword up), but the fireball reads as a flat noisy blob rather than layered fire waves",
}


def build(k):
    import _agent4 as A4
    rnd = random.Random(288)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.004), horizon=(0.02, 0.0, 0.03), ground=(0.0, 0.0, 0.0), strength=1.0)
    # coiled vortex: helical ribbons around the Y axis, widening toward the camera
    vw = k.emission("vortex_w", (0.92, 0.85, 1.0), 2.6)
    vv = k.emission("vortex_v", (0.55, 0.2, 1.0), 2.2)
    for s in range(4):
        pts, ws = [], []
        for i in range(90):
            t = i / 89
            a = s * math.pi / 2 + t * 5.5 * math.pi
            r = 0.4 + 3.6 * t
            pts.append((math.cos(a) * r, 22 - 22 * t, 2.2 + math.sin(a) * r))
            ws.append(0.04 + 0.32 * t)
        k.tag(k.ribbon(f"vortex{s}", pts, ws, vw if s % 2 == 0 else vv, up=(0, 1, 0)), "vortex")
    k.tag(k.motes((0, 10, 2.2), (2.5, 10, 2.5), n=160, r=(0.02, 0.06), color=(0.8, 0.6, 1.0), strength=2.5, seed=1,
                  name="vortex_sparks"), "vortex")
    # fireball dome erupting below
    fm = A4.noise_emission_mat("fire_m", (0.9, 0.12, 0.02), (1.0, 0.7, 0.15), strength=2.2, scale=3.0)
    k.tag(k.sphere("fireball", 3.2, (0.6, 9, -3.4), fm, seg=32, scale=(1.6, 1.0, 1.0)), "fireball")
    k.tag(k.sphere("fireball2", 2.0, (-3.2, 12, -1.4), fm, seg=24), "fireball")
    k.tag(k.sphere("fireball3", 1.6, (3.8, 11, -1.2), fm, seg=24), "fireball")
    # shattered stone blocks thrown outward
    stone = k.mat_noise("stone", (0.12, 0.11, 0.12), (0.32, 0.3, 0.3), scale=6, rough=0.85, bump=0.6)
    for i in range(26):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(1.9, 3.8)
        b = k.box(f"block{i}", (rnd.uniform(0.2, 0.7), rnd.uniform(0.2, 0.6), rnd.uniform(0.15, 0.5)),
                  (math.cos(a) * r, rnd.uniform(3, 10), 2.0 + math.sin(a) * r * 0.9), stone)
        b.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
        k.tag(b, "debris")
    # Arjuna leaping sword-first through the coil
    h = k.hero("arjuna", (0.1, 1.5, 1.0), face=180 + 20, pose_name="sword_draw", tag_name="arjuna")
    h.rig.rotation_euler.x = math.radians(-25)
    A4.no_hero_subsurf()
    s, _, _ = A4.hold_sword(k, h, side="R", length=1.1, m=k.emission("blade_m", (0.85, 0.8, 1.0), 2.5))
    k.tag(s, "arjuna")
    # rim lights: violet from the vortex, orange from the fireball
    k.light("POINT", (0, 3.0, 3.2), color=(0.6, 0.35, 1.0), energy=500, size=0.5)
    k.light("POINT", (0.5, 2.8, -0.2), color=(1.0, 0.45, 0.1), energy=500, size=0.8)
    k.light("AREA", (1.5, -1.5, 1.0), color=(0.9, 0.85, 1.0), energy=350, size=2, target=(0.1, 1.5, 1.9))
    k.camera((0.4, -1.5, 0.6), (0.05, 6, 2.4), lens=22, roll=-14)
    k.post(bloom=0.45, posterize=10, ink=0.8, ink_color=(0.03, 0.0, 0.05), contrast=12, saturation=1.2, vignette=0.35)
