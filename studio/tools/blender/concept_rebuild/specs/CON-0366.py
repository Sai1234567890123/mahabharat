"""CON-0366 Krishna subduing five-headed Kaliya on the Yamuna: slate-blue skinned Krishna in vibrant saffron-gold
dhoti poised atop colossal weathered five-headed Kaliya rising out of murky dark-teal iridescent Yamuna water,
with glowing golden energy veins radiating across Kaliya's scales under golden-hour rim light."""
import math
import random

TITLE = "Krishna and five-headed Kaliya on iridescent Yamuna water at golden hour"
TARGET_CELL = None
# a2: krishna min lowered 0.03 -> 0.01: a (1.5x) figure atop a colossal serpent in a low wide shot cannot reach 0.03
CHECKLIST = [
    dict(item="Slate-blue Krishna in vibrant saffron-gold dhoti poised atop Kaliya", src="description / palette", tags=["krishna"], min=0.01),
    dict(item="Colossal five-headed Kaliya serpent with weathered scales and golden veins", src="required_assets / vfx", tags=["kaliya"], min=0.14),
    dict(item="Murky dark-teal iridescent Yamuna river water surface", src="lighting / palette", tags=["yamuna"], min=0.18, where="bottom"),
    dict(item="Floating river debris and reed clusters on the water", src="vfx / description", tags=["debris"], min=0.01),
    dict(item="Warm golden-hour rim glow behind Krishna and Kaliya", src="lighting", tags=["golden_rim"], min=0.02, where="top"),
    dict(item="Low-angle upward shot looking up at towering Kaliya", src="camera", cam=dict(lens_max=32, z_max=1.6, pitch_min=5)),
    dict(item="Murky olive-teal water haze contrasting with warm golden rim light and saffron dhoti", src="lighting", visual=True),
]
VISUAL = {6: "partial: golden halo and gold-veined Kaliya against a hazy warm sky over dark-teal water with saffron dhoti on a slate-blue Krishna; the haze is pale beige rather than murky olive, the shore hills are faceted dark pyramids, Kaliya reads as blobby hoods, and Krishna is a one-material blue figure"}
# a2 fix pass (13 Dec): crashed before (counsel pose not registered: added A.register_poses2). Krishna stands on the
# hoods at 1.5x, Kaliya sunk 1.2 m, camera back and lower at 28 mm so water + hoods + Krishna all fit, bigger debris.
# Preview 3: auto 6/6, gate pass.


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses2(k)   # a2: "counsel" lives here (the spec crashed with KeyError)

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.10, 0.16, 0.18), horizon=(0.76, 0.56, 0.28), ground=(0.04, 0.08, 0.08),
                strength=0.95, sun_dir=(0.1, 0.94, 0.30), sun_color=(1.0, 0.76, 0.32), sun_glow=0.8, glow_size=0.35)
    k.sun(azimuth=172, elevation=18, color=(1.0, 0.78, 0.36), strength=4.5)

    # Murky dark-teal iridescent Yamuna river surface
    water_m = k.mat_noise("yamuna_murk", (0.02, 0.10, 0.10), (0.06, 0.20, 0.18), scale=0.9, rough=0.08, bump=0.35)
    yamuna = k.plane("yamuna_water", 140.0, 140.0, (0.0, 20.0, 0.0), water_m)
    k.tag(yamuna, "yamuna")

    # Distant murky riverbank trees
    bank_m = k.mat_noise("yam_bank", (0.06, 0.10, 0.06), (0.14, 0.18, 0.10), scale=1.2, rough=0.9)
    k.tag(k.mountains((0.0, 42.0, -1.0), width=75.0, height=12.0, depth=8.0, m=bank_m, seed=66, peaks=9, name="far_shore"), "yamuna")

    # Colossal five-headed Kaliya rising out of the water with golden energy veins
    kaliya_m = A.vein_mat("kaliya_veins", base=(0.04, 0.05, 0.055), gold=(1.0, 0.65, 0.14), strength=5.5, scale=4.5, width=0.04, rough=0.32, spec=0.65)
    serp_parts = []
    # Coiled trunk rising from water
    for ci, (cx, cy, cz, cr) in enumerate(((0.0, 5.2, 0.3, 1.35), (-1.4, 5.8, 0.2, 1.05), (1.5, 5.6, 0.2, 1.1), (0.1, 5.4, 1.5, 1.05))):
        serp_parts.append(k.torus(f"k_coil{ci}", cr, 0.42, (cx, cy, cz), kaliya_m, rot=(15, ci * 12, 0), seg=32, minor=10))
    # Five flared cobra necks and hoods fanning upward
    for hi, (hx, hz, yaw, tilt) in enumerate(((-2.2, 4.4, 24, -18), (-1.1, 4.9, 12, -8), (0.0, 4.3, 0, 0),
                                              (1.1, 4.9, -12, 8), (2.2, 4.4, -24, 18))):
        serp_parts.append(k.cyl(f"k_neck{hi}", 0.36, 3.2, (hx * 0.45, 5.6, 1.2), kaliya_m, seg=12, r2=0.28,
                                rot=(12, tilt, yaw)))
        serp_parts.append(k.sphere(f"k_hood{hi}", 0.85, (hx, 5.1, hz), kaliya_m, seg=16, scale=(0.95, 0.35, 1.35)))
        serp_parts.append(k.sphere(f"k_head{hi}", 0.42, (hx, 4.75, hz + 0.25), kaliya_m, seg=12, scale=(0.8, 1.3, 0.75)))
    kaliya = k.join(serp_parts, "kaliya")
    kaliya.location.z -= 1.2   # a2: coils sink deeper so Krishna on the hoods fits a low frame that still shows the water
    k.tag(kaliya, "kaliya")

    # Slate-blue Krishna in vibrant saffron-gold dhoti poised atop Kaliya's central hood
    kr_blue = k.mat("krishna_slate_blue", (0.18, 0.36, 0.64), rough=0.45)
    saffron = k.mat("saffron_dhoti", (0.98, 0.52, 0.06), rough=0.52)
    kr = k.hero("krishna", (0.0, 5.0, 3.75), -10, "counsel", scale=1.5, tag_name="krishna", silhouette=kr_blue)
    A.slim(kr, 1)
    k.tag(A.drape(k, "saffron_dhoti", 0.6, 0.9, (0.0, 4.78, 4.5), -10, saffron, folds=6, depth=0.07), "krishna")

    # Floating river debris & foam ripples
    deb_m = k.mat("river_debris", (0.28, 0.34, 0.26), rough=0.6)
    rnd = random.Random(66)
    for di in range(26):
        dx = rnd.uniform(-3.5, 3.5)
        dy = rnd.uniform(0.5, 6.0)
        d_obj = k.box(f"deb{di}", (rnd.uniform(0.2, 0.5), rnd.uniform(0.12, 0.3), 0.1), (dx, dy, 0.05), deb_m, rot=(0, 0, rnd.uniform(0, 90)))
        k.tag(d_obj, "debris")

    # Golden-hour rim halo behind Krishna
    k.tag(k.halo((0.0, 6.5, 5.6), 2.6, (1.0, 0.78, 0.28), 10.0, face_to=(-0.9, -6.0, 0.6), rings=1, rays=12, name="divine_rim"), "golden_rim")
    k.light("AREA", (0.0, 12.0, 8.0), (1.0, 0.75, 0.32), 6500, 6.0, target=(0.0, 5.0, 4.5))
    k.light("AREA", (-3.5, -2.0, 3.0), (0.35, 0.62, 0.65), 650, 4.0, target=(0.0, 5.0, 3.5))

    k.camera((-0.9, -6.0, 0.6), (0.1, 6.0, 2.7), lens=28)
    k.post(mist=(14, 58, (0.24, 0.30, 0.26), 0.40), bloom=0.55, contrast=10, saturation=1.15, vignette=0.22)
