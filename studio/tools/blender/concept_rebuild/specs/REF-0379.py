"""REF-0379 Kurukshetra mood key (reel rebuild, original scene, 9:16 anime/graphic): extreme-wide side silhouette of a
four-horse war chariot with its archer and a tattered battle flag, galloping along a dark ridge against a burnt-orange
sunset sun under a blood-crimson sky, smoky sepia dust trailing from the wheels and embers drifting up."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Chariot silhouette against the Kurukshetra sunset"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Backlit four-horse chariot silhouette", src="start_beats / blender_tasks", tags=["chariot"], min=0.02),
    dict(item="Archer warrior standing in the chariot", src="start_beats", tags=["warrior"], min=0.002),
    dict(item="Low orange sunset sun behind", src="lighting / start_beats", tags=["sun"], min=0.004),
    dict(item="Tattered battle flag on the chariot", src="blender_tasks", tags=["flag"], min=0.0008),
    dict(item="Smoky dust clouds and embers", src="vfx_elements", tags=["dust"], min=0.01),
    dict(item="Side silhouette extreme wide, low horizon", src="camera_angle / shot_scale", cam=dict(z_max=2.5, pitch_min=-5, pitch_max=15)),
    dict(item="Backlit orange sunset under a crimson sky, bold graphic silhouette lighting", src="lighting", visual=True),
    dict(item="Burnt orange, blood crimson, sepia dust, slate charcoal; tragic warrior elegy", src="palette / atmosphere", visual=True),
]
VISUAL = {6: "pass: big low sun disc and orange glow behind a black chariot silhouette under a blood-crimson sky band, posterized graphic look",
          7: "partial: burnt orange, crimson, sepia dust and charcoal ground read as a war elegy, but the horse team reads as a lumpy black mass (ink + black emission) and the lower 35 % is flat black ground"}


def build(k):
    import random
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    sun_dir = Vector((0.0, 1.0, 0.16)).normalized()
    k.world_sky(zenith=(0.22, 0.015, 0.02), horizon=(1.0, 0.36, 0.08), ground=(0.08, 0.03, 0.02), strength=1.0)
    k.sun(azimuth=180, elevation=8, color=(1.0, 0.55, 0.25), strength=3.0)
    # big low sun disc (solid emission) behind the chariot
    k.tag(k.disc("sun_disc", 9.0, (3.0, 160, 22), k.emission("sun_m", (1.0, 0.72, 0.3), 6.0), rot=(90, 0, 0)), "sun")
    halo = k.disc("sun_glow", 30.0, (3.0, 161, 22), k.glow_falloff("sun_glow_m", (1.0, 0.45, 0.12), 1.4, 2.0), rot=(90, 0, 0))
    halo.visible_shadow = False
    k.tag(halo, "sunglow")
    k.ground(c1=(0.03, 0.015, 0.01), c2=(0.06, 0.03, 0.02), scale=0.5)
    # dark ridge the chariot rides along, and far slate hills
    k.tag(k.box("ridge", (200, 20, 1.0), (0, 2, -0.2), k.silhouette_mat("ridge_sil", (0.02, 0.01, 0.008))), "ground")
    sil = k.emission("black_sil", (0.0, 0.0, 0.0), 1.0)
    F = 90.0
    ch = k.kit("krk_rank_chariot", (-1.0, 0, 0.3), face=F, m=sil)
    team = k.kit("krk_horse_team", (-1.0, 0, 0.3), face=F, m=sil)
    k.tag(ch, "chariot"); k.tag(team, "chariot")
    # archer on the deck (moved toward the near rail after preview 3: the chariot canopy hid all but his head): kit archer as a black silhouette
    # archer on the deck (moved toward the near rail after preview 3: the chariot canopy hid all but his head): one rigged hero as a pure black silhouette at full draw, aiming forward and up
    k.hero("karna", (-2.2, -0.55, 2.7), face=F, pose_name="bow_full_draw", tag_name="warrior", silhouette=sil)
    import _agent5 as _agent3   # local copies of rocks / no_hero_subsurf
    _agent3.no_hero_subsurf()
    # flagpole + tattered flag streaming back (wind from the gallop)
    k.tag(k.cyl("flagpole", 0.05, 4.2, (-3.6, 0.2, 1.0), sil, seg=6), "flag")
    rnd = random.Random(7)
    pts = [(-3.6 - i * 0.45, 0.2, 4.9 - i * 0.07 + rnd.uniform(-0.12, 0.12)) for i in range(6)]
    k.tag(k.ribbon("flag", pts, [0.9, 0.85, 0.7, 0.55, 0.4, 0.25], sil, up=(0, 1, 0)), "flag")
    # sepia dust trailing from the wheels (opaque toon cloud) + glowing embers
    import _agent5 as A
    dm = k.mat("dust_sepia", (0.55, 0.24, 0.1), 1.0, emit=(0.8, 0.35, 0.12), emit_strength=0.6)
    for i, (x, sc) in enumerate(((-6, 1.0), (-9.5, 1.5), (-13.5, 2.0))):
        k.tag(A.blobs(k, f"dust{i}", (x, 1.2, 0.8 * sc), (1.5 * sc, 1.0, 0.6 * sc), 9, (0.6 * sc, 1.2 * sc), dm, seed=i,
                      squash=(1.5, 1.0, 0.8)), "dust")
    k.tag(k.motes((-2, 2, 4), (10, 3, 4), n=70, r=(0.03, 0.06), color=(1.0, 0.6, 0.2), strength=10.0, seed=3, name="embers"), "dust")
    # far slate hills
    hills = k.mat("hill_slate", (0.12, 0.05, 0.05), 1.0)
    for i, (x, r) in enumerate(((-40, 14), (-10, 10), (25, 16), (55, 12))):
        k.sphere(f"hill{i}", r, (x, 70, -r * 0.6), hills, seg=24, scale=(2.2, 1, 1))
    k.camera((0.0, -15.0, 1.0), (0.0, 0, 4.0), lens=26)
    k.post(mist=(30, 120, (0.95, 0.4, 0.15), 0.35), bloom=0.5, bloom_threshold=0.95, posterize=9, ink=0.5, vignette=0.35,
           saturation=1.15)
