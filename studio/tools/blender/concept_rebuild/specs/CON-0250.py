"""CON-0250 island in the clouds: lone hilltop temple with gilded gopurams above a lavender sea of cloud at dawn."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import _agent4 as a4

TITLE = "Swargarohana: Temple Island above the Cloud Sea"
TARGET_CELL = (9, 4)
CHECKLIST = [
    dict(item="Thick undulating sea of cloud filling the frame", src="description", tags=["cloudsea"], min=0.45),
    dict(item="Ridge / hilltop island piercing the clouds", src="description", tags=["ridge"], min=0.04),
    dict(item="Whitewashed temple courtyard with gilded gopuram spires", src="lighting", tags=["temple"], min=0.006),
    dict(item="Dark pine / palm silhouettes on the ridge", src="palette", tags=["trees"], min=0.004),
    dict(item="High aerial angle looking diagonally down", src="camera", cam=dict(z_min=80, pitch_max=-15)),
    dict(item="Soft diffused dawn light, gentle gold glint on spires", src="lighting", visual=True),
    dict(item="Silver-lavender mist, cloud white, dark greens, warm gold", src="palette", visual=True),
]
VISUAL = {
    5: "partial: soft diffuse lavender light and a gold glint on the gopurams; no visible dawn warmth in the sky",
    6: "pass: silver-lavender cloud sea, dark green ridge and pines, white court, warm gold spires. Ridge is a smooth dark dome (reads more like a whale-back than a forested hill); reel cells are rotated 90 deg",
}


def cloud_sea(k, size, m, seg=120, amp=6.0, seed=0):
    import bmesh
    from mathutils import noise, Vector
    bm = bmesh.new()
    vs = []
    for j in range(seg + 1):
        row = []
        for i in range(seg + 1):
            x, y = (i / seg - 0.5) * size, (j / seg - 0.5) * size
            h = noise.fractal(Vector((x / 55 + seed, y / 55, 0.5)), 1.0, 2.0, 5)
            row.append(bm.verts.new((x, y, max(h, -0.3) * amp)))
        vs.append(row)
    for j in range(seg):
        for i in range(seg):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    return k.mesh_obj("cloudsea", bm, m, smooth=True)


def build(k):
    rnd = random.Random(250)
    k.render_setup(samples=20, style="photoreal", exposure=-0.2)
    k.world_sky(zenith=(0.55, 0.56, 0.68), horizon=(0.85, 0.82, 0.88), strength=1.4)
    cm = k.mat_noise("cloud_m", (0.32, 0.32, 0.42), (0.62, 0.62, 0.72), scale=0.03, rough=1.0, bump=0.6, detail=8)
    sea = cloud_sea(k, 1600, cm, amp=22, seg=200)
    k.tag(sea, "cloudsea")
    forest = k.mat_noise("forest", (0.01, 0.025, 0.015), (0.05, 0.08, 0.05), scale=0.3, rough=0.9, bump=0.8)
    ridge = k.sphere("ridge", 1.0, (0, 0, -8), forest, seg=48, scale=(90, 30, 22))
    ridge.rotation_euler = (0, 0, math.radians(35))
    k.displace(ridge, 0.08, 0.25, seed=2)
    k.tag(ridge, "ridge")
    # temple compound on the crest
    white = k.mat("whitewash", (0.82, 0.8, 0.78), rough=0.7)
    gold = k.mat("gopuram_gold", (0.85, 0.6, 0.25), rough=0.3, metal=1.0)
    T = [k.box("court_wall", (34, 22, 3), (0, 0, 1.5), white),
         k.box("court_floor", (32, 20, 0.5), (0, 0, 2.6), k.mat("court_floor", (0.6, 0.5, 0.45), rough=0.8))]
    for j, (x, y, h) in enumerate([(-10, 0, 14), (6, 0, 18), (16, 4, 9)]):
        T.append(k.spire((x, y, 3), h=h, r=h * 0.2, m=gold, tiers=7, name=f"gopuram{j}"))
    T.append(k.box("mandapa", (8, 6, 4), (-1, 2, 5), white))
    temple = k.join(T, "temple")
    temple.location = (0, 0, 13)
    temple.rotation_euler = (0, 0, math.radians(35))
    k.tag(temple, "temple")
    pm = k.mat("palm_dark", (0.01, 0.03, 0.015), rough=0.8)
    for j, (x, y) in enumerate([(-28, -20), (-34, -14), (-20, -26), (30, 26), (-40, -30)]):
        p = a4.palm(k, (x, y, 10), h=rnd.uniform(14, 20), m=pm, lean=rnd.uniform(-8, 8), seed=j, name=f"palm{j}")
        k.tag(p, "trees")
    for j in range(18):
        u = rnd.uniform(-60, -18)
        t = k.cyl(f"pine{j}", 3.5, 18, (u * 0.82 + rnd.uniform(-6, 6), u * 0.57 + rnd.uniform(-6, 6), 4), pm, seg=8, r2=0.2)
        k.tag(t, "trees")
    k.sun(azimuth=120, elevation=10, color=(1.0, 0.8, 0.6), strength=1.5, angle=8)
    k.camera((-130, -170, 150), (5, 5, 5), lens=40)
    k.post(mist=(150, 600, (0.72, 0.72, 0.82), 0.5), contrast=5, saturation=0.95, vignette=0.15)
