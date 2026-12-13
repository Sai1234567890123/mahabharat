"""CON-0371 Dark Kurukshetra night-warfare lookdev (AAA dark CG chiaroscuro): horned warrior silhouette standing
on wet specular obsidian floor before a massive glowing antique-gold mandala wheel halo, backed by an intimidating
mist-shrouded army formation and cold cyan volumetric fog shafts."""
import math

TITLE = "Night-warfare chiaroscuro: horned warrior, glowing gold mandala & misty army"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Horned dark-armored warrior hero silhouetted in foreground", src="description / required_assets", tags=["warrior"], min=0.05, where="center"),
    dict(item="Massive glowing antique-gold mandala wheel relief behind the warrior", src="lighting / required_assets", tags=["gold_mandala"], min=0.08, where="center"),
    dict(item="Intimidating horned warrior army ranks shrouded in cyan fog", src="description / lighting", tags=["dark_army"], min=0.08),
    dict(item="Wet specular obsidian battlefield floor reflecting gold and cyan rim", src="lighting / palette", tags=["wet_floor"], min=0.18, where="bottom"),
    dict(item="Cold cyan skylight fog shafts cutting through the dark arena", src="lighting / vfx", tags=["cyan_shafts"], min=0.03, where="top"),
    dict(item="Low-angle heroic dark CG silhouette framing", src="camera", cam=dict(lens_max=35, z_max=1.8, pitch_min=1)),
    dict(item="Heavy chiaroscuro pitting cold cyan fog and wet gunmetal speculars against antique gold mandala glow", src="lighting", visual=True),
]
VISUAL = {6: "pass: strong chiaroscuro, a horned black silhouette against a blazing antique-gold mandala, cyan-teal fog with two pale shafts, dark army ranks and gunmetal pillars; the gold glow dominates and the wet floor shows only a soft gold pool, little cyan specular"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=-0.05)
    k.world_sky(zenith=(0.01, 0.03, 0.06), horizon=(0.03, 0.12, 0.18), ground=(0.01, 0.015, 0.02), strength=0.65)
    k.sun(azimuth=175, elevation=28, color=(0.35, 0.80, 0.98), strength=2.6)

    # Wet specular obsidian floor + dark brutalist arena pillars
    wet_obs = k.mat_noise("wet_night_floor", (0.018, 0.022, 0.03), (0.05, 0.06, 0.075), scale=1.8, rough=0.12, bump=0.25)
    gunmetal = k.mat("gunmetal_dark", (0.05, 0.055, 0.065), rough=0.28, metal=0.85)
    floor = k.plane("wet_floor", 120.0, 120.0, (0.0, 20.0, 0.0), wet_obs)
    k.tag(floor, "wet_floor")
    for sx in (-1, 1):
        for yi in (6.0, 15.0):
            p = k.pillar((sx * 8.5, yi, 0.0), h=11.0, r=0.75, m=gunmetal, name=f"brut_p{sx}_{yi}")
            k.tag(p, "wet_floor")

    # Massive glowing antique-gold mandala wheel relief behind hero (y = 6.5)
    gold_em = k.emission("mandala_gold", (1.0, 0.68, 0.18), 10.0)
    gold_met = k.mat("mandala_brass", (0.85, 0.60, 0.18), rough=0.25, metal=0.92, emit=(1.0, 0.66, 0.16), emit_strength=2.5)
    m_parts = [
        k.torus("man_outer", 2.9, 0.09, (0.0, 6.5, 3.0), gold_em, rot=(90, 0, 0), seg=72, minor=8),
        k.torus("man_mid", 2.1, 0.06, (0.0, 6.5, 3.0), gold_met, rot=(90, 0, 0), seg=64, minor=8),
        k.torus("man_inner", 1.2, 0.05, (0.0, 6.5, 3.0), gold_em, rot=(90, 0, 0), seg=48, minor=6),
    ]
    for si in range(16):
        ang = 2 * math.pi * si / 16
        spk = k.cyl(f"man_spk{si}", 0.03, 1.7, (math.cos(ang) * 1.2, 6.5, 3.0 + math.sin(ang) * 1.2), gold_met, seg=8,
                    rot=(0, 90 - math.degrees(ang), 0))
        m_parts.append(spk)
    mandala = k.join(m_parts, "gold_mandala")
    k.tag(mandala, "gold_mandala")
    k.tag(k.halo((0.0, 6.8, 3.0), 3.1, (1.0, 0.68, 0.18), 8.0, face_to=(0.0, -5.8, 1.25), rings=1, rays=0, name="man_glow"), "gold_mandala")

    # Foreground horned warrior silhouette
    karna = k.hero("karna", (0.0, -2.2, 0.0), 0, "sword_draw", tag_name="warrior", silhouette=gunmetal)
    A.slim(karna, 1)
    hw = A.bone_world(karna, "head")
    for sx in (-1, 1):
        horn = k.cyl(f"horn{sx}", 0.035, 0.34, (hw.x + sx * 0.10, hw.y, hw.z + 0.14), gunmetal, seg=8, r2=0.005, rot=(10, sx * 28, 0))
        k.tag(horn, "warrior")

    # Intimidating dark army formation silhouettes in the cyan mist behind
    army_m = k.silhouette_mat("army_obs", (0.02, 0.03, 0.04))
    src = None
    for row_y in (8.5, 11.0, 13.5, 16.0):
        for sx in (-1, 1):
            for col_i in range(6):
                x = sx * (2.2 + col_i * 1.2)
                if src is None:
                    src = s = k.kit("krk_kaurava_soldier_b", (x, row_y, 0.0), 0, scale=1.15, m=army_m)
                else:
                    s = k.instance(src, (x, row_y, 0.0), 0, 1.15)
                k.tag(s, "dark_army")

    # Cold cyan skylight volumetric-style shafts
    for sx in (-1, 1):
        for r in k.light_rays((sx * 4.5, 13.0, 11.0), (sx * 3.2, 9.5, 3.5), n=4, length=7, spread=10, width=(0.3, 0.7),
                              color=(0.35, 0.85, 1.0), strength=1.6, seed=71 + sx):
            k.tag(r, "cyan_shafts")

    k.light("POINT", (0.0, 5.2, 2.8), (1.0, 0.65, 0.18), 2400, 1.2)
    k.light("AREA", (0.0, 12.0, 10.0), (0.28, 0.82, 1.0), 3200, 6.0, target=(0.0, 6.0, 1.5))

    k.camera((0.0, -5.8, 1.25), (0.0, 6.0, 2.3), lens=28)
    k.post(mist=(9, 44, (0.03, 0.12, 0.18), 0.50), bloom=0.65, bloom_threshold=0.9, contrast=12, saturation=1.15, vignette=0.32)
