"""REF-0044 Hastinapura / Indraprastha city establishing shot: high overlook between dark ruined pillars (left and right
margins) onto a hazy sandstone city of terraced rooftops, golden sunlit cliffs rising behind a misty valley
(photoreal-painterly Blender lookdev). The reel's final render is filmed sideways: TARGET_CELL score is rough."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Hastinapura Desert City Overlook Between Ruined Pillars"
TARGET_CELL = (6, 5)
CHECKLIST = [
    dict(item="Dark foreground ruined pillar framing the left margin", src="camera_angle / shot_scale", tags=["pillar_l"], min=0.04, where="left"),
    dict(item="Dark foreground ruined pillar framing the right margin", src="camera_angle / shot_scale", tags=["pillar_r"], min=0.04, where="right"),
    dict(item="Dense sandstone city rooftops and terraced ramparts mid-ground", src="middle_beats", tags=["city"], min=0.12),
    dict(item="Sunlit golden cliffs rising behind the valley", src="middle_beats / lighting", tags=["cliffs"], min=0.12, where="upper_half"),
    dict(item="High majestic overlook looking down", src="camera_angle", cam=dict(pitch_max=-5)),
    dict(item="Crisp raking golden sun on cliffs and rooftops, pillars in deep silhouette", src="lighting", visual=True),
    dict(item="Warm golden haze layering the city tiers (sandstone gold, ochre, olive-grey mist)", src="palette / vfx", visual=True),
]
VISUAL = {5: "partial: warm raking sun on sandstone roofs and cliffs, pillars near-black; cliffs are soft displaced cones rather than crisp sculpted rock", 6: "pass: sandstone gold city under golden haze, olive-ochre tones; reel cell is filmed sideways so vs_target_cell is rough"}


def build(k):
    import _s4 as s
    rnd = random.Random(2)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.45, 0.5, 0.5), horizon=(0.95, 0.8, 0.55), ground=(0.4, 0.33, 0.22), strength=1.0)
    k.ground(size=900, c1=(0.35, 0.27, 0.16), c2=(0.5, 0.4, 0.25), scale=0.05)
    sand = k.mat_noise("sandstone", (0.55, 0.38, 0.2), (0.75, 0.58, 0.34), scale=3, rough=0.85, bump=0.3)
    city = k.city_blocks((0, 95), (90, 75), n=900, h=(4, 14), m=sand, seed=3)
    k.tag(city, "city")
    # terraced ramparts and a few temple spires
    ram = [k.box(f"rampart{i}", (170 - i * 30, 4, 8 + i * 4), (0, 30 + i * 40, (8 + i * 4) / 2), sand) for i in range(4)]
    for i in range(6):
        ram.append(k.spire((rnd.uniform(-60, 60), rnd.uniform(60, 160), 0), h=rnd.uniform(22, 34), r=6, m=sand))
    for o in ram:
        k.tag(o, "city")
    cliff_m = k.mat_noise("cliff", (0.55, 0.35, 0.15), (0.9, 0.68, 0.38), scale=0.6, rough=0.9, bump=0.8)
    cl = k.mountains((0, 260), 520, 190, depth=25, m=cliff_m, seed=5, peaks=14)
    cl.modifiers["disp"].strength = 22
    cl.modifiers["sub"].levels = cl.modifiers["sub"].render_levels = 3
    k.tag(cl, "cliffs")
    # dark ruined foreground pillars hugging the margins
    dark = k.mat_noise("ruin", (0.012, 0.012, 0.01), (0.045, 0.04, 0.035), scale=4, rough=0.9, bump=0.8)
    pl = k.pillar((-6.2, -42, -60), h=130, r=1.5, m=dark, name="pillar_l")
    pr = k.pillar((6.4, -40, -60), h=130, r=1.5, m=dark, name="pillar_r")
    k.tag(pl, "pillar_l"); k.tag(pr, "pillar_r")
    lint = k.box("lintel_broken", (6, 3, 2.5), (-5, -40, 24), dark, rot=(0, 12, 0))
    k.tag(lint, "pillar_l")
    k.sun(azimuth=115, elevation=18, color=(1.0, 0.75, 0.42), strength=5.0)
    k.camera((0, -60, 55), (0, 120, 0), lens=24)
    k.post(mist=(40, 320, (0.8, 0.68, 0.45), 0.4), bloom=0.3, vignette=0.25, saturation=1.05)
