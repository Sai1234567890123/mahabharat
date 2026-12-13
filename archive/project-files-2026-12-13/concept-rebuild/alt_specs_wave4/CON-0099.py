"""CON-0099 EP01 "Arjuna vs Karna" (REF-0211): wide painterly sky battle, two war-chariots facing off on storm-cloud banks,
low tilt looking up, blazing gold astra streaks crossing a charcoal storm, cream sunlit cloud undersides, crimson glow."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Celestial Chariots in the Storm"
TARGET_CELL = (3, 4)
CHECKLIST = [
    dict(item="Two opposing war-chariots riding the storm clouds", src="description / assets (krk_chariot_rig)", tags=["chariots"],
         min=0.03),
    dict(item="Arjuna drawing Gandiva on his chariot", src="assets (gandiva_bow_asset)", tags=["arjuna"], min=0.0008),
    dict(item="Karna answering from the opposing chariot", src="description", tags=["karna"], min=0.0008),
    dict(item="Swirling storm clouds fill the sky", src="vfx", tags=["clouds"], min=0.35),
    dict(item="Glowing gold astra trails crossing the sky", src="lighting / vfx (fire_ember_niagara)", tags=["astra"], min=0.02),
    dict(item="Sweeping low-angle tilt looking up", src="camera", cam=dict(pitch_min=8, lens_max=30)),
    dict(item="High-contrast storm chiaroscuro: dark clouds pierced by blazing gold light", src="lighting", visual=True),
    dict(item="Storm indigo / charcoal, sepia, cream cloud, electric orange-gold, painterly", src="palette / style", visual=True),
]
VISUAL = {}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.045, 0.06), horizon=(0.45, 0.33, 0.22), ground=(0.1, 0.07, 0.05), strength=1.0)
    k.sun(azimuth=160, elevation=25, color=(1.0, 0.82, 0.55), strength=3.5)

    # storm: dark charcoal masses above, cream-lit banks below carrying the chariots
    dark = A.solid_clouds((0, 70, 45), (70, 15, 12), n=22, r=(10, 18), c1=(0.1, 0.1, 0.12), c2=(0.42, 0.4, 0.4), seed=1,
                          name="storm", emit=0.4)
    cream = A.solid_clouds((0, 40, 2), (40, 12, 3), n=20, r=(5, 10), c1=(0.75, 0.6, 0.42), c2=(0.95, 0.85, 0.7), seed=2,
                           name="banks", emit=0.6)
    sepia = A.solid_clouds((0, 55, 20), (60, 10, 8), n=14, r=(6, 12), c1=(0.3, 0.2, 0.12), c2=(0.5, 0.36, 0.22), seed=3,
                           name="sepia", emit=0.4)
    for o in (dark, cream, sepia):
        k.tag(o, "clouds")

    # the two chariots on the banks, facing each other
    Lc, Rc = Vector((-10, 32, 11)), Vector((10, 34, 11.5))
    ca = k.kit("krk_arjuna_chariot", tuple(Lc), face=90)
    cb = k.kit("krk_rank_chariot", tuple(Rc), face=-90)
    k.tag(ca, "chariots"); k.tag(cb, "chariots")
    a = k.hero("arjuna", tuple(Lc + Vector((-0.5, 0, 1.07))), face=90, pose_name="bow_full_draw", scale=1.0)
    kr = k.hero("karna", tuple(Rc + Vector((0.5, 0, 1.07))), face=-90, pose_name="bow_full_draw", scale=1.0)
    lp, _ = A.hand_pos(a, "L"); rp, _ = A.hand_pos(a, "R")
    gold = k.emission("gandiva", (1.0, 0.75, 0.2), 8.0)
    b = k.bow(tuple(lp), h=1.6, m=gold, rot=(0, 0, 270), string_m=gold, draw=(lp - rp).length - 0.09)
    k.tag(b, "arjuna")

    # astra trails: blazing arcs crossing between the chariots and up into the storm
    ast = []
    for i, (p0, p1, p2, w) in enumerate([(lp, (0, 33, 16), Rc + Vector((0, 0, 2.5)), 0.7),
                                         (Rc + Vector((0, 0, 3)), (2, 38, 22), (-6, 45, 30), 0.5),
                                         (lp, (-4, 30, 20), (-2, 50, 38), 0.45)]):
        ast += A.flame_ribbon(A.bezier(p0, p1, p2, n=30), w, name=f"astra{i}", up=(0, 1, 0))
    for o in ast:
        k.tag(o, "astra")
    k.light("POINT", (0, 33, 15), (1.0, 0.6, 0.2), 30000, 2.0)
    k.light("POINT", (11, 35, 13), (1.0, 0.2, 0.08), 8000, 2.0)     # crimson glow on the far side
    A.embers((0, 35, 14), (14, 4, 6), n=250, color=(1.0, 0.6, 0.15), strength=20, seed=5, streak=0.8, dirn=(0.4, 0, 1))

    k.camera((0, -6, 1.5), (0, 34, 14), lens=24)
    k.post(mist=(40, 140, (0.4, 0.3, 0.22), 0.3), kuwahara=6, bloom=0.7, contrast=14, saturation=1.05, vignette=0.35)
