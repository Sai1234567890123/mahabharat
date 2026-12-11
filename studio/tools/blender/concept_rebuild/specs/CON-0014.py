"""CON-0014 Burning Varanavata Parapet Rescue (Kurukshetra / Varanavata). REF-0005's painted half: high crane looking
down a crimson cathedral floor at a small figure. Rebuilt as the crane point past Bhima braced on the smoky burning
terrace edge, looking down onto soldiers circling with firebrands in the courtyard, fire-orange bounce from below.
Arjuna's rig, scaled up, stands in for Bhima (no Bhima rig in the kit)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Burning Varanavata Parapet Rescue"
TARGET_CELL = (6, 4)
CHECKLIST = [
    dict(item="Bhima braced on the high terrace edge", src="description / assets (bhima rig)", tags=["bhima"], min=0.03),
    dict(item="Burning palace terrace with parapet", src="assets", tags=["terrace"], min=0.08),
    dict(item="Soldiers circling with firebrands in the courtyard below", src="description / assets (torch army)",
         tags=["soldiers"], min=0.01),
    dict(item="Smoke drifting off the terrace", src="description", tags=["smoke"], min=0.05),
    dict(item="Ground flames", src="lighting", tags=["flames"], min=0.003),
    dict(item="High crane tilt down (sweeping down to the courtyard)", src="camera", cam=dict(pitch_max=-25, z_min=10)),
    dict(item="Fiery orange bounce light from the ground flames", src="lighting", visual=True),
    dict(item="Deep crimson/burgundy shadows, painted 2D feature look", src="style / palette", visual=True),
]
VISUAL = {6: "pass: courtyard braziers and firebrands throw orange light up the walls, warm rim on Bhima",
          7: "partial: deep crimson shadows and a painted/cel look, but saturated orange-red, little burgundy/violet; "
             "parapet blocks crowd the foreground and the smoke is thin. Cell score is low because the reel's frames "
             "are split pencil-test (pale) / colour (dark), which the concept frame does not reproduce"}


def build(k):
    import random
    import _agent1 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.01, 0.03), horizon=(0.15, 0.04, 0.05), ground=(0.06, 0.02, 0.02), strength=0.5)
    sand = k.mat_noise("burnt_sandstone", (0.16, 0.04, 0.04), (0.3, 0.09, 0.06), scale=1.0, rough=0.85, bump=0.5)
    k.ground(c1=(0.16, 0.05, 0.04), c2=(0.28, 0.1, 0.06), scale=0.4)
    # courtyard flagstones ring + palace walls around it
    walls = [k.box("court_wall_back", (44, 2, 10), (0, -34, 5), sand), k.box("court_wall_L", (2, 40, 10), (-20, -14, 5), sand),
             k.box("court_wall_R", (2, 40, 10), (20, -14, 5), sand)]
    # the terrace: high slab + parapet, Bhima braced at its edge
    ter = [k.box("terrace", (14, 10, 1.0), (0, 4.5, 11.5), sand), k.box("terrace_wall", (14, 10, 11), (0, 4.5, 5.5), sand)]
    for i in range(9):
        ter.append(k.box(f"parapet{i}", (1.0, 0.6, 1.0), (-6 + i * 1.5, -0.2, 12.5), sand))
    for o in ter + walls:
        k.tag(o, "terrace")
    h = k.hero("arjuna", (0.8, 0.6, 12.0), face=10, pose_name="braced", scale=1.15, tag_name="bhima")
    # fire on the terrace behind him + smoke rolling off
    fire = []
    for i, x in enumerate((-6, 6.2)):
        f = k.sphere(f"terrace_fire{i}", 0.8, (x, 1.0, 12.6), k.glow_falloff("fire_m", (1.0, 0.4, 0.08), 25, 1.4), seg=12,
                     scale=(0.6, 0.6, 1.2))
        f.visible_shadow = False
        fire.append(f)
        k.light("POINT", (x, 1.0, 13.5), color=(1.0, 0.45, 0.12), energy=1500, size=0.8)
    smoke = k.cloud_blobs((-8, -4, 14), (3, 5, 3), 14, r=(1.5, 3.0), color=(0.12, 0.07, 0.07), density=0.25, seed=5, name="smoke")
    for o in smoke:
        k.tag(o, "smoke")
    # courtyard: ring of soldiers with firebrands, burning braziers, orange bounce
    sil = k.silhouette_mat("soldier_sil", (0.03, 0.01, 0.01))
    A.ring_of_soldiers(k, (0, -16, 0), 7.0, 0, 330, 16, scale=1.15, kind="krk_kaurava_soldier", m=sil, seed=2, tag_name="soldiers")
    rnd = random.Random(7)
    import math
    tor = []
    for i in range(16):
        a = math.radians(i * 22 + 8)
        tor += A.mashal(k, (math.cos(a) * 6.6, -16 + math.sin(a) * 6.6, 1.0), h=1.4, strength=20,
                        light=(120 if i % 2 == 0 else 0), lean=(rnd.uniform(-15, 15), rnd.uniform(-15, 15)))
    for o in tor:
        k.tag(o, "soldiers")
    for i in range(10):
        x, y = rnd.uniform(-14, 14), rnd.uniform(-28, -4)
        f = k.sphere(f"ground_fire{i}", rnd.uniform(0.5, 1.0), (x, y, 0.4), k.glow_falloff("gfire_m", (1.0, 0.35, 0.06), 20, 1.4),
                     seg=12, scale=(1.4, 1.4, 1.2))
        f.visible_shadow = False
        fire.append(f)
    k.light("AREA", (0, -16, 0.5), color=(1.0, 0.4, 0.1), energy=12000, size=30, target=(0, -10, 20))   # bounce up
    for o in fire:
        k.tag(o, "flames")
    k.tag(A.embers(k, (0, -10, 6), (14, 12, 6), n=160, color=(1.0, 0.5, 0.15), strength=16, seed=9), "flames")
    k.camera((2.0, 3.4, 16.4), (-0.3, -15, 0.5), lens=24, roll=3)
    k.light("AREA", (0.5, -3, 10), color=(1.0, 0.4, 0.15), energy=800, size=2, target=(0.8, 0.6, 13.2))   # fire rim on Bhima
    k.post(mist=(8, 50, (0.25, 0.06, 0.05), 0.35), bloom=0.7, bloom_threshold=0.9, posterize=10, ink=0.7, vignette=0.45,
           saturation=1.05, contrast=8)
