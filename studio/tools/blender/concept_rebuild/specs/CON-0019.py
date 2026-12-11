"""CON-0019 Hastinapur Sabha Cosmic Reveal: the dim indigo carved-pillar court dissolves into a cosmic starfield as
Krishna stands (levitating) at the far end with a blazing solar halo and radiant Sudarshana Chakra and Gada silhouettes.
Slow low push-in, cool hall blue shifting to blinding golden cosmic backlight. 3D lookdev."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hastinapur Sabha Cosmic Reveal"
CHECKLIST = [
    dict(item="Krishna in the vishwaroopa reveal, centred down the nave", src="description / assets", tags=["krishna"], min=0.012, where="center"),
    dict(item="Blazing solar halo behind him", src="description / lighting", tags=["halo"], min=0.03),
    dict(item="Radiant Sudarshana Chakra and Gada silhouettes", src="description / assets", tags=["weapons"], min=0.01),
    dict(item="Carved pillar court (sabha) in cool indigo", src="description / assets", tags=["sabha"], min=0.15),
    dict(item="Cosmic starfield where the hall dissolves", src="description", tags=["cosmos"], min=0.05),
    dict(item="Slow low push-in down the nave", src="camera", cam=dict(z_max=1.6, pitch_min=0, lens_max=40)),
    dict(item="Cool hall blue vs blinding golden cosmic backlight", src="lighting", visual=True),
    dict(item="Regal devotional grandeur at cosmic scale", src="vfx / story", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "pass: cool indigo pillar court framing a blinding golden halo and backlight on the central figure, with stars and violet nebula beyond the open end", 7: "partial: centred levitating Krishna with solar halo rays, a glowing Sudarshana wheel and Gada read as a cosmic reveal down the nave; the gada blows out into a white blob rather than a silhouette, the hall reads intact rather than dissolving, and the motes read as snow"}


def build(k):
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.004, 0.02), horizon=(0.02, 0.02, 0.07), ground=(0.01, 0.01, 0.03), strength=1.0, stars=1.0)
    k.ground(c1=(0.03, 0.035, 0.08), c2=(0.06, 0.06, 0.13), scale=0.4)
    stone = k.mat_noise("sabha_stone", (0.06, 0.07, 0.16), (0.14, 0.15, 0.3), scale=3, rough=0.7, bump=0.4)
    H = k.hall(length=30, width=12, h=8, spacing=5, m=stone, wall_m=stone, arches=True, back_wall=False, roof=False, name="sabha")
    for o in (H if isinstance(H, (list, tuple)) else [H]):
        k.tag(o, "sabha")
    k.light("AREA", (0, 4, 14), color=(0.35, 0.45, 1.0), energy=4000, size=14, target=(0, 12, 0))   # cool hall blue
    # cosmos: nebula glow + dense stars beyond the dissolving far end
    rnd = random.Random(7)
    for i, (x, z, s, c) in enumerate(((0, 10, 22, (0.5, 0.25, 0.9)), (-14, 16, 14, (0.2, 0.3, 0.9)), (13, 6, 12, (0.8, 0.3, 0.6)))):
        n = k.sphere(f"nebula{i}", 1.0, (x, 90, z), k.glow_falloff(f"neb_m{i}", c, 1.5, 2.0), seg=32, scale=(s, 2, s * 0.7))
        n.visible_shadow = False
        k.tag(n, "cosmos")
    k.tag(k.motes((0, 70, 12), (45, 10, 22), n=600, r=(0.05, 0.16), color=(0.85, 0.9, 1.0), strength=20, seed=3, name="stars"), "cosmos")
    k.tag(k.motes((0, 22, 5), (8, 8, 6), n=150, r=(0.02, 0.05), color=(1.0, 0.85, 0.5), strength=15, seed=4, name="dissolve_motes"), "cosmos")
    # Krishna levitating at the far end with the solar halo
    kp = (0, 13, 0.9)
    k.hero("krishna", kp, face=0, pose_name="levitate", scale=1.6, tag_name="krishna")
    cam = (0.3, -2.8, 1.0)
    halo = k.halo((0, 13.8, 3.3), 2.3, color=(1.0, 0.78, 0.3), strength=5, face_to=cam, rays=16)
    k.tag(halo, "halo")
    gold = k.emission("divine_gold", (1.0, 0.7, 0.25), 18)
    ch = k.wheel((-2.8, 13.4, 3.9), r=1.05, spokes=12, m=gold, face=90, name="sudarshana")
    k.tag(ch, "weapons")
    gd = k.kit("krk_gada", (2.8, 13.4, 2.0), face=0, scale=2.4, m=gold)
    k.tag(gd, "weapons")
    k.light("POINT", (0, 15, 3.5), color=(1.0, 0.75, 0.3), energy=6000, size=2)   # golden cosmic backlight
    k.light("AREA", (0, 8, 2.5), color=(1.0, 0.8, 0.45), energy=500, size=3, target=(0, 13, 2.4))
    k.camera(cam, (0, 13, 3.0), lens=38)
    k.post(mist=(25, 80, (0.08, 0.08, 0.25), 0.3), bloom=1.0, bloom_threshold=0.85, vignette=0.4, contrast=10, saturation=1.1)
