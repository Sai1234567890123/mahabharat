"""CON-0195 STAGING: Ashwatthama giving in to vengeful wrath before the night raid. Straight-on, symmetrical,
slightly low medium close-up bust in a dim Hastinapur sabha: fists clenched, head lowered in a glare, the forehead
jewel burning, dark crimson energy licking up behind his shoulders. The one full-colour keyframe of a pencil-test
reel: bold cyan rim from the left, orange rim from the right, flat cool slate-blue cel shadows, a pale sage/cream
painted background with faint pillars (paper feel). Ashwatthama = Karna rig stand-in (no Ashwatthama rig)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Staging: Ashwatthama Gives In to the Dark"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Symmetrical medium close-up bust of the warrior (Ashwatthama), fists clenched", src="description / shot_scale",
         tags=["hero"], min=0.12),
    dict(item="Dark crimson energy surging up around him (corruption beat)", src="lighting / vfx / palette",
         tags=["aura"], min=0.02),
    dict(item="Faint painted sabha background (pillars, pale sage wash)", src="style / story", tags=["hall"], min=0.08),
    dict(item="Straight-on, slightly low medium framing", src="camera_angle", cam=dict(lens_min=45, z_max=1.5, pitch_min=0)),
    dict(item="Bold cyan / orange rim-lit keyframe, high-contrast anime lighting", src="lighting", visual=True),
    dict(item="Graphite line on off-white paper, cool slate-blue cel shadows, pale sage BG, crimson energy",
         src="palette / art_style", visual=True),
    dict(item="Heavy psychological intimidation and dread", src="atmosphere / story", visual=True),
]
VISUAL = {4: "pass: bold cyan rim down his left side and orange rim on his right against a dark body, a hot red forehead jewel; high-contrast keyframe lighting",
          5: "partial: pale sage/cream painted background with faint grey-green pillars and ink lines read as the paper/BG pass, crimson tongues behind him; but Karna's gold armour pulls the figure warm-gold rather than graphite with slate-blue cel shadows",
          6: "partial: straight-on low glare with clenched fists and the burning jewel feels menacing, but the crimson tongues read as large leaf/petal shapes rather than a surging dark energy; Karna rig stands in for Ashwatthama"}


def build(k):
    import bpy
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(5)
    k.render_setup(samples=20, style="anime", exposure=0.2)
    k.world_sky(zenith=(0.35, 0.42, 0.5), horizon=(0.55, 0.6, 0.6), ground=(0.2, 0.22, 0.28), strength=0.5)
    # painted background: pale sage/cream wash wall with faint pillars (paper feel)
    paper = k.mat_noise("paper", (0.62, 0.66, 0.56), (0.78, 0.78, 0.68), scale=3.0, rough=0.95, bump=0.05)
    pil = k.mat_noise("pillar_wash", (0.42, 0.48, 0.44), (0.55, 0.6, 0.54), scale=2.0, rough=0.95, bump=0.05)
    H = [k.plane("bg_wall", 30, 14, (0, 9, 5), paper, rot=(90, 0, 0))]
    for i, x in enumerate((-4.5, -2.6, 2.6, 4.5)):
        H.append(k.cyl(f"pil{i}", 0.42, 9, (x, 7.5, -1), pil, seg=12))
        H.append(k.box(f"cap{i}", (1.2, 1.2, 0.4), (x, 7.5, 3.2), pil))
    H.append(k.box("beam", (12, 0.6, 0.6), (0, 7.5, 3.6), pil))
    hall = k.join(H, "hall")
    k.tag(hall, "hall")
    # the warrior: fists clenched at his sides, chin down, glaring into the lens
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="stand", tag_name="hero")
    from moves import arm
    for s in "LR":
        arm(h, s, (0.35, -0.05, -0.95), (0.25, -0.35, -0.9), (0.2, -0.3, -0.9))
        h.fingers(s, 95)
    h.turn("chest", "X", -6, keep=True)
    h.turn("head", "X", 12)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A3.no_hero_subsurf()
    fj = A4.head_point(h, 0.62)
    gem = k.sphere("jewel", 0.018, (fj.x, fj.y - 0.1, fj.z), k.emission("jewel_m", (1.0, 0.1, 0.12), 25), seg=10)
    k.tag(gem, "hero")
    # dark crimson energy tongues licking up behind his shoulders
    dark = k.emission("aura_dark", (0.2, 0.0, 0.02), 1.0)
    hot = k.emission("aura_hot", (0.85, 0.03, 0.06), 2.5)
    F = []
    for i in range(9):
        x = -0.6 + i * 0.15 + rnd.uniform(-0.04, 0.04)
        hgt = 0.55 + 0.3 * math.cos((x / 0.6) * 1.2) + rnd.uniform(-0.1, 0.15)
        F.append(A3.flame_shape(k, f"aura{i}", (x, 1.2), hgt, 0.15, dark, sway=0.3, phase=i * 1.3,
                                lean=-x * 0.6, y=0.35 + 0.01 * i))
        F.append(A3.flame_shape(k, f"aurah{i}", (x, 1.3), hgt * 0.55, 0.07, hot, sway=0.35, phase=i * 1.3 + 0.5,
                                lean=-x * 0.6, y=0.33 + 0.01 * i))
    F.append(A3.triangles(k, (0, 2.0), (0.9, 0.5), 24, (0.01, 0.03), hot, seed=3, y=0.2))
    for o in F:
        k.tag(o, "aura")
    # the keyframe rims: cyan from his left-back, orange from his right-back; flat cool slate fill from the front
    k.light("SPOT", (-1.9, 0.7, 2.2), color=(0.2, 0.85, 1.0), energy=6000, size=0.4, target=(0, 0, 1.5), spot=40)
    k.light("SPOT", (1.9, 0.7, 2.2), color=(1.0, 0.45, 0.1), energy=3500, size=0.4, target=(0, 0, 1.5), spot=40)
    k.light("POINT", (0, -2.5, 1.2), color=(0.45, 0.55, 0.8), energy=60, size=2.0)
    k.light("POINT", (0, 0.6, 1.5), color=(1.0, 0.1, 0.1), energy=40, size=0.5)
    k.light("SUN", (0, 0, 10), color=(0.8, 0.82, 0.75), energy=4.0, target=(0, 9, 4))
    k.camera((0, -1.8, 1.32), (0, 0, 1.47), lens=50, dof_target=(0, 0, 1.5), fstop=4)
    k.post(bloom=0.3, bloom_threshold=1.2, posterize=7, ink=1.0, vignette=0.25, tint=(0.8, 0.9, 1.0, 0.08),
           saturation=1.0, contrast=12)
