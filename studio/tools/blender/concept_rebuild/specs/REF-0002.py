"""REF-0002 Agneyastra descent (reel 9:16): Arjuna's Agneyastra tears down through black storm clouds over the night
battlefield of Kurukshetra, an incandescent orange-amber thermal trail behind it, a cyan plasma sheath at its head and
electric sparks; warriors below shield their eyes. Dutch-tilted low-to-high view. Original Mahabharata scene that keeps
only the reel's black-vs-fire, blue-rim palette and diagonal plunge (no mechs, monsters, HUDs or film designs)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Agneyastra Plunges Through the Storm over Kurukshetra"
CHECKLIST = [
    dict(item="Blazing celestial astra (arrow) plunging on a diagonal", src="start beats / composition", tags=["astra"], min=0.004),
    dict(item="Incandescent orange thermal trail behind it", src="start beats / lighting", tags=["trail"], min=0.04),
    dict(item="Cyan plasma sheath / electric sparks", src="palette / vfx", tags=["plasma"], min=0.004),
    dict(item="Dense black-violet storm clouds", src="middle beats / atmosphere", tags=["clouds"], min=0.15),
    dict(item="Warriors below bracing and shielding their eyes", src="mahabharata_application", tags=["warriors"], min=0.03, where="bottom"),
    dict(item="Dutch-tilted low-to-high camera", src="camera_angle", cam=dict(pitch_min=15, lens_max=30)),
    dict(item="Extreme chiaroscuro: obsidian black vs fiery orange with blue rim", src="lighting / palette", visual=True),
    dict(item="Violent thermal turbulence, plunging energy", src="atmosphere / motion", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: black ground and sky vs a white-hot astra head, orange trail and cyan spark spray read; preview 4 over-lit the storm into orange pillow blobs (cloud under-light cut ~3x after, not re-rendered); blue rim on warriors still faint", 7: "fail: GATE FAIL (preview 4: plasma 0.003 < 0.004 after the spark count was cut to unhide the head; sheath widened after, not re-rendered). Diagonal plunge reads; warriors read as dark leg-columns, not clearly shielding eyes"}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.004, 0.01), horizon=(0.05, 0.03, 0.05), ground=(0.01, 0.01, 0.01), strength=0.6)
    k.ground(c1=(0.05, 0.035, 0.025), c2=(0.1, 0.07, 0.05), scale=0.6)
    # astra: plunging from upper right toward the field far ahead-left
    tip = Vector((-1.0, 24.0, 15.0))
    d = Vector((-0.55, 0.15, -0.82)).normalized()          # travel direction
    gold = k.mat("astra_gold", (1.0, 0.7, 0.3), 0.25, metal=1.0, emit=(1.0, 0.6, 0.2), emit_strength=6)
    shaft = k.cyl("astra_shaft", 0.4, 7.0, (0, 0, 0), gold, seg=10)
    shaft.location = tip - d * 7.6
    shaft.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    head = k.cyl("astra_head", 1.1, 3.2, (0, 0, 0), k.emission("astra_head_m", (1.0, 0.9, 0.6), 30), seg=10, r2=0.0)
    head.location = tip - d * 1.6
    head.rotation_euler = shaft.rotation_euler
    for o in (shaft, head):
        k.tag(o, "astra")
    # cyan plasma sheath around the head + electric sparks
    sheath = k.cyl("plasma_sheath", 2.2, 4.5, (0, 0, 0), k.glow_falloff("plasma_m", (0.35, 0.85, 1.0), 8, 1.5), seg=24, r2=0.1)
    sheath.location = tip - d * 7.0
    sheath.rotation_euler = shaft.rotation_euler
    sheath.visible_shadow = False
    k.tag(sheath, "plasma")
    k.tag(a1.embers(k, tuple(tip - d * 3), (4.5, 4.5, 4.5), n=70, color=(0.4, 0.9, 1.0), strength=25, seed=5, name="cyan_sparks",
                    length=(0.4, 1.4), width=(0.03, 0.07), dir=tuple(-d)), "plasma")
    # thermal trail: nested glowing cones widening back up the path
    for i, (r0, L, c, s) in enumerate(((4.2, 40, (1.0, 0.45, 0.08), 6), (8.0, 55, (1.0, 0.3, 0.05), 3.0), (13.0, 70, (0.7, 0.12, 0.03), 1.4))):
        cone = k.cyl(f"trail{i}", r0, L, (0, 0, 0), k.glow_falloff(f"trail_m{i}", c, s, 1.6), seg=32, r2=0.3)
        cone.location = tip - d * (1.5 + L)
        cone.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        cone.visible_shadow = False
        k.tag(cone, "trail")
    k.tag(a1.embers(k, tuple(tip - d * 20), (8, 8, 12), n=120, color=(1.0, 0.5, 0.12), strength=18, seed=6, name="trail_embers",
                    length=(0.5, 1.6), width=(0.05, 0.12), dir=tuple(d)), "trail")
    for j, t in enumerate((4, 18, 36)):
        k.light("POINT", tuple(tip - d * t), color=(1.0, 0.45, 0.12), energy=5e4 / (1 + j), size=3)
    # storm clouds: black-violet masses, under-lit by the fire
    cm = k.mat_noise("storm", (0.1, 0.06, 0.13), (0.38, 0.2, 0.34), scale=0.5, rough=1.0, bump=0.3)
    rnd = random.Random(4)
    C = []
    for i in range(40):
        p = (rnd.uniform(-60, 60), rnd.uniform(60, 130), rnd.uniform(30, 110))
        c = k.sphere(f"cloud{i}", 1.0, p, cm, seg=24, scale=(rnd.uniform(9, 18), rnd.uniform(7, 12), rnd.uniform(6, 10)))
        k.displace(c, 6.0, 2.0, seed=i)
        C.append(c)
    for o in C:
        o.visible_shadow = False
        k.tag(o, "clouds")
    # warriors below, bracing / shielding eyes, rim-lit
    wm = k.mat("warrior_m", (0.05, 0.035, 0.03), 0.7)
    for i, (x, y) in enumerate(((-1.6, 1.0), (0.9, 1.6), (2.4, 0.6), (-3.0, 2.4), (0.0, 3.5))):
        k.tag(a1.raised_hands_figure(k, (x, y + 5.0, 0), wm, face=180 + rnd.uniform(-20, 20), h=rnd.uniform(1.7, 1.85), seed=i,
                                     name=f"brace{i}"), "warriors")
    ch = k.kit("krk_rank_chariot", (5.5, 9, 0), face=150, m=wm)
    k.tag(ch, "warriors")
    k.soldier_line(-14, 12, 16, 12, kind="krk_kaurava_soldier", m=k.silhouette_mat("far_sil"), seed=2, face=180, jitter=1.2,
                   tag_name="warriors")
    k.light("AREA", (0, 30, 4), color=(0.3, 0.6, 1.0), energy=3000, size=10, target=(0, 1, 1.5))   # blue plasma rim
    k.light("AREA", (1, 14, 3.5), color=(0.3, 0.65, 1.0), energy=2500, size=6, target=(0, 6, 1.4))   # close blue rim on warriors
    k.light("AREA", (-10, 60, 8), color=(1.0, 0.4, 0.15), energy=1.2e4, size=30, target=(0, 95, 60))   # fire under-light on storm
    k.camera((0.5, -4.5, 1.2), (-1.0, 40.0, 19.0), lens=22, roll=14)
    k.post(mist=(40, 120, (0.1, 0.05, 0.06), 0.3), bloom=1.0, bloom_threshold=0.8, vignette=0.4, contrast=12, saturation=1.15)
