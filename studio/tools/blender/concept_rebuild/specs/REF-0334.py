"""REF-0334 end beat as a Mahabharata frame (9:16): Hanuman (the vanara on Arjuna's banner, Bhima's brother) stands
in a misty Himalayan valley holding the whole uprooted Dronagiri peak overhead with both hands: tree-covered rock
with waterfalls spilling off it, snowy ranges behind. Low-to-level wide reveal shot through out-of-focus yellow and
pink wildflowers with green firefly bokeh. Soft overcast daylight, emerald greens, slate rock, warm brown fur.
(No Hanuman rig exists: the figure is built from primitives.)"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Hanuman Raises Dronagiri"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Muscular Hanuman beneath, holding the peak aloft with both hands", src="end_beats", tags=["hanuman"], min=0.02, where="center"),
    dict(item="Tree-covered mossy mountain peak lifted overhead", src="end_beats / blender_tasks", tags=["mountain"], min=0.08, where="upper_half"),
    dict(item="Waterfalls cascading off the lifted peak", src="middle_beats / vfx", tags=["waterfall"], min=0.003),
    dict(item="Out-of-focus yellow and pink wildflowers in the foreground", src="start_beats / blender_tasks", tags=["flowers"], min=0.01, where="bottom"),
    dict(item="Glowing green firefly bokeh in the foreground", src="vfx_elements", tags=["bokeh"], min=0.002),
    dict(item="Snowy ranges and mist behind", src="end_beats / atmosphere", tags=["peaks"], min=0.03),
    dict(item="Low-to-level wide heroic reveal with shallow depth of field", src="camera_angle / shot_scale", cam=dict(z_max=3.0, pitch_min=5, lens_max=35, dof=True)),
    dict(item="Soft overcast misty daylight; emerald greens, yellow/pink flowers, slate rock, ice-white snow, warm brown fur", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: soft grey overcast light, slate rock, dark moss and pines, yellow/pink flowers and warm brown-gold fur read; waterfalls are faint short streaks, snow on the far ranges is grey in the mist, and the primitive vanara body reads as a toy figure, not photoreal fur"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(334)
    k.render_setup(samples=20, style="photoreal", exposure=-0.6)
    k.world_sky(zenith=(0.45, 0.52, 0.6), horizon=(0.8, 0.84, 0.86), ground=(0.12, 0.15, 0.08), strength=0.9,
                sun_dir=(-0.4, 0.6, 0.6), sun_color=(1.0, 0.95, 0.85), sun_glow=0.0)
    k.sun(azimuth=150, elevation=40, color=(1.0, 0.95, 0.88), strength=2.2, angle=12)
    k.ground(size=600, c1=(0.05, 0.12, 0.04), c2=(0.1, 0.2, 0.06), scale=0.4, bump=0.4)
    cam = Vector((0, -32, 0.8))
    # Hanuman: primitive giant, legs planted, both arms straight up
    fur = k.mat_noise("hanu_fur", (0.22, 0.1, 0.04), (0.42, 0.22, 0.09), scale=30, rough=0.75, bump=0.3)
    dhoti = k.mat("hanu_dhoti", (0.85, 0.38, 0.05), 0.6)
    gold = k.mat("hanu_gold", (0.8, 0.58, 0.2), 0.3, metal=1.0)
    skin = k.mat("hanu_face", (0.5, 0.25, 0.12), 0.6)
    J = dict(pelvis=(0, 0, 0.95), chest=(0, 0, 1.45), head=(0, -0.02, 1.76), sL=(0.26, 0, 1.52), eL=(0.36, 0, 1.95), hL=(0.32, 0, 2.35),
             sR=(-0.26, 0, 1.52), eR=(-0.36, 0, 1.95), hR=(-0.32, 0, 2.35), pL=(0.13, 0, 0.9), kL=(0.27, -0.06, 0.5), fL=(0.33, 0, 0.05),
             pR=(-0.13, 0, 0.9), kR=(-0.27, -0.06, 0.5), fR=(-0.33, 0, 0.05))
    body = a4.figure(k, J, fur, cloth=dhoti, armor=None, name="hanu_body", s=1.0, head_r=0.13, muscle=1.4)
    tail = a4.tube(k, [(0, 0.12, 0.95), (0.3, 0.45, 0.7), (0.55, 0.6, 1.1), (0.5, 0.5, 1.5)], 0.05, 0.025, fur, name="tail")
    P = [body, tail,
         k.sphere("muzzle", 0.07, (0, -0.12, 1.72), skin, seg=14, scale=(1.1, 0.8, 0.75)),
         k.cyl("crown", 0.1, 0.2, (0, -0.02, 1.86), gold, seg=12, r2=0.03),
         k.torus("mala", 0.2, 0.02, (0, -0.06, 1.38), gold, rot=(70, 0, 0), seg=32, minor=6),
         k.torus("armletL", 0.085, 0.02, (0.31, 0, 1.75), gold, seg=20, minor=6),
         k.torus("armletR", 0.085, 0.02, (-0.31, 0, 1.75), gold, seg=20, minor=6)]
    hanu = k.join(P, "hanuman")
    S = 5.5
    hanu.scale = (S, S, S)
    k.tag(hanu, "hanuman")
    top = 2.35 * S
    # the lifted Dronagiri: displaced rock mass, mossy, pines on top, waterfalls off the edge
    rock = k.mat_noise("mt_rock", (0.06, 0.065, 0.07), (0.16, 0.17, 0.17), scale=2, rough=0.85, bump=0.8)
    moss = k.mat_noise("mt_moss", (0.02, 0.06, 0.02), (0.09, 0.12, 0.08), scale=6, rough=0.9, bump=0.5)
    base = k.sphere("mt_base", 1.0, (0, 0, 0), rock, seg=48, scale=(10.0, 7.0, 4.0))
    base.data.transform(base.matrix_basis); base.matrix_basis.identity()
    base.location = (0, 1.0, top + 3.0)
    k.displace(base, 3.0, 4.0, seed=3)
    crest = k.sphere("mt_crest", 1.0, (0, 0, 0), moss, seg=48, scale=(8.5, 6.0, 6.0))
    crest.data.transform(crest.matrix_basis); crest.matrix_basis.identity()
    crest.location = (1.0, 1.5, top + 7.0)
    k.displace(crest, 2.6, 3.5, seed=4)
    spire = k.cyl("mt_spire", 4.0, 7.0, (0, 0, 0), rock, seg=24, r2=0.6)
    spire.location = (-1.5, 2.5, top + 10.0)
    k.displace(spire, 1.4, 2.0, seed=6)
    M = [base, crest, spire]
    pine = k.mat("pine", (0.02, 0.07, 0.03), 0.8)
    for i in range(45):
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(2.0, 8.5)
        x, y = 1.0 + math.cos(a) * r, 1.5 + math.sin(a) * r * 0.7
        z = top + 7.0 + 5.2 * math.sqrt(max(0.0, 1 - (r / 9.0) ** 2)) - 0.6
        M.append(k.cyl(f"pine{i}", rnd.uniform(0.5, 0.8), rnd.uniform(2.0, 3.4), (x, y, z), pine, seg=8, r2=0.0))
    for i in range(10):
        x0, y0 = rnd.uniform(-6, 6), rnd.uniform(-2, 3)
        M.append(a4.tube(k, [(x0, y0, top + 0.6), (x0 + rnd.uniform(-0.6, 0.6), y0, top - 0.6), (x0 + rnd.uniform(-1, 1), y0, top - rnd.uniform(1.2, 2.4))],
                         0.18, 0.04, k.mat("root", (0.12, 0.07, 0.04), 0.9), name=f"root{i}", seg=6))
    for o in M:
        k.tag(o, "mountain")
    wm = a4.soft_glow("water_m", (0.85, 0.92, 1.0), 2.2, 0.5, noise=0.4)
    for j, (x, z0) in enumerate(((-6.5, top + 7), (5.5, top + 8.5), (-2.5, top + 6))):
        pts = [(x + 0.2 * math.sin(t * 3), -5.2 - 0.6 * t, z0 - 9.0 * t) for t in [i / 8 for i in range(9)]]
        w = k.ribbon(f"fall{j}", pts, [0.5 + 0.6 * t for t in [i / 8 for i in range(9)]], wm, up=(0, 1, 0))
        w.visible_shadow = False
        k.tag(w, "waterfall")
    for i in range(30):
        c = k.box(f"deb{i}", [rnd.uniform(0.15, 0.5)] * 3, (rnd.uniform(-8, 8), rnd.uniform(-3, 4), top - rnd.uniform(0.5, 7)), rock,
                  rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90)))
        k.tag(c, "mountain")
    # snowy ranges + mist behind
    k.tag(k.mountains((0, 160, 0), 320, 70, depth=60, m=k.mat_noise("himal", (0.35, 0.4, 0.45), (0.9, 0.92, 0.95), scale=0.5,
                                                                    rough=0.7, bump=0.5), seed=5, peaks=9), "peaks")
    for i in range(5):
        mm = k.disc(f"mist{i}", rnd.uniform(30, 45), (rnd.uniform(-60, 60), rnd.uniform(60, 90), rnd.uniform(0, 8)),
                    a4.soft_glow(f"mist{i}_m", (0.82, 0.86, 0.9), 0.5, 1.4, noise=0.6), rot=(90, 0, 0))
        mm.visible_shadow = False
        k.tag(mm, "peaks")
    # valley trees either side
    leaf = k.mat_noise("leaf_m", (0.03, 0.1, 0.03), (0.07, 0.18, 0.05), scale=2, rough=0.9, bump=0.3)
    bark = k.mat("bark_m", (0.06, 0.04, 0.03), 0.9)
    for i, (x, y) in enumerate(((-16, 10), (17, 14), (-22, 30), (24, 34))):
        o = k.tree((x, y, 0), h=12, trunk_r=0.5, canopy_r=5, bark=bark, leaf=leaf, seed=i, name=f"tree{i}")
    # foreground wildflowers (blurred by DOF) and green bokeh
    stem = k.mat("stem_m", (0.05, 0.15, 0.04), 0.8)
    k.grass((0, -28.0), (3.0, 1.5), n=900, h=(0.25, 0.7), m=stem, seed=2)
    yel = k.mat("flower_y", (1.0, 0.8, 0.08), 0.5)
    pink = k.mat("flower_p", (1.0, 0.45, 0.6), 0.5)
    for nm, m, n, c in (("flowers_y", yel, 140, (0, -28.0)), ("flowers_p", pink, 60, (0.5, -28.3))):
        f = a4.flower_meadow(k, c, (2.6, 1.4), n, m, r=(0.03, 0.06), seed=len(nm))
        f.location.z += 0.25
        k.tag(f, "flowers")
    k.tag(k.motes((0, -27, 1.6), (3.5, 2.5, 1.6), n=40, r=(0.02, 0.05), color=(0.35, 1.0, 0.2), strength=4, seed=3, name="bokeh"), "bokeh")
    k.light("AREA", (6, -30, 14), color=(0.85, 0.9, 1.0), energy=9000, size=12, target=(0, 0, 10))
    k.light("POINT", (0, -6, 4), color=(1.0, 0.75, 0.5), energy=2500, size=2)
    k.camera(tuple(cam), (0, 0, 14), lens=28, dof_target=(0, 0, 10), fstop=1.2)
    k.post(mist=(40, 220, (0.78, 0.83, 0.86), 0.35), bloom=0.4, vignette=0.25, saturation=1.1, contrast=8)
