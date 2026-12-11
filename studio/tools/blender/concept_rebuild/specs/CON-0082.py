"""CON-0082 White-Core Flame Blade Diagonal (Kurukshetra, Karna vs Arjuna). Anime splash look of REF-0028."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "White-Core Flame Blade Diagonal"
TARGET_CELL = (1, 2)
CHECKLIST = [
    dict(item="Sweeping diagonal flame arc across the frame", src="description / animation", tags=["flame"], min=0.06),
    dict(item="Hero (Karna) in an ascending slash follow-through", src="description / assets", tags=["karna"], min=0.04),
    dict(item="Hero sword with glowing blade edge", src="assets / style vfx", tags=["sword"], min=0.001),
    dict(item="Dark ash ribbons wrapped around the fire", src="description", tags=["ash"], min=0.005),
    dict(item="Tattered ember trail and incandescent sparks", src="animation / vfx", tags=["embers"], min=0.002),
    dict(item="Wide 35 mm tilted hero camera", src="camera", cam=dict(lens_max=38, lens_min=30)),
    dict(item="3-tier flame (white core / yellow / orange) against cool slate storm sky", src="lighting / palette", visual=True),
    dict(item="Warm orange under-light from the blade on the hero", src="style lighting", visual=True),
]
VISUAL = {6: "partial: white-yellow core inside orange fire reads as a diagonal, but the flame is a stiff jagged band, not painterly; "
               "sky slate grey on the left but the volume clouds render near-black on the right",
          7: "partial: warm light on the dhoti and sword arm; the flame passes across the chest and hides the upper body"}


def build(k):
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.22, 0.24, 0.3), horizon=(0.45, 0.4, 0.4), ground=(0.08, 0.07, 0.07), strength=1.0)
    k.cloud_blobs((0, 40, 10), (40, 6, 8), 12, r=(5, 10), color=(0.3, 0.3, 0.35), density=0.6, seed=2)
    k.ground(c1=(0.08, 0.07, 0.07), c2=(0.16, 0.12, 0.1), scale=0.5)
    k.sun(azimuth=20, elevation=35, color=(0.65, 0.72, 0.9), strength=0.8)

    h = k.hero("karna", (0, 0, 0), face=-15, pose_name="slash_up", scale=1.0)
    steel = k.mat("blade_m", (0.9, 0.85, 0.75), rough=0.15, metal=1.0, emit=(1, 0.8, 0.45), emit_strength=6)
    sw, grip, tip = A.hold_sword(h, "R", 1.4, steel)
    k.tag(sw, "sword")

    p0 = Vector((-3.0, -1.0, 0.1))
    mid = grip + Vector((-0.2, -0.3, -0.25))
    p2 = tip + (tip - grip).normalized() * 1.6 + Vector((1.2, 0, 0.4))
    core = [p + Vector((0, 0.45, 0)) for p in A.bezier(p0, mid, p2, n=40)]
    fl = A.flame_ribbon(core, 0.24, layers=((1.0, 0.97, 0.85, 6, 0.3), (1.0, 0.75, 0.15, 3.5, 0.65), (1.0, 0.35, 0.05, 2.2, 1.0)), name="flame")
    fl2 = A.flame_ribbon(A.jitter(core, 0.08, 2, offset=-0.22), 0.26,
                         layers=((1.0, 0.6, 0.1, 2.5, 0.6), (0.95, 0.25, 0.03, 1.6, 1.0)), name="flameB")
    fl3 = A.flame_ribbon(A.jitter(core, 0.1, 3, offset=0.25), 0.2,
                         layers=((1.0, 0.5, 0.08, 2.0, 0.7), (0.8, 0.12, 0.03, 1.3, 1.0)), name="flameC")
    for o in fl + fl2 + fl3:
        k.tag(o, "flame")
    ash_m = k.mat("ash_m", (0.03, 0.025, 0.025), rough=0.9)
    for i, off in enumerate((-0.4, 0.42, -0.1)):
        pts = A.jitter(core, 0.15, 10 + i, offset=off)
        w = [0.07 * (1 - abs(j / len(pts) - 0.5) * 1.6) + 0.01 for j in range(len(pts))]
        a = k.ribbon(f"ash{i}", pts, w, ash_m, up=(0, 1, 0))
        k.tag(a, "ash")
    em = A.embers(((p0 + p2) / 2), (4.5, 1.5, 2.5), n=120, color=(1, 0.55, 0.12), strength=6, seed=4, streak=0.15,
                  dirn=(p2 - p0))
    k.tag(em, "embers")
    em2 = A.embers((0, 1, 2.5), (6, 3, 3), n=150, color=(1, 0.7, 0.25), strength=6, seed=6)
    k.tag(em2, "embers")

    k.light("POINT", tuple(grip + Vector((0.3, -0.6, -0.6))), color=(1, 0.5, 0.15), energy=250, size=0.6)
    k.light("POINT", tuple(Vector(core[10]) + Vector((0, -0.3, 0))), color=(1, 0.45, 0.1), energy=150, size=0.5)

    k.camera((-0.6, -5.6, 0.85), (0.1, 0, 1.4), lens=35, roll=14)
    k.post(bloom=0.35, bloom_threshold=1.2, posterize=10, ink=0.8, saturation=1.1, contrast=6, vignette=0.3)
