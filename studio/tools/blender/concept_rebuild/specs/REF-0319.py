"""REF-0319 end beat as a Mahabharata frame (9:16): Hanuman (the spirit on Arjuna's banner) awakens in deep
meditation, floating cross-legged among spiral galaxies; his eyes and hair ignite neon emerald, a green aura field
swells around him and cyan-green lightning crackles off it. Low-angle floating god-pose framing, painterly stylised
with neon emissive accents. (No Hanuman rig exists: the figure is built from primitives.)"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Hanuman's Emerald Awakening"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hanuman meditating cross-legged, floating, centre frame", src="end_beats", tags=["hanuman"], min=0.04, where="center"),
    dict(item="Eyes and hair ignited neon emerald green", src="end_beats / vfx", tags=["emerald"], min=0.003),
    dict(item="Swirling spiral galaxies / violet nebula behind", src="start_beats / vfx", tags=["galaxy"], min=0.05),
    dict(item="Green cosmic aura energy field around him", src="end_beats / vfx", tags=["aura"], min=0.05),
    dict(item="Crackling cyan-green lightning arcs", src="end_beats / vfx", tags=["lightning"], min=0.005),
    dict(item="Low-angle floating god-pose framing", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Warm painterly key on auburn fur and skin, neon emerald self-illumination", src="lighting", visual=True),
    dict(item="Deep-space indigo, magenta-violet nebula, auburn, red-white tilak, electric emerald", src="palette", visual=True),
]
VISUAL = {6: "partial: warm key and neon emerald hair-fire, eyes and aura read against black space; the green bounce turns the auburn fur olive-yellow and the primitive face does not read as a vanara muzzle at this size",
          7: "pass: deep indigo-black space, magenta-violet and teal spiral galaxies, electric emerald aura and cyan-green bolts, saffron dhoti; the red-white tilak is too small to read"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(319)
    k.render_setup(samples=20, style="painterly", exposure=0.2)
    k.world_sky(zenith=(0.004, 0.003, 0.02), horizon=(0.02, 0.01, 0.05), strength=1.0, stars=1.5)
    skin = k.mat("hanu_skin", (0.45, 0.2, 0.08), 0.55)
    fur = k.mat_noise("auburn_fur", (0.22, 0.07, 0.02), (0.4, 0.14, 0.04), scale=30, rough=0.8, bump=0.4)
    dhoti = k.mat("saffron_dhoti", (0.85, 0.32, 0.03), 0.6)
    gold = k.mat("crown_gold", (0.8, 0.55, 0.18), 0.25, metal=1.0)
    green = k.emission("emerald", (0.0, 1.0, 0.4), 14)
    J = dict(pelvis=(0, 0, 0.25), chest=(0, 0, 0.78), head=(0, -0.03, 1.22), sL=(0.25, 0, 0.84), eL=(0.4, -0.1, 0.52),
             hL=(0.42, -0.3, 0.3), sR=(-0.25, 0, 0.84), eR=(-0.4, -0.1, 0.52), hR=(-0.42, -0.3, 0.3), pL=(0.13, 0, 0.2),
             kL=(0.5, -0.28, 0.12), fL=(-0.12, -0.34, 0.1), pR=(-0.13, 0, 0.2), kR=(-0.5, -0.28, 0.12), fR=(0.12, -0.36, 0.12))
    body = a4.figure(k, J, fur, cloth=dhoti, name="hanu_body", s=1.0, head_r=0.16, muscle=1.3)
    P = [body,
         k.sphere("muzzle", 0.09, (0, -0.17, 1.15), skin, seg=16, scale=(1.1, 0.8, 0.75)),
         k.sphere("earL", 0.05, (0.16, 0, 1.24), skin, seg=10, scale=(0.4, 1, 1.2)),
         k.sphere("earR", 0.05, (-0.16, 0, 1.24), skin, seg=10, scale=(0.4, 1, 1.2)),
         k.cyl("crown", 0.11, 0.24, (0, 0, 1.33), gold, seg=12, r2=0.03),
         k.torus("mala", 0.2, 0.02, (0, -0.06, 0.72), k.mat("rudraksha", (0.15, 0.05, 0.02), 0.6), rot=(70, 0, 0), seg=32, minor=6)]
    tail = a4.tube(k, [(0, 0.15, 0.2), (0.2, 0.45, 0.4), (0.55, 0.55, 0.7), (0.75, 0.3, 1.1), (0.6, 0.15, 1.3)], 0.06, 0.03, fur,
                   name="tail")
    P.append(tail)
    hanu = k.join(P, "hanuman")
    hanu.location = (0, 0, 0.9)
    k.tag(hanu, "hanuman")
    tilak = k.join([k.box("tilak_w", (0.012, 0.01, 0.07), (0, -0.2, 2.23), k.emission("tilak_white", (1, 1, 1), 2)),
                    k.box("tilak_r", (0.008, 0.01, 0.06), (0, -0.205, 2.23), k.emission("tilak_red", (1, 0.05, 0.02), 3))], "tilak")
    k.tag(tilak, "hanuman")
    # emerald eyes and flame-hair igniting
    E = [k.sphere(f"eye{s}", 0.03, (s * 0.06, -0.19, 2.17), green, seg=10, scale=(1.4, 0.6, 0.8)) for s in (-1, 1)]
    E.append(k.sphere("hair_glow", 0.19, (0, 0.06, 2.18), k.emission("hair_em", (0.1, 1.0, 0.45), 4), seg=16, scale=(1.05, 0.8, 1.0)))
    for i in range(9):
        a = math.radians(-80 + 160 * i / 8)
        base = Vector((math.sin(a) * 0.18, 0.08, 2.2 + math.cos(a) * 0.1))
        E.append(k.ribbon(f"flame{i}", [tuple(base), tuple(base + Vector((math.sin(a) * 0.22, 0.05, 0.3))),
                                         tuple(base + Vector((math.sin(a) * 0.2, 0.1, 0.6)))], [0.16, 0.1, 0.0],
                          k.glow_falloff("flame_m", (0.1, 1.0, 0.45), 1.6, 0.8), up=(0, 1, 0)))
    for o in E:
        o.visible_shadow = False
        k.tag(o, "emerald")
    cam = Vector((0, -5.2, 0.9))
    # galaxies + violet nebula behind
    k.tag(a4.spiral_galaxy(k, (-2.5, 26, 10.5), 10.0, cam, color=(0.65, 0.3, 1.0), strength=2.0, tilt=50, name="gal_violet"), "galaxy")
    k.tag(a4.spiral_galaxy(k, (5.5, 30, -2.5), 7.0, cam, color=(0.2, 0.9, 0.6), core=(0.8, 1.0, 0.8), strength=1.6, tilt=65,
                           name="gal_green"), "galaxy")
    for i in range(5):
        d = k.disc(f"nebula{i}", rnd.uniform(4, 7), (rnd.uniform(-5, 5), rnd.uniform(16, 24), rnd.uniform(-1, 9)),
                   a4.soft_glow(f"neb{i}_m", (0.8, 0.15, 0.75) if i % 2 else (0.35, 0.15, 0.9), 0.9, 1.5, noise=0.7),
                   rot=(90, 0, rnd.uniform(0, 90)))
        d.visible_shadow = False
        k.tag(d, "galaxy")
    # emerald aura field + rings
    au = k.sphere("aura", 1.0, (0, 0.7, 1.8), a4.soft_glow("aura_m", (0.05, 1.0, 0.45), 1.4, 1.8), seg=32, scale=(1.1, 0.4, 1.35))
    au.visible_shadow = False
    k.tag(au, "aura")
    k.tag(k.halo((0, 0.8, 2.1), 0.75, color=(0.1, 1.0, 0.5), strength=3, face_to=cam, rings=2, name="aura_halo"), "aura")
    bm = k.emission("bolt_m", (0.35, 1.0, 0.85), 5)
    for i in range(5):
        a = math.radians(-40 + 260 * i / 5 + rnd.uniform(-15, 15))
        p0 = Vector((math.cos(a) * 0.9, 0.2, 1.7 + math.sin(a) * 1.2))
        p1 = Vector((math.cos(a) * 2.0, rnd.uniform(-0.2, 0.8), 1.7 + math.sin(a) * 2.4))
        k.tag(a4.zigzag_bolt(k, p0, p1, bm, n=9, jitter=0.16, w=0.035, seed=i, name=f"bolt{i}"), "lightning")
    k.tag(k.motes((0, 0.5, 1.8), (2.2, 1.5, 2.5), n=120, r=(0.01, 0.03), color=(0.2, 1.0, 0.6), strength=10, seed=2, name="sparks"),
          "lightning")
    # warm painterly key on the face and fur + green under-glow
    k.light("SPOT", (-2.0, -3.5, 2.6), color=(1.0, 0.7, 0.42), energy=900, size=0.6, target=(0, 0, 1.6), spot=30)
    k.light("POINT", (0, -0.9, 1.0), color=(0.1, 1.0, 0.45), energy=120, size=0.3)
    k.light("POINT", (1.5, 1.5, 3.2), color=(0.55, 0.3, 1.0), energy=300, size=0.5)
    k.camera(tuple(cam), (0, 0, 2.0), lens=30)
    k.post(bloom=0.6, bloom_threshold=0.9, kuwahara=5, vignette=0.35, contrast=10, saturation=1.2)
