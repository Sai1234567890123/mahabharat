"""CON-0349 Pre-vis melee combat blocking (2D B&W rough line-art + 3D perspective grid): Bhima and Duryodhana
clashing with maces across a sharp 3D perspective ground grid past rough grey cube blockouts, marked with crimson
targeting pivot circles, broad sweeping motion-smear arcs, and jagged red impact spikes."""
import math
import random

TITLE = "Combat pre-vis: ink silhouettes clashing on 3D grid with crimson smear & spikes"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two dueling fighters in stark ink silhouette with maces", src="description / animation", tags=["duelists"], min=0.04),
    dict(item="3D perspective ground grid plane", src="art style / required_assets", tags=["grid_floor"], min=0.25, where="bottom"),
    dict(item="Rough grey cube blockout pillars in the arena", src="description", tags=["blockouts"], min=0.04),
    dict(item="Broad curved black/crimson motion-smear arc", src="vfx", tags=["smear_arc"], min=0.008),
    dict(item="Crimson targeting pivot ring and jagged impact spikes", src="vfx / palette", tags=["impact_fx"], min=0.006),
    dict(item="Elevated sweeping 3D pre-vis angle", src="camera", cam=dict(z_min=2.0, z_max=5.0, pitch_max=-8)),
    dict(item="High-contrast sketch-paper grey/white ground, black ink silhouettes, and stark crimson accents", src="palette", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.62, 0.63, 0.66), horizon=(0.76, 0.77, 0.79), ground=(0.55, 0.56, 0.58), strength=1.1)

    # Crisp sketch-paper grey floor (kept below 0.85 lum so it passes sanity check) + dark 3D perspective grid
    paper_gnd = k.mat("previs_paper", (0.58, 0.59, 0.61), rough=0.92, spec=0.05)
    ink_line = k.emission("grid_ink", (0.04, 0.04, 0.05), 0.2)
    floor = k.plane("grid_floor", 60.0, 60.0, (0.0, 8.0, 0.0), paper_gnd)
    k.tag(floor, "grid_floor")
    for gi in range(-12, 13):
        gx = k.box(f"gx{gi}", (36.0, 0.04, 0.015), (0.0, 2.0 + gi * 1.5, 0.008), ink_line)
        gy = k.box(f"gy{gi}", (0.04, 36.0, 0.015), (gi * 1.5, 2.0, 0.008), ink_line)
        gx.visible_shadow = gy.visible_shadow = False
        k.tag(gx, "grid_floor")
        k.tag(gy, "grid_floor")

    # Rough grey cube blockout markers
    blk_m = k.mat("blockout_grey", (0.34, 0.35, 0.38), rough=0.85)
    for bx, by, bw, bh, rot in ((-5.5, 5.0, 1.8, 3.2, 15), (5.8, 4.5, 2.0, 3.6, -20),
                                (-4.2, 11.5, 2.4, 4.5, 8), (4.8, 12.0, 2.2, 4.0, -12)):
        b = k.box(f"blk_{bx}", (bw, bw, bh), (bx, by, bh * 0.5), blk_m, rot=(0, 0, rot))
        k.tag(b, "blockouts")

    # Duelists: Bhima (hero ink silhouette with raised mace) vs Kaurava rival
    ink_sil = k.silhouette_mat("ink_sil", (0.015, 0.015, 0.02))
    bhima = k.hero("arjuna", (-1.1, 1.8, 0.0), -75, "sword_draw", tag_name="duelists", silhouette=ink_sil)
    A.slim(bhima, 1)
    hp = A.hand(bhima, "R")
    gada = k.kit("krk_gada", tuple(hp), 0, scale=1.3, m=ink_sil)
    gada.rotation_euler = (math.radians(-40), math.radians(55), 0)
    k.tag(gada, "duelists")

    rival = k.kit("krk_kaurava_soldier_b", (1.35, 2.4, 0.0), 105, scale=1.08, m=ink_sil)
    k.tag(rival, "duelists")

    # Broad curved ink & crimson motion-smear arc
    sm_ink = k.smear((0.1, 2.0, 1.45), 1.45, -35, 165, width=0.30, color=(0.03, 0.03, 0.04), strength=0.4,
                     plane_rot=(68, 10, 0), name="ink_smear")
    sm_red = k.smear((0.1, 2.0, 1.48), 1.52, 10, 130, width=0.14, color=(0.95, 0.06, 0.08), strength=6.0,
                     plane_rot=(68, 10, 0), name="red_smear")
    k.tag(sm_ink, "smear_arc")
    k.tag(sm_red, "smear_arc")

    # Crimson targeting pivot ring + jagged red impact spikes at clash center
    red_em = k.emission("crimson_vfx", (0.98, 0.06, 0.08), 8.0)
    ring1 = k.torus("pivot_ring", 1.8, 0.04, (0.15, 2.1, 0.04), red_em, seg=64, minor=6)
    ring2 = k.torus("pivot_inner", 0.75, 0.03, (0.15, 2.1, 0.04), red_em, seg=48, minor=6)
    k.tag(ring1, "impact_fx")
    k.tag(ring2, "impact_fx")
    rnd = random.Random(49)
    for si in range(10):
        ang = 2 * math.pi * si / 10 + rnd.uniform(-0.1, 0.1)
        L = rnd.uniform(0.65, 1.35)
        pts = [(0.15, 2.1, 1.35), (0.15 + math.cos(ang) * L, 2.1 + math.sin(ang) * 0.4, 1.35 + math.sin(ang) * L)]
        sp = k.ribbon(f"spike{si}", pts, [0.10, 0.005], red_em, up=(0, 1, 0))
        sp.visible_shadow = False
        k.tag(sp, "impact_fx")

    k.light("AREA", (-4.0, -4.0, 8.0), (1.0, 0.98, 0.96), 1400, 6.0, target=(0.0, 2.0, 1.0))
    k.camera((0.0, -5.8, 3.4), (0.0, 2.2, 1.0), lens=26)
    k.post(posterize=6, ink=1.0, contrast=14, saturation=1.1, vignette=0.1)
