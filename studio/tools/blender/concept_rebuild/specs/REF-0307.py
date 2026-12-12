"""REF-0307 as a Mahabharata frame (9:16): night establishing shot of a Dwaraka temple, end beat of a slow upward
tilt: warm amber floodlights grazing the stepped stone tiers below, the shikhara crowned by its amalaka and a Neel
Chakra finial silhouetted against a glowing full moon, slate night clouds and dark palm fronds. Steep low angle."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Moon behind the Neel Chakra: Dwaraka Temple Night Tilt"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Floodlit stepped stone tiers of the temple (lower frame)", src="start_beats / middle_beats", tags=["jagmohan"], min=0.08),
    dict(item="Curvilinear shikhara rising to the summit", src="blender_tasks", tags=["shikhara"], min=0.06),
    dict(item="Full moon aligned directly behind the summit", src="end_beats", tags=["moon"], min=0.004, where="upper_half"),
    dict(item="Neel Chakra finial and flag silhouetted on top", src="end_beats / blender_tasks", tags=["flag"], min=0.0008),
    dict(item="Slate night clouds and dark palm fronds", src="end_beats / atmosphere", tags=["clouds", "palms"], min=0.006),
    dict(item="Steep low-angle upward tilt", src="camera_angle", cam=dict(z_max=3, pitch_min=15)),
    dict(item="Warm amber-gold floodlights on stone vs cool silver moonlight and slate clouds", src="lighting", visual=True),
    dict(item="Amber-gold stone, charcoal shadows, silver-white moon, deep slate sky", src="palette", visual=True),
]
VISUAL = {6: "partial: warm amber floodlight grazes every tier and the moon glows behind the finial with slate clouds around it; cool silver moonlight on the stone is not visible and the stone reads one flat gold",
          7: "partial: amber-gold stone, silver-white moon, dark slate sky; palm fronds are black on black and barely read, the Neel Chakra and flag are tiny against the moon glare"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.025, 0.032, 0.05), horizon=(0.06, 0.07, 0.09), strength=1.0, stars=0.5)
    stone = k.mat_noise("sandstone", (0.42, 0.3, 0.17), (0.62, 0.48, 0.3), scale=3, rough=0.75, bump=0.6)
    dark = k.mat_noise("deul_stone", (0.12, 0.11, 0.1), (0.25, 0.23, 0.21), scale=2, rough=0.8, bump=0.6)
    jm = a4.pyramid_roof(k, (0, -6, 0), base=28, h=22, tiers=12, m=stone)
    k.tag(jm, "jagmohan")
    sp = k.spire((0, 18, 0), h=64, r=12, m=dark, tiers=16)
    k.tag(sp, "shikhara")
    top = Vector((0, 18, 64 * 0.92 + 12 * 0.35))
    # neel chakra + flag on the summit
    ch = k.torus("neel_chakra", 1.0, 0.12, top + Vector((0, 0, 1.0)), k.mat("chakra_m", (0.5, 0.55, 0.6), rough=0.3, metal=1), rot=(90, 0, 0))
    pole = k.cyl("flagpole", 0.08, 5.0, top + Vector((0, 0, 3.0)), k.mat("pole", (0.3, 0.3, 0.3)))
    flag = k.ribbon("flag", [top + Vector((0, 0, 5.2)), top + Vector((1.6, -0.3, 4.9)), top + Vector((3.4, 0.2, 4.4)), top + Vector((5.0, -0.2, 4.1))],
                    [2.2, 2.0, 1.6, 0.9], k.mat("flag_white", (0.9, 0.9, 0.92), rough=0.7), up=(0, 1, 0))
    for o in (ch, pole, flag):
        k.tag(o, "flag")
    cam = Vector((6, -70, 1.6))
    # full moon behind the spire summit, slightly left
    d = (top - cam).normalized()
    mc = cam + d * 900 + Vector((0, 0, 40))
    moon = k.sphere("moon", 28, mc, k.emission("moon_m", (0.95, 0.95, 1.0), 12), seg=48)
    glow = k.disc("moon_glow", 110, mc + Vector((0, 20, 0)), a4.soft_glow("moon_glow_m", (0.6, 0.7, 0.9), 1.5, 2.5), rot=(90, 0, 0))
    k.tag(moon, "moon"); k.tag(glow, "moon")
    # slate clouds round the moon, lit from behind
    for i, (off, r) in enumerate([((-150, 30, -60), 90), ((140, 30, 40), 110), ((-60, 40, 170), 120), ((170, 20, -140), 80), ((-190, 20, 80), 90)]):
        c = k.disc(f"cloud{i}", r, mc + Vector(off), a4.soft_glow(f"cloud{i}_m", (0.4, 0.45, 0.55), 2.2, 1.2, noise=1.0), rot=(0, 0, 0))
        c.rotation_euler = (cam - (mc + Vector(off))).to_track_quat("Z", "Y").to_euler()
        k.tag(c, "clouds")
    # palm silhouettes at right and far left
    sil = k.silhouette_mat("palm_sil", (0.005, 0.007, 0.006))
    for i, (x, y, h, l) in enumerate([(30, -45, 50, -12), (-22, -46, 44, 14), (34, -25, 60, 4)]):
        k.tag(a4.palm(k, (x, y, 0), h=h, m=sil, lean=l, seed=i, name=f"palm{i}"), "palms")
    # warm sodium floodlights grazing the cornices from below
    for x in (-14, 0, 14):
        k.light("SPOT", (x, -75, 2), color=(1.0, 0.6, 0.22), energy=300000, size=1, target=(x * 0.4, -6, 34), spot=30, blend=0.5)
    k.light("SPOT", (0, -60, 2), color=(1.0, 0.62, 0.25), energy=250000, size=1, target=(0, 18, 58), spot=25, blend=0.5)
    # cool silver moonlight from behind-left; faint blue beam
    k.sun(azimuth=170, elevation=35, color=(0.6, 0.7, 1.0), strength=0.6)
    k.light("SPOT", (12, 30, 0.5), color=(0.3, 0.5, 1.0), energy=400000, size=0.2, target=(30, 160, 400), spot=3, blend=0.2)
    for o in k.light_rays(tuple(top + Vector((-26, 860, 4))), tuple(top), n=5, length=200, spread=3, width=(1, 4), color=(0.7, 0.78, 1.0), strength=0.15, seed=3, name="moonhaze"):
        o.visible_shadow = False
    k.camera(cam, top + Vector((0, 0, -6)), lens=40)
    k.post(bloom=0.6, bloom_threshold=0.9, vignette=0.3, contrast=10)
