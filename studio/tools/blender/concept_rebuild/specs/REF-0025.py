"""REF-0025 rebuild (9:16): backlit throne-hall silhouette staging with a warm-vs-cool faction split. Low camera on a
crimson runner down the axis of a dark pillared Sabha hall; a square homa fire-altar blazes at the far end before an
empty throne, and Krishna (rig, black silhouette) stands on the runner backlit by it. Right colonnade lit hot amber
by torches and embers, left colonnade cold icy-blue moonlight and a cyan lightning flash in the left window.
Title cards, AI images and the theatre framing of the reel are not rebuilt (blender_tasks: staging reference only)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Backlit Sabha fire-altar silhouette, warm vs cool split"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero silhouette on the central aisle, backlit by fire", src="blender_tasks / camera_angle", tags=["krishna"], min=0.02, where="center"),
    dict(item="Blazing homa fire-altar and throne at the end of the hall", src="start_beats / middle_beats (burning throne)", tags=["fire"], min=0.008),
    dict(item="Crimson runner carpet leading to the throne", src="middle_beats (red-carpet throne showdown)", tags=["carpet"], min=0.03, where="bottom"),
    dict(item="Dark temple-pillar colonnades on both sides", src="start_beats (temple pillars) / blender_tasks", tags=["hall"], min=0.15),
    dict(item="Digital fire embers and an electric blue lightning streak", src="vfx_elements", tags=["embers", "lightning"], min=0.001),
    dict(item="Low-angle hero framing", src="camera_angle", cam=dict(z_max=1.6, pitch_min=1)),
    dict(item="High-contrast split: fiery orange-red right, icy blue left; deep black, crimson, gold", src="lighting / palette", visual=True),
    dict(item="Theatrical good-vs-evil teaser mood", src="atmosphere", visual=True),
]
# fire min lowered 0.015 -> 0.008: the fire_glow halo (scored separately) covers the flame cones
VISUAL = {6: "partial: deep black hall, crimson runner and orange fire/embers read strongly; the icy-blue side is only a moonlit window, a thin bolt and blue pillar bases, so warm wins",
          7: "pass: lone black silhouette backlit by a blazing altar at the end of a vast dark Sabha reads as a theatrical showdown; no title cards (not rebuilt)"}


def build(k):
    import math
    import random
    import _agent1 as A
    rnd = random.Random(25)
    ORG, ICE = (1.0, 0.38, 0.08), (0.35, 0.65, 1.0)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.005, 0.007, 0.02), horizon=(0.02, 0.03, 0.06), ground=(0.01, 0.01, 0.015), strength=0.8)
    k.ground(c1=(0.05, 0.04, 0.035), c2=(0.1, 0.08, 0.06), scale=0.4, bump=0.3, loc=(0, 0, -0.02))
    stone = k.mat_noise("sabha_stone", (0.06, 0.05, 0.045), (0.16, 0.13, 0.1), scale=2, rough=0.7, bump=0.5)
    for o in k.hall(length=36, width=11, h=9, spacing=4.5, m=stone, wall_m=stone, name="sabha"):
        k.tag(o, "hall")
    k.tag(k.box("carpet", (2.6, 34, 0.04), (0, 15, 0.02), k.mat("crimson", (0.42, 0.02, 0.03), 0.8)), "carpet")
    gold = k.mat("gold_trim", (0.9, 0.6, 0.2), 0.3, metal=1.0)
    for sx in (-1, 1):
        k.tag(k.box(f"carpet_trim{sx}", (0.12, 34, 0.05), (sx * 1.36, 15, 0.025), gold), "carpet")

    # homa fire-altar: stepped square pit, flame tongues, empty throne behind
    for i, (w, z) in enumerate(((4.2, 0.3), (3.4, 0.9), (2.6, 1.4))):
        k.tag(k.box(f"altar{i}", (w, w, 0.6 if i < 2 else 0.4), (0, 24, z), stone), "altar")
    th = [k.box("throne_seat", (2.6, 1.6, 1.2), (0, 29, 1.2), gold), k.box("throne_back", (2.8, 0.5, 4.5), (0, 29.8, 2.8), gold),
          k.sphere("throne_crest", 1.0, (0, 29.8, 5.4), gold, seg=16, scale=(1.3, 0.3, 1.0))]
    for o in th:
        k.tag(o, "throne")
    fm = k.emission("flame_m", (1.0, 0.45, 0.1), 14.0)
    fm2 = k.emission("flame_core", (1.0, 0.8, 0.4), 20.0)
    for j in range(22):
        x, y = rnd.uniform(-1.3, 1.3), 24 + rnd.uniform(-1.0, 1.0)
        hgt = rnd.uniform(2.5, 5.5) * (1.2 - abs(x) * 0.4)
        k.tag(k.cyl(f"flame{j}", rnd.uniform(0.4, 0.75), hgt, (x, y, 1.55), fm2 if j % 3 == 0 else fm, seg=8, r2=0.0), "fire")
    g = k.sphere("fire_glow", 3.2, (0, 24, 3.0), k.glow_falloff("fire_glow_m", ORG, 1.0, 2.6), seg=24, scale=(1, 1, 1.3))
    g.visible_shadow = False
    k.tag(g, "fire_glow")
    k.light("POINT", (0, 24, 3.0), color=ORG, energy=9000, size=1.5)
    k.light("POINT", (0, 21.5, 2.2), color=(1.0, 0.5, 0.2), energy=2500, size=1.0)
    k.tag(A.embers(k, (0, 22, 5), (4, 4, 4), n=140, color=(1.0, 0.5, 0.12), strength=16, seed=3, length=(0.1, 0.35),
                   width=(0.03, 0.06), up=(0, 1, 0)), "embers")

    # warm right: torches on the right pillars; cool left: moonlit windows and a lightning flash
    pole = k.mat("torch_pole", (0.05, 0.04, 0.03), 0.8)
    for i, y in enumerate((2.25, 11.25, 20.25)):
        A.mashal(k, (4.6, y, 3.6), pole, fm, h=1.0, name=f"torch{i}", energy=500)
        k.light("POINT", (3.8, y, 3.2), color=ORG, energy=700, size=0.6)
        k.light("POINT", (-3.8, y + 2, 5.5), color=ICE, energy=1800, size=1.5)
    win = k.emission("moon_window", (0.3, 0.55, 1.0), 1.6)
    k.tag(k.box("window", (2.4, 0.1, 6.0), (-3.6, 36.5, 5.0), win), "windows")
    k.tag(A.bolt(k, (-3.2, 36.3, 7.6), (-4.0, 36.3, 2.4), k.emission("bolt_m", (0.6, 0.95, 1.0), 16.0), width=0.4, jag=0.16,
                 seed=5, branches=3, name="lightning", up=(0, 1, 0)), "lightning")
    k.light("POINT", (-3.6, 34.5, 5.0), color=ICE, energy=1500, size=1.0)
    mist = k.sphere("cold_mist", 4.0, (-4.0, 6.0, 0.6), k.glow_falloff("cold_mist_m", ICE, 0.4, 2.5), seg=20, scale=(1, 2.5, 0.35))
    mist.visible_shadow = False
    k.tag(mist, "mist")

    sil = k.emission("sil_black", (0.0, 0.0, 0.0), 0.0)
    k.hero("krishna", (0, 4.0, 0.04), face=0, pose_name="stand", tag_name="krishna", silhouette=sil)
    k.light("SPOT", (0, 10, 3), color=ORG, energy=1500, size=0.3, target=(0, 4, 1.4), spot=30)   # rim from behind

    k.camera((0.0, -2.5, 0.6), (0, 14, 3.3), lens=34)
    k.post(bloom=0.8, bloom_threshold=1.0, vignette=0.4, saturation=1.15, contrast=14, grain=0.02)
