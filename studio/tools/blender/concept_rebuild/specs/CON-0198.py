"""CON-0198 STAGING: rough sakuga key of a Karna vs Arjuna clash, eye-level wide on a dust-choked plain. Arjuna (rig)
braces, fists forward, as Karna (primitive stand-in, no second rig) drives a rising uppercut into him; the impact
throws 2D lightning streaks and a massive radial dust plume. Grey-toned cel shading with heavy ink lines over a
minimal unpainted cream layout (rough pencil tie-down feel), a harsh red-orange backfire rim and Karna's cyan eye glow."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Staging: Rough Sakuga Clash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two warriors (Arjuna and Karna) locked in a punch / uppercut clash", src="description / shot_scale",
         tags=["arjuna", "karna"], min=0.02),
    dict(item="Massive billowing radial dust plume behind the impact", src="vfx", tags=["dust"], min=0.06),
    dict(item="2D lightning streaks and upward air-trails from the hit", src="vfx", tags=["bolts"], min=0.004),
    dict(item="Minimal / unpainted background layout", src="art_style", tags=["paper"], min=0.15),
    dict(item="Eye-level wide arena clash", src="camera_angle / shot_scale", cam=dict(z_max=1.9, pitch_min=-8, pitch_max=8)),
    dict(item="Rough pencil line and grey-toned cel shading over the layout", src="art_style / lighting", visual=True),
    dict(item="Slate grey and dusty cream, with red-orange rim and pale cyan eye glow", src="palette / lighting",
         visual=True),
    dict(item="Raw, kinetic, fearless sakuga energy in pose and spacing", src="story / camera_plan", visual=True),
]
VISUAL = {
    5: "partial: heavy ink outlines and flat grey cel bands read as a cleaned-up key, not a loose pencil tie-down (no Freestyle on CPU)",
    6: "partial: slate grey and dusty cream dominate; the red-orange backfire rim and cyan eye glow are too small to read at preview size",
    7: "partial: rising uppercut, braced recoil and radiating bolts give the clash energy, but the stand-in Karna is a stiff primitive",
}


def build(k):
    import bpy
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(198)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.8, 0.78, 0.72), horizon=(0.85, 0.82, 0.74), ground=(0.4, 0.38, 0.34), strength=0.9)
    # unpainted cream layout card + slate dune line + dusty ground
    paper = k.mat_noise("paper", (0.78, 0.75, 0.66), (0.86, 0.83, 0.74), scale=2.0, rough=0.95, bump=0.02)
    k.tag(k.plane("paper", 80, 30, (0, 18, 10), paper, rot=(90, 0, 0)), "paper")
    dune = k.mat("dune", (0.45, 0.45, 0.44), 0.9)
    D = [k.sphere(f"dune{i}", rnd.uniform(3, 5), (-30 + i * 7 + rnd.uniform(-2, 2), 16, -2.5), dune, seg=24,
                  scale=(1.8, 0.4, 0.45)) for i in range(9)]
    k.tag(k.join(D, "dunes"), "paper")
    k.ground(size=200, c1=(0.36, 0.34, 0.31), c2=(0.5, 0.47, 0.42), scale=0.5, bump=0.3)
    # Arjuna braces with fists forward, facing +X toward the incoming hit
    h = k.hero("arjuna", (-0.85, 0, 0), face=90, pose_name="braced", tag_name="arjuna")
    bpy.context.view_layer.update()
    A3.no_hero_subsurf()
    # Karna stand-in: lunging uppercut toward -X, grey cel body, dulled gold armour
    skin = k.mat("karna_skin", (0.42, 0.36, 0.32), 0.6)
    cloth = k.mat("karna_dhoti", (0.55, 0.5, 0.42), 0.8)
    arm_m = k.mat("karna_kavach", (0.5, 0.42, 0.28), 0.4, metal=0.5)
    J = dict(pelvis=(1.0, 0, 0.95), chest=(0.82, 0, 1.38), head=(0.68, -0.02, 1.66),
             sR=(0.72, -0.22, 1.45), eR=(0.42, -0.24, 1.35), hR=(0.2, -0.18, 1.72),
             sL=(0.92, 0.22, 1.45), eL=(1.12, 0.32, 1.22), hL=(1.32, 0.28, 1.36),
             pL=(0.95, -0.12, 0.92), kL=(0.62, -0.14, 0.55), fL=(0.52, -0.14, 0.06),
             pR=(1.08, 0.12, 0.92), kR=(1.38, 0.14, 0.5), fR=(1.72, 0.14, 0.06))
    kr = A4.figure(k, J, skin, cloth, arm_m, name="karna")
    hair = k.mat("karna_hair", (0.08, 0.07, 0.07), 0.6)
    crown = k.mat("karna_crown", (0.6, 0.5, 0.3), 0.35, metal=0.6)
    eye = k.emission("eye_glow", (0.55, 0.95, 1.0), 25)
    K = [kr, k.sphere("karna_hair", 0.13, (0.74, 0.0, 1.71), hair, seg=12, scale=(1.1, 1.0, 0.9)),
         k.cyl("karna_crown", 0.1, 0.12, (0.69, -0.02, 1.76), crown, seg=12, r2=0.06)]
    for sy in (-0.045, 0.045):
        K.append(k.sphere(f"karna_eye{sy}", 0.014, (0.57, -0.02 + sy, 1.68), eye, seg=8))
    k.tag(k.join(K, "karna_all"), "karna")
    # impact: lightning streaks and upward air trails radiating from the fist contact
    bolt_m = k.emission("bolt_m", (0.85, 0.95, 1.0), 6)
    hit = (0.05, -0.15, 1.75)
    B = []
    for i in range(7):
        a = math.radians(-30 + i * 45 + rnd.uniform(-12, 12))
        L = rnd.uniform(0.9, 1.7)
        p1 = (hit[0] + math.cos(a) * L, hit[1] - 0.05, hit[2] + math.sin(a) * L)
        B.append(A4.zigzag_bolt(k, hit, p1, bolt_m, n=8, jitter=0.12, w=0.12, seed=i, name=f"bolt{i}"))
    trail = k.mat("trail_m", (0.92, 0.9, 0.84), 0.8)
    for i in range(5):
        x = 0.25 + i * 0.12
        B.append(k.ribbon(f"trail{i}", [(x, -0.3, 0.9 + 0.1 * i), (x - 0.05, -0.3, 1.7 + 0.15 * i), (x - 0.15, -0.3, 2.6 + 0.2 * i)],
                          [0.03, 0.06, 0.005], trail, up=(0, 1, 0)))
    for o in B:
        k.tag(o, "bolts")
    # massive radial dust plume billowing out behind and around the fighters
    dust = k.mat("dust_m", (0.74, 0.7, 0.62), 0.95)
    dust2 = k.mat("dust_m2", (0.55, 0.52, 0.47), 0.95)
    P = []
    for i in range(14):
        a = math.radians(rnd.uniform(20, 160))
        r = rnd.uniform(1.4, 3.2)
        s = rnd.uniform(0.5, 0.95) * (0.6 + r / 5)
        P.append(k.sphere(f"plume{i}", s, (math.cos(a) * r * 1.2, 2.6 + rnd.uniform(-0.3, 0.6), math.sin(a) * r * 0.55),
                          rnd.choice((dust, dust, dust2)), seg=16, scale=(1.3, 0.8, 1.0)))
    for i in range(12):
        x = rnd.choice((-1, 1)) * rnd.uniform(1.6, 4.5)
        P.append(k.sphere(f"kick{i}", rnd.uniform(0.3, 0.6), (x, rnd.uniform(-0.8, 0.6), 0.15), dust, seg=12,
                          scale=(1.8, 1.0, 0.6)))
    k.tag(k.join(P, "plume"), "dust")
    # light: flat bright diffuse key + harsh red-orange backfire rim
    k.sun(azimuth=20, elevation=50, color=(1.0, 0.97, 0.9), strength=3.0)
    k.light("SPOT", (0.0, 3.5, 2.6), color=(1.0, 0.35, 0.12), energy=2500, size=0.4, target=(0, 0, 1.2), spot=60)
    k.camera((0.15, -5.6, 1.4), (0.15, 0, 1.3), lens=38)
    k.post(posterize=6, ink=1.0, saturation=0.55, contrast=10, vignette=0.15, tint=(0.92, 0.9, 0.85, 0.1))
