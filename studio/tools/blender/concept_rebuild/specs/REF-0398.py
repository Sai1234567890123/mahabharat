"""REF-0398 end beat as a Mahabharata frame (9:16): Arjuna's divine awakening on a storm sea. He lands in a fierce
martial crouch on a wave-lashed black rock in a dark emerald ocean, eyes and Vaishnava tilak blazing white-cyan, wind
streaks and spray tearing past. Low combat angle, cel-shaded anime. (No other show's characters, markings or
captions: Arjuna rig, our own tilak, no text cards.)"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Arjuna awakens on the storm sea"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Awakened hero landing in a fierce martial crouch", src="end_beats", tags=["hero"], min=0.06, where="center"),
    dict(item="Dark emerald storm ocean around him", src="end_beats / palette", tags=["sea"], min=0.1),
    dict(item="Wave-lashed rock he lands on", src="end_beats", tags=["rock"], min=0.02, where="bottom"),
    dict(item="Directional wind streaks and spray", src="vfx_elements", tags=["wind"], min=0.005),
    dict(item="Fierce low combat angle", src="camera_angle", cam=dict(z_max=1.2, pitch_min=0)),
    dict(item="Blinding white-cyan emissive eyes and markings against a near-black storm sea", src="lighting / vfx_elements", visual=True),
    dict(item="Cel-shaded anime: abyssal indigo-teal, storm slate, spectral cyan-white", src="art_style / palette", visual=True),
]
VISUAL = {
    5: "partial: white-cyan eye glow and a soft rim read on the teal hero against a dark sea, but the eyes merge into one white blob on the face at this size, the tilak is lost, and the sea is mid teal rather than near-black",
    6: "partial: indigo sky bands, teal-emerald sea, slate rock and cel posterize read; the wind/spray streaks form a busy crossed white grid instead of directional drawn streaks",
}


def build(k):
    import bpy
    import _agent2 as a2
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.06, 0.12), horizon=(0.2, 0.36, 0.36), ground=(0.02, 0.05, 0.05), strength=1.2)
    k.light("AREA", (-2.5, 3.5, 3.5), (0.6, 0.95, 1.0), 700, 2, target=(0, 0.3, 1.0))
    k.light("AREA", (2.0, -3.0, 0.8), (0.45, 0.75, 0.8), 350, 3, target=(0, 0.3, 0.8))
    sea_m = k.mat_noise("sea", (0.03, 0.16, 0.13), (0.07, 0.3, 0.24), scale=0.8, rough=0.55, bump=0.8)
    sea = k.plane("sea", 300, 300, (0, 0, -0.6), sea_m)
    k.tag(sea, "sea")
    # rolling dark swells as squashed spheres
    for i, (x, y, s) in enumerate(((-6, 9, 3), (5, 12, 4), (-1, 20, 6), (9, 22, 5), (-11, 18, 5))):
        w = k.sphere(f"swell{i}", s, (x, y, -0.6), sea_m, seg=20, scale=(1.6, 0.8, 0.35))
        k.tag(w, "sea")
    rock_m = k.mat_noise("rock", (0.01, 0.012, 0.014), (0.05, 0.06, 0.065), scale=3, rough=0.7, bump=1.0)
    r = k.sphere("rock", 1.6, (0, 0.3, -1.25), rock_m, seg=24, scale=(1.3, 1.0, 0.8))
    k.tag(r, "rock")
    foam_m = k.emission("foam", (0.75, 0.95, 0.95), 1.2)
    foam = k.torus("foam", 2.0, 0.12, (0, 0.3, -0.5), foam_m, seg=48, minor=8)
    k.tag(foam, "wind")
    h = k.hero("arjuna", (0, 0.3, 0.0), face=0, pose_name="crouch_roar", tag_name="hero")
    a2.tint_hero(h, (0.25, 0.5, 0.55), fac=0.45, blend="COLOR")
    hp = a2.head_pos(h)
    eye = k.emission("eyes", (0.85, 1.0, 1.0), 3.0)
    for s in (-1, 1):
        k.sphere(f"eye{s}", 0.03, (hp.x + s * 0.035, hp.y - 0.12, hp.z + 0.04), eye, seg=8)
    k.box("tilak", (0.012, 0.01, 0.07), (hp.x, hp.y - 0.125, hp.z + 0.1), eye)
    # thin aura ribbons behind the figure
    aura = []
    for i, a in enumerate((90,)):
        pts = a2.arc_points((hp.x, hp.y + 0.4, hp.z - 0.4), 0.9 + 0.15 * i, a - 50, a + 50, n=20, plane="XZ")
        aura.append(k.ribbon(f"aura{i}", pts, [0.015] * len(pts), k.emission(f"aura_m{i}", (0.6, 0.95, 1.0), 1.2),
                             up=(0, 1, 0)))
    wl = a2.rain((0, 1.5, 1.2), (4, 2, 3), n=40, length=(1.0, 2.5), slant=(1, 0.2, 0.12), color=(0.8, 1.0, 1.0),
                 strength=2.5, width=0.03, seed=7, name="wind")
    k.tag(wl, "wind")
    rn = a2.rain((0, 3, 2), (6, 4, 4), n=250, length=(0.3, 0.7), slant=(0.5, 0, -1), strength=2.5, width=0.022, seed=3,
                 name="spray")
    k.tag(rn, "wind")
    k.camera((0.6, -3.4, 0.8), (0, 0.3, 0.95), lens=32)
    k.post(posterize=10, ink=0.6, bloom=0.3, saturation=1.1, contrast=10, vignette=0.35,
           tint=(0.6, 0.9, 0.95, 0.12))
