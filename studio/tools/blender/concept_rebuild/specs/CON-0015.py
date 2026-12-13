"""CON-0015 Night Camp Banner-Raise Crane (Kurukshetra): Arjuna hoists the kapi-dhvaja war standard overhead before a
circular sacred pavilion on a raised vedi as the orbiting crane reveals the glowing Pandava night camp in the valley
below; warm fire-pot key light and a cold moonlit rim. 2D anime / cel look (one frame of the orbit)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Night Camp Banner-Raise Crane"
CHECKLIST = [
    dict(item="Hero hoisting the war standard overhead", src="description / animation", tags=["hero"], min=0.02),
    dict(item="Kapi-dhvaja (ape) banner raised high", src="assets", tags=["banner"], min=0.01, where="upper_half"),
    dict(item="Circular sacred pavilion behind the hero", src="description", tags=["pavilion"], min=0.06),
    dict(item="Glowing night camp tent array in the valley", src="description / assets", tags=["camp"], min=0.03),
    dict(item="Fire pots lighting the vedi", src="lighting", tags=["firepots"], min=0.002),
    dict(item="Elevated orbit view pitching down past the hero to the valley", src="camera", cam=dict(pitch_max=-3, lens_max=35)),
    dict(item="Warm fire-pot key vs moonlit blue rim", src="lighting", visual=True),
    dict(item="Triumphant, grand scale; cel-shaded anime look", src="vfx / style", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: warm fire-pot cones and glowing camp lamps against dark shadow read, but the moonlit blue rim is lost; posterize + ink turn the vedi floor into muddy red-olive bands", 7: "fail: gate passes but the high orbit frame reads small and muddy: hero is a small dark figure seen from above with the pole slicing the frame, the ape banner is a dark shape at the top edge, no sky, tents read as festive red-cream stripes; not triumphant or grand"}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.02, 0.06), horizon=(0.08, 0.12, 0.25), ground=(0.02, 0.02, 0.03), strength=0.9, stars=0.6,
                sun_dir=Vector((-0.3, 1.0, 0.45)).normalized(), sun_color=(0.8, 0.88, 1.0), sun_glow=3.0, glow_size=0.02)
    k.sun(azimuth=200, elevation=28, color=(0.55, 0.7, 1.0), strength=1.8)          # moon rim from behind
    k.ground(c1=(0.04, 0.035, 0.03), c2=(0.08, 0.065, 0.05), scale=0.4)
    stone = k.mat_noise("vedi_stone", (0.2, 0.19, 0.2), (0.28, 0.26, 0.26), scale=3, rough=0.85, bump=0.0)
    H = 4.0
    V = [k.cyl("vedi", 9.0, H, (0, 0, 0), stone, seg=48)]
    # circular pavilion (mandapa): ring of carved pillars, ring beam and dome
    P = []
    for i in range(10):
        a = math.radians(36 * i)
        P.append(k.pillar((-5.0 + math.cos(a) * 3.6, 1.5 + math.sin(a) * 3.6, H), h=5.0, r=0.3, m=stone, name=f"mp{i}"))
    P.append(k.torus("ring_beam", 3.6, 0.35, (-5.0, 1.5, H + 5.2), stone))
    dome = k.sphere("dome", 4.0, (-5.0, 1.5, H + 5.3), stone, seg=32, scale=(1, 1, 0.75))
    P.append(dome)
    P.append(k.cyl("kalasha", 0.4, 1.2, (-5.0, 1.5, H + 8.1), k.mat("gold", (1.0, 0.7, 0.3), 0.3, metal=1.0), seg=12, r2=0.05))
    for o in P + V:
        k.tag(o, "pavilion")
    # hero hoisting the banner pole overhead
    hx, hy = 1.2, -1.5
    k.hero("arjuna", (hx, hy, H), face=-25, pose_name="arms_raised", tag_name="hero")
    pole_m = k.mat("pole_wood", (0.25, 0.15, 0.07), 0.6)
    pole = k.cyl("dhvaja_pole", 0.08, 4.2, (hx, hy + 0.1, H + 1.2), pole_m, seg=10)
    k.tag(pole, "hero")
    ban = k.kit("krk_ape_banner", (hx + 0.1, hy + 0.1, H + 3.6), face=-25, scale=1.5)
    k.tag(ban, "banner")
    # fire pots on the vedi rim
    fm = k.emission("pot_flame", (1.0, 0.55, 0.15), 3)  # anime: >3 clips to white
    pot_m = k.mat("pot", (0.15, 0.08, 0.04), 0.6)
    for i, a in enumerate((200, 240, 280, 320, 160)):
        x, y = math.cos(math.radians(a)) * 7.8, math.sin(math.radians(a)) * 7.8
        k.tag(k.cyl(f"pot{i}", 0.4, 0.8, (x, y, H), pot_m, seg=12, r2=0.55), "pavilion")
        f = k.cyl(f"potfire{i}", 0.45, 1.2, (x, y, H + 0.8), fm, seg=10, r2=0.0)
        f.visible_shadow = False
        k.tag(f, "firepots")
        k.light("POINT", (x, y, H + 1.6), color=(1.0, 0.5, 0.15), energy=200, size=0.5)
    # small warm key in front of the hero (the old AREA key left a blown-out pool on the vedi floor)
    k.light("POINT", (hx - 0.8, hy - 1.6, H + 2.6), color=(1.0, 0.55, 0.2), energy=120, size=0.3)
    # night camp in the valley: tent array with campfire glows
    rnd = random.Random(4)
    src = k.kit("krk_war_tent", (-20, -30, 0), face=0, scale=1.2)
    T = [src]
    for i in range(45):
        x, y = rnd.uniform(-60, 40), rnd.uniform(-90, -18)
        T.append(k.instance(src, (x, y, 0), face=rnd.uniform(0, 360), scale=rnd.uniform(1.0, 1.3)))
    for t in T:
        k.tag(t, "camp")
    cf = k.emission("campfire", (1.0, 0.5, 0.12), 6)
    F = [k.sphere(f"cf{i}", 0.7, (rnd.uniform(-60, 40), rnd.uniform(-90, -16), 0.6), cf, seg=8) for i in range(70)]
    fires = k.join(F, "campfires"); fires.visible_shadow = False
    k.tag(fires, "camp")
    for (x, y) in ((-25, -35), (10, -50), (-40, -70), (20, -80), (-5, -25)):
        k.light("POINT", (x, y, 4), color=(1.0, 0.5, 0.15), energy=1.5e4, size=6)
    k.tag(a1.embers(k, (-10, -50, 6), (40, 30, 5), n=120, seed=2, name="camp_embers", strength=14), "camp")
    # high orbit point behind-right of the hero, pitched ~35 deg down: banner against the camp, valley below
    k.camera((3.9, 2.1, H + 6.0), (1.2, -1.5, H + 2.85), lens=24)
    k.post(mist=(20, 110, (0.05, 0.07, 0.18), 0.55), bloom=0.9, bloom_threshold=0.8, posterize=9, ink=0.9, vignette=0.35,
           saturation=1.1)
