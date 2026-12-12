"""REF-0228 Blinding Astra lightning clash in rust-red Kurukshetra dust: dark crimson-cloaked warrior blasting white
branching lightning across red canyon storm toward Arjuna channeling glow on his bow/blade."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Astra Lightning Clash in Rust Kurukshetra Dust"
TARGET_CELL = (5, 7)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Hero warrior channeling white-gold weapon glow on right", src="middle_beats", tags=["arjuna"], min=0.025, where="right"),
    dict(item="Dark crimson-cloaked adversary on left unleashing storm lightning", src="start_beats / lighting", tags=["opponent"], min=0.025, where="left"),
    dict(item="Jagged white-hot branching lightning bolts bridging the duel", src="middle_beats / vfx_elements", tags=["lightning"], min=0.02),
    dict(item="Rust-terracotta desert canyon cliffs and dust-choked ground", src="palette / blender_tasks", tags=["canyon"], min=0.25),
    dict(item="Swirling rust desert storm dust plumes", src="vfx_elements", tags=["dust"], min=0.01),
    dict(item="Low-angle canyon duel framing", src="camera_angle", cam=dict(lens_max=32, z_max=1.5)),
    dict(item="Smoky rust-red storm light dominated by neon crimson and blinding white lightning", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(228)
    k.render_setup(samples=20, style="anime", exposure=-0.1)
    k.world_sky(zenith=(0.14, 0.04, 0.03), horizon=(0.56, 0.18, 0.10), ground=(0.24, 0.08, 0.04), strength=0.75)

    # Rust-red canyon terrain & flanking sandstone cliffs
    canyon_m = k.mat_noise("rust_canyon", (0.28, 0.09, 0.05), (0.54, 0.18, 0.10), scale=1.2, rough=0.92, bump=0.55)
    k.tag(k.plane("canyon_floor", 160, 160, (0, 20, 0), canyon_m), "canyon")
    k.tag(k.mountains((-12, 24, 0), 22, 16, depth=14, m=canyon_m, seed=3, name="cliff_L", peaks=5), "canyon")
    k.tag(k.mountains((12, 26, 0), 22, 18, depth=14, m=canyon_m, seed=5, name="cliff_R", peaks=5), "canyon")

    # Opponent on left in obsidian cloak + crimson glow
    obs = k.silhouette_mat("opp_obsidian", (0.015, 0.01, 0.012))
    opp = k.kit("krk_kaurava_soldier_b", (-1.45, 2.2, 0.0), face=-68, scale=1.15, m=obs)
    cloak = k.ribbon("opp_cloak", [(-1.55, 2.2, 1.55), (-1.95, 2.5, 1.05), (-2.35, 2.8, 0.4)], [0.35, 0.55, 0.45], obs, up=(0, -1, 0))
    crim_blade = k.sword((-0.85, 1.85, 1.15), length=1.25, m=k.emission("crim_saber", (1.0, 0.08, 0.08), 16.0), rot=(55, -52, 18), name="crim_edge")
    for o in (opp, cloak, crim_blade):
        k.tag(o, "opponent")

    # Hero on right channeling white-hot weapon glare
    arj = k.hero("arjuna", (1.45, 2.2, 0.0), face=72, pose_name="sword_draw", tag_name="arjuna")
    arj.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    w_blade = k.sword((0.92, 1.75, 1.12), length=1.2, m=k.emission("white_saber", (0.95, 0.98, 1.0), 18.0), rot=(50, 52, -15), name="white_edge")
    k.tag(w_blade, "arjuna")

    # Branching white lightning bolts & impact flare bridging the duel
    b1 = _agent3.lightning_bolt(k, (-0.8, 1.8, 1.45), (0.85, 1.75, 1.38), width=0.065, jitter=0.22, segs=14,
                                color=(0.98, 0.99, 1.0), strength=20.0, up=(0, -1, 0), seed=1, name="main_bolt")
    b2 = _agent3.lightning_bolt(k, (-0.1, 1.8, 1.55), (0.95, 1.8, 2.35), width=0.04, jitter=0.25, segs=10,
                                color=(0.88, 0.95, 1.0), strength=16.0, up=(0, -1, 0), seed=2, name="fork_bolt1")
    b3 = _agent3.lightning_bolt(k, (-0.6, 1.9, 1.35), (0.55, 1.9, 0.65), width=0.035, jitter=0.22, segs=10,
                                color=(1.0, 0.28, 0.18), strength=15.0, up=(0, -1, 0), seed=3, name="fork_bolt2")
    halo = k.halo((0.45, 1.7, 1.42), 0.72, (1.0, 0.96, 0.92), strength=16.0, face_to=(0.0, -6.2, 1.15), rings=1, rays=12, name="clash_glare")
    for o in (b1, b2, b3, halo):
        o.visible_shadow = False
        k.tag(o, "lightning")

    # Swirling rust storm dust puffs
    dust_m = k.mat("rust_dust", (0.52, 0.20, 0.12), rough=0.92)
    for i in range(12):
        k.tag(k.sphere(f"rdust_{i}", rnd.uniform(0.35, 0.85), (rnd.uniform(-2.6, 2.6), rnd.uniform(1.6, 5.5), rnd.uniform(0.2, 1.0)),
                       dust_m, seg=10, scale=(1.4, 0.9, 0.7)), "dust")

    k.light("POINT", (0.0, 1.4, 1.45), color=(0.95, 0.96, 1.0), energy=1200, size=0.4)
    k.light("SPOT", (-2.5, 1.2, 2.2), color=(1.0, 0.14, 0.10), energy=1400, size=0.5, target=(-1.2, 2.2, 1.3), spot=45)

    k.camera((0.0, -6.2, 1.15), (0.0, 2.0, 1.45), lens=26)
    k.post(mist=(10, 50, (0.48, 0.16, 0.10), 0.5), bloom=0.85, bloom_threshold=0.78, posterize=12, ink=0.9,
           ink_color=(0.04, 0.015, 0.01), contrast=12, vignette=0.35)
