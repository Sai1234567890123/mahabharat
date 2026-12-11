"""REF-0010 (reel 9:16) Garuda low-altitude chase: high-angle rear-three-quarter chase camera looking down over
Garuda's spread espresso-brown wings onto a sunlit burnt-sienna canyon floor, golden backlit dust plumes trailing
beneath the wings, smaller birds swirling below, hazy gold sun ahead. Garuda built from primitives (no rig).
Matches the reel's framing/light/palette beat only."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Garuda Low Chase over the Sunlit Canyon"
CHECKLIST = [
    dict(item="Colossal dark-feathered Garuda, full wingspan from behind", src="middle_beats / blender_tasks", tags=["garuda"], min=0.1),
    dict(item="Sunlit rocky canyon floor and walls", src="middle_beats / palette", tags=["canyon"], min=0.3),
    dict(item="Backlit golden dust plumes trailing beneath the wings", src="vfx_elements / lighting", tags=["dust"], min=0.03),
    dict(item="Bird flock swirling below", src="analysis F2", tags=["birds"], min=0.003),
    dict(item="High-angle rear chase looking down", src="camera_angle", cam=dict(pitch_max=-15)),
    dict(item="Harsh warm backlit sun, golden dust under dark wings", src="lighting / palette", visual=True),
    dict(item="Gritty dusty heavy momentum and mythic scale", src="atmosphere", visual=True),
]
TARGET_CELL = None
VISUAL = {5: "partial: warm backlit amber canyon with dark wings and amber-lit primaries reads, but the dust plumes are soft beige blobs, not bright backlit plumes, and the sky is a flat cream band", 6: "partial: big dark wingspan skimming the canyon floor over a bird swarm gives scale; Garuda is a primitive eagle (no rig) and the canyon walls read as lumpy orange mounds rather than cliffs"}


def build(k):
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="photoreal", exposure=-0.2)
    sd = Vector((0.15, 1.0, 0.3)).normalized()
    k.world_sky(zenith=(0.45, 0.38, 0.32), horizon=(1.0, 0.75, 0.45), ground=(0.5, 0.3, 0.15), strength=1.2, sun_dir=sd,
                sun_color=(1.0, 0.8, 0.5), sun_glow=4.0, glow_size=0.008)
    k.sun(azimuth=172, elevation=18, color=(1.0, 0.72, 0.42), strength=4.5)
    rnd = random.Random(3)
    sand = k.mat_noise("canyon_sand", (0.42, 0.2, 0.09), (0.62, 0.36, 0.18), scale=0.15, rough=0.95, bump=0.6)
    C = [k.ground(c1=(0.3, 0.14, 0.06), c2=(0.6, 0.36, 0.18), scale=0.25, bump=0.8)]
    for sx in (-1, 1):
        for j in range(6):
            w = k.cyl(f"wall{sx}{j}", rnd.uniform(10, 16), rnd.uniform(18, 30), (sx * rnd.uniform(32, 42), 30 + j * 28, 0), sand,
                      seg=16, r2=rnd.uniform(6, 10))
            k.displace(w, strength=4, size=1.2, seed=j + 5 * sx)
            w.modifiers["sub"].levels = w.modifiers["sub"].render_levels = 4
            C.append(w)
    for j in range(10):
        C.append(k.sphere(f"boulder{j}", rnd.uniform(1, 3), (rnd.uniform(-20, 20), rnd.uniform(20, 120), 0), sand, seg=10,
                          scale=(1.3, 1, 0.6)))
    for o in C:
        k.tag(o, "canyon")
    g = A.garuda(k, (0, 26, 9), span=13, pitch=16, bank=4, flap=0.1)
    k.tag(g, "garuda")
    D = A.cloud_cards(k, (0, 40, 1.5), (12, 12, 1.0), 22, r=(2.5, 5), c1=(0.8, 0.55, 0.3), c2=(1.0, 0.8, 0.5),
                      strength=0.55, seed=8, squash=0.5, power=3.5, name="dust")
    for o in D:
        k.tag(o, "dust")
    bm = k.mat("small_birds", (0.05, 0.035, 0.025), 0.8)
    k.tag(A.flock(k, (2, 45, 4), (14, 14, 2.5), 40, span=(1.2, 2.0), m=bm, seed=5, spiral=1.0, name="flock"), "birds")
    k.camera((-1.0, 15.0, 15.5), (0.0, 40.0, 2.0), lens=24)
    k.post(mist=(30, 220, (1.0, 0.78, 0.5), 0.4), bloom=0.6, bloom_threshold=1.0, vignette=0.3, saturation=1.05, contrast=8)
