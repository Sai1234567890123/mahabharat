"""REF-0325 reel rebuild (original scene): documentary aerial over an Indraprastha / Maya Sabha style tiered granite
vimana, ~68 m, crowned by a domed shikhara and golden kalasha, in a walled stone courtyard with a gopuram, set in
green paddy fields with palms. Infographic overlays: a cyan height gauge with ticks beside the tower, cyan contour
outlines on the tiers, and a translucent violet construction ramp hologram running in from the fields to the top.
Partial wooden scaffolding and tiny oxen teams on one side. Clean bright daylight, sky blue."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Indraprastha vimana: documentary aerial with hologram overlays"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tiered granite vimana tower in a stone courtyard", src="start_beats / blender_tasks", tags=["vimana"], min=0.08,
         where="center"),
    dict(item="Golden kalasha on the domed crown", src="start_beats", tags=["kalasha"], min=0.001),  # lowered: a 9 m finial on a 70 m tower in a regional aerial
    dict(item="Lush green fields around the temple", src="middle_beats / palette", tags=["fields"], min=0.08),
    dict(item="Cyan height overlay and contour outlines", src="start_beats / vfx", tags=["holo_cyan"], min=0.004),
    dict(item="Translucent violet ramp hologram", src="middle_beats / vfx", tags=["holo_ramp"], min=0.01),
    dict(item="Aerial isometric documentary view", src="camera_angle", cam=dict(pitch_max=-15, z_min=40)),
    dict(item="Warm granite ochre, field green, sky blue, glowing cyan/violet holograms in clean daylight",
         src="palette / lighting", visual=True),
    dict(item="Clean stylized-realistic documentary CGI with infographic overlays", src="art_style", visual=True),
]
VISUAL = {6: "pass: warm granite-ochre tiered vimana and gopuram, green paddy fields, gold kalasha, cyan gauge and tier contours, violet ramp hologram in clean daylight; little sky in frame",
          7: "partial: clean documentary CGI with readable infographic overlays, but the ramp hologram stops in mid-air at the frame edge, the 68 m label is cropped, and oxen/workers are too small to read"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(325)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.18, 0.36, 0.75), horizon=(0.7, 0.8, 0.9), ground=(0.3, 0.35, 0.25), strength=0.9)
    k.sun(azimuth=-40, elevation=48, color=(1.0, 0.93, 0.82), strength=3.4)

    granite = k.mat_noise("granite", (0.42, 0.3, 0.17), (0.56, 0.42, 0.26), scale=0.8, rough=0.85, bump=0.3)
    gold = k.mat("gold", (0.95, 0.65, 0.18), rough=0.25, metal=1.0)
    # fields: green paddies in patches with darker bunds
    k.tag(k.ground(size=900, c1=(0.08, 0.22, 0.04), c2=(0.18, 0.36, 0.08), scale=0.05, bump=0.1), "fields")
    for i in range(40):
        x, y = rnd.uniform(-260, 260), rnd.uniform(-200, 400)
        if abs(x) < 70 and abs(y) < 80:
            continue
        c = rnd.choice([(0.12, 0.32, 0.05), (0.2, 0.42, 0.08), (0.28, 0.4, 0.1)])
        k.tag(k.plane(f"paddy{i}", rnd.uniform(25, 50), rnd.uniform(20, 45), (x, y, 0.03 + 0.01 * i), k.mat(f"pad{i}", c, rough=0.6)),
              "fields")
    # courtyard: paving, enclosure wall, gopuram on the near side
    k.tag(k.box("court", (120, 140, 0.6), (0, 10, 0.0), k.mat_noise("paving", (0.24, 0.18, 0.11), (0.32, 0.24, 0.15), scale=0.4)),
          "court")
    for sx, sy, w, d in ((0, -60, 120, 2), (0, 80, 120, 2), (-60, 10, 2, 140), (60, 10, 2, 140)):
        k.tag(k.box(f"wall{sx}{sy}", (w, d, 6), (sx, sy, 3), granite), "court")
    k.tag(a4.gopuram(k, (0, -60, 0), 0.8, granite, storeys=6), "court")

    # the vimana: base, 13 receding tiers with cornices, octagon-ish dome, golden kalasha
    P = [k.box("vb", (32, 32, 14), (0, 10, 7), granite)]
    for j in range(-3, 4):
        P.append(k.box(f"vb_pil{j}", (1.6, 33, 12), (j * 4.4, 10, 7), granite))
    z = 14
    contours = []
    for i in range(13):
        f = 1 - i / 14
        s = 30 * f + 4
        P.append(k.box(f"vt{i}", (s, s, 2.6), (0, 10, z + 1.3), granite))
        P.append(k.box(f"vc{i}", (s + 1.4, s + 1.4, 0.8), (0, 10, z + 3.0), granite))
        contours.append((s + 1.5, z + 3.0))
        z += 3.4
    P.append(k.box("vneck", (8, 8, 2), (0, 10, z + 1), granite))
    P.append(k.sphere("vdome", 6.5, (0, 10, z + 4.2), granite, seg=8, scale=(1, 1, 0.75)))
    k.tag(k.join(P, "vimana"), "vimana")
    k.tag(k.join([k.cyl("kal0", 1.6, 2.6, (0, 10, z + 8.6), gold, seg=16, r2=1.5),
                  k.sphere("kal1", 2.1, (0, 10, z + 12.0), gold, seg=16),
                  k.cyl("kal2", 0.8, 4.0, (0, 10, z + 13.4), gold, seg=12, r2=0.05)], "kalasha"), "kalasha")
    top = z + 17.4
    # small mandapa in front of the vimana
    k.tag(k.box("mandapa", (22, 30, 9), (0, -18, 4.5), granite), "vimana")
    k.tag(a4.pyramid_roof(k, (0, -18, 9), base=22, h=10, tiers=6, m=granite, name="mroof"), "vimana")

    # cyan height gauge with ticks, and contour outlines on the tiers
    cyan = k.emission("cyan_holo", (0.1, 0.95, 1.0), 4.0)
    gx, gy = 26, -4
    H = [k.box("gauge", (0.5, 0.5, top), (gx, gy, top / 2), cyan)]
    for t in range(0, int(top) + 1, 10):
        H.append(k.box(f"tick{t}", (3.5 if t % 20 == 0 else 2.0, 0.4, 0.4), (gx, gy, t), cyan))
    H.append(k.box("gauge_top", (8, 0.4, 0.5), (gx - 3, gy, top), cyan))
    for i, (s, cz) in enumerate(contours[::2]):
        for (dx, dy, w, d) in ((0, -s / 2, s, 0.25), (0, s / 2, s, 0.25), (-s / 2, 0, 0.25, s), (s / 2, 0, 0.25, s)):
            H.append(k.box(f"cont{i}_{dx}_{dy}", (w, d, 0.25), (dx, 10 + dy, cz + 0.45), cyan))
    k.tag(k.join(H, "holo_cyan"), "holo_cyan")
    cu = bpy.data.curves.new("hlabel", "FONT"); cu.body = "68 m"; cu.size = 7.0
    lab = bpy.data.objects.new("hlabel", cu); bpy.context.scene.collection.objects.link(lab)
    lab.data.materials.append(cyan)
    lab.location = (gx + 3, gy - 2, top - 3)
    lab.rotation_euler = (math.radians(70), 0, math.radians(30))
    k.tag(lab, "holo_cyan")

    # violet construction ramp hologram from the far fields up to the top tiers
    violet = a4.spectral_mat("ramp_holo", (0.65, 0.2, 1.0), strength=3.0, base=0.5, blend=0.3)
    L = 200.0
    ang = math.atan2(top - 8, L)
    ramp = k.box("ramp", (L, 30, 3.0), (0, 0, 0), violet)
    ramp.rotation_euler = (0, -ang, 0)
    ramp.location = (-16 - L / 2 * math.cos(ang), 4, (top - 8) / 2)
    ramp.visible_shadow = False
    k.tag(ramp, "holo_ramp")
    redge = k.emission("ramp_edge", (0.75, 0.35, 1.0), 3.0)
    for sx in (-1, 1):
        e = k.box(f"ramp_edge{sx}", (L, 0.7, 0.7), (0, 0, 0), redge)
        e.rotation_euler = (0, -ang, 0)
        e.location = (-16 - L / 2 * math.cos(ang), 4 + sx * 15, (top - 8) / 2 + 1.6)
        k.tag(e, "holo_ramp")

    # timber scaffolding on the left face, oxen teams and workers as tiny dark figures
    tim = k.mat("timber", (0.4, 0.26, 0.12), rough=0.85)
    S = []
    for i in range(6):
        for j in range(7):
            S.append(k.cyl(f"sc_v{i}_{j}", 0.25, 6, (-20, -4 + i * 5.6, j * 6), tim, seg=6))
            S.append(k.box(f"sc_h{i}_{j}", (0.4, 5.6, 0.4), (-20, -1.2 + i * 5.6, j * 6 + 5.8), tim))
    k.tag(k.join(S, "scaffold"), "scaffold")
    ox = k.mat("ox", (0.75, 0.7, 0.62), rough=0.8)
    for i in range(10):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-50, -30)
        k.box(f"ox{i}", (1.0, 2.2, 1.3), (x, y, 1.2), ox)
    a4.palm(k, (-75, -20, 0), h=16, m=k.mat("palm_leaf", (0.1, 0.3, 0.06), rough=0.8), seed=1, name="palmA")
    for i in range(14):
        a4.palm(k, (rnd.choice([-1, 1]) * rnd.uniform(70, 110), rnd.uniform(-80, 120), 0), h=rnd.uniform(12, 18),
                m=k.mat(f"palm_leaf{i}", (0.1, 0.3, 0.06), rough=0.8), seed=i + 2, name=f"palm{i}")

    k.camera((70, -105, 125), (-8, 8, 26), lens=36)
    k.post(bloom=0.25, bloom_threshold=1.2, vignette=0.15, saturation=1.08, contrast=6,
           mist=(200, 700, (0.62, 0.75, 0.9), 0.15))
