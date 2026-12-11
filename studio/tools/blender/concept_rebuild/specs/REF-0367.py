"""REF-0367 Kunti's moonlit Ganga farewell (vertical reel): eye-level by the river at night, Kunti in a white/blue cotton
sari kneels at the water's edge setting a woven basket with infant Karna (a faint golden glow from his kavach) onto the
rippling current, under a monochrome cobalt-blue moon wash, misty far bank."""
import math
TITLE = "Kunti sets infant Karna's basket on the moonlit Ganga"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Kunti kneeling at the water's edge in a pale sari", src="start_beats / mahabharata_application", tags=["kunti"], min=0.03),
    dict(item="Woven river basket with the infant, faint golden glow", src="start_beats / blender_tasks", tags=["basket"], min=0.008),
    dict(item="Rippling moonlit river water with reflections", src="vfx_elements", tags=["river"], min=0.2),
    dict(item="Moon in the night sky", src="lighting", tags=["moon"], min=0.002),
    dict(item="Misty far riverbank / reeds", src="start_beats", tags=["bank"], min=0.03),
    dict(item="Eye-level nocturnal river shot", src="camera_angle", cam=dict(z_max=1.6, pitch_min=-15, pitch_max=5)),
    dict(item="Monochromatic cobalt-blue moonlit wash", src="lighting", visual=True),
    dict(item="Palette: deep cobalt and sapphire blues, white sari, a touch of gold", src="palette", visual=True),
]
VISUAL = {6: "pass: monochrome cobalt-blue moon wash over river, bank and figure; only the basket glows warm",
          7: "partial: cobalt/sapphire blues, pale sari, gold kavach glow in the basket read; Kunti is a crude primitive draped figure (no female hero rig in the kit), cut at the left edge"}
# Retry (wave 4, checker fixed for 9:16): moon now scores; river was 11 % < 20 % because the near bank filled the lower
# frame. Tried: the bank now ends at x=0.8 (Kunti kneels at its corner). Still GATE FAIL (river 11.3 %): the camera sits
# right above the bank's corner so its dark top still fills the lower third. Next fix: cut the bank to y -2.2..-1.1 only
# (or move the camera out over the water to (3.2, -0.8, 0.8) looking back at her) so water fills the lower frame.
# Wave 5: bank cut to y -2.2..-1.1 and the river plane extended to y=-10 so water (not void) runs under the camera.


def build(k):
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.005, 0.015, 0.06), horizon=(0.03, 0.08, 0.22), ground=(0.01, 0.02, 0.05), strength=1.0, stars=0.5)
    k.sun(azimuth=160, elevation=25, color=(0.45, 0.6, 1.0), strength=1.2, angle=0.8)
    # river: dark glossy water with ripple bump, near bank of wet earth
    wat = k.mat_noise("water", (0.01, 0.03, 0.08), (0.03, 0.08, 0.18), scale=6, rough=0.08, bump=0.15, metal=0.3)
    riv = k.plane("river", 300, 300, (0, 140, 0), wat)
    k.tag(riv, "river")
    bank = k.box("near_bank", (6.8, 1.1, 0.6), (-2.6, -1.65, -0.15), k.mat_noise("mud", (0.01, 0.015, 0.025), (0.04, 0.05, 0.07), scale=3))
    k.tag(bank, "bank")
    far = k.mountains((0, 70, 0), 220, 8, depth=4, m=k.mat("far_bank", (0.02, 0.05, 0.12), 0.9), seed=2)
    k.tag(far, "bank")
    reed = k.mat("reed", (0.01, 0.025, 0.04), 0.8)
    for i in range(26):
        x = -4.5 + i * 0.35 + math.sin(i * 3.1) * 0.15
        if -1.6 < x < 2.2:
            continue
        k.tag(k.cyl(f"reed{i}", 0.012, 1.0 + (i % 4) * 0.3, (x, -1.25 + math.sin(i) * 0.2, 0), reed, seg=5, r2=0.002,
                    rot=(math.sin(i) * 8, math.cos(i) * 8, 0)), "bank")
    # Kunti: kneeling draped figure (pale sari cone body, bowed head, veil)
    sari = k.mat("sari", (0.75, 0.8, 0.9), 0.6)
    skin = k.mat("skin", (0.35, 0.22, 0.16), 0.6)
    P = [k.cyl("k_body", 0.34, 0.85, (0, 0, 0), sari, seg=24, r2=0.13),
         k.sphere("k_head", 0.1, (0.0, -0.16, 0.98), skin, seg=16),
         k.sphere("k_veil", 0.12, (0.0, -0.1, 1.02), sari, seg=16, scale=(1, 1.1, 1.15)),
         k.cyl("k_arm", 0.05, 0.6, (0.1, -0.15, 0.72), sari, seg=8, rot=(75, 0, 0))]
    ku = k.join(P, "kunti")
    ku.location = (0.1, -1.45, 0.15)
    ku.rotation_euler = (math.radians(22), 0, math.radians(0))
    k.tag(ku, "kunti")
    # woven basket with the infant on the water just in front of her
    wick = k.mat_noise("wicker", (0.25, 0.16, 0.07), (0.45, 0.3, 0.14), scale=40, rough=0.8, bump=0.6)
    bas = [k.sphere("bas_bowl", 0.32, (0, 0, 0), wick, seg=20, scale=(1.3, 1.0, 0.45)),
           k.torus("bas_rim", 0.38, 0.04, (0, 0, 0.12), wick, scale=(1.15, 0.92, 1)),
           k.sphere("bas_cloth", 0.25, (0, 0, 0.12), k.mat("swaddle", (0.85, 0.85, 0.8), 0.7), seg=16, scale=(1.2, 0.9, 0.35))]
    b = k.join(bas, "basket")
    b.location = (0.15, -0.5, 0.02)
    b.scale = (1.3, 1.3, 1.3)
    k.tag(b, "basket")
    k.tag(k.sphere("kavach_glow", 0.07, (0.15, -0.5, 0.22), k.emission("gold_glow", (1.0, 0.72, 0.3), 12), seg=12), "basket")
    k.light("POINT", (0.1, -0.6, 0.45), (1.0, 0.7, 0.3), 8, 0.2)
    # the moon (small, high), cool moon rim on her
    moon = k.sphere("moon", 6.0, (-124, 110, 46), k.emission("moon_m", (0.8, 0.88, 1.0), 6), seg=24)
    k.tag(moon, "moon")
    k.light("AREA", (-2, 4, 3), (0.5, 0.65, 1.0), 220, 3.0, target=(0.3, -1.5, 0.8))
    k.light("AREA", (2.0, -4.5, 1.5), (0.35, 0.45, 0.9), 40, 3.0, target=(0.3, -1.5, 0.8))
    cam = (2.6, -3.4, 0.95)
    k.camera(cam, (-0.1, -1.0, 0.6), lens=36)
    k.post(mist=(20, 120, (0.05, 0.1, 0.25), 0.5), bloom=0.5, bloom_threshold=0.9, contrast=10, saturation=1.1, vignette=0.35)
