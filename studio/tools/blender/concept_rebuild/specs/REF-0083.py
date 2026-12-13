"""REF-0083 Lone archer in sunset mist: Arjuna stands as a black silhouette, bow at his side, on a misty plain
dead centre in front of a blazing low sun, crimson-rust clouds above, glowing amber mist pooling around his feet
(start beats 001-025, end beat 094-100: Kurukshetra dusk). The reel is landscape; TARGET_CELL (0, 4) is a 16:9 cell,
so its score is rough."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arjuna Alone in the Kurukshetra Dusk Mist"
TARGET_CELL = (0, 4)
CHECKLIST = [
    dict(item="Lone bow-bearing warrior silhouette, centred", src="start_beats", tags=["arjuna"], min=0.01),
    dict(item="Blazing amber-gold sun core behind him", src="palette / lighting", tags=["sun"], min=0.004),
    dict(item="Deep crimson-rust cloud bank", src="palette", tags=["clouds"], min=0.1),
    dict(item="Low-lying glowing mist layers", src="vfx_elements", tags=["mist"], min=0.05),
    dict(item="Dark misty plain under him", src="shot_scale", tags=["ground"], min=0.1),
    dict(item="Atmospheric dust motes", src="vfx_elements", tags=["motes"], min=0.0005),
    dict(item="Eye-level wide across the misty horizon", src="camera_angle", cam=dict(z_max=3.0, pitch_min=-8, pitch_max=8)),
    dict(item="Fiery golden-hour backlight crushing the foreground to silhouette; orange/rust/charcoal palette", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: backlit black archer on a dark plain with a hot sun core and horizontal glare band; sky stays too orange and evenly bright vs the reel's dark smoky-purple cloud ceiling, figure slightly under the coverage bar (0.008). Landscape reel: cell score rough"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    cam = Vector((0, -16, 1.4))
    k.world_sky(zenith=(0.04, 0.03, 0.05), horizon=(0.35, 0.07, 0.04), ground=(0.12, 0.03, 0.02), strength=0.8)
    k.tag(k.ground(c1=(0.05, 0.02, 0.015), c2=(0.1, 0.04, 0.025), scale=0.4), "ground")
    sun_c = Vector((0, 120, 4.0))
    _s5.tag_all(k, _s5.sun_disc(k, sun_c, 1.6, cam, color=(1.0, 0.6, 0.3), strength=60, glow=6.0), "sun")
    rnd = random.Random(7)
    C = []
    cm = k.mat_noise("cloud_rust", (0.04, 0.025, 0.035), (0.25, 0.06, 0.04), scale=3.0, rough=1.0, bump=0.0)
    for i in range(40):
        x = rnd.uniform(-70, 70)
        z = rnd.uniform(9, 45)
        C.append(k.sphere(f"cloud{i}", rnd.uniform(8, 18), (x, rnd.uniform(90, 140), z), cm, seg=16,
                          scale=(1.6, 0.5, rnd.uniform(0.12, 0.25))))
    for o in C:
        o.visible_shadow = False
    _s5.tag_all(k, C, "clouds")
    M = []
    for i in range(5):
        M.append(k.sphere(f"mist{i}", 1.0, (rnd.uniform(-6, 6), 10 + i * 16, 0.0),
                          k.glow_falloff(f"mist_m{i}", (1.0, 0.3, 0.1), 0.7 + 0.15 * i, 1.4), seg=24,
                          scale=(40, 8, 1.6 + 0.3 * i)))
    M.append(k.sphere("glare", 1.0, (0, 100, 4.5), k.glow_falloff("glare_m", (1.0, 0.55, 0.3), 6.0, 1.0), seg=24,
                      scale=(70, 2, 1.2)))
    for o in M:
        o.visible_shadow = False
    _s5.tag_all(k, M, "mist")
    sil = k.silhouette_mat("sil", (0.01, 0.006, 0.005))
    h = k.hero("arjuna", (0, 0, 0), face=10, pose_name="stand", scale=1.15, silhouette=sil)
    k.tag(h.rig, "arjuna")
    k.tag(k.bow((0.55, -0.05, 1.0), h=1.7, m=sil, rot=(0, 8, 0)), "arjuna")
    k.tag(k.motes((0, 4, 2), (8, 6, 2), n=150, r=(0.01, 0.025), color=(1.0, 0.6, 0.25), strength=8, seed=2, name="motes"), "motes")
    k.sun(180, 4, color=(1.0, 0.35, 0.12), strength=3)
    k.light("AREA", (0, 3, 2.5), color=(1.0, 0.45, 0.15), energy=400, size=4, target=(0, 0, 1))
    k.camera(tuple(cam), (0, 0, 2.2), lens=42)
    k.post(mist=(4, 60, (0.55, 0.14, 0.07), 0.55), bloom=0.8, bloom_threshold=0.85, vignette=0.4, saturation=1.1, contrast=12)
