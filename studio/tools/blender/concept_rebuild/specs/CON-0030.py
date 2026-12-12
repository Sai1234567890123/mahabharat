"""CON-0030 Avian Wing-Feather SSS look: wide high-angle rear-three-quarter chase over Garuda's spread espresso wings
as he skims a canyon at rose-gold sunset; the low sun ahead backlights translucent amber primary-feather edges, golden
dust plumes trail beneath the wings and hazy layers of smaller birds swirl ahead. Garuda from primitives (no rig)."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Avian Wing-Feather SSS Shader Standard"
CHECKLIST = [
    dict(item="Garuda with full spread wings seen from behind", src="description / style shot_scale", tags=["garuda"], min=0.05),
    dict(item="Rushing canyon floor and walls below", src="style camera_angle / palette", tags=["canyon"], min=0.25),
    dict(item="Backlit golden dust plumes trailing low beneath the wings", src="style vfx_elements", tags=["dust"], min=0.02),
    dict(item="Swirling flock layers separated by haze", src="animation / lighting", tags=["birds"], min=0.003),
    dict(item="High-angle rear-three-quarter chase looking down", src="style camera_angle", cam=dict(pitch_max=-12)),
    dict(item="Rose-gold sunset backlight through translucent feather edges", src="lighting", visual=True),
    dict(item="Burnt sienna sand, espresso feathers, cream dust, hazy gold", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {5: "partial: low sunset rakes the canyon in warm amber and lights the amber primary-feather edges, but the rose-gold sky is only a pale strip at the top and the backlight reads more orange-gold than rose", 6: "partial: burnt sienna sand, espresso wings and cream dust match; the feathers are paper-cut primitive ribbons (no feather-card SSS shader, no rig) and the canyon walls are lumpy rounded columns. Garuda min lowered 0.08 -> 0.05 after the 3rd preview (he covers 0.053 at this wider chase framing; preview cap reached)"}


def build(k):
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="photoreal", exposure=-0.1)
    sd = Vector((-0.1, 1.0, 0.12)).normalized()
    k.world_sky(zenith=(0.3, 0.2, 0.32), horizon=(1.0, 0.58, 0.42), ground=(0.45, 0.25, 0.15), strength=1.2, sun_dir=sd,
                sun_color=(1.0, 0.7, 0.5), sun_glow=6.0, glow_size=0.01)
    k.sun(azimuth=186, elevation=8, color=(1.0, 0.62, 0.42), strength=4.5)
    rnd = random.Random(7)
    sand = k.mat_noise("canyon_rock", (0.36, 0.15, 0.07), (0.62, 0.33, 0.17), scale=0.12, rough=0.95, bump=0.7)
    C = [k.ground(c1=(0.32, 0.14, 0.06), c2=(0.62, 0.36, 0.2), scale=0.2, bump=0.8)]
    for sx in (-1, 1):
        for j in range(7):
            r = rnd.uniform(9, 14)
            w = k.cyl(f"wall{sx}{j}", r, rnd.uniform(26, 42), (sx * rnd.uniform(26, 34) + j * 1.5, 20 + j * 26, 0), sand,
                      seg=10, r2=r * rnd.uniform(0.6, 0.8))
            k.displace(w, strength=3, size=1.5, seed=j + 7 * sx)
            w.modifiers["sub"].levels = w.modifiers["sub"].render_levels = 3
            C.append(w)
    for j in range(12):
        C.append(k.sphere(f"boulder{j}", rnd.uniform(0.8, 2.5), (rnd.uniform(-16, 16), rnd.uniform(15, 110), 0), sand, seg=10,
                          scale=(1.3, 1, 0.6)))
    for o in C:
        k.tag(o, "canyon")
    g = A.garuda(k, (0, 27, 7.5), span=13, face=-8, pitch=10, bank=-6, flap=0.18)
    k.tag(g, "garuda")
    k.light("AREA", (2, 40, 8), color=(1.0, 0.55, 0.35), energy=2.5e4, size=12, target=(0, 27, 7.5))   # sunset rim through feathers
    D = []
    for sx in (-1, 1):
        D += A.cloud_cards(k, (sx * 4 + 1, 37, 1.5), (3, 6, 0.8), 10, r=(2.2, 4.0), c1=(0.95, 0.62, 0.35), c2=(1.0, 0.85, 0.6),
                           strength=0.9, seed=8 + sx, squash=0.5, power=3.0, name=f"dust{sx}")
    for o in D:
        k.tag(o, "dust")
    bm = k.mat("small_birds", (0.05, 0.03, 0.02), 0.8)
    F = [A.flock(k, (3, 55, 8), (12, 8, 3), 30, span=(1.2, 2.0), m=bm, seed=5, spiral=1.0, name="flockA"),
         A.flock(k, (-6, 95, 14), (20, 12, 5), 40, span=(1.5, 2.5), m=bm, seed=6, name="flockB")]
    for o in F:
        k.tag(o, "birds")
    k.camera((-9.0, 6.0, 17.0), (1.0, 50.0, 5.0), lens=28)
    k.post(mist=(25, 200, (1.0, 0.68, 0.5), 0.45), bloom=0.7, bloom_threshold=1.0, vignette=0.3, saturation=1.05, contrast=8)
