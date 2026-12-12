"""REF-0358 hero photograph as a Mahabharata frame (9:16): evening prayers at the Kurukshetra camp. A towering golden
Vishnu murti (Kaumodaki gada at his side) rides a processional platform above a dense crowd of devotees throwing
magenta gulal, against a deep cobalt blue-hour sky with dark tent and shrine silhouettes. A single tight warm ray
isolates only the deity's face; the rest stays twilight blue. Slightly low-angle medium-wide telephoto framing."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Evening aarti: the golden murti in the gulal crowd"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Towering golden deity idol above the crowd, centred", src="start_beats / camera_angle", tags=["idol"], min=0.06, where="center"),
    dict(item="Warm golden ray lighting the deity's face", src="lighting / middle_beats", tags=["face_ray"], min=0.002, where="upper_half"),
    dict(item="Dense devotee crowd filling the lower frame", src="start_beats / shot_scale", tags=["crowd"], min=0.08, where="bottom"),
    dict(item="Drifting magenta gulal powder clouds", src="vfx_elements / palette", tags=["gulal"], min=0.01),
    dict(item="Skyline silhouettes under the twilight sky", src="start_beats", tags=["skyline"], min=0.01),
    dict(item="Slightly low-angle telephoto looking up at the idol", src="camera_angle / shot_scale", cam=dict(lens_min=60, pitch_min=3)),
    dict(item="Deep cobalt blue-hour sky, vivid magenta crowd, glowing gold face highlight", src="palette / lighting", visual=True),
    dict(item="Magical devotional spectacle: one focused warm ray isolating the face amid dust", src="atmosphere / blender_tasks", visual=True),
]
VISUAL = {6: "partial: deep cobalt blue-hour sky and vivid magenta devotees with pink gulal specks read well, but the gold highlight is only a rim on the shoulders and two hot-spots for eyes; the face itself stays dark",
          7: "fail: the warm ray renders as a thin solid yellow stick out of the head (reads as a spear, not a light shaft) and does not light the face; the murti is a primitive dvarapala-style figure, not a sculpted Vishnu"}


def build(k):
    import random
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(358)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.025, 0.12), horizon=(0.05, 0.1, 0.32), ground=(0.01, 0.01, 0.03), strength=1.0)
    k.sun(azimuth=200, elevation=6, color=(0.35, 0.45, 1.0), strength=0.4)
    k.ground(c1=(0.03, 0.025, 0.04), c2=(0.05, 0.04, 0.06), loc=(0, 0, -0.02))

    gold = k.mat_noise("murti_gold", (0.55, 0.32, 0.08), (0.8, 0.55, 0.18), scale=12, rough=0.3, metal=1.0, bump=0.2)
    idol = k.guardian_statue((0, 0, 2.2), h=10.0, m=gold, weapon="gada", name="murti")
    k.tag(idol, "idol")
    cart = k.mat("cart_wood", (0.12, 0.05, 0.03), 0.7)
    k.tag(k.box("cart", (5.5, 5.0, 2.2), (0, 0, 1.1), cart), "idol")
    for sx in (-1, 1):   # marigold garland swags on the cart
        k.tag(k.torus(f"garland{sx}", 1.2, 0.12, (sx * 1.4, -2.55, 1.6), k.mat("marigold", (0.9, 0.35, 0.02), 0.6),
                      rot=(90, 0, 0), scale=(1, 0.5, 1)), "idol")
    # face of the murti (head centre at local z 24/30*h above base)
    fz = 2.2 + 24.0 / 30.0 * 10.0
    face = Vector((0, -0.07, fz))
    k.light("SPOT", (1.5, -22, fz + 9), color=(1.0, 0.72, 0.32), energy=9000, size=0.15,
            target=tuple(face), spot=4, blend=0.5)
    k.light("SPOT", (3, -10, fz + 6), color=(1.0, 0.75, 0.38), energy=6000, size=0.1, target=tuple(face), spot=6, blend=0.5)
    k.light("POINT", (0, 5, fz + 1), color=(1.0, 0.6, 0.22), energy=700, size=0.5)   # warm rim behind the murti
    for o in A.open_rays(k, (2.4, -4, fz + 4.0), tuple(face), n=4, length=4.6, spread=1.5, width=(0.08, 0.2),
                         color=(1.0, 0.75, 0.38), strength=0.5, seed=4):
        k.tag(o, "face_ray")
    k.light("AREA", (0, -14, 1.5), color=(0.3, 0.4, 1.0), energy=300, size=10, target=(0, 0, 4))   # cool fill
    k.light("SPOT", (0, -26, 5), color=(1.0, 0.35, 0.65), energy=30000, size=2, target=(0, -7, 0), spot=22, blend=0.5)   # gulal-pink crowd light

    # crowd of devotees with raised hands, magenta-dusted
    mag = k.mat_noise("gulal_cloth", (0.45, 0.02, 0.2), (0.8, 0.08, 0.4), scale=6, rough=0.8)
    dark = k.mat("devotee_dark", (0.05, 0.02, 0.06), 0.8)
    for i in range(110):
        x = rnd.uniform(-9, 9)
        y = rnd.uniform(-12, -2.6)
        f = A.raised_hands_figure(k, (x, y, 0), mag if rnd.random() < 0.6 else dark, face=rnd.uniform(150, 210),
                                  h=rnd.uniform(1.6, 1.85), seed=i, name=f"dev{i}")
        k.tag(f, "crowd")
    for j in range(6):
        k.tag(k.motes((rnd.uniform(-7, 7), rnd.uniform(-11, -3), rnd.uniform(1.8, 3.2)), (2.5, 1.5, 0.8), n=260,
                      r=(0.02, 0.05), color=(1.0, 0.12, 0.5), strength=1.2, seed=j, name=f"gulal{j}"), "gulal")
    for j in range(14):   # aarti flames held over the crowd
        p = (rnd.uniform(-7, 7), rnd.uniform(-11, -3), rnd.uniform(2.0, 2.4))
        k.sphere(f"aarti{j}", 0.07, p, k.emission(f"aarti_m{j}", (1.0, 0.55, 0.15), 12), scale=(1, 1, 1.6))
    # skyline: camp tents, shrine spires, banner poles
    sil = k.silhouette_mat("skyline_sil", (0.008, 0.01, 0.03))
    for i, x in enumerate((-16, -9, 8, 15)):
        k.tag(k.spire((x, 25 + i * 3, 0), h=rnd.uniform(11, 16), r=2.5, m=sil, name=f"sp{i}"), "skyline")
    for i in range(10):
        x = rnd.uniform(-22, 22)
        k.tag(k.cyl(f"tent{i}", rnd.uniform(2.5, 4), rnd.uniform(3, 5), (x, rnd.uniform(14, 30), 0), sil, seg=10, r2=0.1),
              "skyline")
        k.tag(k.cyl(f"pole{i}", 0.06, rnd.uniform(7, 11), (x + 1, rnd.uniform(12, 24), 0), sil, seg=5), "skyline")
    k.motes((0, -4, 5), (8, 6, 5), n=300, r=(0.01, 0.025), color=(1.0, 0.8, 0.5), strength=1.5, seed=9, name="dust")
    k.camera((0, -34, 1.7), (0, 0, 7.2), lens=70)
    k.post(bloom=0.5, bloom_threshold=1.2, vignette=0.35, saturation=1.15, contrast=12, grain=0.02)
