"""CON-0191 LOOK: Swargarohana stair-climb as a stylised handmade-3D game cinematic. Extreme wide, straight-on low
architectural angle up a monumental modular slate-teal stone tower; a steep stair runs up its face to a blinding amber
portal doorway whose light shaft spills down the steps. A tiny figure (Krishna rig, Fez-like scale) climbs mid-stair.
Warm slot-window glows, golden energy ribbons spiralling the tower, dust motes. Clay-like stylised 3D, bold colour
blocking: dark slate teal / charcoal vs glowing amber-gold."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Swargarohana: The Tower Stair"
TARGET_CELL = None
# hero min 0.0015: Fez-scale tiny climber is the point of the shot
CHECKLIST = [
    dict(item="Monumental modular stone tower filling the frame", src="description / style", tags=["tower"], min=0.25),
    dict(item="Steep monumental stair rising up the tower face", src="description", tags=["stairs"], min=0.05),
    dict(item="Tiny climbing figure at indie-game scale against the architecture", src="description", tags=["hero"], min=0.0015),
    dict(item="Blinding amber portal doorway with a light shaft", src="lighting / vfx", tags=["portal"], min=0.01),
    dict(item="Glowing golden energy ribbons / runes and dust motes", src="vfx", tags=["runes"], min=0.006),
    dict(item="Straight-on low architectural angle, extreme wide", src="camera", cam=dict(lens_max=28, z_max=3.0, pitch_min=5)),
    dict(item="Low-key teal exterior with warm slot glows and dramatic directional shadow contrast; dark slate teal / charcoal "
              "vs amber-gold colour blocking", src="lighting palette", visual=True),
    dict(item="Tactile handmade C4D clay surface feel with clean character-to-environment separation", src="vfx style",
         visual=True),
]
VISUAL = {6: "pass: low-key slate-teal tower-world, warm amber slot windows and a blinding amber portal glow at the stair head, hard sun shadows across the stair; the dust motes read a little like snow",
          7: "partial: matte clay-like blocks with clean figure/stair separation, but surfaces are flat noise (no handmade sculpt detail) and the stair reads as a pale ramp more than distinct steps"}


def build(k):
    import bpy
    rnd = random.Random(11)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.08, 0.11), horizon=(0.12, 0.25, 0.28), ground=(0.04, 0.07, 0.08), strength=0.8)
    k.sun(azimuth=-50, elevation=30, color=(0.6, 0.85, 0.9), strength=3.0)
    k.ground(c1=(0.08, 0.13, 0.14), c2=(0.12, 0.18, 0.19), scale=0.3, bump=0.2)
    slate = k.mat_noise("slate_clay", (0.1, 0.2, 0.22), (0.16, 0.28, 0.3), scale=1.2, rough=0.85, bump=0.15)
    char = k.mat_noise("charcoal_clay", (0.05, 0.07, 0.08), (0.09, 0.12, 0.13), scale=1.5, rough=0.9, bump=0.15)
    # tower: stacked modular blocks, slightly offset, with corner buttresses and crenellation
    T = []
    z = 0.0
    for i, (w, d, hh) in enumerate(((18, 12, 8), (16, 11, 9), (14.5, 10, 8), (13, 9, 9), (11, 8, 7), (8, 6, 5))):
        T.append(k.box(f"tier{i}", (w, d, hh), (0, 0, z + hh / 2), slate if i % 2 == 0 else char))
        T.append(k.box(f"band{i}", (w + 0.8, d + 0.8, 0.6), (0, 0, z + hh), char))
        for sx in (-1, 1):
            T.append(k.box(f"butt{i}{sx}", (1.6, d + 1.2, hh), (sx * (w / 2 + 0.3), 0, z + hh / 2), char))
        z += hh
    for j in range(5):
        T.append(k.box(f"cren{j}", (1.0, 1.0, 1.4), (-3 + j * 1.5, -3.0, z + 0.7), char))
    # flanking modular terraces and side towers (the wider tower-world)
    for sx in (-1, 1):
        for j, (w, hh, x) in enumerate(((8, 14, 15), (6, 24, 23), (10, 8, 33))):
            T.append(k.box(f"side{sx}{j}", (w, 8, hh), (sx * x, 2.0 + 3 * j, hh / 2), char if j % 2 else slate))
            T.append(k.box(f"sidecap{sx}{j}", (w + 0.8, 8.8, 0.6), (sx * x, 2.0 + 3 * j, hh), char))
    tower = k.join(T, "tower")
    k.tag(tower, "tower")
    # warm slot windows on the front faces
    amber = k.emission("slot_amber", (1.0, 0.6, 0.2), 6)
    W = []
    for zz, w, y in ((4.0, 18, -6.02), (12.5, 16, -5.52), (21, 14.5, -5.02), (29.5, 13, -4.52), (37, 11, -4.02)):
        for j in range(6):
            x = -w / 2 + 1.6 + j * (w - 3.2) / 5
            if abs(x) < 2.6 and zz < 22:
                continue
            W.append(k.box(f"slot{zz}_{j}", (0.25, 0.1, 1.6), (x, y, zz), amber))
    k.tag(k.join(W, "slots"), "tower")
    # stair up the face: from the ground in front to the portal at z=17 on tier 2
    S = []
    n = 34
    for i in range(n):
        S.append(k.box(f"step{i}", (3.6, 0.55, 0.5 * (i + 1)), (0, -6.0 - (n - i) * 0.5 + 0.25, 0.25 * (i + 1)), slate))
    for sx in (-1, 1):
        r = k.box(f"rail{sx}", (0.5, 0.5, 26.0), (sx * 2.05, -6.0 - n * 0.25, 0.25 * n * 0.5 + 0.3), char)
        r.rotation_euler = (math.radians(-45), 0, 0)
        r.scale = (1, 1, 0.92)
        S.append(r)
    stairs = k.join(S, "stairs")
    k.tag(stairs, "stairs")
    # portal doorway at the top of the stair
    pz = 0.5 * n
    P = [k.box("portal_glow", (3.4, 0.2, 5.0), (0, -5.55, pz + 2.5), k.emission("portal_m", (1.0, 0.72, 0.32), 12))]
    P.append(k.box("lintel", (5.0, 1.0, 0.9), (0, -5.9, pz + 5.4), char))
    for sx in (-1, 1):
        P.append(k.box(f"jamb{sx}", (0.9, 1.0, 5.5), (sx * 2.0, -5.9, pz + 2.75), char))
    for o in P[:1]:
        k.tag(o, "portal")
    pg = k.sphere("portal_halo", 3.2, (0, -6.2, pz + 2.5), k.glow_falloff("portal_halo_m", (1.0, 0.7, 0.3), 1.4, 1.8), seg=24)
    pg.visible_shadow = False
    k.tag(pg, "portal")
    k.join(P[1:], "door_frame")
    k.light("SPOT", (0, -5.3, pz + 2.5), color=(1.0, 0.65, 0.3), energy=60000, size=0.8, target=(0, -22, 0), spot=40)
    k.light("POINT", (0, -6.6, pz + 2.6), color=(1.0, 0.65, 0.3), energy=2500, size=1.0)
    # tiny climber mid-stair
    si = 7
    hz = 0.5 * (si + 1)
    hy = -6.0 - (n - si) * 0.5 + 0.25
    h = k.hero("krishna", (0.3, hy, hz), face=180, pose_name="stand")
    k.tag(h.rig, "hero")
    # golden energy ribbons spiralling up and around the tower, rune specks and dust motes
    gold = k.emission("rune_gold", (1.0, 0.75, 0.3), 3.0)
    R = []
    for s in range(2):
        pts = []
        for t in range(40):
            a = s * math.pi + t * 0.33
            rr = 12.5 - t * 0.15
            pts.append((math.cos(a) * rr, math.sin(a) * rr * 0.8 - 1.0, 2.0 + t * 1.0))
        R.append(k.ribbon(f"ribbon{s}", pts, [0.3] * 40, gold, up=(0, 0, 1)))
    runes = k.join(R, "ribbons")
    runes.visible_shadow = False
    k.tag(runes, "runes")
    k.tag(k.motes((0, -14, 8), (10, 8, 8), n=220, r=(0.03, 0.08), color=(1.0, 0.8, 0.45), strength=6, seed=2, name="dust"), "runes")
    k.camera((0.0, -31.0, 1.6), (0.0, 0.0, 15.0), lens=20)
    k.post(mist=(30, 120, (0.08, 0.18, 0.2), 0.3), bloom=0.5, bloom_threshold=1.0, vignette=0.35, saturation=1.1,
           contrast=10)
