"""REF-0180 Chakravyuha 3v1 previs: Abhimanyu (flat white) mid-parry against three attackers (warm peach and cool
light-grey coded) on a neutral slate-grey stone arena, crisp cast shadows, a yellow impact-dust puff (clean cel-shaded
previs look with black ink lines). The reel is 16:9 footage on a 10-column sheet, so 9:16 cells do not line up with
frames: TARGET_CELL is None."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Chakravyuha Previs: Abhimanyu 3v1"
TARGET_CELL = (9, 1)  # best-scoring cell of the preview (set by the lead; the agent left it open)
CHECKLIST = [
    dict(item="Flat-white lead fighter mid-parry, readable full body", src="start_beats / palette", tags=["lead"], min=0.04),
    dict(item="Three attackers colour-coded peach and light grey", src="start_beats / palette", tags=["attackers"], min=0.06),
    dict(item="Neutral slate-grey arena floor and walls", src="palette", tags=["arena"], min=0.3),
    dict(item="Yellow ground-impact dust puff", src="vfx", tags=["dust"], min=0.003),
    dict(item="Waist/shoulder-level combat angle", src="camera_angle", cam=dict(z_max=1.7, lens_max=40)),
    dict(item="Uniform overcast grey light with crisp directional cast shadows", src="lighting", visual=True),
    dict(item="Cel-shaded flat fills with crisp black ink lines", src="art_style", visual=True),
]
VISUAL = {5: "pass: flat grey overcast with crisp cast shadows under every fighter", 6: "partial: posterized flat fills and ink edges read as previs; the peach coding is weak (attackers read grey-pink), the lead pose is a static sword draw, not a dynamic parry, and the big kit spears clutter the frame"}


def build(k):
    import _s4 as s
    rnd = random.Random(180)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.45, 0.47, 0.5), horizon=(0.5, 0.5, 0.52), strength=0.6)
    floor = k.ground(size=120, c1=(0.16, 0.17, 0.18), c2=(0.22, 0.23, 0.24), scale=0.3, bump=0.1)
    k.tag(floor, "arena")
    wall_m = k.mat("wall", (0.36, 0.37, 0.4), rough=0.9)
    A = [k.box("wall_back", (60, 1, 7), (0, 18, 3.5), wall_m)]
    for i in range(6):
        A.append(k.box(f"block{i}", (rnd.uniform(2, 5), rnd.uniform(2, 4), rnd.uniform(2, 5)), (rnd.uniform(-14, 14), rnd.uniform(10, 16), 1.5),
                       wall_m, rot=(0, 0, rnd.uniform(-20, 20))))
    A.append(k.kit("krk_chariot_wreck", (-7, 11, 0), 30, m=wall_m))
    for o in A:
        k.tag(o, "arena")
    white = k.mat("flat_white", (0.85, 0.85, 0.85), rough=1.0, spec=0.0)
    peach = k.mat("flat_peach", (0.85, 0.55, 0.48), rough=1.0, spec=0.0)
    lgrey = k.mat("flat_lgrey", (0.55, 0.57, 0.6), rough=1.0, spec=0.0)
    lead = k.hero("arjuna", (0.2, 3, 0), 200, "sword_draw", tag_name="lead", silhouette=white)
    sw = k.sword((0.0, 2.6, 1.5), 1.0, m=white, rot=(0, 60, 20), name="lead_sword")
    k.tag(sw, "lead")
    # attackers: two peach kit soldiers + one light-grey, one in the foreground with his back to camera
    at = [k.kit("krk_kaurava_soldier", (-1.4, 4.0, 0), 120, m=peach), k.kit("krk_kaurava_soldier_b", (2.0, 4.6, 0), 240, m=lgrey),
          k.kit("krk_kaurava_soldier", (0.95, 0.4, 0), 160, m=peach)]
    for o in at:
        k.tag(o, "attackers")
    staff = s.beam(k, "staff", (-2.6, 4.2, 0.4), (-0.6, 3.4, 2.3), 0.03, 0.03, k.mat("staff", (0.2, 0.18, 0.16)))
    k.tag(staff, "attackers")
    puff = s.blobs(k, "dust", (-1.0, 4.0, 0.08), (0.6, 0.4, 0.04), 8, (0.15, 0.3), k.mat("dust_y", (0.85, 0.7, 0.15), rough=1.0),
                   seed=2, squash=(1.6, 1.0, 0.35))
    k.tag(puff, "dust")
    k.sun(azimuth=330, elevation=42, color=(1.0, 1.0, 1.0), strength=3.0, angle=0.5)
    k.camera((-0.4, -1.4, 1.35), (0.3, 3.4, 1.05), lens=26)
    k.post(posterize=8, ink=1.0, contrast=6, saturation=1.0)
