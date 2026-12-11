"""CON-0264 Cosmic Vishwaroopam / Narayanastra scale: extreme cosmic wide shot framing a curved obsidian planetary
horizon on the left edge against a towering four-armed nebula Krishna backed by a spinning golden Sudarshana Chakra
and swirling astral galaxies."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Cosmic Vishwaroopam: Four-Armed Nebula Deity Over Planetary Horizon"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal four-armed cosmic deity towering on the right", src="original_shot_description", tags=["deity"], min=0.06, where="right"),
    dict(item="Curved obsidian planetary horizon framing the left edge", src="original_shot_description / lighting_plan", tags=["planet"], min=0.10, where="left"),
    dict(item="Glowing golden Sudarshana Chakra backlighting the deity", src="lighting_plan", tags=["chakra"], min=0.02),
    dict(item="Swirling astral nebula and galactic portal behind him", src="original_shot_description / lighting_plan", tags=["nebula"], min=0.06),
    dict(item="Wide tilted cosmic perspective", src="camera_plan", cam=dict(lens_max=30)),
    dict(item="Deep cosmic cobalt, astral violet, stardust white, obsidian rock horizon, and burning solar gold", src="lighting_plan", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.006, 0.025), horizon=(0.015, 0.01, 0.045), ground=(0.003, 0.004, 0.015),
                strength=1.0, stars=3.8, star_color=(0.88, 0.92, 1.0))
    cam = Vector((-1.2, -4.5, 0.6))
    # curved obsidian planetary horizon on the left edge
    obs_m = k.mat_noise("planet_obsidian", (0.01, 0.01, 0.015), (0.045, 0.042, 0.055), scale=0.25, rough=0.75, bump=0.8)
    pl = k.sphere("planet_horizon", 22.0, (-21.0, 18.0, -5.0), obs_m, seg=48)
    k.displace(pl, strength=0.6, size=3.5, seed=264)
    atm = k.torus("planet_limb", 22.1, 0.35, (-21.0, 18.0, -5.0),
                  k.glow_falloff("limb_cobalt", (0.18, 0.55, 1.0), 4.0, 1.5), rot=(85, 0, -30), seg=96, minor=10)
    atm.visible_shadow = False
    for o in (pl, atm):
        k.tag(o, "planet")
    # colossal four-armed cosmic deity on the right
    dx, dy, dz = 3.8, 21.0, -7.5
    kr = k.hero("krishna", (dx, dy, dz), -20, "arms_raised", scale=8.2, tag_name="deity")
    # two extra colossal cosmic upper arms extending outward from his shoulders
    skin_m = k.mat_noise("cosmic_skin", (0.02, 0.04, 0.14), (0.08, 0.16, 0.38), scale=0.6, rough=0.35, metal=0.25)
    gold_m = k.mat("cosmic_gold", (1.0, 0.72, 0.2), rough=0.2, metal=0.95, emit=(1.0, 0.65, 0.15), emit_strength=1.5)
    arms = []
    for sx in (-1, 1):
        pts = [(dx + sx * 1.5, dy + 0.4, dz + 11.2), (dx + sx * 4.2, dy - 0.3, dz + 12.6), (dx + sx * 6.0, dy - 1.0, dz + 14.8)]
        arms.append(a4.tube(k, pts, 0.62, 0.38, skin_m, name=f"extra_arm{sx}"))
        arms.append(k.sphere(f"extra_hand{sx}", 0.48, pts[-1], skin_m, seg=14))
        arms.append(k.torus(f"armlet{sx}", 0.56, 0.12, pts[1], gold_m, rot=(65, sx * 35, 0), seg=24, minor=8))
    for o in arms:
        k.tag(o, "deity")
    # blazing golden Sudarshana Chakra backlighting the deity
    ch_pos = (dx, dy + 3.0, dz + 13.8)
    ch = a4.chakra(k, ch_pos, 5.4, cam, color=(1.0, 0.72, 0.18), strength=14.0, teeth=18, name="sudarshana")
    k.tag(ch, "chakra")
    # swirling galactic portal & astral violet/cobalt nebulae
    neb = [
        a4.spiral_galaxy(k, (dx + 0.5, dy + 11.0, dz + 11.0), 14.0, cam, color=(0.45, 0.32, 1.0),
                         core=(1.0, 0.85, 0.55), arms=4, strength=2.6, name="portal_galaxy", tilt=45.0),
        k.disc("nebula_violet", 16.0, (dx - 2.0, dy + 13.0, dz + 9.0),
               a4.soft_glow("neb_v", (0.35, 0.16, 0.75), 1.6, 1.8, noise=0.7), rot=(90, 0, 0)),
        k.disc("nebula_cobalt", 14.0, (dx + 4.0, dy + 12.0, dz + 13.0),
               a4.soft_glow("neb_c", (0.12, 0.42, 0.95), 1.8, 1.6, noise=0.65), rot=(90, 0, 0)),
        k.motes((0.5, 16.0, 4.0), (14, 8, 10), n=220, r=(0.03, 0.08), color=(0.95, 0.92, 1.0), strength=6.0, seed=9),
    ]
    for o in neb:
        o.visible_shadow = False
        k.tag(o, "nebula")
    k.light("POINT", (dx, dy + 1.5, dz + 13.5), color=(1.0, 0.72, 0.22), energy=65000, size=2.0)
    k.light("AREA", (-9.0, 12.0, 7.0), color=(0.25, 0.55, 1.0), energy=18000, size=8.0, target=(dx, dy, dz + 11.0))
    k.camera(tuple(cam), (1.2, 20.0, 3.6), lens=24, roll=16)
    k.post(bloom=0.75, bloom_threshold=0.9, vignette=0.35, contrast=12, saturation=1.15)
