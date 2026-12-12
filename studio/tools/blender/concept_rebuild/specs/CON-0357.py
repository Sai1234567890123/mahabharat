"""CON-0357 Naimisharanya hermitage grove and Ganga ghats pilgrimage: tall vertical sal/pine tree corridor pierced
by warm golden volumetric forest god-rays, lone white-tunic pilgrim reflecting along the forest path opening onto
jade-turquoise Ganga water and terracotta-white stepped ghat buildings."""
import math
import random

TITLE = "Hermitage pilgrimage: tall forest corridor with god-rays opening to Ganga ghats"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tall vertical sal/pine forest trunks framing a corridor", src="required_assets / lighting", tags=["forest_corridor"], min=0.22),
    dict(item="Lone pilgrim hero in pale tunic standing in the forest corridor", src="description", tags=["pilgrim"], min=0.025),
    dict(item="Stepped terracotta-white Ganga ghat buildings and saffron accent flags", src="required_assets / palette", tags=["ghats"], min=0.06),
    dict(item="Jade-turquoise Ganga river water at the end of the corridor", src="palette / description", tags=["ganga_river"], min=0.06),
    dict(item="Warm golden forest god-rays slicing through the tree trunks", src="vfx / lighting", tags=["god_rays"], min=0.03),
    dict(item="Eye-level contemplative corridor framing", src="camera", cam=dict(z_min=1.0, z_max=2.4, pitch_min=-4, pitch_max=10)),
    dict(item="Warm olive-amber filmic color grading with golden sunbeams piercing dark charcoal trunks", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.28, 0.22), horizon=(0.86, 0.68, 0.36), ground=(0.08, 0.09, 0.06),
                strength=0.95, sun_dir=(0.25, 0.9, 0.36), sun_color=(1.0, 0.80, 0.42), sun_glow=0.75, glow_size=0.35)
    k.sun(azimuth=150, elevation=22, color=(1.0, 0.80, 0.42), strength=4.5)

    k.ground(220, c1=(0.12, 0.14, 0.08), c2=(0.22, 0.22, 0.12), scale=1.2)

    bark = k.mat_noise("sal_bark", (0.06, 0.05, 0.04), (0.14, 0.11, 0.08), scale=4.0, rough=0.92, bump=0.5)
    leaf = k.mat_noise("sal_leaf", (0.10, 0.18, 0.06), (0.24, 0.30, 0.10), scale=2.5, rough=0.8)

    # Tall vertical sal/pine forest trunks flanking the central path
    rnd = random.Random(57)
    for i in range(14):
        side = -1 if i % 2 == 0 else 1
        x = side * rnd.uniform(2.4, 6.2)
        y = -3.0 + (i // 2) * 3.0 + rnd.uniform(-0.6, 0.6)
        h = rnd.uniform(13.0, 18.0)
        tr = k.cyl(f"sal_tr{i}", rnd.uniform(0.28, 0.48), h, (x, y, 0.0), bark, seg=10, r2=0.18)
        cn = k.sphere(f"sal_can{i}", rnd.uniform(2.4, 3.6), (x, y, h * 0.88), leaf, seg=10, scale=(1.2, 1.2, 0.55))
        k.tag(tr, "forest_corridor")
        k.tag(cn, "forest_corridor")

    # Jade-turquoise Ganga river & stepped terracotta-white ghat buildings beyond
    river = k.plane("ganga_river", 60.0, 26.0, (0.0, 34.0, 0.05), k.mat("jade_ganga", (0.08, 0.44, 0.40), rough=0.08, spec=0.9))
    k.tag(river, "ganga_river")

    terra = k.mat_noise("ghat_terra", (0.58, 0.30, 0.18), (0.74, 0.42, 0.26), scale=2.0, rough=0.8)
    cream = k.mat_noise("ghat_white", (0.72, 0.68, 0.60), (0.86, 0.82, 0.74), scale=2.0, rough=0.75)
    saffron = k.mat("saffron_flag", (0.98, 0.42, 0.05), rough=0.6)

    for gi in range(5):
        st = k.box(f"ghat_step{gi}", (28.0, 1.2, 0.35), (0.0, 23.0 + gi * 0.9, 1.5 - gi * 0.32), cream)
        k.tag(st, "ghats")
    for gx, gw, gh, mat_g in ((-6.5, 4.2, 5.5, terra), (-1.5, 3.6, 4.2, cream), (3.8, 4.8, 6.2, terra), (8.5, 3.8, 4.8, cream)):
        bld = k.box(f"ghat_bld_{gx}", (gw, 3.6, gh), (gx, 46.0, gh * 0.5), mat_g)
        sp = k.spire((gx, 46.0, gh), h=3.2, r=1.0, m=mat_g, tiers=4, name=f"g_sp_{gx}")
        flg = k.box(f"saffron_{gx}", (0.8, 0.05, 0.45), (gx, 44.8, gh + 3.4), saffron)
        for o in (bld, sp, flg):
            k.tag(o, "ghats")

    # Lone pilgrim in pale cream-white tunic
    pil = k.hero("arjuna", (-0.3, 2.2, 0.0), 172, "stand", tag_name="pilgrim",
                 silhouette=k.mat("pilgrim_white", (0.74, 0.72, 0.66), 0.78))
    A.slim(pil, 1)

    # Warm golden volumetric-style forest god-rays
    for r in k.light_rays((6.0, 12.0, 15.0), (-2.0, 4.0, 0.0), n=12, length=24, spread=10, width=(0.4, 1.3),
                          color=(1.0, 0.80, 0.40), strength=2.4, seed=11):
        k.tag(r, "god_rays")

    k.camera((0.0, -7.5, 1.6), (0.0, 16.0, 3.2), lens=28)
    k.post(mist=(16, 65, (0.58, 0.48, 0.28), 0.38), bloom=0.45, contrast=8, saturation=1.08, vignette=0.25)
