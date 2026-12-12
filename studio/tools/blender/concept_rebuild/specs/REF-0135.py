"""REF-0135 the divine release: on the blood-crimson plain of Kurukshetra under a blazing amber sky, Arjuna at full draw
in low heroic profile beside his white-horsed ratha; a glowing golden arrow streaks up across the sky and bursts into a
radial solar flare. Red banners snap and a red dust cloud rolls behind. Cel-shaded anime, dark ink lines."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "The Golden Arrow Over the Crimson Plain"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna at full draw, large in the low foreground", src="start_beats / end_beats", tags=["arjuna"], min=0.04),
    dict(item="Glowing golden arrow comet trail streaking across the sky", src="end_beats / vfx_elements", tags=["arrow"], min=0.008),
    dict(item="Radial starburst solar flash where the arrow bursts", src="end_beats / vfx_elements", tags=["flare"], min=0.01, where="top"),
    dict(item="Blood-crimson battlefield plain", src="palette / art_style", tags=["ground"], min=0.15, where="bottom"),
    dict(item="Ratha with white horses", src="start_beats", tags=["ratha"], min=0.015),
    dict(item="Red banners and red billowing dust cloud", src="start_beats / vfx_elements", tags=["banners", "dust"], min=0.004),
    dict(item="Low heroic angle", src="camera_angle", cam=dict(z_max=1.2, pitch_min=5)),
    dict(item="Warm golden-amber sun, crisp cel rim light, deep warm brown shadow blocks; crimson ground, golden-ochre sky, burnished gold", src="lighting / palette / art_style", visual=True),
]
VISUAL = {
    7: "partial: golden-ochre sky, blood-crimson plain, crisp posterized cel blocks with ink and warm rim on Arjuna read; but the white horses go tan under the amber light, the trail reads olive-gold rather than glowing, and the flare is a pale disc with spikes",
}


def build(k):
    import bpy
    import moves
    from bows import Bow
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(135)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.75, 0.42, 0.14), horizon=(1.0, 0.72, 0.32), ground=(0.4, 0.08, 0.04), strength=1.0)
    k.sun(azimuth=150, elevation=18, color=(1.0, 0.72, 0.38), strength=4.0, angle=1.0)
    k.ground(size=600, c1=(0.4, 0.04, 0.03), c2=(0.58, 0.1, 0.05), scale=0.3, bump=0.2)
    # Arjuna, profile facing +X, at full draw
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (-0.2, 0, 0), face=60, pose_name="bow_full_draw", scale=1.0, tag_name="arjuna")
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    k.tag(bow.obj, "arjuna")
    grip = bow.grip_world()
    # golden comet trail: thin at the bow, fat and bright at the arrow head, up into the sky
    head = Vector((6.0, 20.0, 15.0))
    pts = A.bezier(grip + Vector((0.4, 0, 0.1)), Vector((3.5, 9.0, 6.5)), head, n=24)
    ws = [0.05 + 0.9 * (i / 24) ** 1.5 for i in range(25)]
    # emission only and modest strength: a see-through glow layer goes grey, and strong emission clips to white-grey
    core = k.ribbon("trail_core", pts, ws, k.emission("trail_core_m", (1.0, 0.75, 0.2), 1.6), up=(0, -0.3, 1))
    for o in (core,):
        o.visible_shadow = False
        k.tag(o, "arrow")
    k.tag(k.arrow(pts[-2], head + (head - pts[-2]).normalized() * 0.9, r=0.06, m=k.emission("arrow_m", (1.0, 0.85, 0.4), 4.0)), "arrow")
    # solar flare burst ahead of the arrow
    cam = (0.6, -4.0, 0.6)
    fl = k.halo(head + Vector((0.8, 2.0, 1.6)), 2.3, color=(1.0, 0.7, 0.2), strength=2.0, face_to=cam, rings=2, rays=16)
    fl.visible_shadow = False
    k.tag(fl, "flare")
    # the ratha with its white team behind him, angled toward camera
    k.tag(k.kit("krk_arjuna_chariot", (0.8, 14.0, 0), 30, 1.0), "ratha")
    k.tag(k.kit("krk_horse_team", (0.8, 14.0, 0), 30, 1.0), "ratha")
    crim = k.mat("crimson_m", (0.65, 0.03, 0.03), 0.6)
    pole = k.mat("pole_m", (0.3, 0.18, 0.08), 0.6)
    for i, (x, y) in enumerate(((0.2, 15.2), (1.6, 15.8), (-6, 26), (6, 28))):
        k.tag(k.cyl(f"staff{i}", 0.05, 6.0, (x, y, 0), pole, seg=6), "banners")
        p = [Vector((x - 0.35 * j, y + 0.1 * j, 5.8 - 0.07 * j + 0.18 * math.sin(j * 1.4 + i))) for j in range(8)]
        k.tag(k.ribbon(f"flag{i}", p, [0.9 - 0.05 * j for j in range(8)], crim, up=(0, 1, 0)), "banners")
    # red billowing dust cloud rolling behind
    dm = k.mat_noise("dust_m", (0.55, 0.14, 0.07), (0.78, 0.32, 0.14), scale=0.6, rough=1.0, bump=0.1)
    k.tag(A.cloud_bank((-10, 30, 3), (16, 5, 2.5), n=14, r=(3, 6), m=dm, seed=5, name="dust", disp=1.2), "dust")
    # warm fill from the camera side so his face reads against the rim
    k.light("AREA", (4, -8, 3), color=(1.0, 0.75, 0.5), energy=900, size=4, target=(0, 0, 1.5))
    k.camera(cam, (0.6, 2.0, 2.6), lens=28)
    k.post(bloom=0.25, posterize=10, ink=0.9, saturation=1.15, contrast=10, vignette=0.25)
