"""REF-0298 Shvetatma: Bhishma on the bed of arrows (Sharasayya), solemn high angle, black-and-white ink-card look
with letterboxed art-card framing. (No Bhishma rig: Karna's rig stands in, white-washed by the monochrome grade.)"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Shvetatma: Bhishma on the Bed of Arrows (Ink Card)"
TARGET_CELL = (9, 6)
CHECKLIST = [
    dict(item="Bhishma lying on the bed of arrows", src="end_beats", tags=["karna"], min=0.05),
    dict(item="Hundreds of arrows bristling under and around him", src="mahabharata_application", tags=["arrows"], min=0.08),
    dict(item="Battlefield debris: broken wheel, banners, bows", src="atmosphere", tags=["debris"], min=0.02),
    dict(item="Solemn high-angle framing over the arrow-bed", src="camera_angle", cam=dict(pitch_max=-30)),
    dict(item="Letterboxed static art-card framing", src="camera_movement", visual=True),
    dict(item="Pure monochrome ink black / paper white, hatched shadows", src="palette / lighting", visual=True),
    dict(item="Tragic, stoic mythological gravity", src="atmosphere", visual=True),
]
VISUAL = {
    4: "pass: black letterbox bars above and below the card (camera-parented black planes; the ID pass does not count them)",
    5: "partial: paper white and ink black with posterized grey washes; ink outline pass gives line work but there is no true crosshatching, and the ink colour leaves a faint plum cast",
    6: "pass: lone figure laid out on a splayed fan of shafts, high solemn angle; head is foreshortened at the far end so the face does not read",
}


def build(k):
    rnd = random.Random(298)
    k.render_setup(samples=20, style="anime", exposure=0.6)
    k.world_sky(zenith=(0.9, 0.9, 0.9), horizon=(0.8, 0.8, 0.8), strength=1.2)
    paper = k.mat_noise("paper_ground", (0.35, 0.35, 0.35), (0.85, 0.85, 0.85), scale=2.5, rough=0.9, bump=1.0, detail=14)
    k.ground(size=80, c1=(0.4, 0.4, 0.4), c2=(0.85, 0.85, 0.85), scale=1.5, bump=1.0)
    ink = k.mat("ink_arrow", (0.03, 0.03, 0.03), rough=0.6)
    white = k.mat("white_cloth", (0.85, 0.85, 0.85), rough=0.7)
    h = k.hero("karna", (0.0, -0.9, 0.75), face=0, pose_name="stand", scale=1.0)
    h.rig.rotation_euler = (math.radians(-90), 0, 0)   # supine, head toward +Y
    k.set_mat(h.rig, k.mat("ink_skin", (0.7, 0.7, 0.7), rough=0.5))
    # the arrow bed: shafts driven up through the body from the earth, fanning outward
    A = []
    for i in range(240):
        x, y = rnd.uniform(-0.6, 0.6), rnd.uniform(-1.1, 1.1)
        base = Vector((x * 0.8, y * 1.1, 0))
        out = 1.0 if abs(x) > 0.25 else 0.3      # outer shafts splay sideways, inner ones stay under the body
        tip = base + Vector((x * rnd.uniform(1.0, 2.2) * out, rnd.uniform(-0.25, 0.25), rnd.uniform(0.55, 0.85)))
        A.append(k.arrow(tuple(base), tuple(tip), r=0.008, m=ink, head_m=ink, name=f"ar{i}"))
    for i in range(160):   # spent arrows strewn and stuck in the field around
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(1.5, 4.5)
        base = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        tip = base + Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(0.3, 0.8)))
        A.append(k.arrow(tuple(base), tuple(tip), r=0.008, m=ink, head_m=ink, name=f"fa{i}"))
    k.tag(k.join(A, "arrows"), "arrows")
    D = [k.wheel((2.2, 1.8, 0.4), r=0.8, m=ink, rim_m=white, face=30, name="broken_wheel"),
         k.bow((-1.6, 1.2, 0.05), h=1.8, m=ink, rot=(90, 0, 40), name="fallen_bow")]
    D[0].rotation_euler = (math.radians(70), 0, math.radians(30))
    for j in range(3):
        D.append(k.ribbon(f"banner{j}", [(-2.5 + j, -2.2 + j * 0.4, 0.02), (-1.8 + j, -1.6 + j * 0.3, 0.05), (-1.2 + j, -1.9 + j * 0.2, 0.02)],
                          [0.4, 0.5, 0.3], white))
    for o in D:
        k.tag(o, "debris")
    # hard graphic light: one key, ink-black shadows
    k.sun(azimuth=-40, elevation=55, color=(1, 1, 1), strength=5.0, angle=2.0)
    cam = Vector((0.5, -2.4, 3.6))
    k.camera(tuple(cam), (0, 0.1, 0.8), lens=30)
    # letterbox art-card bars (the reel's static cards sit in black bars)
    import bpy
    c = bpy.context.scene.camera
    fwd = (Vector((0, 0.1, 0.8)) - cam).normalized()
    blk = k.emission("card_black", (0, 0, 0), 0.0)
    for sgn in (1, -1):
        bar = k.plane(f"card_bar{sgn}", 2.0, 0.16, (0, 0, 0), blk)
        bar.parent = c
        bar.location = (0, sgn * 0.235, -0.35)
        k.tag(bar, "card")
    k.post(saturation=0.0, ink=1.0, posterize=5, contrast=25, grain=0.15, vignette=0.2)
