"""REF-0380 Draupadi Swayamvaram, Karna on the dais (reel rebuild, original scene, 9:16): proud low-angle hero shot of
Karna standing on the tiered swayamvara dais under a gold-and-crimson royal umbrella, carved gold archways with a gold
lattice screen behind him, crimson pavilion canopies to the sides, clean pale-blue daylight sky above; warm golden key on
his face and jewelry with soft bloom on the gold."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Karna on the Swayamvara dais"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna standing proud on the raised dais", src="end_beats / middle_beats", tags=["karna"], min=0.04),
    dict(item="Tiered dais", src="blender_tasks", tags=["dais"], min=0.04, where="lower_third"),
    dict(item="Carved gold swayamvara archways and gold lattice", src="blender_tasks / start_beats", tags=["arches"], min=0.08),
    dict(item="Royal umbrella / pavilion canopies", src="blender_tasks / end_beats", tags=["canopy"], min=0.03),
    dict(item="Pale-blue exterior sky over the pavilion", src="lighting / palette", tags=["sky"], min=0.04, where="upper_half"),
    dict(item="Low-angle heroic hero shot", src="camera_angle", cam=dict(z_max=1.6, pitch_min=8)),
    dict(item="Warm golden key on face and jewelry, clean cool daylight sky, warm bloom on gold", src="lighting / vfx", visual=True),
    dict(item="Metallic gold, crimson accents, warm skin, kohl black, pale sky blue; tense royal assembly", src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: warm golden key on Karna's face, crown and jewelry with soft bloom on the gold and a clean pale-blue sky; the sunlit gold beams at upper left run hot and the stone dais reads flat cream",
          7: "partial: metallic gold, crimson umbrella and dais risers, warm skin and pale sky blue read as a royal assembly; the tension of the reaction triangle is missing (no Draupadi or Krishna in this single low-angle beat) and the gold umbrella pole crosses the lattice beside him"}


def build(k):
    import _agent5 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.55, 0.85), horizon=(0.7, 0.82, 0.95), ground=(0.3, 0.25, 0.2), strength=1.0)
    k.sun(azimuth=-30, elevation=35, color=(1.0, 0.85, 0.6), strength=2.5)
    gold = k.mat("gold", (0.92, 0.64, 0.22), 0.28, metal=1.0)
    crimson = k.mat("crimson", (0.32, 0.01, 0.02), 0.6)
    ivory = k.mat_noise("ivory_stone", (0.75, 0.68, 0.55), (0.88, 0.82, 0.7), scale=2, rough=0.6)
    k.ground(c1=(0.55, 0.45, 0.3), c2=(0.7, 0.6, 0.42), scale=0.4, bump=0.1)
    # tiered dais: three steps, crimson risers with gold edges
    D = []
    for i, (w, d) in enumerate(((7.0, 5.0), (5.4, 3.8), (3.8, 2.6))):
        z = 0.5 * i
        D.append(k.box(f"dais{i}", (w, d, 0.5), (0, 6.5, z + 0.25), ivory))
        D.append(k.box(f"dais_trim{i}", (w + 0.04, 0.06, 0.12), (0, 6.5 - d / 2 - 0.01, z + 0.44), gold))
        D.append(k.box(f"dais_riser{i}", (w * 0.96, 0.04, 0.26), (0, 6.5 - d / 2 - 0.02, z + 0.2), crimson))
    for o in D:
        k.tag(o, "dais")
    kr = k.hero("karna", (0, 6.5, 1.5), face=0, pose_name="stand")
    # royal umbrella (chhatra) over Karna: gold pole, crimson dome with gold rim and fringe
    U = [k.cyl("chhatra_pole", 0.04, 4.3, (0.7, 6.9, 1.5), gold, seg=8),
         k.cyl("chhatra_dome", 1.3, 0.5, (0.7, 6.9, 5.5), crimson, seg=32, r2=0.12),
         k.torus("chhatra_rim", 1.3, 0.05, (0.7, 6.9, 5.5), gold),
         k.sphere("chhatra_finial", 0.12, (0.7, 6.9, 6.1), gold, seg=12)]
    for i in range(24):
        a = 2 * math.pi * i / 24
        U.append(k.cyl(f"fringe{i}", 0.025, 0.35, (0.7 + 1.3 * math.cos(a), 6.9 + 1.3 * math.sin(a), 5.15), gold, seg=6))
    for o in U:
        k.tag(o, "canopy")
    # side pavilion canopies (crimson cloth roofs on gold posts)
    for sx in (-1, 1):
        P = [k.cyl(f"pav_roof{sx}", 3.2, 1.6, (sx * 6.5, 9, 5.0), crimson, seg=8, r2=0.2),
             k.cyl(f"pav_rim{sx}", 3.25, 0.25, (sx * 6.5, 9, 4.9), gold, seg=8)]
        for j, (dx, dy) in enumerate(((-2.2, -2.2), (2.2, -2.2), (-2.2, 2.2), (2.2, 2.2))):
            P.append(k.cyl(f"pav_post{sx}{j}", 0.12, 5.0, (sx * 6.5 + dx, 9 + dy, 0), gold, seg=10))
        for o in P:
            k.tag(o, "canopy")
    # carved gold archways behind the dais, gold lattice screen in the central bay
    R = []
    xs = (-6.0, -2.2, 2.2, 6.0)
    for i, x in enumerate(xs):
        R.append(k.cyl(f"arch_col{i}", 0.28, 6.0, (x, 11, 0), gold, seg=16))
        R.append(k.box(f"arch_cap{i}", (0.8, 0.8, 0.3), (x, 11, 6.1), gold))
    for i in range(3):
        R.append(k.arch((xs[i], 11, 6.2), (xs[i + 1], 11, 6.2), 1.6, 0.35, gold, name=f"arch{i}", pointed=0.8))
    R.append(k.box("arch_beam", (13, 0.6, 0.6), (0, 11, 8.3), gold))
    jm = A.jali_mat("gold_lattice", stone=(0.9, 0.62, 0.2), scale=7.0, hole=0.32)
    R.append(k.plane("lattice", 4.2, 6.0, (0, 11.2, 3.0), jm, rot=(90, 0, 0)))
    for o in R:
        k.tag(o, "arches")
    k.tag(k.plane("sky_card", 160, 180, (0, 40, 70), k.emission("sky_blue", (0.55, 0.72, 0.95), 1.0), rot=(90, 0, 0)), "sky")
    # warm golden key on Karna's face, gold bounce from below
    k.light("AREA", (-2.0, 3.0, 4.0), color=(1.0, 0.78, 0.45), energy=600, size=1.5, target=(0, 6.5, 3.2))
    k.light("AREA", (1.5, 4.0, 1.6), color=(1.0, 0.65, 0.3), energy=200, size=1.0, target=(0, 6.5, 3.2))
    k.camera((0.35, 2.4, 0.9), (0.0, 6.5, 3.3), lens=32)
    k.post(bloom=0.6, bloom_threshold=0.9, vignette=0.25, saturation=1.1, contrast=8)
