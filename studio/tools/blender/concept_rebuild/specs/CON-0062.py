"""CON-0062 Palace Lounge Takia & Kalash Props: tabletop close-up prop dressing featuring embroidered round bolster
cushions (takia) with gold tassels, hammered brass kalash, lotus blossoms, and pearl thali. Stylized Painterly."""
import math
import pathlib
import sys

from mathutils import Matrix, Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Palace Lounge Takia & Kalash Props"
CHECKLIST = [
    dict(item="Embroidered round bolster cushion (takia) with gold tassels", src="description / assets", tags=["takia"], min=0.06),
    dict(item="Hammered brass kalash pot catching specular reflections", src="description / assets", tags=["kalash"], min=0.025),
    dict(item="Pearl thali tray and sculpted pink lotus blossoms", src="description / assets", tags=["lotus", "thali"], min=0.03),
    dict(item="Crimson brocade divan & lotus palace lounge base", src="set", tags=["divan"], min=0.20),
    dict(item="Tabletop close-up prop dressing camera", src="camera", cam=dict(lens_min=38, lens_max=65, dof=True)),
    dict(item="Soft specular brass reflections & warm palace intimacy", src="lighting / style", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "pending",
}


def build(k):
    import _agent1 as a1
    import _w19_A as w
    k.render_setup(samples=20, style="painterly", exposure=-0.2)
    k.world_sky(zenith=(0.16, 0.1, 0.12), horizon=(0.32, 0.2, 0.2), ground=(0.12, 0.06, 0.06), strength=0.6)

    # crimson-gold brocade divan and a deep rose silk wall behind
    divan_m = k.mat_noise("brocade_divan", (0.2, 0.015, 0.03), (0.36, 0.04, 0.05), scale=40.0, rough=0.75, bump=0.35)
    brass_m = a1.bronze_verdigris("hammered_brass", bronze=(0.82, 0.58, 0.22), verd=(0.7, 0.5, 0.2), hammer=34.0, amount=0.2,
                                  ao_dist=0.03, rough=(0.2, 0.35), patch_scale=3.0)
    pink_m = k.mat("lotus_pink", (0.85, 0.32, 0.42), rough=0.5)
    pale_m = k.mat("lotus_pale", (0.95, 0.66, 0.7), rough=0.5)
    pearl_m = k.mat("thali_pearl", (0.95, 0.92, 0.86), rough=0.15, spec=0.85)
    gold_m = k.mat("tassel_gold", (0.95, 0.7, 0.22), rough=0.3, metal=0.9)

    k.tag(k.box("palace_divan", (4.0, 3.0, 0.4), (0, 0.2, 0.2), divan_m), "divan")
    k.tag(k.plane("lounge_wall", 8, 5, (0, 1.6, 1.5), k.mat_noise("wall_silk", (0.2, 0.07, 0.08), (0.3, 0.12, 0.12), scale=3.0,
                  rough=0.8, bump=0.1), rot=(90, 0, 0)), "divan")

    # embroidered round bolster (takia): maroon silk with zari bands, gold end caps and hanging tassels
    takia_m = w.band_mat("takia_silk", base=(0.42, 0.05, 0.07), band=(0.92, 0.68, 0.22), scale=9.0, width=0.16, rough=0.5, axis="Z")
    ax = Vector((1.0, 0.45, 0.0)).normalized()
    c0 = Vector((-0.15, 0.55, 0.57))
    body = k.cyl("takia_body", 0.17, 0.9, (0, 0, 0), takia_m, seg=32)
    body.data.transform(Matrix.Translation((0, 0, -0.45)))
    body.location = c0
    body.rotation_mode = "QUATERNION"
    body.rotation_quaternion = ax.to_track_quat("Z", "Y")
    tparts = [body]
    for sgn in (-1, 1):
        e = c0 + ax * (0.45 * sgn)
        cap = k.sphere(f"takia_cap{sgn}", 0.17, tuple(e), gold_m, seg=24, scale=(1, 1, 1))
        cap.scale = (0.35, 1.0, 1.0)
        cap.rotation_euler = (0, 0, math.atan2(ax.y, ax.x))
        tparts.append(cap)
        tparts.append(k.sphere(f"takia_knob{sgn}", 0.04, tuple(e + ax * (0.07 * sgn)), gold_m, seg=12))
        tparts.append(k.cyl(f"takia_tassel{sgn}", 0.03, 0.2, tuple(e + ax * (0.08 * sgn) - Vector((0, 0, 0.22))), gold_m, seg=12, r2=0.05))
    k.tag(k.join(tparts, "takia_bolster"), "takia")

    # hammered brass kalash with flared neck, mango leaves and a coconut crest
    kx, ky = 0.5, 0.05
    kal = [k.sphere("kalash_belly", 0.17, (kx, ky, 0.56), brass_m, seg=32, scale=(1.0, 1.0, 0.9)),
           k.cyl("kalash_foot", 0.1, 0.05, (kx, ky, 0.4), brass_m, seg=24, r2=0.08),
           k.cyl("kalash_neck", 0.075, 0.09, (kx, ky, 0.69), brass_m, seg=24, r2=0.12),
           k.torus("kalash_lip", 0.12, 0.012, (kx, ky, 0.78), brass_m, seg=32, minor=6)]
    leaf_m = k.mat("mango_leaf", (0.06, 0.22, 0.05), rough=0.5)
    for i in range(6):
        a = 2 * math.pi * i / 6
        d = Vector((math.cos(a), math.sin(a), 0.0))
        p0 = Vector((kx, ky, 0.79)) + d * 0.06
        kal.append(k.ribbon(f"mango_leaf{i}", [tuple(p0), tuple(p0 + d * 0.1 + Vector((0, 0, 0.05))), tuple(p0 + d * 0.2 - Vector((0, 0, 0.01)))],
                            [0.03, 0.05, 0.005], leaf_m, up=(0, 0, 1)))
    kal.append(k.sphere("kalash_coconut", 0.075, (kx, ky, 0.87), k.mat("coco", (0.3, 0.17, 0.08), 0.8), seg=16, scale=(1, 1, 1.15)))
    k.tag(k.join(kal, "brass_kalash"), "kalash")

    # shallow hammered brass thali heaped with pearls
    thali = [k.cyl("thali_plate", 0.26, 0.03, (-0.2, -0.22, 0.40), brass_m, seg=48, r2=0.29),
             k.torus("thali_rim", 0.285, 0.013, (-0.2, -0.22, 0.43), brass_m, seg=48, minor=6)]
    import random
    rnd = random.Random(62)
    for i in range(40):
        a = rnd.uniform(0, 2 * math.pi); rr = 0.2 * math.sqrt(rnd.random())
        thali.append(k.sphere(f"pearl_{i}", 0.017, (-0.2 + math.cos(a) * rr, -0.22 + math.sin(a) * rr, 0.445 + 0.02 * (1 - rr / 0.2)),
                              pearl_m, seg=10))
    k.tag(k.join(thali, "pearl_thali"), "thali")

    # open pink lotus blossoms on the divan
    for j, (lx, ly, r) in enumerate(((-0.62, -0.12, 0.2), (0.22, -0.5, 0.17), (0.78, -0.25, 0.13))):
        k.tag(w.lotus_bloom(k, (lx, ly, 0.4), r, pink_m, pale_m, gold_m, name=f"lotus{j}", seed=j), "lotus")

    # soft warm key making long brass speculars, lilac fill, warm back rim
    k.light("AREA", (1.4, -1.3, 1.6), color=(1.0, 0.82, 0.55), energy=170, size=1.6, target=(0.0, -0.1, 0.5))
    k.light("AREA", (-1.5, -1.1, 1.3), color=(0.8, 0.72, 0.9), energy=60, size=2.2, target=(0.0, -0.1, 0.5))
    k.light("AREA", (-0.6, 1.3, 1.4), color=(1.0, 0.7, 0.45), energy=90, size=1.0, target=(0.0, 0.0, 0.6))

    k.camera((0.1, -2.0, 1.25), (0.05, 0.0, 0.52), lens=50, dof_target=(-0.2, -0.22, 0.45), fstop=4.0)
    k.post(kuwahara=4, bloom=0.4, bloom_threshold=0.9, vignette=0.3, saturation=1.1)
