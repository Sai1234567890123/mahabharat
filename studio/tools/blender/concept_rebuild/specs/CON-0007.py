"""CON-0007 Vishwaroopa Silhouette Crowd Gaze (Kurukshetra, Krishna & Arjuna), 2D anime / cel look."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vishwaroopa Silhouette Crowd Gaze"
CHECKLIST = [
    dict(item="Horizontal row of silhouetted charioteers and soldiers", src="description / assets", tags=["crowd"], min=0.08, where="bottom"),
    dict(item="Raised hands in reverent stillness", src="animation", tags=["raised"], min=0.01),
    dict(item="Krishna towering and expanding luminously in the mist", src="description / animation", tags=["krishna"], min=0.04, where="upper_half"),
    dict(item="Blazing rear golden halo", src="lighting / assets", tags=["halo"], min=0.05),
    dict(item="Volumetric fog layers", src="vfx", tags=["fog"], min=0.1),
    dict(item="Low wide 24 mm behind the soldier line", src="camera", cam=dict(lens_max=26, z_max=2.0, pitch_min=3)),
    dict(item="Golden mist, sepia-umber palette, cel-shaded anime look", src="style / palette", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: golden mist and sepia-umber palette read, cel posterize + ink look; the fog cards show a hard horizontal edge across mid-frame and Krishna is warm-skinned, not blue"}
# a2 fix pass (13 Dec): Krishna moved to y 36 and the halo with him (krishna 0.031 -> passes), camera aims a little
# higher. Preview: auto 6/6, gate pass.


def build(k):
    import random
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.05, 0.025), horizon=(0.75, 0.5, 0.2), ground=(0.12, 0.08, 0.04), strength=1.0,
                sun_dir=Vector((0.0, 1.0, 0.3)).normalized(), sun_color=(1.0, 0.75, 0.35), sun_glow=6.0, glow_size=0.08)
    k.ground(c1=(0.1, 0.06, 0.03), c2=(0.2, 0.13, 0.06), scale=0.5)
    cam_loc = Vector((0.0, -6.0, 1.3))
    # Krishna: towering luminous figure far behind the line, arms opening
    kr = k.hero("krishna", (0, 36, 0.0), face=0, pose_name="levitate", scale=14.0, tag_name="krishna")
    k.light("AREA", (0, 30, 20), color=(1.0, 0.8, 0.45), energy=1.5e5, size=12, target=(0, 36, 14))   # soft front glow on him
    halo_c = Vector((0, 40, 22))
    h = k.halo(tuple(halo_c), 12, color=(1.0, 0.72, 0.3), strength=10, face_to=tuple(cam_loc), rings=3, rays=24)
    k.tag(h, "halo")
    k.sun(azimuth=180, elevation=14, color=(1.0, 0.72, 0.35), strength=4.0)                         # rear golden backlight
    # fog layers: warm glowing cards stacked in depth, between the line and Krishna
    for i, (y, z, a) in enumerate([(12, 1.5, 0.9), (22, 3.0, 1.2), (34, 4.5, 1.6), (40, 1.0, 2.0)]):
        f = k.plane(f"fogcard{i}", 140, 7 + i * 2, (0, y, z), k.glow_falloff(f"fog_m{i}", (0.95, 0.62, 0.28), a, 1.8), rot=(90, 0, 0))
        f.visible_shadow = False
        k.tag(f, "fog")
    # soldier line just in front of the camera: kit soldiers + chariots, all silhouettes
    sil = k.silhouette_mat("crowd_sil", (0.02, 0.012, 0.008))
    k.soldier_line(-9, -1.5, 1.2, 7, kind="krk_pandava_archer", m=sil, seed=4, jitter=0.35, face=180, tag_name="crowd")
    k.soldier_line(1.8, 9, 1.0, 7, kind="krk_kaurava_soldier", m=sil, seed=5, jitter=0.35, face=180, tag_name="crowd")
    ch = k.kit("krk_rank_chariot", (-12, 4.0, 0), face=95, m=sil)
    ch2 = k.instance(ch, (12, 4.5, 0), face=85)
    for o in (ch, ch2):
        k.tag(o, "crowd")
    # raised-hands soldiers in the gap of the line (low-poly silhouettes: a second rigged hero ran out of memory)
    import _agent1 as a1
    rnd = random.Random(8)
    for i, x in enumerate([-1.0, 0.3, 1.2, -4.5, 4.8]):
        f = a1.raised_hands_figure(k, (x, rnd.uniform(0.4, 0.9) if abs(x) < 2 else 2.2, 0), sil, face=180 + rnd.uniform(-10, 10),
                                   h=rnd.uniform(1.7, 1.85), seed=i, name=f"praying{i}")
        k.tag(f, "raised")
    k.camera(tuple(cam_loc), (0.0, 40.0, 8.5), lens=24)
    k.post(mist=(15, 60, (0.85, 0.56, 0.25), 0.5), bloom=0.7, bloom_threshold=0.8, posterize=9, ink=0.9, vignette=0.35,
           saturation=1.1)
