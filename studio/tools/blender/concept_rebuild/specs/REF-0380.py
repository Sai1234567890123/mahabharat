"""REF-0380 Draupadi Swayamvaram royal canopy pavilion establishing (9:16 vertical ornate assembly): proud Karna
standing on the raised carved gold Swayamvar dais flanked by vibrant crimson, gold, and teal royal umbrella canopies
and seated suitors beneath pale daylight sky."""
import math

TITLE = "Swayamvaram royal canopy pavilion: carved gold arches & proud Karna on dais"
TARGET_CELL = (7, 2)
CHECKLIST = [
    dict(item="Proud crowned Karna standing on the raised royal dais", src="middle_beats / end_beats", tags=["karna"], min=0.05, where="center"),
    dict(item="Colorful crimson, gold, and teal royal umbrella canopies", src="end_beats / blender_tasks", tags=["canopies"], min=0.08, where="top"),
    dict(item="Carved gold Swayamvaram pavilion archways and tiered dais", src="blender_tasks / palette", tags=["pavilion"], min=0.20),
    dict(item="Seated rival suitor princes flanking the courtyard", src="middle_beats", tags=["suitors"], min=0.04),
    dict(item="Wide architectural establishing angle looking slightly up at the dais", src="camera_angle", cam=dict(lens_max=34, z_min=1.0, z_max=2.4, pitch_min=-2, pitch_max=10)),
    dict(item="Warm golden pavilion sunlight under crisp pale daylight sky with crimson and teal accents", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.38, 0.62, 0.88), horizon=(0.76, 0.86, 0.94), ground=(0.45, 0.38, 0.28), strength=1.0)
    k.sun(azimuth=-45, elevation=48, color=(1.0, 0.94, 0.80), strength=4.2)

    gold = k.mat("sw_pav_gold", (0.88, 0.64, 0.18), rough=0.25, metal=0.92)
    sand = k.mat_noise("sw_pav_sand", (0.58, 0.44, 0.28), (0.74, 0.58, 0.38), scale=1.8, rough=0.72)
    crimson = k.mat("umb_crimson", (0.76, 0.08, 0.08), rough=0.55)
    teal = k.mat("umb_teal", (0.06, 0.45, 0.54), rough=0.55)

    # Raised tiered courtyard dais & carved gold archways
    pav_objs = [
        k.plane("pav_floor", 60.0, 60.0, (0.0, 10.0, 0.0), sand),
        k.box("dais_tier1", (7.5, 6.0, 0.6), (0.0, 4.0, 0.3), sand),
        k.box("dais_tier2", (5.2, 4.2, 0.6), (0.0, 4.5, 0.9), gold),
        k.box("balustrade", (7.2, 0.3, 0.8), (0.0, 1.2, 1.0), sand),
    ]
    for sx in (-1, 1):
        pav_objs.append(k.pillar((sx * 2.2, 5.8, 1.2), h=5.0, r=0.32, m=gold, name=f"pavp_{sx}"))
    pav_objs.append(k.arch((-2.2, 5.8, 6.4), (2.2, 5.8, 6.4), 1.8, 0.45, gold, name="pav_arch", pointed=0.9))
    for o in pav_objs:
        k.tag(o, "pavilion")

    # Colorful crimson, gold & teal royal umbrella canopies overhead
    for ui, (ux, uy, uz, um) in enumerate(((-1.9, 5.2, 4.8, crimson), (0.0, 5.6, 5.4, gold), (1.9, 5.2, 4.8, teal))):
        pole = k.cyl(f"umb_pole{ui}", 0.04, 3.2, (ux, uy, uz - 3.2), gold, seg=8)
        dome = k.cyl(f"umb_dome{ui}", 1.1, 0.45, (ux, uy, uz), um, seg=14, r2=0.08)
        k.tag(pole, "canopies")
        k.tag(dome, "canopies")

    # Proud Karna standing on raised dais
    ka = k.hero("karna", (0.0, 3.6, 1.20), -14, "stand", tag_name="karna")
    A.slim(ka, 1)

    # Seated suitor princes flanking the dais
    for sx, m in ((-1, crimson), (1, teal)):
        for i in range(2):
            s = k.kit("krk_pandava_archer", (sx * (1.8 + i * 0.9), 2.2 + i * 1.4, 0.25), -sx * 35, scale=0.92, m=m)
            k.tag(s, "suitors")

    k.light("AREA", (-3.0, -3.0, 6.5), (1.0, 0.92, 0.78), 1800, 5.0, target=(0.0, 4.0, 2.2))
    k.camera((0.0, -8.2, 1.7), (0.0, 6.0, 2.6), lens=28)
    k.post(mist=(20, 75, (0.76, 0.82, 0.88), 0.20), bloom=0.40, contrast=8, saturation=1.15, vignette=0.18)
