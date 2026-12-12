"""REF-0291 as a Mahabharata frame (9:16): night over Indraprastha. Arjuna (rig) stands braced on the parapet of a palace
rooftop, a heroic low-angle silhouette rimmed in harsh crimson lamp-light on one side and electric cyan from a
Maya-Sabha energy vortex behind him. Dark tiered rooftops fall away below under a midnight-blue sky; radial speed lines
and embers. Extreme Dutch tilt, crushed blacks, inked anime finish."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Arjuna on the Indraprastha rooftops: crimson and cyan night"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Heroic low-angle silhouette of the warrior on a rooftop", src="camera_angle / start_beats",
         tags=["arjuna"], min=0.05),
    dict(item="Dark rooftop / cityscape blocks falling away", src="blender_tasks / start_beats", tags=["city"], min=0.12),
    dict(item="Glowing cyan energy vortex behind him", src="middle_beats / vfx_elements", tags=["vortex"], min=0.05),
    dict(item="Crimson lamp lights in the city", src="start_beats / lighting", tags=["lamps"], min=0.004),
    dict(item="Radial speed lines and embers", src="vfx_elements", tags=["speedlines"], min=0.01),
    dict(item="Extreme Dutch tilt, low angle", src="camera_angle", cam=dict(pitch_min=8)),
    dict(item="Harsh red and cyan rim light on near-black crushed shadows, midnight-blue sky", src="lighting / palette",
         visual=True),
    dict(item="Inked high-contrast anime finish", src="art_style", visual=True),
]
# Dutch roll is not checkable by check.py's cam keys; judged by eye in item 6's render
VISUAL = {
    6: "pass: near-black crushed shadows, harsh cyan backlight and a crimson rim/floor spill on Arjuna, midnight-blue edges; the sky barely shows behind the vortex",
    7: "partial: hard posterized inks and a strong low-angle Dutch silhouette, but the city below is almost lost in black and Arjuna's face and costume don't read",
}


def build(k):
    import _agent4 as A4
    rnd = random.Random(291)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.005, 0.01, 0.04), horizon=(0.05, 0.09, 0.24), ground=(0.0, 0.0, 0.01), strength=1.6,
                stars=0.4)
    roof = k.mat("roof_dark", (0.03, 0.035, 0.06), rough=0.85)
    # the rooftop he stands on: terrace slab, low parapet at its far edge behind him
    k.tag(k.box("terrace", (8, 6, 0.4), (0, -1.6, -0.2), roof), "city")
    k.tag(k.box("parapet", (8, 0.35, 0.55), (0, 1.3, 0.27), roof), "city")
    # the city beyond and below: dark blocks and tall towers rising out of the dark, crimson lamps on them
    k.tag(k.city_blocks((0, 45), (50, 35), n=140, h=(4, 16), m=roof, seed=9), "city").location.z = -14
    lamp = k.emission("lamp_red", (1.0, 0.06, 0.04), 3.0)
    for i in range(16):
        x = rnd.uniform(-22, 22); y = rnd.uniform(14, 60); r = rnd.uniform(1.2, 2.4); top = rnd.uniform(2, 14)
        k.tag(k.cyl(f"tower{i}", r, top + 18, (x, y, -18), roof, seg=8), "city")
        k.tag(k.cyl(f"tower_cap{i}", r * 0.5, 2.5, (x, y, top), roof, seg=8), "city")
        for j in range(8):
            a = rnd.uniform(0, 2 * math.pi); z = rnd.uniform(top - 10, top - 0.5)
            k.tag(k.sphere(f"lamp{i}_{j}", 0.6, (x + math.cos(a) * r, y - abs(math.sin(a)) * r - 0.1, z), lamp, seg=6),
                  "lamps")
    for i, x in enumerate((-3.4, -2.2, 1.9, 3.2)):
        k.tag(k.cyl(f"lamp_post{i}", 0.04, 0.5, (x, 1.3, 0.55), roof, seg=6), "city")
        k.tag(k.sphere(f"parapet_lamp{i}", 0.13, (x, 1.3, 1.1), lamp, seg=8), "lamps")
        k.light("POINT", (x, 1.15, 1.1), color=(1.0, 0.08, 0.05), energy=40, size=0.1)
    # cyan Maya-Sabha energy vortex behind the hero: concentric emissive ribbons swirling
    cm = k.emission("cyan_m", (0.2, 1.0, 0.9), 2.2)
    cw = k.emission("cyan_w", (0.75, 1.0, 1.0), 2.6)
    for s in range(5):
        pts, ws = [], []
        for i in range(70):
            t = i / 69
            a = s * 2 * math.pi / 5 + t * 3.2 * math.pi
            r = 0.6 + 2.4 * t
            pts.append((math.cos(a) * r, 3.4 + t * 0.5, 2.0 + math.sin(a) * r))
            ws.append(0.06 + 0.3 * t)
        k.tag(k.ribbon(f"vortex{s}", pts, ws, cw if s == 0 else cm, up=(0, 1, 0)), "vortex")
    # Arjuna braced at the parapet, facing the camera below
    h = k.hero("arjuna", (0, 0, 0), face=10, pose_name="braced", tag_name="arjuna")
    A4.no_hero_subsurf()
    # radial speed lines from behind his head + embers
    sl = k.emission("speed_m", (0.85, 0.95, 1.0), 1.6)
    c = (0, 3.3, 1.9)
    for i in range(28):
        a = 2 * math.pi * i / 28 + rnd.uniform(-0.05, 0.05)
        r0, r1 = rnd.uniform(2.6, 3.4), rnd.uniform(5.0, 7.5)
        k.tag(k.ribbon(f"speed{i}", [(c[0] + math.cos(a) * r0, c[1], c[2] + math.sin(a) * r0),
                                     (c[0] + math.cos(a) * r1, c[1], c[2] + math.sin(a) * r1)], [0.12, 0.0], sl,
                       up=(0, 1, 0)), "speedlines")
    k.tag(k.motes((0, 0, 1.5), (3, 2, 2), n=70, r=(0.01, 0.03), color=(1.0, 0.45, 0.12), strength=2.5, seed=7,
                  name="embers"), "speedlines")
    # rim lights: crimson from screen left, cyan from behind right; almost no front fill
    k.light("SPOT", (-2.5, 1.8, 1.6), color=(1.0, 0.05, 0.08), energy=2500, size=0.3, target=(0, 0, 1.3), spot=60)
    k.light("SPOT", (2.2, 2.4, 2.2), color=(0.1, 1.0, 0.95), energy=800, size=0.3, target=(0, 0, 1.3), spot=60)
    k.light("AREA", (0, -3, 0.4), color=(0.3, 0.4, 0.8), energy=60, size=2, target=(0, 0, 1.2))
    k.camera((0.45, -2.6, 0.3), (0, 2, 1.9), lens=24, roll=-18)
    k.post(bloom=0.35, posterize=9, ink=1.0, ink_color=(0.0, 0.0, 0.02), contrast=16, saturation=1.25, vignette=0.4)
