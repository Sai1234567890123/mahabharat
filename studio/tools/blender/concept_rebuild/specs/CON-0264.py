"""CON-0264 Vishwaroopa at cosmic scale: extreme wide shot, a curved obsidian planetary horizon on the left edge, a
towering four-armed Krishna silhouette in deep space, backlit by a self-luminous nebula core and a blazing golden
Sudarshana Chakra. Tilted cosmic perspective. Cobalt, astral violet, stardust white, solar gold."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Vishwaroopa over the Planet's Edge"
CHECKLIST = [
    dict(item="Towering four-armed cosmic Krishna silhouette", src="description / lighting", tags=["krishna"], min=0.04),
    dict(item="Curved planetary horizon on the left edge", src="description", tags=["planet"], min=0.06, where="left"),
    dict(item="Glowing golden Sudarshana Chakra backlighting the figure", src="lighting / vfx", tags=["chakra"], min=0.01),
    dict(item="Self-luminous nebula core and swirling galactic portal", src="lighting / description", tags=["nebula"], min=0.1),
    dict(item="Stardust and drifting celestial bodies", src="style atmosphere / vfx", tags=["stars"], min=0.002),
    dict(item="Tilted cosmic perspective, extreme wide lens", src="camera", cam=dict(lens_max=28)),
    dict(item="Self-luminous nebula and golden chakra backlight carve the colossal silhouette", src="lighting", visual=True),
    dict(item="Deep cobalt, astral violet, stardust white, obsidian horizon, burning solar gold", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: blazing gold chakra and violet-blue nebula backlight the colossal figure; the figure is lit grey-blue rather than a dark carved silhouette and the second pair of arms does not read (four-armed form fails at thumbnail)",
          7: "partial: cobalt void, violet nebula, stardust white, solar gold all present; the obsidian planet edge on the left is dark but its left limb is lost in black, only a blue sheen marks the curve"}


def build(k):
    import bpy
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(64)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.006, 0.025), horizon=(0.01, 0.012, 0.04), strength=1.0, stars=6.0, star_color=(0.85, 0.9, 1.0))
    cam = Vector((0, 0, 0))
    # nebula core and galactic portal behind the deity
    N = [a4.spiral_galaxy(k, (20, 700, 60), 260, cam, color=(0.35, 0.3, 1.0), core=(1.0, 0.85, 0.6), strength=1.4, tilt=30, name="portal")]
    for i, (p, r, c) in enumerate((((-150, 650, 150), 200, (0.5, 0.2, 0.85)), ((200, 680, -40), 220, (0.15, 0.3, 1.0)),
                                   ((40, 660, 260), 180, (0.6, 0.3, 0.9)), ((0, 640, 40), 140, (0.4, 0.65, 1.0)))):
        N.append(k.disc(f"nebula{i}", r, p, a4.soft_glow(f"neb{i}", c, 3.0, 1.4, noise=0.9), rot=(90, 0, 0)))
    for o in N:
        o.visible_shadow = False
        k.tag(o, "nebula")
    # curved obsidian planet on the left edge with a thin atmospheric rim
    pc = Vector((-430, 330, -230))
    pl = k.sphere("planet", 420, tuple(pc), k.mat_noise("obsidian_rock", (0.006, 0.006, 0.01), (0.03, 0.028, 0.04), scale=8, rough=0.5),
                  seg=128)
    k.tag(pl, "planet")
    k.light("AREA", tuple(pc + Vector((150, 520, 300))), color=(0.4, 0.6, 1.0), energy=2e7, size=80, target=tuple(pc))
    # moons / drifting bodies and stardust
    for i, (p, r) in enumerate((((140, 420, 120), 10), ((-60, 500, 210), 6), ((170, 380, -60), 4))):
        k.tag(k.sphere(f"moon{i}", r, p, k.mat("moon_m", (0.1, 0.1, 0.14), 0.6), seg=48), "stars")
    k.tag(k.motes((0, 300, 50), (250, 100, 160), n=500, r=(0.3, 0.9), color=(0.85, 0.9, 1.0), strength=10, seed=5, name="stardust"),
          "stars")
    # colossal Krishna, obsidian-blue silhouette, standing on the void
    sil = k.mat("obsidian_skin", (0.02, 0.03, 0.07), 0.35, metal=0.3)
    K = Vector((40, 300, -120))
    S = 90.0
    h = k.hero("krishna", tuple(K), face=0, pose_name="arms_raised", scale=S, tag_name="krishna", silhouette=sil)
    bpy.context.view_layer.update()
    neck = a4.head_point(h, 0.0)
    for sx in (-1, 1):   # second pair of arms, held out at the sides
        arm = a4.tube(k, [neck + Vector((sx * 10, -6, -10)), neck + Vector((sx * 34, -14, -26)), neck + Vector((sx * 54, -18, -16))],
                      5.0, 3.0, sil, name=f"arm2_{sx}")
        k.tag(arm, "krishna")
    # Sudarshana Chakra blazing behind the head
    hc = a4.head_point(h, 0.5)
    ch = a4.chakra(k, hc + Vector((0, 30, 2)), 42, cam, color=(1.0, 0.72, 0.25), strength=25, teeth=24)
    ha = k.halo(tuple(hc + Vector((0, 36, 2))), 70, color=(1.0, 0.65, 0.2), strength=4, face_to=cam, rings=2, rays=16, name="aura")
    k.tag(ch, "chakra"); k.tag(ha, "chakra")
    k.light("POINT", tuple(hc + Vector((0, 30, 0))), color=(1.0, 0.7, 0.3), energy=2e6, size=20)
    k.light("AREA", tuple(K + Vector((-80, 40, 120))), color=(0.4, 0.55, 1.0), energy=8e6, size=60, target=tuple(K + Vector((0, 0, 40))))
    k.camera(tuple(cam), (-10, 300, 20), lens=22, roll=-12)
    k.post(bloom=0.8, bloom_threshold=0.85, vignette=0.35, contrast=8, saturation=1.15)
