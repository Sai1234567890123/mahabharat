"""REF-0365 Surya-Kavach reveal: crowned Karna on a cliff edge at golden hour, low angle, drawing his bow before a giant
setting sun, golden sun-emblem chest armour throwing solar beams, fire-orange sky, river valley below (vertical reel)."""
import math
TITLE = "Karna draws his bow on the cliff before the giant sun"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crowned Karna drawing his bow, heroic centre", src="end_beats / mahabharata_application", tags=["karna"], min=0.05, where="center"),
    dict(item="Giant setting sun behind him", src="end_beats / lighting", tags=["sun"], min=0.04),
    dict(item="Rocky cliff edge he stands on", src="end_beats / camera_angle", tags=["cliff"], min=0.08),
    dict(item="Solar energy beams shooting from the Kavach chest armour", src="vfx_elements", tags=["beams"], min=0.01),
    dict(item="River valley / distant land below", src="shot_scale", tags=["valley"], min=0.03),
    dict(item="Low-angle silhouette framing against the sun", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Rich golden-hour sunset flare", src="lighting", visual=True),
    dict(item="Palette: molten gold, fiery orange-yellow, warm skin, dark silhouette", src="palette", visual=True),
]
VISUAL = {6: "pass: rich golden-hour glow, huge low sun haloing the horizon, warm flare",
          7: "partial: molten gold / fiery orange / warm skin read; Karna is lit rather than a dark silhouette, the bow itself is not modelled (pose only), Kavach burst reads as a white starburst"}
# GATE FAIL after 3 previews: cliff 0 %. The dark rock under his feet sits in the bottom of the 9:16 frame, which the ID pass
# never sees (check.py renders reels at 320x180, so only the middle band of the frame is scored).
# Next fix: drop the camera to z ~0.4 and/or push the ledge toward the camera (y -3.5) so the rock edge fills the lower frame; add k.bow in his hand.


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="3d", exposure=-1.0)
    cam = (0.6, -2.7, 1.2)
    k.world_sky(zenith=(0.25, 0.08, 0.04), horizon=(1.0, 0.55, 0.15), ground=(0.3, 0.12, 0.05), strength=1.2,
                sun_dir=(0, 1, 0.12), sun_color=(1.0, 0.7, 0.3), sun_glow=4.0, glow_size=0.25)
    k.sun(azimuth=180, elevation=8, color=(1.0, 0.6, 0.25), strength=3.0, angle=2.0)
    # the cliff: a rough rock spur he stands on, the valley floor far below
    rock = k.mat_noise("rock", (0.08, 0.05, 0.035), (0.22, 0.13, 0.07), scale=2.5, rough=0.9, bump=0.8)
    cl = k.cyl("cliff", 4.5, 40, (0, 0.5, -40), rock, seg=9, r2=3.2, smooth=False)
    k.displace(cl, 0.8, 1.5, seed=2)
    k.tag(cl, "cliff")
    led = k.box("ledge", (5.0, 5.0, 3.0), (0.3, -1.2, -1.5), rock, rot=(0, 3, 6))
    k.displace(led, 0.25, 0.8, seed=5)
    k.tag(led, "cliff")
    val = k.plane("valley", 2000, 2000, (0, 600, -60), k.mat_noise("valley_m", (0.18, 0.1, 0.04), (0.35, 0.2, 0.08), scale=0.01))
    k.tag(val, "valley")
    riv = k.plane("river", 30, 900, (20, 500, -59.8), k.mat("river_m", (1.0, 0.7, 0.35), 0.05, metal=0.6), rot=(0, 0, 8))
    k.tag(riv, "valley")
    k.tag(k.mountains((0, 900, -60), 1600, 120, m=k.mat("far_ridge", (0.35, 0.16, 0.06), 0.9), seed=4), "valley")
    # giant sun behind him
    sun = k.sphere("sun_disc", 75, (20, 320, 45), k.emission("sun_m", (1.0, 0.72, 0.3), 4.0), seg=32)
    k.tag(sun, "sun")
    ka = k.hero("karna", (0, 0, 0), 15, "bow_full_draw")
    A.slim(ka, 1)
    hb = A.bone_world(ka, "chest")
    # solar beams from the Kavach
    k.tag(k.halo((hb.x, hb.y - 0.2, hb.z + 0.05), 0.2, (1.0, 0.85, 0.4), 6, face_to=cam, rings=2, rays=16, name="kavach"), "beams")
    k.light("AREA", (0, 3, 3), (1.0, 0.65, 0.3), 700, 2.0, target=(0, 0, 1.5))
    k.light("AREA", (2.0, -3.0, 2.0), (1.0, 0.75, 0.5), 90, 2.0, target=(0, 0, 1.5))
    k.motes((0, 2, 2), (4, 4, 2.5), 80, (0.01, 0.025), (1.0, 0.75, 0.3), 8.0, seed=2)
    k.camera(cam, (0.0, 3.0, 2.1), lens=26)
    k.post(mist=(60, 700, (1.0, 0.55, 0.2), 0.35), bloom=0.7, bloom_threshold=0.9, contrast=12, saturation=1.15, vignette=0.3)
