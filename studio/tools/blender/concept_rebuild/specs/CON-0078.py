"""CON-0078 Mist-Separated Prabhamandala Halo: Krishna (divine form) dead-centre in a locked symmetrical 50 mm medium
shot; an ornate carved brass prabhamandala ring behind his head and shoulders, glowing cobalt volumetric mist behind
the ring so his silhouette separates cleanly; a rear cool spot, halo emissive, crackling static around the chakra."""
import math
TITLE = "Mist-Separated Prabhamandala Halo"
TARGET_CELL = (5, 4)   # blue-skinned deity inside cobalt halo rings
CHECKLIST = [
    dict(item="Divine figure (Krishna) centred, symmetrical", src="description / camera", tags=["krishna"], min=0.08, where="center"),
    dict(item="Ornate carved brass prabhamandala halo ring behind him", src="description / assets", tags=["halo"], min=0.05),
    dict(item="Glowing cobalt volumetric mist behind the ring", src="description / assets", tags=["mist"], min=0.08),
    dict(item="Crackling static around the weapon head (Sudarshana)", src="animation", tags=["static"], min=0.003),
    dict(item="Symmetrical locked 50 mm", src="camera", cam=dict(lens_min=45, lens_max=55)),
    dict(item="Rear cool volumetric spot + halo emissive; silhouette separates from the mist", src="lighting", visual=True),
    dict(item="Storm slate / electric cyan / lightning gold palette", src="style palette", visual=True),
]
VISUAL = {5: "pass: cobalt mist glow and brass ring sit behind him, his warm silhouette separates cleanly; rear cool spot rims the crown", 6: "partial: cobalt/electric cyan and gold dominate, storm-slate clouds are mostly hidden by the mist; no crimson"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.02, 0.06), horizon=(0.05, 0.09, 0.2), ground=(0.01, 0.015, 0.03), strength=0.6)
    cam = (0, -3.7, 1.5)
    kr = k.hero("krishna", (0, 0, 0), 0, "levitate")
    # storm-cloud backdrop: dark slate blobs far behind
    cloud = k.mat_noise("cloudm", (0.02, 0.035, 0.08), (0.08, 0.12, 0.25), scale=1.2, rough=1.0, bump=0.6)
    import random
    rnd = random.Random(4)
    for i in range(16):
        k.tag(k.sphere(f"cl{i}", rnd.uniform(1.5, 3.0), (rnd.uniform(-6, 6), rnd.uniform(5, 8), rnd.uniform(-0.5, 5.5)), cloud,
                       seg=16, scale=(1.4, 0.6, 0.8)), "clouds")
    # cobalt mist: layered soft glows behind the ring (see-through)
    hc = (0, 0.55, 1.8)
    k.tag(S.haze(k, "mist0", (0, 1.2, 1.7), 3.4, 3.4, cam, (0.05, 0.3, 1.0), 1.2, 1.6), "mist")
    k.tag(S.haze(k, "mist1", (0, 2.5, 1.5), 8.0, 6.0, cam, (0.05, 0.2, 0.8), 0.35, 2.0), "mist")
    k.tag(S.haze(k, "mist2", hc, 1.5, 1.5, cam, (0.25, 0.55, 1.0), 1.6, 1.5), "mist")
    brass = k.mat("brass", (0.85, 0.55, 0.2), rough=0.28, metal=1.0, emit=(1.0, 0.6, 0.2), emit_strength=0.6)
    halo = S.ornate_halo(k, hc, 0.95, cam, brass, teeth=24)
    k.tag(halo, "halo")
    # chakra on the raised right hand with crackling static bolts
    hr = S.hand_pos(kr, "R")
    ch_c = hr + Vector((0, -0.05, 0.25))
    gold = k.emission("chakra_m", (1.0, 0.75, 0.3), 12)
    ch = S.ornate_halo(k, ch_c, 0.16, cam, gold, teeth=12, name="chakra")
    k.tag(ch, "chakra")
    bm = k.emission("static_m", (0.6, 0.9, 1.0), 10)
    for i in range(7):
        a = 2 * math.pi * i / 7
        p0 = ch_c + Vector((math.cos(a) * 0.15, 0, math.sin(a) * 0.15))
        p1 = ch_c + Vector((math.cos(a) * 0.55, -0.05, math.sin(a) * 0.32))
        k.tag(S.bolt(k, tuple(p0), tuple(p1), 6, 0.06, bm, seed=i, name=f"static{i}", w=0.018), "static")
    # rear cool spot + key + gold rim
    k.light("SPOT", (0, 4, 4), color=(0.3, 0.6, 1.0), energy=3000, size=0.5, target=(0, 0, 1.6), spot=40)
    k.light("AREA", (-1.5, -3.5, 2.8), color=(1.0, 0.85, 0.7), energy=250, size=2.0, target=(0, 0, 1.5))
    k.light("AREA", (2.5, 1.0, 2.0), color=(1.0, 0.7, 0.3), energy=200, size=1.0, target=(0, 0, 1.6))
    k.light("POINT", tuple(ch_c), color=(0.6, 0.85, 1.0), energy=40, size=0.1)
    gm = k.mat_noise("ground", (0.01, 0.015, 0.03), (0.04, 0.06, 0.12), scale=2, rough=0.3, bump=0.4)
    k.tag(k.plane("ground", 60, 60, (0, 10, 0), gm), "ground")
    k.tag(S.embers(k, (0, 0.5, 1.5), (2.5, 1.5, 1.5), n=60, color=(0.6, 0.85, 1.0), strength=6, seed=7), "motes")
    k.camera(cam, (0, 0, 1.42), lens=50)
    k.post(bloom=0.7, bloom_threshold=1.0, contrast=12, saturation=1.15, vignette=0.55)
