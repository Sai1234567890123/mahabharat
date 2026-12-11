"""CON-0187 OTS David-vs-Goliath weapon-lock: agile warrior gripping wrist/sword of towering pale giant on magenta crags."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "OTS Agile Hero vs Towering Giant Weapon-Lock"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Agile foreground warrior in lower-right OTS gripping giant's sword/wrist", src="description / camera", tags=["hero"], min=0.04, where="right"),
    dict(item="Towering pale-skinned giant looming left-of-center", src="description / camera", tags=["giant"], min=0.06, where="left"),
    dict(item="Huge obsidian-and-gold sword diagonal across the magenta sky", src="description / palette", tags=["sword"], min=0.008),
    dict(item="Amethyst-violet jagged rock crag arena", src="description / palette", tags=["crags"], min=0.12),
    dict(item="Low-angle OTS confrontation framing", src="camera", cam=dict(lens_max=32, pitch_min=5)),
    dict(item="Amber-orange rim on giant/sword vs magenta sky fill and cyan rim on foreground warrior", src="lighting", visual=True),
    dict(item="Stylized Spider-Verse comic-action shapes and painterly rock shading", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def _giant(k, loc, skin_m, armor_m):
    parts = [
        k.cyl("g_legL", 0.24, 1.45, (-0.36, 0, 0), armor_m, seg=10, r2=0.3),
        k.cyl("g_legR", 0.24, 1.45, (0.36, 0, 0), armor_m, seg=10, r2=0.3),
        k.cyl("g_waist", 0.42, 0.65, (0, 0, 1.35), armor_m, seg=12, r2=0.36),
        k.sphere("g_chest", 0.62, (0, 0, 2.35), skin_m, seg=16, scale=(1.25, 0.78, 1.15)),
        k.sphere("g_shL", 0.28, (-0.82, 0, 2.68), armor_m, seg=12),
        k.sphere("g_shR", 0.28, (0.82, 0, 2.68), armor_m, seg=12),
        k.cyl("g_uarmR", 0.17, 0.95, (0.92, -0.35, 2.15), skin_m, seg=10, rot=(48, -22, 0)),
        k.cyl("g_farmR", 0.14, 0.85, (1.05, -0.95, 1.72), skin_m, seg=10, rot=(65, -18, 0)),
        k.cyl("g_uarmL", 0.17, 0.95, (-0.88, 0.1, 2.05), skin_m, seg=10, rot=(-15, 25, 0)),
        k.sphere("g_head", 0.27, (0, -0.05, 3.08), skin_m, seg=14, scale=(0.9, 1.0, 1.15)),
        k.cyl("g_crown", 0.22, 0.35, (0, 0, 3.28), armor_m, seg=8, r2=0.08),
    ]
    g = k.join(parts, "giant")
    g.location = loc
    g.rotation_euler = (0, 0, math.radians(-18))
    return g


def build(k):
    import bpy
    import moves
    import _agent3
    rnd = random.Random(63)
    k.render_setup(samples=20, style="painterly", exposure=-0.1)
    k.world_sky(zenith=(0.24, 0.04, 0.20), horizon=(0.68, 0.12, 0.35), ground=(0.10, 0.025, 0.09), strength=0.95)

    # Amethyst-violet jagged rock crag arena
    crag_m = k.mat_noise("amethyst_crag", (0.11, 0.035, 0.16), (0.28, 0.09, 0.32), scale=1.6, rough=0.82, bump=0.45)
    k.tag(k.plane("arena_floor", 120, 120, (0, 20, 0), crag_m), "crags")
    for i in range(12):
        ang = rnd.uniform(-1.3, 1.3)
        dist = rnd.uniform(6.0, 22.0)
        cx, cy = math.sin(ang) * dist * 1.1, math.cos(ang) * dist
        if abs(cx) < 2.2 and cy < 6.0:
            cx += 3.5 if cx >= 0 else -3.5
        sp = k.cyl(f"crag_{i}", rnd.uniform(0.8, 2.0), rnd.uniform(3.0, 8.5), (cx, cy, -0.4), crag_m,
                   seg=6, r2=0.18, rot=(rnd.uniform(-18, 18), rnd.uniform(-22, 22), rnd.uniform(0, 180)), smooth=False)
        k.displace(sp, 0.28, 1.5, i)
        k.tag(sp, "crags")

    # Towering pale-skinned giant looming center-left
    pale_m = k.mat("pale_giant", (0.76, 0.74, 0.78), rough=0.55)
    obs_m = k.mat("obsidian_gold", (0.04, 0.035, 0.05), rough=0.3, metal=0.8)
    giant = _giant(k, (-0.85, 2.2, 0.0), pale_m, obs_m)
    k.tag(giant, "giant")

    # Diagonal obsidian-and-gold giant sword across the magenta sky
    blade_m = k.mat("necro_blade", (0.03, 0.025, 0.04), rough=0.22, metal=0.9)
    gold_m = k.emission("gold_edge", (1.0, 0.72, 0.16), 3.5)
    sw = k.sword((0.15, 1.25, 1.55), length=2.6, m=blade_m, rot=(28, -55, 18), name="giant_sword")
    edge_glow = k.ribbon("sword_edge", [(0.15, 1.25, 1.55), (-0.85, 1.65, 2.65), (-1.75, 2.05, 3.65)],
                         [0.03, 0.05, 0.015], gold_m, up=(0, -1, 0))
    k.tag(sw, "sword")
    k.tag(edge_glow, "sword")

    # Agile foreground warrior in lower-right gripping the giant's wrist/hilt
    arj = k.hero("arjuna", (0.70, -0.50, 0.0), face=48, pose_name="sword_draw", scale=0.92, tag_name="hero")
    moves.arm(arj, "L", (0.25, -0.45, -0.2), (-0.15, -0.75, 0.35), (-0.45, -0.95, 0.75))
    moves.arm(arj, "R", (-0.15, -0.5, -0.15), (-0.25, -0.8, 0.25), (-0.35, -0.95, 0.62))
    arj.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Rose-pink battle mist motes + warm/cool complementary rim lights
    k.tag(k.motes((-0.2, 1.4, 1.8), (3.5, 2.5, 1.5), n=120, r=(0.008, 0.02), color=(1.0, 0.45, 0.65), strength=6.0, seed=4), "crags")
    k.light("SPOT", (-3.5, 3.5, 3.8), color=(1.0, 0.62, 0.2), energy=2200, size=0.8, target=(-0.8, 2.2, 2.2), spot=45)
    k.light("AREA", (2.8, -2.2, 2.5), color=(0.25, 0.85, 1.0), energy=600, size=2.0, target=(0.7, -0.5, 1.2))

    k.camera((1.35, -2.15, 1.05), (-0.35, 1.5, 1.95), lens=26)
    k.post(mist=(8, 55, (0.52, 0.11, 0.30), 0.45), bloom=0.55, bloom_threshold=0.85, kuwahara=4, ink=0.65,
           contrast=10, saturation=1.2, vignette=0.3)
