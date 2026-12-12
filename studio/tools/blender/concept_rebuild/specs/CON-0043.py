"""CON-0043 Colossal Temple-Bell Archway Fly-Through: fast 24 mm rear-chase aerial shot diving beneath a massive carved
bronze temple bell inside a stone mandapa portal framing distant misty waterfalls. 3D Lookdev."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Colossal Temple-Bell Archway Fly-Through"
CHECKLIST = [
    dict(item="Flying warrior diving beneath the bell gripping a golden Gada", src="description / animation", tags=["flyer"], min=0.02, where="center"),
    dict(item="Massive carved bronze temple bell hanging in the archway", src="description / assets", tags=["bell"], min=0.06, where="upper_half"),
    dict(item="Dark stone mandapa portal framing the shot", src="description / assets", tags=["archway"], min=0.14),
    dict(item="Distant misty waterfalls beyond the portal", src="description / lighting", tags=["waterfalls"], min=0.04),
    dict(item="24 mm forward fly-through rail camera", src="camera", cam=dict(lens_max=28)),
    dict(item="Dark archway foreground contrasting bright misty waterfall valley", src="lighting", visual=True),
    dict(item="Exhilarating aerial speed & monumental temple scale", src="story / vfx", visual=True),
]
TARGET_CELL = (5, 1)
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def aerial_gada(h):
    """Horizontal flying pose gripping a golden Gada at the right side."""
    import moves
    h.turn("torso", "X", 74)
    h.turn("head", "X", -58)
    moves.arm(h, "R", (0.25, -0.35, -0.85), (0.15, -0.55, -0.75), (0.1, -0.6, -0.7))
    moves.arm(h, "L", (0.45, -0.25, -0.75), (0.35, -0.45, -0.65), (0.3, -0.5, -0.6))
    h.fingers("R", 80); h.fingers("L", 25)


def build(k):
    import _agent1 as a1
    k.POSES["aerial_gada"] = aerial_gada
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.16, 0.22), horizon=(0.48, 0.56, 0.64), ground=(0.10, 0.12, 0.14), strength=0.9)
    k.sun(azimuth=175, elevation=26, color=(0.82, 0.88, 0.98), strength=2.6)

    # Stone mandapa archway portal in foreground/midground
    stone = k.mat_noise("mandapa_stone", (0.06, 0.06, 0.065), (0.13, 0.12, 0.12), scale=3.5, rough=0.85, bump=0.6)
    arch_parts = [
        k.pillar((-3.8, 4.2, 0.0), h=7.5, r=0.62, m=stone, name="mand_pL"),
        k.pillar((3.8, 4.2, 0.0), h=7.5, r=0.62, m=stone, name="mand_pR"),
        k.box("mand_lintel", (10.5, 1.8, 1.3), (0.0, 4.2, 8.6), stone),
        k.box("mand_roof", (11.5, 2.6, 1.0), (0.0, 4.2, 9.7), stone),
        k.arch((-3.8, 4.2, 6.2), (3.8, 4.2, 6.2), 1.8, 0.75, stone, name="mand_arch", pointed=0.8),
        k.box("cliff_ledge_l", (14, 16, 8), (-9.0, 8.0, -3.5), stone),
        k.box("cliff_ledge_r", (14, 16, 8), (9.0, 8.0, -3.5), stone),
    ]
    for o in arch_parts:
        k.tag(o, "archway")

    # Massive carved bronze temple bell hanging inside the mandapa portal
    bronze_m = k.mat_noise("temple_bronze", (0.34, 0.22, 0.10), (0.58, 0.39, 0.18), scale=6.0, rough=0.38, metal=0.88, bump=0.35)
    bell = a1.temple_bell(k, (0.0, 4.2, 5.4), bronze_m, scale=1.25, name="colossal_bell")
    k.tag(bell, "bell")

    # Diving flyer gripping a golden Gada at side
    k.hero("karna", (0.0, 1.4, 3.0), face=180, pose_name="aerial_gada", tag_name="flyer")
    gold_m = k.mat("gada_gold", (0.98, 0.72, 0.22), rough=0.22, metal=0.95)
    gada = k.join([
        k.cyl("gada_shaft", 0.032, 1.05, (-0.35, 1.35, 2.75), gold_m, seg=10, rot=(82, 0, 0)),
        k.sphere("gada_head", 0.16, (-0.35, 2.38, 2.62), gold_m, seg=14, scale=(1.0, 1.25, 1.0)),
    ], "golden_gada")
    k.tag(gada, "flyer")

    # Distant bright misty canyon cliffs & waterfalls beyond the portal
    cliff_m = k.mat_noise("valley_cliff", (0.10, 0.13, 0.14), (0.18, 0.22, 0.20), scale=1.5, rough=0.9, bump=0.6)
    foam_m = k.emission("waterfall_foam", (0.78, 0.88, 0.94), 2.8)
    wf_mist = k.glow_falloff("waterfall_mist_m", (0.75, 0.85, 0.92), 1.6, 1.6)
    wf_parts = [
        k.box("canyon_l", (18, 14, 32), (-12, 34, 4), cliff_m),
        k.box("canyon_r", (18, 14, 32), (12, 34, 4), cliff_m),
        k.box("canyon_back", (38, 8, 30), (0, 42, 4), cliff_m),
        k.ribbon("wf_center", [(0.0, 37.0, 14.0), (0.0, 36.2, 2.0), (0.0, 35.5, -6.0)], [2.8, 3.6, 4.4], foam_m, up=(0, -1, 0)),
        k.ribbon("wf_left", [(-4.2, 36.5, 12.0), (-4.0, 35.8, -5.0)], [1.4, 2.0], foam_m, up=(0, -1, 0)),
        k.ribbon("wf_right", [(4.4, 36.5, 13.0), (4.2, 35.8, -5.0)], [1.5, 2.1], foam_m, up=(0, -1, 0)),
    ]
    for o in wf_parts:
        k.tag(o, "waterfalls")
    mist_pool = k.sphere("wf_pool_mist", 1.0, (0.0, 32.0, -1.5), wf_mist, seg=16, scale=(14.0, 5.0, 4.0))
    mist_pool.visible_shadow = False
    k.tag(mist_pool, "waterfalls")

    k.light("AREA", (0.0, 26.0, 10.0), color=(0.78, 0.88, 0.98), energy=9000, size=10.0, target=(0.0, 4.0, 4.5))
    k.camera((0.32, -3.5, 3.2), (0.0, 12.0, 3.8), lens=24, roll=-4)
    k.post(mist=(14, 70, (0.58, 0.66, 0.74), 0.50), bloom=0.65, bloom_threshold=0.88, vignette=0.4, contrast=10)
