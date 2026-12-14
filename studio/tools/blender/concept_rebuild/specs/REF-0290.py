"""REF-0290 as a Mahabharata frame (9:16): Karna (rig, braced) ignites inside a long wooden corridor of the Hastinapura
palace: mahogany posts, cream lattice screen panels, polished floor. A gold-orange flame aura and a rainbow rim smear
burst off him and bounce on the glossy boards; dust hangs in the warm air. Low eye-level three-quarter look down the
corridor, cel-shaded with additive glow."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Karna ignites in the palace corridor"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior in a braced power-up stance (Karna)", src="middle_beats / shot_scale", tags=["karna"], min=0.04),
    dict(item="Modular wooden corridor: mahogany posts and beams", src="blender_tasks", tags=["corridor"], min=0.2),
    dict(item="Cream lattice screen panels lining the walls", src="blender_tasks / palette", tags=["screens"], min=0.06),
    dict(item="Hand-drawn flame ribbons and rainbow rim smear off the character", src="vfx_elements", tags=["fx"],
         min=0.04),
    dict(item="Glossy floor reflecting the character's glow", src="blender_tasks / lighting", tags=["floor"], min=0.06,
         where="bottom"),
    dict(item="Low eye-level three-quarter view down the corridor", src="camera_angle", cam=dict(lens_max=35)),
    dict(item="Warm mahogany and cream ambient vs blazing amber-gold and rainbow rim", src="lighting / palette",
         visual=True),
    dict(item="Cel-shaded hall with additive glow, mist and dust", src="art_style / atmosphere", visual=True),
]
VISUAL = {
    6: "pass: warm mahogany beams, cream glowing lattice panels, amber flame tongues and a full rainbow arc on Karna, orange bounce on the glossy boards",
    7: "partial: posterize + ink give a cel look with glow and fine dust, but the flames read as flat orange cards, not drawn smoke; a fill light's reflection leaves a pale blob on the floor at the bottom; no shoji (Japanese) detail on purpose, Indian lattice instead",
}


def build(k):
    import _agent4 as A4
    rnd = random.Random(290)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.1, 0.07, 0.05), horizon=(0.2, 0.14, 0.09), ground=(0.05, 0.03, 0.02), strength=0.6)
    maho = k.mat_noise("mahogany", (0.12, 0.04, 0.02), (0.28, 0.1, 0.04), scale=14, rough=0.55, bump=0.3)
    floor = k.mat("floor_gloss", (0.16, 0.06, 0.025), rough=0.12)
    screen = A4.jali_mat("screen_m", color=(0.92, 0.84, 0.66), scale=7.0, hole=0.25)
    glowpanel = k.emission("panel_light", (1.0, 0.82, 0.55), 1.2)
    green = k.mat("emerald", (0.02, 0.32, 0.12), rough=0.5)
    W, L = 3.6, 30
    k.tag(k.plane("floor", W + 0.4, L, (0, L / 2 - 3, 0.0), floor), "floor")
    k.tag(k.box("ceiling", (W + 0.6, L, 0.2), (0, L / 2 - 3, 3.3), maho), "corridor")
    for i in range(16):
        y = -3 + i * 2.0
        for sx in (-1, 1):
            x = sx * W / 2
            k.tag(k.box(f"post{i}_{sx}", (0.2, 0.2, 3.2), (x, y, 1.6), maho), "corridor")
            if i < 15:
                # backlit glow sheet behind each lattice panel, panel in front
                k.tag(k.plane(f"glow{i}_{sx}", 1.8, 2.3, (x + sx * 0.12, y + 1.0, 1.55), glowpanel, rot=(90, 0, 90)),
                      "screens")
                k.tag(k.box(f"screen{i}_{sx}", (0.04, 1.8, 2.3), (x, y + 1.0, 1.55), screen), "screens")
                k.tag(k.box(f"rail{i}_{sx}", (0.12, 1.8, 0.25), (x, y + 1.0, 0.2), green if i % 2 else maho), "corridor")
                k.tag(k.box(f"lintel{i}_{sx}", (0.16, 1.8, 0.22), (x, y + 1.0, 2.82), maho), "corridor")
        k.tag(k.box(f"beam{i}", (W + 0.4, 0.22, 0.26), (0, y, 3.1), maho), "corridor")
    k.tag(k.box("end_wall", (W, 0.2, 3.3), (0, L - 3.2, 1.65), screen), "screens")
    # Karna braced, facing three-quarter toward camera
    h = k.hero("karna", (0, 4.5, 0), face=-25, pose_name="braced", tag_name="karna")
    A4.no_hero_subsurf()
    # flame ribbons rising off him and a rainbow rim arc
    fo = k.emission("flame_o", (1.0, 0.28, 0.02), 1.0)
    fy = k.emission("flame_y", (1.0, 0.6, 0.08), 1.2)
    for i in range(22):
        a = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(0.25, 0.55)
        x0, y0 = math.cos(a) * r0, 4.5 + math.sin(a) * r0 * 0.5 + 0.2
        hgt = rnd.uniform(1.2, 2.8)
        pts, ws = [], []
        for j in range(9):
            t = j / 8
            pts.append((x0 + math.copysign(0.35 * t * t, x0) + 0.08 * math.sin(t * 5 + i), y0, t * hgt))
            ws.append(0.22 * (1 - t) ** 0.8 + 0.015)
        k.tag(k.ribbon(f"flame{i}", pts, ws, fy if i % 3 == 0 else fo, up=(0, 1, 0)), "fx")
    rainbow = [(1.0, 0.1, 0.1), (1.0, 0.5, 0.05), (1.0, 0.95, 0.2), (0.2, 1.0, 0.3), (0.1, 0.6, 1.0), (0.6, 0.2, 1.0)]
    for i, c in enumerate(rainbow):
        k.tag(k.smear((0, 4.75 + 0.01 * i, 1.15), 1.05 + 0.07 * i, 10, 170, width=0.07, color=c, strength=1.4,
                      plane_rot=(90, 0, 0), name=f"rainbow{i}"), "fx")
    k.tag(k.motes((0, 7, 1.6), (1.5, 5, 1.4), n=220, r=(0.004, 0.01), color=(1.0, 0.8, 0.5), strength=1.5, seed=5,
                  name="dust"), "fx")
    k.light("POINT", (0, 4.2, 1.1), color=(1.0, 0.6, 0.2), energy=500, size=0.4)
    k.light("POINT", (0.3, 3.6, 2.4), color=(1.0, 0.75, 0.3), energy=150, size=0.3)
    k.light("AREA", (1.0, 1.0, 2.6), color=(1.0, 0.85, 0.65), energy=80, size=1.5, target=(0, 4.5, 1.2))
    k.camera((0.9, 0.9, 0.95), (-0.1, 8.0, 1.4), lens=26)
    k.post(mist=(3, 25, (0.55, 0.35, 0.18), 0.35), bloom=0.4, posterize=10, ink=0.8, ink_color=(0.06, 0.02, 0.0),
           contrast=10, saturation=1.15, vignette=0.3)
