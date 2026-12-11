"""CON-0095 EP01 "Arjuna vs Karna": low-angle medium-wide heroic portrait of Karna with his bow before a blazing solar
backlight, smoke, embers and arrow streaks, his chariot behind. REF-0202 (monochrome edit, used for light layout only)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Karna Solar Backlight Heroic Portrait"
TARGET_CELL = (1, 3)
CHECKLIST = [
    dict(item="Karna, medium-wide heroic portrait, centre of frame", src="description / story", tags=["karna"], min=0.08),
    dict(item="Blazing solar disc / kavach glow directly behind him", src="lighting", tags=["sun"], min=0.02, where="upper_half"),
    dict(item="Karna's chariot framing him", src="story / assets (krk_chariot_rig)", tags=["chariot"], min=0.03),
    dict(item="Arrow overlays streaking through the frame", src="vfx / assets (bow_arrow_vfx)", tags=["arrows"], min=0.002),
    dict(item="Crimson embers drifting", src="assets (fire_ember_niagara)", tags=["embers"], min=0.003),
    dict(item="Battlefield smoke banks behind him", src="lighting", tags=["smoke"], min=0.05),
    dict(item="Low-angle heroic tilt", src="camera", cam=dict(z_max=1.2, pitch_min=5)),
    dict(item="Blazing solar backlight + warm rim carving Karna's silhouette against smoke", src="lighting", visual=True),
    dict(item="Molten gold / burnt orange / crimson / charcoal ash palette, painterly 2.5D look", src="palette / style", visual=True),
]
VISUAL = {7: "partial: huge solar disc + kavach halo right behind Karna and warm rim, but the frame is washed out (sky/mist too bright), "
             "so Karna reads mid-tone rather than a carved silhouette; preview 3 embers bloomed into white blobs (strength cut 60->12 after, unpreviewed)",
          8: "partial: molten gold/burnt orange palette with a painterly kuwahara look; crimson and charcoal under-represented. The reel is a "
             "black-and-white edit, so concept text (gold) wins and vs_target_cell stays low (~21-24 vs old 28)"}


def build(k):
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(95)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.9, 0.55, 0.25), horizon=(1.0, 0.85, 0.6), ground=(0.08, 0.05, 0.04), strength=1.8)
    g = k.ground(c1=(0.05, 0.04, 0.035), c2=(0.14, 0.1, 0.07), scale=1.0, bump=0.5)

    gold = k.mat("kavach_gold", (0.9, 0.6, 0.2), rough=0.3, metal=1.0)
    h = k.hero("karna", (0, 0, 0), face=-12, pose_name="stand", scale=1.0)
    lp, _ = A.hand_pos(h, "L")
    b = k.bow(tuple(lp), h=1.8, m=k.mat("bow_m", (0.2, 0.1, 0.04), rough=0.4, metal=0.4), rot=(0, 0, 180),
              string_m=k.emission("str_m", (1, 0.85, 0.6), 2.0))
    k.tag(b, "karna")

    # chariot behind him, smoke banks lit from behind
    ch = k.kit("krk_rank_chariot", (3.2, 6.0, 0), face=60)
    k.tag(ch, "chariot")
    sm = A.solid_clouds((0, 30, 4), (40, 8, 5), n=16, r=(4, 9), c1=(0.05, 0.035, 0.03), c2=(0.25, 0.12, 0.06), seed=3,
                        name="smoke")
    k.tag(sm, "smoke")

    # the sun disc + kavach radiance behind his head
    cam = Vector((0.6, -3.4, 0.5))
    sun = k.sphere("sun_disc", 3.6, (0.35, 40, 13.0), k.emission("sun_m", (1.0, 0.85, 0.55), 30), seg=24)
    k.tag(sun, "sun")
    ha = k.halo((0.05, 0.4, 1.75), 0.5, color=(1, 0.75, 0.3), strength=14, face_to=tuple(cam), rays=16, name="kavach_halo")
    k.tag(ha, "sun")
    k.sun(azimuth=185, elevation=14, color=(1.0, 0.65, 0.3), strength=6.0)
    k.light("AREA", (-1.5, 2.0, 2.2), (1.0, 0.55, 0.2), 900, 1.5, target=(0, 0, 1.4))     # warm rim
    k.light("AREA", (1.5, 1.5, 2.0), (1.0, 0.45, 0.15), 600, 1.5, target=(0, 0, 1.4))
    k.light("AREA", (0.5, -3, 1.0), (0.5, 0.35, 0.3), 8, 3, target=(0, 0, 1.2))          # faint front fill

    # arrows streaking through, embers
    am = k.emission("arrow_m", (1.0, 0.8, 0.45), 6)
    for i in range(9):
        y = rnd.uniform(2, 12); z = rnd.uniform(2.0, 6.0); x = rnd.uniform(-8, 4)
        a = k.arrow((x, y, z), (x + 3.2, y + 0.5, z + rnd.uniform(-0.6, 0.2)), r=0.03, m=am, head_m=am, name=f"arrow{i}")
        k.tag(a, "arrows")
    em = A.embers((0.3, -0.3, 1.3), (2.5, 1.5, 1.5), n=500, color=(1.0, 0.25, 0.04), strength=12, seed=2)
    k.tag(em, "embers")

    k.camera(tuple(cam), (0.15, 0, 1.45), lens=35, roll=-4, dof_target=(0, 0, 1.4), fstop=4)
    k.post(mist=(15, 80, (1.0, 0.65, 0.35), 0.3), bloom=0.7, kuwahara=5, vignette=0.35, contrast=18, saturation=0.9)
