"""CON-0038 Ink-Wash Parva Title Sequence: 2.5D hybrid parchment & watercolor sequence framing a graceful
blessing figure and flowing Ganga river under warm golden aura brushstrokes. Stylized Painterly / Arcane Hybrid."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ink-Wash Parva Title Sequence"
CHECKLIST = [
    dict(item="Graceful blessing sage/deity in tribhanga stance", src="description / animation", tags=["sage"], min=0.05),
    dict(item="Warm golden aura watercolor brushstrokes framing the sage", src="lighting / vfx", tags=["brushstrokes"], min=0.02),
    dict(item="Flowing Ganga river ribbon and lotuses across lower frame", src="description", tags=["river"], min=0.03, where="bottom"),
    dict(item="Layered 2.5D parchment paper backdrop", src="assets / style", tags=["parchment"], min=0.20),
    dict(item="Slow 2.5D pan camera over layered paper texture", src="camera", cam=dict(lens_min=32, lens_max=55)),
    dict(item="Warm golden aura brushstrokes on ivory parchment", src="lighting / palette", visual=True),
    dict(item="Serene Ajanta-revival classical Indian painterly aesthetic", src="style / vfx", visual=True),
]
TARGET_CELL = (0, 2)
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def blessing_wash(h):
    """Graceful tribhanga blessing hand flow for ink-wash title frame."""
    import moves
    h.move("torso", (0.05, 0.0, -0.02))
    h.turn("hips", "Y", -7)
    h.turn("chest", "Y", 9, keep=True)
    h.turn("head", "Y", -10)
    h.turn("head", "Z", 12, keep=True)
    moves.arm(h, "R", (0.35, -0.35, -0.45), (-0.12, -0.65, 0.55), (-0.08, -0.4, 0.9), palm=(0, -1, 0))
    moves.arm(h, "L", (0.4, -0.2, -0.75), (0.38, -0.4, -0.55), (0.45, -0.5, -0.45))
    h.fingers("R", 8, spread=6)
    h.fingers("L", 14, spread=6)


def build(k):
    import _agent1 as a1
    k.POSES["blessing_wash"] = blessing_wash
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.82, 0.66, 0.45), horizon=(0.88, 0.74, 0.54), ground=(0.74, 0.58, 0.40), strength=0.95)

    # Layered 2.5D parchment paper sheets in depth
    paper_a = k.mat_noise("parchment_a", (0.76, 0.60, 0.40), (0.86, 0.72, 0.52), scale=2.2, rough=0.9, bump=0.35)
    paper_b = k.mat_noise("parchment_b", (0.68, 0.52, 0.34), (0.78, 0.62, 0.42), scale=3.0, rough=0.92, bump=0.4)
    k.tag(k.plane("parchment_floor", 60, 60, (0, 10, 0), paper_a), "parchment")
    k.tag(k.plane("parchment_wall", 32, 16, (0, 6.0, 4.0), paper_b, rot=(90, 0, 0)), "parchment")

    # Flowing Ganga river ribbon & lotus blossoms in lower frame
    river_m = k.mat_noise("ganga_wash", (0.28, 0.54, 0.58), (0.48, 0.72, 0.74), scale=3.5, rough=0.35, bump=0.15)
    lotus_m = k.mat("ganga_lotus", (0.92, 0.54, 0.50), rough=0.55)
    riv_pts = [(-5.5, -1.6, 0.04), (-2.2, -0.9, 0.04), (0.5, -0.5, 0.04), (3.4, -1.1, 0.04), (6.0, -0.4, 0.04)]
    riv = k.ribbon("ganga_river", riv_pts, [1.4, 1.8, 2.0, 1.7, 1.5], river_m, up=(0, 0, 1))
    k.tag(riv, "river")
    for i, (lx, ly) in enumerate(((-1.6, -1.0), (0.9, -0.7), (2.2, -1.1))):
        k.tag(k.sphere(f"lotus_fl{i}", 0.24, (lx, ly, 0.12), lotus_m, seg=12, scale=(1.2, 1.0, 0.45)), "river")

    # Sage / deity in graceful blessing tribhanga stance
    k.hero("krishna", (-0.45, 0.0, 0.08), face=-14, pose_name="blessing_wash", tag_name="sage")
    gold_m = k.mat("title_gold", (0.94, 0.70, 0.22), rough=0.28, metal=0.88)
    silk_m = k.mat("title_silk", (0.94, 0.88, 0.74), rough=0.55)
    k.tag(a1.kiritamukuta_crown(k, (-0.42, -0.02, 1.75), gold_m, k.mat("gem", (0.8, 0.15, 0.15), 0.2), scale=0.95, name="sage_crown"), "sage")
    k.tag(a1.pleated_dhoti_skirt(k, (-0.40, 0.0, 0.08), silk_m, gold_m, scale=1.0, name="sage_dhoti"), "sage")

    # Warm golden watercolor aura brushstroke arcs behind sage
    brush_m = k.glow_falloff("aura_brush_m", (0.98, 0.72, 0.24), 2.4, 1.3)
    ink_m = k.mat("sumi_ink", (0.14, 0.09, 0.06), rough=0.85)
    strokes = [
        k.smear((-0.42, 0.45, 1.45), 1.05, -35, 215, width=0.28, color=(0.98, 0.74, 0.26), strength=3.2, plane_rot=(90, 0, 0), name="gold_arc1"),
        k.smear((-0.42, 0.55, 1.40), 1.45, 15, 175, width=0.20, color=(0.95, 0.64, 0.18), strength=2.6, plane_rot=(90, 0, 0), name="gold_arc2"),
        k.ribbon("ink_swirl", [(-2.6, 0.9, 0.6), (-1.2, 0.8, 1.8), (1.4, 0.8, 2.2), (3.2, 0.9, 1.2)], [0.06, 0.12, 0.09, 0.03], ink_m, up=(0, -1, 0)),
    ]
    for s in strokes:
        s.visible_shadow = False
        k.tag(s, "brushstrokes")
    k.tag(k.disc("wash_aura", 0.95, (-0.42, 0.65, 1.50), brush_m, rot=(90, 0, 0)), "brushstrokes")

    k.light("AREA", (-1.8, -3.5, 3.0), color=(1.0, 0.92, 0.78), energy=360, size=4.5, target=(0.0, 0.0, 1.25))
    k.light("AREA", (2.0, -3.0, 2.2), color=(0.96, 0.88, 0.76), energy=220, size=4.5, target=(0.0, 0.0, 1.25))

    k.camera((0.0, -4.4, 1.35), (0.0, 0.0, 1.20), lens=42)
    k.post(kuwahara=6, bloom=0.4, bloom_threshold=0.9, vignette=0.22, saturation=1.08)
