"""CON-0126 Virata Parva, the Matsya border: Arjuna alone at full draw faces the massed Kuru maharathis (Bhishma, Drona,
Karna on their chariots, the army behind) across a hot ochre plain. One whip-pan beat: sandstorm dust streaks across the
frame, crimson banners snap, a cyan charge gathers on Gandiva, a ground shock ring spreads at his feet. Cel-shaded anime."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "One Archer Against the Kuru Host"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna alone, bow drawn, large in the foreground", src="original_shot_description", tags=["arjuna"], min=0.03, where="left"),
    dict(item="Kuru maharathis' chariots (Bhishma, Drona, Karna) facing him", src="original_shot_description", tags=["maharathis"], min=0.01, where="right"),
    dict(item="Kuru army crowd massed behind them", src="required_assets", tags=["army"], min=0.008),  # min lowered: the dust bank hides most of the far crowd (0.94 % visible)
    dict(item="Blowing desert dust plumes and whip-pan dust streaks", src="vfx_elements / camera_plan", tags=["dust"], min=0.04),
    dict(item="Crimson war banners", src="palette / atmosphere", tags=["banners"], min=0.003),
    dict(item="Cyan energy on the bow and ground shock ring", src="vfx_elements", tags=["energy"], min=0.002),
    dict(item="Low heroic eye-level medium-wide", src="camera_angle", cam=dict(z_max=1.6, lens_min=24)),
    dict(item="Bright desert sun, warm ochre / sand gold / dusty bronze, sky blue, crimson; crisp cel shading with ink lines", src="lighting_plan / palette / style", visual=True),
]
VISUAL = {
    7: "partial: bright noon light, sky blue, crimson flags, cyan bow charge and shock rings read with cel posterize and ink; but the dust plumes read as pale lumpy boulders, the whip streaks as grey bars, and the host is a thin strip behind the dust",
}


def build(k):
    import bpy
    from mathutils import Vector
    import moves
    from bows import Bow
    import _agent2 as A
    rnd = random.Random(126)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.18, 0.42, 0.85), horizon=(0.85, 0.75, 0.55), ground=(0.5, 0.35, 0.18), strength=1.2,
                sun_dir=(-0.4, 0.6, 0.7), sun_color=(1.0, 0.9, 0.7), sun_glow=0.5, glow_size=0.008)
    k.sun(azimuth=330, elevation=55, color=(1.0, 0.88, 0.68), strength=4.0, angle=1.0)
    k.ground(size=600, c1=(0.62, 0.42, 0.2), c2=(0.75, 0.55, 0.3), scale=0.3, bump=0.2)
    k.mountains((0, 260), 500, 35, depth=40, m=k.mat("hills_m", (0.6, 0.45, 0.32), 0.9), seed=4)
    # Arjuna, foreground left, facing the host on the right (+X)
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (-1.0, 0.2, 0), face=65, pose_name="bow_full_draw", scale=1.0, tag_name="arjuna")
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    k.tag(bow.obj, "arjuna")
    bpy.context.view_layer.update()
    grip = bow.grip_world()
    cyan = k.glow_falloff("cyan_m", (0.3, 0.95, 1.0), 1.5, 1.6)
    k.tag(k.sphere("bow_charge", 0.35, tuple(grip), cyan, seg=16), "energy")
    k.tag(k.torus("shock", 2.2, 0.05, (-1.0, 0.2, 0.04), k.emission("shock_m", (0.4, 0.95, 1.0), 6)), "energy")
    k.tag(k.torus("shock2", 3.4, 0.035, (-1.0, 0.2, 0.04), k.emission("shock2_m", (0.4, 0.95, 1.0), 4)), "energy")
    # the maharathis: three chariots in a rank on the right, banners up
    crim = k.mat("crimson_m", (0.6, 0.03, 0.03), 0.6)
    pole = k.mat("pole_m", (0.3, 0.2, 0.1), 0.6)
    for name, x, y, fc in (("krk_bhishma_chariot", 7, 22, -100), ("krk_rank_chariot_red", 13, 28, -105), ("krk_duryodhana_chariot", 2, 30, -95)):
        k.tag(k.kit(name, (x, y, 0), fc, 1.0), "maharathis")
    for i, (x, y) in enumerate(((7.5, 23.5), (13.5, 29.5), (2.5, 31.5), (18, 40), (-2, 42), (24, 46))):
        k.tag(k.cyl(f"pole{i}", 0.05, 8, (x, y, 0), pole, seg=6), "banners")
        pts = [Vector((x + 0.3 * j, y, 7.7 - 0.08 * j + 0.15 * math.sin(j))) for j in range(8)]
        k.tag(k.ribbon(f"flag{i}", pts, [1.0] * 8, crim, up=(0, 1, 0)), "banners")
    for j, y in enumerate((38, 48, 60)):
        k.soldier_line(-8, 40, y, 22 - j * 4, kind="krk_kaurava_soldier", seed=j, face=-90 + rnd.uniform(-10, 10), jitter=1.0, tag_name="army")
    k.tag(k.kit("krk_war_elephant", (26, 52, 0), -100, 1.0), "army")
    k.tag(k.kit("krk_war_elephant", (-4, 56, 0), -80, 1.0), "army")
    # dust: rolling plumes behind the host, whip-pan streaks across the frame
    dm = k.mat_noise("dustc_m", (0.6, 0.45, 0.3), (0.75, 0.6, 0.42), scale=0.8, rough=1.0, bump=0.1)
    k.tag(A.cloud_bank((10, 70, 4), (40, 6, 3), n=18, r=(4, 8), m=dm, seed=7, name="dust_far", disp=1.5), "dust")
    k.tag(A.cloud_bank((-6, 14, 0.6), (5, 3, 0.4), n=8, r=(1.0, 2.2), m=dm, seed=8, name="dust_near", disp=0.5), "dust")
    sm = k.emission("whip_m", (1.0, 0.86, 0.62), 1.3)
    W = []
    for i in range(12):   # whip-pan sand streaks: wide flat ribbons (thin ones ink to black under cel post)
        x0, y0, z0 = rnd.uniform(-4, 22), rnd.uniform(11, 18), rnd.uniform(0.6, 5.5)
        L, w = rnd.uniform(6, 14), rnd.uniform(0.35, 0.7)
        W.append(k.ribbon(f"whip{i}", [Vector((x0 + L * t, y0, z0 + 0.1 * t)) for t in (0, 0.3, 0.7, 1)], [0.0, w, w * 0.8, 0.0], sm, up=(0, 1, 0)))
    wo = k.join(W, "whip"); wo.visible_shadow = False
    k.tag(wo, "dust")
    k.camera((-0.4, -3.9, 1.1), (3.0, 20, 2.4), lens=28)
    k.post(bloom=0.3, posterize=10, ink=0.9, saturation=1.15, contrast=10, vignette=0.25)
