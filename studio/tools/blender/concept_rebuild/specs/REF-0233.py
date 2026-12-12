"""REF-0233 Indra descending on pale four-tusked Airavata through storm clouds amidst vertical lightning."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Indra Descending on Four-Tusked Airavata"
TARGET_CELL = (1, 3)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Golden-crowned Indra riding high aloft with Vajra weapon", src="start_beats / lighting", tags=["indra"], min=0.015, where="upper_half"),
    dict(item="Monumental pale-ivory four-tusked Airavata elephant emerging from clouds", src="start_beats / art_style", tags=["airavata"], min=0.08, where="center"),
    dict(item="Glowing golden Vajra thunderbolt scepter held aloft", src="start_beats / lighting", tags=["vajra"], min=0.002),
    dict(item="Billowing storm clouds around Airavata's legs and charcoal sky", src="start_beats / atmosphere", tags=["clouds"], min=0.14),
    dict(item="Jagged vertical lightning bolts flashing behind storm cloud banks", src="vfx_elements", tags=["lightning"], min=0.012),
    dict(item="Strong heroic low-angle upward tilt magnifying monumental scale", src="camera_angle", cam=dict(lens_max=32, pitch_min=12)),
    dict(item="Dark charcoal-olive storm sky lit by lightning and warm golden Indra halo", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(233)
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.04, 0.045, 0.05), horizon=(0.14, 0.14, 0.12), ground=(0.02, 0.02, 0.02), strength=0.55)

    # Pale-ivory four-tusked Airavata emerging through storm clouds
    ivory_skin = k.mat("airavata_ivory", (0.76, 0.68, 0.64), rough=0.55)
    tusk_m = k.mat("ivory_tusk", (0.94, 0.90, 0.82), rough=0.35)
    gold_m = k.mat("indra_gold", (0.90, 0.66, 0.16), rough=0.25, metal=0.92)

    air = k.kit("krk_war_elephant", (0.0, 2.5, 0.4), face=-12, scale=1.35, m=ivory_skin)
    k.tag(air, "airavata")
    # Extra pair of curved ivory tusks for Airavata's iconic four-tusk silhouette
    for sx in (-1, 1):
        for tz, tr in ((1.95, 18), (1.65, 32)):
            tk = k.cyl(f"tusk_{sx}_{tz}", 0.08, 1.35, (sx * 0.42, 0.85, tz), tusk_m, seg=10, r2=0.015, rot=(68 + tr, sx * 16, 0))
            k.tag(tk, "airavata")
    # Golden howdah cloth
    cloth = k.box("air_saddle", (1.65, 2.1, 0.45), (0.0, 2.4, 3.65), gold_m)
    k.tag(cloth, "airavata")

    # Golden-crowned Indra seated high aloft holding glowing Vajra
    indra = k.hero("karna", (0.0, 2.2, 3.85), face=-10, pose_name="arms_raised", scale=1.05, tag_name="indra")
    indra.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    cam_pos = (0.5, -7.2, 0.95)
    vajra_em = k.emission("vajra_glow", (1.0, 0.82, 0.28), 14.0)
    vj = k.cyl("vajra_shaft", 0.035, 1.25, (0.58, 1.95, 5.25), vajra_em, seg=8, rot=(10, 12, 0))
    vj_h = k.halo((0.68, 1.95, 5.95), 0.55, (1.0, 0.86, 0.35), strength=14.0, face_to=cam_pos, rings=1, rays=8, name="vajra_flare")
    k.tag(vj, "vajra"); k.tag(vj_h, "vajra")

    # Billowing storm cloud deck & floor around Airavata's legs
    cloud_m = k.mat_noise("storm_clouds", (0.14, 0.14, 0.15), (0.58, 0.56, 0.54), scale=0.8, rough=0.92, bump=0.3)
    k.tag(k.plane("cloud_deck", 140, 140, (0, 20, 0.6), cloud_m), "clouds")
    for i in range(18):
        cx = rnd.uniform(-5.5, 5.5)
        cy = rnd.uniform(-1.0, 7.5)
        cz = rnd.uniform(0.3, 1.8)
        c = k.sphere(f"scloud_{i}", rnd.uniform(0.7, 1.6), (cx, cy, cz), cloud_m, seg=12, scale=(1.5, 1.1, 0.65))
        k.tag(c, "clouds")

    # Vertical lightning bolts behind storm clouds
    for i, lx in enumerate((-2.8, 2.6, -1.2, 1.5)):
        b = _agent3.lightning_bolt(k, (lx, 6.5, 11.5), (lx + rnd.uniform(-0.8, 0.8), 6.5, 1.2), width=0.075, jitter=0.45,
                                   segs=14, color=(0.94, 0.97, 1.0), strength=18.0, up=(0, -1, 0), seed=33 + i, name=f"indra_bolt_{i}")
        k.tag(b, "lightning")

    k.light("POINT", (0.0, 4.5, 6.5), color=(0.88, 0.92, 1.0), energy=4200, size=1.5)
    k.light("SPOT", (1.2, 0.5, 6.8), color=(1.0, 0.78, 0.34), energy=1800, size=0.6, target=(0.0, 2.2, 4.8), spot=42)
    k.light("AREA", (0.0, -5.0, 3.5), color=(0.55, 0.58, 0.65), energy=500, size=6.0, target=(0.0, 2.5, 2.5))

    k.camera(cam_pos, (0.0, 2.0, 3.4), lens=26)
    k.post(mist=(12, 65, (0.14, 0.14, 0.13), 0.45), bloom=0.75, bloom_threshold=0.82, contrast=10, vignette=0.3)
