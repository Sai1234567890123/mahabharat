"""CON-0084 Ash-Desaturated Sky Fire Contrast (Kurukshetra, ChariotDuel). Anime splash look of REF-0028.
The research asks for a compositor grade preset (AST-0024): _agent2.ash_grade drains all but the brightest fire."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ash-Desaturated Sky Fire Contrast"
TARGET_CELL = (1, 0)
CHECKLIST = [
    dict(item="Slate-grey cloud plate fills the background", src="description / lighting", tags=["clouds"], min=0.25),
    dict(item="Molten weapon highlight (flaming blade) dominates", src="description", tags=["blade"], min=0.03),
    dict(item="Hero in medium-close bust framing", src="style shot scale", tags=["karna"], min=0.12),
    dict(item="Tattered ember ribbon trails", src="animation", tags=["embers"], min=0.003),
    dict(item="Sky drained to cool slate grey while fire keeps full colour (grade preset)", src="description / camera", visual=True),
    dict(item="Cool cloud plate vs warm rim on the hero", src="lighting", visual=True),
    dict(item="Molten orange / crimson / charcoal / slate palette", src="palette", visual=True),
]
VISUAL = {4: "pass: warmth-keyed grade drains clouds/sky/armour to cool slate while the blade fire keeps full orange-white",
          5: "partial: cool cloud plate vs warm orange rim/edges on the hero; rim is patchy (only warm pixels survive the grade)",
          6: "partial: molten orange, charcoal and slate present; little crimson; ember streaks read a bit like rain"}


def build(k):
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.13, 0.17), horizon=(0.36, 0.33, 0.33), ground=(0.08, 0.07, 0.07), strength=1.0)
    k.sun(azimuth=-20, elevation=30, color=(0.75, 0.8, 0.95), strength=0.7)
    k.ground(c1=(0.1, 0.08, 0.07), c2=(0.18, 0.13, 0.1), scale=0.5)
    cl = A.solid_clouds((0, 45, 6), (40, 8, 12), n=24, r=(5, 11), seed=8, c1=(0.15, 0.16, 0.2), c2=(0.38, 0.38, 0.42), emit=0.35)
    k.tag(cl, "clouds")

    h = k.hero("karna", (0, 0, 0), face=-20, pose_name="slash_up", scale=1.0)
    steel = k.mat("blade_m", (1.0, 0.85, 0.6), rough=0.15, metal=1.0, emit=(1, 0.6, 0.2), emit_strength=10)
    sw, grip, tip = A.hold_sword(h, "R", 1.3, steel)
    k.tag(sw, "blade")
    d = (tip - grip).normalized()
    pts = [grip + d * (0.15 + 1.25 * i / 24) for i in range(25)]
    fl = A.flame_ribbon(A.jitter(pts, 0.03, 1), 0.32, layers=((1.0, 0.95, 0.8, 6, 0.25), (1.0, 0.7, 0.12, 3.5, 0.6),
                                                            (1.0, 0.3, 0.04, 2.2, 1.0)), name="bladefire")
    trail = A.bezier(tip + Vector((0.5, 0.3, 0.6)), tip + Vector((-0.6, 0.2, -0.6)), grip + Vector((-1.2, 0.3, -1.4)), n=30)
    fl2 = A.flame_ribbon(A.jitter(trail, 0.06, 4, axis=(1, 0, 0)), 0.09, layers=((1.0, 0.55, 0.08, 2.2, 0.55), (0.85, 0.12, 0.03, 1.4, 1.0)), name="trail")
    for o in fl:
        k.tag(o, "blade")
    for o in fl2:
        k.tag(o, "embers")
    em = A.embers(tuple(grip + Vector((0, 0.3, 0.2))), (1.6, 0.6, 1.4), n=120, color=(1, 0.5, 0.1), strength=15, seed=3, streak=0.14,
                  dirn=(0.5, 0, 1))
    k.tag(em, "embers")

    k.light("POINT", tuple(grip + d * 0.6 + Vector((0, -0.4, -0.3))), color=(1, 0.45, 0.12), energy=180, size=0.4)
    k.light("AREA", (1.2, 1.5, 2.2), color=(1, 0.5, 0.18), energy=250, size=1.0, target=(0, 0, 1.5))   # warm rim

    k.camera((-0.3, -2.45, 1.35), (0.05, 0, 1.6), lens=40, roll=10)
    nt = k.post(bloom=0.4, bloom_threshold=1.2, posterize=10, ink=0.7, saturation=1.1, contrast=6, vignette=0.3)
    A.ash_grade(nt, sat=0.12, lo=0.3, hi=0.9)
