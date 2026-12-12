"""REF-0374 Karna deflecting incoming arrow volley off glowing Kavach chest shield (9:16 vertical action beat):
heroic low-angle silhouette against cool twilight cerulean-blue sky as an incoming arrow shower shatters against a
blazing golden solar burst on his chest."""
import math
import random

TITLE = "Karna deflecting arrow rain with blazing golden Kavach shield flare"
TARGET_CELL = (7, 3)
CHECKLIST = [
    dict(item="Karna standing heroically braced against the incoming volley", src="end_beats / blender_tasks", tags=["karna"], min=0.07, where="center"),
    dict(item="Blazing golden sun-crest Kavach burst flaring on his chest", src="vfx_elements / end_beats", tags=["kavach_glow"], min=0.04, where="center"),
    dict(item="Volley of incoming arrows streaking and shattering on the shield", src="end_beats / blender_tasks", tags=["arrows"], min=0.01),
    dict(item="Cool twilight cerulean-blue sky backdrop", src="lighting / palette", tags=["sky_backdrop"], min=0.25),
    dict(item="Heroic slight low-angle medium-full action framing", src="camera_angle", cam=dict(z_min=0.9, z_max=1.8, pitch_min=-1, pitch_max=10)),
    dict(item="Cool cerulean twilight contrasted with blinding golden Kavach impact flare", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.22, 0.58), horizon=(0.35, 0.56, 0.88), ground=(0.06, 0.10, 0.20), strength=0.95)
    k.sun(azimuth=-45, elevation=32, color=(0.75, 0.88, 1.0), strength=2.8)

    # Twilight cerulean-blue sky & distant battle ground
    sky_p = k.plane("sky_card", 18.0, 26.0, (0.0, 14.0, 5.0),
                    A.gradient_emit("twi_sky", (0.22, 0.42, 0.78), (0.08, 0.20, 0.56), 1.3, axis="Y", lo=-10, hi=10),
                    rot=(90, 0, 0))
    gnd = k.plane("battle_gnd", 60.0, 60.0, (0.0, 8.0, 0.0), k.mat("twi_earth", (0.10, 0.12, 0.18), 0.9))
    k.tag(sky_p, "sky_backdrop")
    k.tag(gnd, "sky_backdrop")

    # Heroic braced Karna
    ka = k.hero("karna", (0.0, 0.6, 0.0), 14, "braced", tag_name="karna")
    A.slim(ka, 1)

    # Blazing golden sun-crest Kavach impact flare on chest
    cx, cy, cz = 0.04, 0.42, 1.38
    kav_disc = k.halo((cx, cy, cz), 0.85, (1.0, 0.82, 0.22), 18.0, face_to=(-0.3, -3.8, 1.3), rings=2, rays=14, name="kavach_burst")
    kav_core = k.sphere("kav_core", 0.16, (cx, cy, cz), k.emission("kav_sun", (1.0, 0.92, 0.45), 16.0), seg=12)
    kav_core.visible_shadow = False
    k.tag(kav_disc, "kavach_glow")
    k.tag(kav_core, "kavach_glow")

    # Incoming arrow volley streaking & rebounding off the golden Kavach shield
    arr_m = k.mat("arr_dark", (0.12, 0.08, 0.05), 0.5)
    head_g = k.emission("arr_tip_g", (1.0, 0.82, 0.25), 8.0)
    rnd = random.Random(74)
    for ai in range(14):
        tx = cx + rnd.uniform(-0.55, 0.55)
        tz = cz + rnd.uniform(-0.55, 0.65)
        ty = cy - rnd.uniform(0.05, 0.22)
        p0 = (tx + rnd.uniform(-0.75, 0.35), ty - rnd.uniform(1.1, 2.0), tz + rnd.uniform(0.25, 0.95))
        arw = k.arrow(p0, (tx, ty, tz), r=0.014, m=arr_m, head_m=head_g, name=f"in_arr{ai}")
        k.tag(arw, "arrows")

    k.light("POINT", (cx, cy - 0.3, cz), (1.0, 0.78, 0.22), 1200, 0.4)
    k.light("AREA", (-2.0, -2.5, 3.0), (0.55, 0.78, 1.0), 480, 3.0, target=(0.0, 0.6, 1.3))

    k.camera((-0.3, -3.8, 1.3), (0.0, 0.5, 1.45), lens=42)
    k.post(bloom=0.72, bloom_threshold=0.85, contrast=10, saturation=1.18, vignette=0.22)
