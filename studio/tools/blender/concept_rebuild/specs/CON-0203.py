"""CON-0203 STAGING (FINAL tier): the night raid on the fourteenth day. Arjuna (rig) leaps centre-right through a narrow
lane between the dark camp houses at the edge of Kurukshetra, bow drawn back, while a gaunt skeletal rakshasa (primitive
figure) lunges at him from left of centre. Violet-indigo fog fills the lane, warm amber torch rims and distant
lamp bokeh sit behind; golden impact sparks fly between them. Low side three-quarter camera, full-body two-shot (16:9).
Only the FINAL lit tier is staged here; the previs/animation tiers are the same camera with grey materials."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Staging: Night-Lane Leap vs the Rakshasa"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Leaping armoured hero (Arjuna) centre-right, clear of the ground", src="description", tags=["arjuna"],
         min=0.02, where="right"),
    dict(item="Gaunt skeletal adversary left of centre", src="description", tags=["rakshasa"], min=0.012, where="left"),
    dict(item="Narrow street walled by dark buildings", src="description / lighting", tags=["street"], min=0.2),
    dict(item="Distant streetlamp bokeh down the lane", src="lighting", tags=["lamps"], min=0.002),
    dict(item="Golden impact sparks between the fighters", src="style vfx", tags=["sparks"], min=0.002),
    dict(item="Low-angle side three-quarter framing", src="camera_plan", cam=dict(z_max=1.2, pitch_min=0)),
    dict(item="Violet-indigo fog against warm amber-gold rim lights", src="lighting", visual=True),
    dict(item="Dusky violet-plum haze, charcoal buildings, gold/amber edge accents", src="palette", visual=True),
]
VISUAL = {
    6: "pass: violet-indigo lane haze with warm amber rims on both fighters, lamp bokeh and a golden spark burst between them",
    7: "partial: violet-plum sky and haze, charcoal houses and amber edges match; the foreground paving reads warm khaki and the figures are mostly dark silhouettes",
}
# only the FINAL tier is staged (one frame, not the 3-tier breakdown); the rakshasa is a primitive figure (no rig)


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(203)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.02, 0.07), horizon=(0.16, 0.09, 0.22), ground=(0.03, 0.02, 0.04), strength=1.0)
    cam = Vector((1.5, -4.0, 0.6))
    # narrow lane along +Y: paving, charcoal house walls both sides with balconies and doorways
    k.ground(size=200, c1=(0.05, 0.04, 0.06), c2=(0.1, 0.08, 0.1), scale=1.2, bump=0.4, loc=(0, 0, -0.02))
    wall = k.mat_noise("wall", (0.06, 0.05, 0.07), (0.13, 0.11, 0.13), scale=1.5, rough=0.9, bump=0.4)
    trim = k.mat("trim", (0.2, 0.14, 0.1), 0.6)
    W = []
    for sx in (-1, 1):
        y = -6.0
        i = 0
        while y < 40:
            d = rnd.uniform(3.5, 6.0)
            h = rnd.uniform(5.5, 9.0)
            x = sx * (3.0 + rnd.uniform(0, 0.4))
            W.append(k.box(f"house{sx}_{i}", (1.6, d - 0.1, h), (x + sx * 0.8, y + d / 2, 0), wall))
            W.append(k.box(f"balc{sx}_{i}", (0.5, d * 0.6, 0.12), (x - sx * 0.2, y + d / 2, h * 0.55), trim))
            W.append(k.box(f"eave{sx}_{i}", (0.7, d, 0.15), (x - sx * 0.25, y + d / 2, h), trim))
            y += d
            i += 1
    k.tag(k.join(W, "lane_houses"), "street")
    # distant hanging lamps down the lane (bokeh) + torch practicals
    lamp = k.emission("lamp", (1.0, 0.62, 0.25), 18)
    L = []
    for i in range(14):
        p = (rnd.choice((-1, 1)) * rnd.uniform(1.6, 2.6), rnd.uniform(9, 38), rnd.uniform(2.2, 5.0))
        L.append(k.sphere(f"lamp{i}", 0.26, p, lamp, seg=10))
        if i % 3 == 0:
            k.light("POINT", p, color=(1.0, 0.6, 0.25), energy=150, size=0.3)
    k.tag(k.join(L, "lamps"), "lamps")
    # Arjuna leaping centre-right toward -X, airborne, bow raised
    h = k.hero("arjuna", (0.9, 0.6, 0.7), face=-90, pose_name="stand", tag_name="arjuna")
    h.move("foot_ik.L", (0.0, -0.3, 0.4))
    h.move("foot_ik.R", (0.0, 0.25, 0.1))
    arm(h, "L", (0.6, -0.8, 0.2), (0.5, -0.85, 0.15), (0.4, -0.9, 0.1))
    arm(h, "R", (0.6, 0.3, 0.5), (-0.2, -0.6, 0.5), (-0.4, -0.5, 0.5))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A3.no_hero_subsurf()
    wood = k.mat("bow_wood", (0.25, 0.12, 0.05), 0.5)
    hl = (h.rig.matrix_world @ h.pb["hand_fk.L"].matrix).translation
    b = k.bow(tuple(hl + Vector((0.31, 0, 0))), h=1.7, m=wood, rot=(0, 0, 0), name="gandiva")
    k.tag(b, "arjuna")
    # gaunt skeletal rakshasa lunging from left of centre toward +X
    bone = k.mat("bone", (0.42, 0.38, 0.4), 0.7)
    rag = k.mat("rag", (0.1, 0.06, 0.1), 0.9)
    J = dict(pelvis=(-1.3, 0.8, 1.0), chest=(-1.0, 0.8, 1.55), head=(-0.78, 0.78, 1.9),
             sL=(-1.05, 1.02, 1.62), eL=(-0.65, 1.0, 1.75), hL=(-0.2, 0.95, 1.95),
             sR=(-1.0, 0.58, 1.62), eR=(-0.6, 0.55, 1.45), hR=(-0.25, 0.55, 1.6),
             pL=(-1.3, 0.92, 0.98), kL=(-0.95, 0.95, 0.55), fL=(-1.0, 0.95, 0.04),
             pR=(-1.3, 0.68, 0.98), kR=(-1.75, 0.66, 0.5), fR=(-2.15, 0.66, 0.06))
    R = [A4.figure(k, J, bone, rag, None, name="rakshasa", s=1.15, muscle=0.5, head_r=0.13)]
    eye = k.emission("rk_eye", (1.0, 0.3, 0.1), 6)
    for dy in (-0.05, 0.05):
        R.append(k.sphere(f"rk_eye{dy}", 0.02, (-0.75 * 1.15, (0.78 + dy) * 1.15 - 0.12, 1.92 * 1.15), eye, seg=6))
    for i in range(5):                      # claw fingers
        R.append(k.cyl(f"claw{i}", 0.012, 0.22, (-0.2 * 1.15, 0.95 * 1.15 + (i - 2) * 0.03, 1.95 * 1.15), bone, seg=4, r2=0.0,
                       rot=(0, 70, 0)))
    k.tag(k.join(R, "rakshasa_all"), "rakshasa")
    # golden sparks where his claws meet the bow
    k.tag(A3.starburst(k, (0.0, 0.85, 2.1), 14, r=(0.25, 0.8), w=0.07, m=k.emission("spark", (1.0, 0.82, 0.4), 12),
                       cam=tuple(cam), seed=3, name="sparks"), "sparks")
    # light: violet ambient, warm amber rim from behind and a torch down the lane
    k.sun(azimuth=200, elevation=25, color=(0.55, 0.45, 1.0), strength=0.6)
    k.light("SPOT", (0.0, 5.0, 3.5), color=(1.0, 0.65, 0.3), energy=3000, size=0.4, target=(0, 0.7, 1.6), spot=50)
    k.light("POINT", (2.4, 2.0, 2.5), color=(1.0, 0.7, 0.35), energy=200, size=0.3)
    k.light("AREA", (4.5, -7.5, 2.5), color=(0.55, 0.45, 1.0), energy=600, size=3, target=(0, 0.7, 1.4))
    k.camera(tuple(cam), (-0.25, 1.2, 1.55), lens=26, dof_target=(0, 0.7, 1.5), fstop=2.0)
    k.post(mist=(5, 30, (0.22, 0.12, 0.3), 0.55), bloom=0.6, bloom_threshold=0.9, kuwahara=4, vignette=0.3,
           saturation=1.1, contrast=8)
