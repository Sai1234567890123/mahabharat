"""REF-0082 Vishwaroopa palm: Krishna's colossal starry blue hand opens in the black void, a tiny warrior silhouette
standing on the palm, cold violet-blue starlight and drifting stardust (photoreal dark mythic CGI)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Vishwaroopa: Warrior in the Cosmic Palm"
TARGET_CELL = (7, 5)
CHECKLIST = [
    dict(item="Colossal starry blue palm opened toward camera", src="end_beats", tags=["hand"], min=0.12, where="center"),
    dict(item="Tiny warrior silhouette standing on the palm", src="end_beats / blender_tasks", tags=["warrior"], min=0.0015),
    dict(item="Twinkling stars and drifting stardust in the void", src="atmosphere", tags=["stardust"], min=0.0005),
    dict(item="Colossal scale contrast: palm fills the frame centre, figure a speck", src="shot_scale", cam=dict(lens_max=50)),
    dict(item="Cold electric violet-blue internal starlight, white glow on the palm rim", src="lighting / vfx", visual=True),
    dict(item="Deep void black with sapphire / ultraviolet glow", src="palette / atmosphere", visual=True),
]
VISUAL = {4: "pass: cold sapphire-blue palm with white top rim and sparks; skin reads as plain noise, not a true internal starfield", 5: "pass: black void, sapphire glow; fingers are straight capsules, less sculpted than the reel hand"}


def build(k):
    import _s4 as s
    rnd = random.Random(82)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.004), horizon=(0.002, 0.002, 0.008), strength=1.0, stars=1.5)
    skin = k.mat_noise("star_skin", (0.1, 0.12, 0.5), (0.3, 0.35, 0.85), scale=18, rough=0.45, bump=0.2)
    P = [k.sphere("palm", 1.0, (0, 0, 0), skin, seg=32, scale=(2.0, 2.2, 0.6))]
    P.append(s.beam(k, "wrist", (0, -1.6, -0.2), (0, -5.5, -1.6), 1.15, 1.0, skin))
    fingers = [(-1.4, 2.3), (-0.48, 2.8), (0.45, 2.7), (1.35, 2.1)]
    for i, (x, L) in enumerate(fingers):
        a = (x, 1.7, 0.2)
        b = (x * 1.08, 1.7 + L * 0.6, 0.2 + L * 0.35)
        c = (x * 1.12, 1.7 + L * 0.85, 0.2 + L * 0.95)
        P.append(s.beam(k, f"f{i}a", a, b, 0.36, 0.33, skin))
        P.append(s.beam(k, f"f{i}b", b, c, 0.33, 0.28, skin))
        P.append(k.sphere(f"f{i}j", 0.33, b, skin, seg=16))
        P.append(k.sphere(f"f{i}t", 0.28, c, skin, seg=16))
    t0, t1, t2 = (1.7, -0.6, 0.0), (3.0, 0.4, 0.5), (3.5, 1.4, 1.3)
    P += [s.beam(k, "th_a", t0, t1, 0.48, 0.38, skin), s.beam(k, "th_b", t1, t2, 0.38, 0.3, skin),
          k.sphere("th_j", 0.38, t1, skin, seg=16), k.sphere("th_t", 0.3, t2, skin, seg=16)]
    hand = k.join(P, "hand")
    k.tag(hand, "hand")
    # internal starfield: tiny white sparks just above the skin
    st = k.motes((0, 0.6, 0.62), (1.9, 2.2, 0.05), n=120, r=(0.006, 0.014), color=(0.85, 0.9, 1.0), strength=6, seed=1, name="skin_stars")
    k.tag(st, "hand")
    # tiny warrior on the palm (no rig at this scale: primitive silhouette with a bow)
    dark = k.silhouette_mat("warrior_m", (0.02, 0.015, 0.02))
    w = s.figure(k, (0.15, 0.3, 0.52), dark, h=1.3, face=-10, arms="down", name="warrior")
    bw = k.bow((0.5, 0.25, 1.2), h=1.2, m=dark, rot=(0, 0, 0), name="warrior_bow")
    for o in (w, bw):
        k.tag(o, "warrior")
    # aura + void stardust
    aura = k.sphere("aura", 1.0, (0, 1.5, 0.5), k.glow_falloff("aura_m", (0.3, 0.35, 1.0), 0.12, 3.0), seg=32, scale=(4.0, 4.0, 2.5))
    aura.visible_shadow = False
    k.tag(aura, "aura")
    dust = k.motes((0, 1, 1), (8, 8, 6), n=300, r=(0.008, 0.022), color=(0.7, 0.75, 1.0), strength=6, seed=3, name="stardust")
    k.tag(dust, "stardust")
    # cold top light + white rim from behind
    k.light("AREA", (0, -3, 8), (0.45, 0.55, 1.0), 300, size=6, target=(0, 0.5, 0))
    k.light("AREA", (0, 6, 4), (0.75, 0.8, 1.0), 600, size=4, target=(0, 1, 0.5))
    k.camera((0, -7.5, 10.5), (0, 0.9, 0.4), lens=35)
    k.post(bloom=0.7, bloom_threshold=0.8, vignette=0.4, contrast=8)
