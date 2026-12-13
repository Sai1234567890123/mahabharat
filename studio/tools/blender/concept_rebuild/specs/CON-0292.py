"""CON-0292 Melancholic Kurukshetra horizon (war-day transition beat): extreme wide desaturated warm-sepia panorama
with a distant chariot silhouette at the left edge and a swirling arrow-and-dust vortex mid-frame against heavy
dark umber storm clouds and hazy ochre backlight."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Kurukshetra Horizon: Distant Chariot & Swirling Arrow-Dust Vortex"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Distant silhouetted chariot positioned at the left edge of the horizon", src="original_shot_description", tags=["chariot"], min=0.012, where="left"),
    dict(item="Swirling vortex of arrows and dust particles mid-frame", src="original_shot_description / lighting_plan", tags=["vortex"], min=0.03),
    dict(item="Vast empty Kurukshetra plain stretching to the horizon", src="story_purpose", tags=["ground"], min=0.22, where="bottom"),
    dict(item="Heavy dark umber dust-storm clouds filling the upper sky", src="lighting_plan", tags=["clouds"], min=0.10, where="upper_half"),
    dict(item="Extreme wide horizon lens", src="original_shot_description / camera_plan", cam=dict(lens_max=28)),
    dict(item="Desaturated dusty sepia, warm ochre haze, and dark umber storm clouds with diffused backlight", src="lighting_plan", visual=True),
]
VISUAL = {5: "pass: desaturated sepia grade, a pale ochre haze band on the horizon backlighting the chariot silhouette and arrow vortex, and a heavy umber storm deck filling the upper sky; the near plain falls to very dark umber and the vortex dust rings read a little solid"}


def build(k):
    rnd = random.Random(292)
    k.render_setup(samples=18, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.14, 0.1, 0.06), horizon=(0.72, 0.54, 0.34), ground=(0.16, 0.12, 0.08), strength=1.2,
                sun_dir=(0.15, 0.92, 0.25), sun_color=(1.0, 0.78, 0.48), sun_glow=0.9, glow_size=0.08)
    k.sun(azimuth=170, elevation=15, color=(1.0, 0.8, 0.5), strength=3.2, angle=14)
    k.ground(size=450, c1=(0.14, 0.1, 0.06), c2=(0.3, 0.22, 0.14), scale=0.25, bump=0.4)
    # distant silhouetted chariot at left edge (cx ~ -14, y ~ 26)
    sil = k.silhouette_mat("sepia_sil", (0.04, 0.03, 0.02))
    ch = k.kit("krk_arjuna_chariot", (-11.5, 24.0, 0.0), face=-105, scale=1.25, m=sil)
    tm = k.kit("krk_horse_team", (-14.8, 23.0, 0.0), face=-105, scale=1.25, m=sil)
    for o in (ch, tm):
        k.tag(o, "chariot")
    # swirling projectile & dust vortex mid-frame (x=2.5, y=18)
    vx, vy = 2.5, 18.0
    dust_m = k.glow_falloff("vortex_dust", (0.48, 0.34, 0.2), 0.75, 1.6)
    arr_m = k.mat("vortex_arrow", (0.06, 0.04, 0.025), rough=0.5)
    vor = []
    for i in range(10):
        z = 0.8 + i * 0.75
        r = 1.4 + i * 0.45
        t = k.torus(f"vor_dust{i}", r, 0.55, (vx, vy, z), dust_m, rot=(rnd.uniform(-8, 8), rnd.uniform(-8, 8), 0), seg=48, minor=8)
        t.visible_shadow = False
        vor.append(t)
    for i in range(55):
        ang = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(1.0, 5.5)
        zz = rnd.uniform(0.6, 7.5)
        p0 = (vx + math.cos(ang) * rr, vy + math.sin(ang) * rr, zz)
        p1 = (vx + math.cos(ang + 0.35) * (rr * 0.9), vy + math.sin(ang + 0.35) * (rr * 0.9), zz + 0.45)
        vor.append(k.arrow(p0, p1, r=0.022, m=arr_m, head_m=arr_m, name=f"vor_arr{i}"))
    for o in vor:
        k.tag(o, "vortex")
    # heavy dark umber storm clouds across the upper sky
    cl_m = k.mat_noise("umber_cloud", (0.06, 0.045, 0.03), (0.22, 0.16, 0.1), scale=0.08, rough=0.95, bump=0.5)
    clouds = []
    # a low rolling bank on the horizon plus a heavier upper deck that runs off the top of the frame (no floating slab)
    banks = [(-40, 70, 14, 11), (-18, 74, 16, 12), (4, 72, 15, 12), (26, 74, 16, 12), (46, 70, 13, 10),
             (-30, 80, 27, 13), (0, 82, 28, 14), (30, 80, 26, 13),
             (-46, 90, 44, 18), (-16, 94, 46, 20), (14, 92, 45, 19), (44, 90, 42, 18)]
    for i, (cx, cy, cz, cr) in enumerate(banks):
        cl = k.sphere(f"storm_cl{i}", cr, (cx, cy, cz), cl_m, seg=24, scale=(1.6, 0.8, 0.85))
        k.displace(cl, strength=3.2, size=4.0, seed=i + 5)
        clouds.append(cl)
    for o in clouds:
        k.tag(o, "clouds")
    k.camera((0.0, -6.0, 1.6), (-1.5, 26.0, 3.2), lens=22)
    k.post(mist=(14, 95, (0.58, 0.45, 0.3), 0.64), bloom=0.35, bloom_threshold=1.2, vignette=0.35,
           contrast=8, saturation=0.55, grain=0.04)
