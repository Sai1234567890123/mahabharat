"""REF-0320 as a Mahabharata frame (9:16): a dark memorial gallery in Hastinapura. A terracotta-clay statue of Bhishma
lies on his Sharashayya, a bed of arrows, one hand raised in blessing, on a stone plinth; behind him a carved stone
bas-relief battle frieze, a bronze chariot-wheel sculpture leaning at the side and a tall blue-lit Vishvarupa figure
in the shadows. High-contrast theatrical spots: warm amber key beams through gallery haze, crimson ambient wash and cyan
rim accents. Slightly low heroic handheld angle."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Bhishma on the Bed of Arrows: Memorial Gallery"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Weathered clay statue of Bhishma lying on the Sharashayya", src="start_beats / end_beats", tags=["bhishma"], min=0.04,
         where="center"),
    dict(item="Bed of arrows under and piercing the statue", src="start_beats / end_beats", tags=["arrows"], min=0.01),
    dict(item="Carved stone bas-relief battle frieze behind", src="start_beats / blender_tasks", tags=["relief"], min=0.08),
    dict(item="Bronze chariot-wheel sculpture", src="start_beats / blender_tasks", tags=["wheel"], min=0.01),
    dict(item="Theatrical spotlight beams in gallery haze", src="atmosphere / lighting", tags=["beams"], min=0.02),
    dict(item="Low-angle heroic tilt on the statue", src="camera_angle", cam=dict(pitch_min=2, z_max=1.2)),
    dict(item="High-contrast theatrical spots: warm amber key, crimson wash, cyan rim", src="lighting", visual=True),
    dict(item="Stone grey, terracotta clay, antique bronze, deep crimson, electric cyan, obsidian black", src="palette", visual=True),
]
VISUAL = {6: "partial: warm amber key pools on the statue and frieze with a crimson-tinted wall and a cyan rim on the left figure, but the front fill floods the floor and plinth so the frame is mid-key orange, not high-contrast; the spot beam is a faint haze column",
          7: "partial: terracotta clay Bhishma, antique-bronze wheel, crimson wall wash and a touch of cyan read; stone grey and obsidian black are lost under the warm light, and the primitive statue reads as smooth tubes rather than sculpted clay"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(320)
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    k.world_sky(zenith=(0.004, 0.002, 0.002), horizon=(0.01, 0.004, 0.004), strength=0.5)
    floor = k.mat_noise("gallery_floor", (0.06, 0.05, 0.045), (0.14, 0.12, 0.11), scale=3, rough=0.25, bump=0.1)
    stone = k.mat_noise("relief_stone", (0.12, 0.115, 0.11), (0.3, 0.29, 0.27), scale=8, rough=0.85, bump=0.6)
    clay = k.mat_noise("terracotta", (0.32, 0.12, 0.05), (0.5, 0.24, 0.12), scale=12, rough=0.85, bump=0.7)
    bronze = k.mat("antique_bronze", (0.35, 0.22, 0.09), 0.4, metal=1.0)
    k.tag(k.plane("floor", 40, 40, (0, 0, 0), floor), "floor")
    # plinth + Bhishma lying along X, face up, right hand raised
    k.tag(k.box("plinth", (3.4, 1.4, 0.6), (0, 0, 0.3), stone), "plinth")
    J = dict(pelvis=(0, 0, 0), chest=(0.55, 0, 0.02), head=(0.92, 0, 0.06), sL=(0.6, 0.24, 0), eL=(0.35, 0.34, -0.02),
             hL=(0.12, 0.3, 0.0), sR=(0.6, -0.24, 0), eR=(0.62, -0.42, 0.3), hR=(0.7, -0.38, 0.6), pL=(-0.05, 0.12, 0),
             kL=(-0.5, 0.13, 0.04), fL=(-0.95, 0.14, 0.02), pR=(-0.05, -0.12, 0), kR=(-0.5, -0.13, 0.06), fR=(-0.95, -0.14, 0.03))
    body = a4.figure(k, J, clay, name="bhishma_body", s=1.3, head_r=0.12, muscle=1.05)
    beard = k.sphere("beard", 0.1, (1.14, 0, 0.0), clay, seg=12, scale=(1.4, 0.9, 0.6))
    crown = k.cyl("bh_crown", 0.1, 0.18, (1.2, 0, 0.07), clay, seg=10, r2=0.05, rot=(0, 90, 0))
    bh = k.join([body, beard, crown], "bhishma")
    bh.location = (-0.2, 0, 1.3)
    k.tag(bh, "bhishma")
    # the arrow bed: shafts from the plinth top up to the body, more piercing through
    shaft = k.mat("arrow_shaft", (0.2, 0.12, 0.06), 0.6)
    A = []
    for i in range(110):
        x, y = rnd.uniform(-1.4, 1.4), rnd.uniform(-0.45, 0.45)
        A.append(k.cyl(f"ar{i}", 0.008, 0.75, (x, y, 0.6), shaft, seg=5, rot=(rnd.uniform(-10, 10), rnd.uniform(-10, 10), 0)))
    for i in range(18):
        x, y = rnd.uniform(-1.2, 1.0), rnd.uniform(-0.2, 0.2)
        A.append(k.cyl(f"pierce{i}", 0.01, rnd.uniform(0.5, 0.9), (x, y, 1.35), shaft, seg=5,
                       rot=(rnd.uniform(-25, 25), rnd.uniform(-25, 25), 0)))
        A.append(k.sphere(f"fl{i}", 0.03, (x, y, 1.35 + 0.65), k.mat("fletch", (0.75, 0.7, 0.6), 0.8), seg=6, scale=(0.4, 1, 2)))
    k.tag(k.join(A, "arrows"), "arrows")
    # bas-relief battle frieze on the back wall: two registers of carved figures, chariot wheels, horses
    W = [k.box("relief_wall", (9, 0.4, 9), (0, 3.2, 4.5), stone)]
    for row, z in enumerate((1.1, 3.0)):
        for i in range(12):
            W += a4.figurine(k, (-4.1 + i * 0.75, 2.95, z), 1.4, stone, rnd, name=f"rf{row}_{i}")
        W.append(k.box(f"register{row}", (9, 0.3, 0.12), (0, 2.95, z - 0.05), stone))
    for i, x in enumerate((-3.0, 0.4, 3.2)):
        wr = k.wheel((x, 2.9, 4.9), r=0.5, spokes=12, m=stone, rim_m=stone, face=90, name=f"rwheel{i}")
        W.append(wr)
    for o in W:
        k.tag(o, "relief")
    # bronze chariot-wheel sculpture leaning at the right
    wh = k.wheel((0, 0, 0), r=1.1, spokes=16, m=bronze, rim_m=bronze, face=90, name="bronze_wheel")
    wh.location = (1.9, 1.1, 1.05)
    wh.rotation_euler = (math.radians(8), 0, math.radians(65))
    k.tag(wh, "wheel")
    # tall Vishvarupa silhouette at back left, lit cyan
    vj = dict(pelvis=(0, 0, 1.0), chest=(0, 0, 1.5), head=(0, 0, 1.82), sL=(0.25, 0, 1.55), eL=(0.55, 0, 1.8), hL=(0.7, 0, 2.15),
              sR=(-0.25, 0, 1.55), eR=(-0.55, 0, 1.8), hR=(-0.7, 0, 2.15), pL=(0.12, 0, 0.95), kL=(0.14, 0, 0.5), fL=(0.15, 0, 0.05),
              pR=(-0.12, 0, 0.95), kR=(-0.14, 0, 0.5), fR=(-0.15, 0, 0.05))
    vis = a4.figure(k, vj, k.mat("obsidian", (0.01, 0.012, 0.015), 0.3), name="vishvarupa", s=2.2)
    vis.location = (-3.2, 2.2, 0)
    k.tag(vis, "statue")
    # light: amber spots on Bhishma, crimson wash on the walls, cyan rims
    k.light("SPOT", (0.6, -1.0, 6.0), color=(1.0, 0.6, 0.25), energy=3500, size=0.3, target=(0, 0, 1.3), spot=28, blend=0.2)
    k.light("SPOT", (-1.5, 1.0, 6.5), color=(1.0, 0.55, 0.2), energy=5000, size=0.3, target=(-0.3, 2.9, 2.6), spot=60, blend=0.5)
    k.light("AREA", (0, -3, 5.5), color=(0.8, 0.03, 0.03), energy=600, size=6, target=(0, 3, 3.5))
    k.light("AREA", (0.8, -5.0, 1.6), color=(1.0, 0.45, 0.25), energy=350, size=2, target=(0, 0, 0.6))
    k.light("SPOT", (0.5, -2.5, 5.0), color=(1.0, 0.6, 0.3), energy=2500, size=0.3, target=(0, -1.6, 0), spot=40, blend=0.4)
    k.light("SPOT", (-1.5, 4.5, 5), color=(0.1, 0.9, 1.0), energy=2500, size=0.3, target=(-3.2, 2.2, 2.5), spot=25)
    k.light("SPOT", (1.5, 2.6, 2.6), color=(0.15, 0.85, 1.0), energy=800, size=0.3, target=(0, 0, 1.4), spot=35)
    for o in k.light_rays((0.6, -1.0, 6.0), (0, 0, 1.0), n=3, length=6, spread=4, width=(0.15, 0.3), color=(1.0, 0.65, 0.3),
                          strength=0.07, seed=1, name="spotbeam"):
        k.tag(o, "beams")
    for o in k.light_rays((-1.5, 4.5, 5.0), (-3.2, 2.2, 2.0), n=2, length=5, spread=4, width=(0.2, 0.3), color=(0.2, 0.9, 1.0),
                          strength=0.25, seed=2, name="cyanbeam"):
        k.tag(o, "beams")
    k.tag(k.motes((0, 0.5, 3), (3, 2, 2.5), n=40, r=(0.006, 0.015), color=(1.0, 0.75, 0.45), strength=4, seed=3, name="dust"), "beams")
    k.camera((1.2, -3.4, 0.8), (-0.1, 0.4, 1.4), lens=22, roll=-3)
    k.post(mist=(3, 14, (0.12, 0.03, 0.03), 0.25), bloom=0.5, bloom_threshold=0.9, vignette=0.4, contrast=14, saturation=1.1)
