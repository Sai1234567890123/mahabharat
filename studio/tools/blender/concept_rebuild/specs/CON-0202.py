"""CON-0202 Extreme wide symmetrical hero: silhouetted figure with arms outstretched under five hovering golden arcane sigils."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Symmetrical Silhouetted Hero Under Five Arcane Sigils"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone silhouetted figure with arms outstretched centered at end of path", src="description / animation", tags=["figure"], min=0.015, where="center"),
    dict(item="Five hovering golden-amber arcane mandala sigil discs above", src="description / lighting", tags=["sigils"], min=0.05, where="upper_half"),
    dict(item="Dark obsidian stone path leading toward the figure", src="description / palette", tags=["path"], min=0.12, where="bottom"),
    dict(item="Luminous silver-white wildflower clusters bordering the path", src="description / palette", tags=["flowers"], min=0.015),
    dict(item="Low-angle centered symmetrical push-in framing", src="camera", cam=dict(lens_max=30, z_max=1.2, pitch_min=8)),
    dict(item="Blazing amber-gold sigils piercing deep emerald-charcoal nocturnal fog", src="lighting", visual=True),
    dict(item="Mystical nocturnal dark-fantasy Cycles aesthetic with glowing meadow blossoms", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def _sigil(k, idx, center, r, rot_x, m_core, m_ring):
    parts = [
        k.torus(f"sig_{idx}_r1", r, r * 0.025, (0, 0, 0), m_core, rot=(rot_x, 0, 0), seg=64, minor=6),
        k.torus(f"sig_{idx}_r2", r * 0.72, r * 0.018, (0, 0, 0), m_ring, rot=(rot_x, 0, 0), seg=48, minor=6),
        k.torus(f"sig_{idx}_sq", r * 0.85, r * 0.015, (0, 0, 0), m_ring, rot=(rot_x, 0, 45), seg=4, minor=4),
        k.torus(f"sig_{idx}_sq2", r * 0.85, r * 0.015, (0, 0, 0), m_ring, rot=(rot_x, 0, 0), seg=4, minor=4),
    ]
    s = k.join(parts, f"sigil_{idx}")
    s.location = center
    s.visible_shadow = False
    return s


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(202)
    k.render_setup(samples=20, style="3d", exposure=-0.15)
    k.world_sky(zenith=(0.015, 0.045, 0.048), horizon=(0.055, 0.13, 0.12), ground=(0.01, 0.02, 0.02), strength=0.55)

    # Dark obsidian stone path & meadow banks
    path_m = k.mat_noise("obsidian_path", (0.02, 0.018, 0.02), (0.06, 0.05, 0.045), scale=1.8, rough=0.45, bump=0.5)
    grass_m = k.mat_noise("night_meadow", (0.015, 0.04, 0.03), (0.04, 0.09, 0.06), scale=2.0, rough=0.9)
    k.tag(k.plane("meadow_floor", 120, 120, (0, 20, 0), grass_m), "path")
    for i in range(18):
        y = -1.0 + i * 0.9
        slab = k.box(f"slab_{i}", (rnd.uniform(2.2, 2.8), 0.78, 0.14), (rnd.uniform(-0.15, 0.15), y, 0.04), path_m,
                     rot=(0, 0, rnd.uniform(-4, 4)))
        k.tag(slab, "path")

    # Luminous silver-white wildflower clusters bordering the stone path
    fl_m = k.mat("silver_flower", (0.85, 0.88, 0.90), rough=0.5, emit=(0.8, 0.86, 0.92), emit_strength=1.2)
    for i in range(70):
        side = -1 if i % 2 == 0 else 1
        fx = side * rnd.uniform(1.4, 5.5)
        fy = rnd.uniform(-0.5, 16.0)
        fl = k.sphere(f"flower_{i}", rnd.uniform(0.06, 0.14), (fx, fy, 0.16), fl_m, seg=8, scale=(1.2, 1.2, 0.6))
        k.tag(fl, "flowers")

    # Lone silhouetted figure centered at the end of the path, arms outstretched
    sil = k.silhouette_mat("ritual_sil", (0.012, 0.015, 0.018))
    fig = k.hero("karna", (0.0, 14.0, 0.0), face=0, pose_name="levitate", scale=1.2, tag_name="figure", silhouette=sil)
    fig.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Five hovering golden-amber arcane sigils towering symmetrically above
    m_core = k.emission("sigil_gold", (1.0, 0.74, 0.22), 12.0)
    m_ring = k.emission("sigil_amber", (1.0, 0.58, 0.14), 7.5)
    sigil_specs = [
        ((0.0, 15.2, 5.2), 2.4, 72),
        ((0.0, 15.8, 7.2), 3.4, 78),
        ((-3.6, 15.0, 6.2), 1.7, 75),
        ((3.6, 15.0, 6.2), 1.7, 75),
        ((0.0, 16.4, 9.6), 4.2, 82),
    ]
    for idx, (c, r, rx) in enumerate(sigil_specs):
        k.tag(_sigil(k, idx, c, r, rx, m_core, m_ring), "sigils")

    # Central volumetric-style golden sigil emission backlighting path & flowers
    k.light("AREA", (0.0, 16.0, 6.0), color=(1.0, 0.70, 0.22), energy=8500, size=6.0, target=(0.0, 5.0, 0.5))
    k.light("SPOT", (0.0, 15.5, 4.5), color=(1.0, 0.76, 0.30), energy=3600, size=0.8, target=(0.0, 14.0, 1.2), spot=55)

    k.camera((0.0, -2.5, 0.65), (0.0, 14.0, 4.2), lens=24)
    k.post(mist=(6, 48, (0.04, 0.11, 0.10), 0.62), bloom=0.8, bloom_threshold=0.78, contrast=10, vignette=0.35)
