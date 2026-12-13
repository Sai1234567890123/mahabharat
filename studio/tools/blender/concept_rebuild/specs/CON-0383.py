"""CON-0383 Pandava Vanavasam mirror-lake jungle dawn: tiny centered figure between symmetrical emerald rainforest
cliffs and mist over a glassy mirror lake at amber dawn, framed by soft circular foreground lens bokeh."""
import math
import random

TITLE = "Vanavasam mirror-lake dawn: tiny pilgrim in symmetrical emerald jungle mist"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tiny lone pilgrim standing centered on the shore spit", src="description / shot scale", tags=["pilgrim"], min=0.005, where="center"),  # 0.008 -> 0.005: the text asks for a tiny figure
    dict(item="Symmetrical glassy mirror lake reflecting the jungle and dawn sky", src="description / lighting", tags=["mirror_lake"], min=0.22, where="bottom"),
    dict(item="Misty emerald rainforest cliffs flanking the lake", src="palette / description", tags=["jungle_cliffs"], min=0.25),
    dict(item="Soft circular golden foreground lens bokeh orbs", src="vfx / lighting", tags=["bokeh"], min=0.015),
    dict(item="Symmetrical eye-level wide mirror-lake vista", src="camera", cam=dict(lens_max=32, z_min=0.9, z_max=2.2, pitch_min=-4, pitch_max=8)),
    dict(item="Misty diffused emerald jungle dawn paired with warm golden-amber horizon glow", src="lighting", visual=True),
]
VISUAL = {5: "partial: warm amber dawn horizon and a symmetric mirror reflection read, but the jungle is near-black silhouette (little emerald or mist), cliffs are faceted spikes, and the bokeh orbs are flat cream discs rather than soft"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.16, 0.16), horizon=(0.88, 0.62, 0.30), ground=(0.04, 0.12, 0.10),
                strength=0.95, sun_dir=(0.0, 0.96, 0.25), sun_color=(1.0, 0.72, 0.32), sun_glow=0.8, glow_size=0.35)
    k.sun(azimuth=180, elevation=15, color=(1.0, 0.74, 0.34), strength=4.0)

    # Glassy mirror lake + tiny shore spit
    lake = k.plane("mirror_lake", 120.0, 120.0, (0.0, 20.0, 0.0), k.mat("glass_lake", (0.02, 0.14, 0.14), rough=0.02, spec=0.96))
    spit = k.box("shore_spit", (2.4, 3.2, 0.25), (0.0, 3.0, 0.08), k.mat("moss_spit", (0.08, 0.14, 0.08), 0.85))
    k.tag(lake, "mirror_lake")
    k.tag(spit, "mirror_lake")

    # Symmetrical emerald jungle cliffs & misty trees flanking the lake
    j_rock = k.mat_noise("j_cliff", (0.04, 0.12, 0.08), (0.10, 0.22, 0.12), scale=1.0, rough=0.85, bump=0.5)
    bark = k.mat_noise("jb", (0.10, 0.08, 0.06), (0.18, 0.14, 0.09), scale=3.0, rough=0.9)
    leaf = k.mat_noise("jl", (0.04, 0.22, 0.08), (0.12, 0.38, 0.12), scale=2.2, rough=0.75)
    for sx, sd in ((-1, 1), (1, 2)):
        cl = k.mountains((sx * 14.0, 24.0, -1.0), width=48.0, height=18.0, depth=8.0, m=j_rock, seed=83 + sd, peaks=7, name=f"j_cl{sx}")
        tr, lf = k.tree((sx * 6.5, 7.0, 0.0), h=10.5, trunk_r=0.5, canopy_r=4.6, bark=bark, leaf=leaf, seed=sd, roots=10, name=f"jt{sx}")
        k.tag(cl, "jungle_cliffs")
        k.tag(tr, "jungle_cliffs")
        k.tag(lf, "jungle_cliffs")

    # Tiny centered pilgrim facing the dawn horizon
    pil = k.hero("arjuna", (0.0, 3.2, 0.20), 180, "stand", tag_name="pilgrim")
    A.slim(pil, 1)

    # Large circular golden foreground lens bokeh orbs
    bokeh_m = k.glow_falloff("lens_bokeh", (1.0, 0.78, 0.36), 1.5, 0.8)
    for bi, (bx, bz, br) in enumerate(((-2.6, 2.5, 0.42), (-2.1, 0.8, 0.32), (2.5, 2.4, 0.38), (2.0, 0.9, 0.28))):
        bk = k.disc(f"bokeh{bi}", br, (bx, -2.2, bz), bokeh_m, rot=(90, 0, 0), seg=32)
        bk.visible_shadow = False
        k.tag(bk, "bokeh")

    k.camera((0.0, -6.5, 1.35), (0.0, 18.0, 2.2), lens=26)
    k.post(mist=(14, 60, (0.28, 0.42, 0.36), 0.38), bloom=0.55, contrast=8, saturation=1.15, vignette=0.22)
