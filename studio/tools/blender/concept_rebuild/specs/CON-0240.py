"""CON-0240 Sharad Purnima: full moon behind Dwaraka's floodlit temple spire and flag (night ritual establishing)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Full Moon behind the Floodlit Temple Spire"
CHECKLIST = [
    dict(item="Floodlit tiered jagmohan roof (golden stone cornices)", src="description / lighting", tags=["jagmohan"], min=0.12),
    dict(item="Tall shikhara spire rising behind it", src="description", tags=["shikhara"], min=0.06),
    dict(item="Full moon directly behind the spire top", src="camera", tags=["moon"], min=0.004, where="upper_half"),
    dict(item="Billowing white flag on the summit", src="camera / palette", tags=["flag"], min=0.0008),
    dict(item="Slate storm clouds and palm silhouettes in the night sky", src="palette / style atmosphere", tags=["clouds", "palms"], min=0.006),
    dict(item="Locked-off telephoto low-angle tilt up to the summit", src="camera", cam=dict(lens_min=70, z_max=3, pitch_min=5)),
    dict(item="Warm sodium floodlight on cornices vs cool silver moonlight + faint blue beam", src="lighting", visual=True),
    dict(item="Burnished gold stone, charcoal clouds, silver moon, white flag, deep black", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: warm sodium floodlight grazes every cornice and the bloom reads well; silver moonlight on the stone and the blue beam are barely visible",
          7: "partial: burnished gold stone, silver moon, white flag and a deep black sky; the charcoal clouds and palm silhouettes vanish into the black, and the spire is lit warm and flat"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.008, 0.012, 0.025), horizon=(0.03, 0.04, 0.06), strength=1.0, stars=0.5)
    stone = k.mat_noise("sandstone", (0.42, 0.3, 0.17), (0.62, 0.48, 0.3), scale=3, rough=0.75, bump=0.6)
    dark = k.mat_noise("deul_stone", (0.12, 0.11, 0.1), (0.25, 0.23, 0.21), scale=2, rough=0.8, bump=0.6)
    jm = a4.pyramid_roof(k, (0, -6, 0), base=34, h=40, tiers=16, m=stone)
    k.tag(jm, "jagmohan")
    sp = k.spire((0, 18, 0), h=70, r=14, m=dark, tiers=16)  # taller/wider so more of it clears the jagmohan
    k.tag(sp, "shikhara")
    top = Vector((0, 18, 70 * 0.92 + 14 * 0.35))
    # neel chakra + flag on the summit
    ch = k.torus("neel_chakra", 1.0, 0.12, top + Vector((0, 0, 1.0)), k.mat("chakra_m", (0.5, 0.55, 0.6), rough=0.3, metal=1), rot=(90, 0, 0))
    pole = k.cyl("flagpole", 0.08, 5.0, top + Vector((0, 0, 3.0)), k.mat("pole", (0.3, 0.3, 0.3)))
    flag = k.ribbon("flag", [top + Vector((0, 0, 5.2)), top + Vector((1.6, -0.3, 4.9)), top + Vector((3.4, 0.2, 4.4)), top + Vector((5.0, -0.2, 4.1))],
                    [1.4, 1.2, 0.9, 0.5], k.mat("flag_white", (0.9, 0.9, 0.92), rough=0.7), up=(0, 1, 0))
    for o in (ch, pole, flag):
        k.tag(o, "flag")
    cam = Vector((0, -112, 1.6))
    # full moon behind the spire summit, slightly left
    d = (top - cam).normalized()
    mc = cam + d * 900 + Vector((-26, 0, 4))
    moon = k.sphere("moon", 11, mc, k.emission("moon_m", (0.95, 0.95, 1.0), 12), seg=48)
    glow = k.disc("moon_glow", 40, mc + Vector((0, 20, 0)), a4.soft_glow("moon_glow_m", (0.6, 0.7, 0.9), 1.2, 2.5), rot=(90, 0, 0))
    k.tag(moon, "moon"); k.tag(glow, "moon")
    # slate clouds round the moon, lit from behind
    for i, (p, r) in enumerate([((-70, 820, 230), 60), ((60, 820, 260), 70), ((-10, 840, 320), 80), ((90, 800, 180), 50)]):
        c = k.disc(f"cloud{i}", r, p, a4.soft_glow(f"cloud{i}_m", (0.35, 0.4, 0.5), 1.6, 1.2, noise=1.0), rot=(90, 0, 0))
        k.tag(c, "clouds")
    # palm silhouettes at right and far left
    sil = k.silhouette_mat("palm_sil", (0.005, 0.007, 0.006))
    for i, (x, y, h, l) in enumerate([(27, -45, 44, -8), (36, -25, 52, 6), (-30, -40, 40, 10)]):
        k.tag(a4.palm(k, (x, y, 0), h=h, m=sil, lean=l, seed=i, name=f"palm{i}"), "palms")
    # warm sodium floodlights grazing the cornices from below
    for x in (-14, 0, 14):
        k.light("SPOT", (x, -75, 2), color=(1.0, 0.6, 0.22), energy=300000, size=1, target=(x * 0.4, -6, 34), spot=30, blend=0.5)
    k.light("SPOT", (0, -60, 2), color=(1.0, 0.62, 0.25), energy=250000, size=1, target=(0, 18, 66), spot=25, blend=0.5)
    # cool silver moonlight from behind-left; faint blue beam
    k.sun(azimuth=170, elevation=35, color=(0.6, 0.7, 1.0), strength=0.6)
    k.light("SPOT", (12, 30, 0.5), color=(0.3, 0.5, 1.0), energy=400000, size=0.2, target=(30, 160, 400), spot=3, blend=0.2)
    k.volume_box((120, 120, 220), (0, 60, 110), density=0.0004, color=(0.8, 0.85, 1.0))
    k.camera(cam, Vector((0, 0, 48)), lens=70)
    k.post(bloom=0.6, bloom_threshold=0.9, vignette=0.3, contrast=10)
