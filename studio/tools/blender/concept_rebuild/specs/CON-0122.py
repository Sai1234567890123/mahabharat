"""CON-0122 Karna Day 17 sunken-wheel stance, costume palette, and banner/mist composition. Painterly dark-fantasy
2D/AI mythic illustration: Karna in bronze-gold Kavach armor, saffron uttariya & plum dhoti beside his sunken chariot
wheel, deep burgundy banners behind, luminous radial Surya halo, violet storm lightning, and cold slate-teal mist."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna Day 17 Sunken Wheel Stance with Banners and Mist"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna in three-quarter stance with saffron uttariya and plum dhoti", src="original_shot_description / lighting_plan", tags=["karna"], min=0.035),
    dict(item="Sunken ornate chariot wheel half-buried beside Karna", src="original_shot_description", tags=["wheel"], min=0.025),
    dict(item="Deep burgundy war banners and poles behind", src="original_shot_description / lighting_plan", tags=["banners"], min=0.025),
    dict(item="Luminous radial golden Surya halo behind Karna", src="style lighting / vfx_elements", tags=["halo"], min=0.02),
    dict(item="Cold slate-teal ground mist and storm lightning accent", src="lighting_plan / vfx_elements", tags=["mist"], min=0.03),
    dict(item="Slight low-angle heroic framing", src="camera_plan", cam=dict(lens_min=28, z_max=1.5, pitch_min=0)),
    dict(item="Cold slate-teal mist vs warm bronze-gold armor, saffron/plum accents, and deep burgundy banners", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.11, 0.16), horizon=(0.28, 0.34, 0.4), ground=(0.06, 0.06, 0.08), strength=1.0,
                sun_dir=(0.0, 1.0, 0.12), sun_color=(1.0, 0.72, 0.28), sun_glow=1.8, glow_size=0.16)
    k.sun(azimuth=170, elevation=16, color=(1.0, 0.78, 0.42), strength=3.8, angle=3.0)

    k.ground(size=300, c1=(0.08, 0.08, 0.1), c2=(0.16, 0.15, 0.17), scale=0.45, rough=0.88, bump=0.4)

    # Karna in calm resolute stance + saffron uttariya & plum dhoti drape
    k.hero("karna", (-0.45, 0.0, 0.0), face=15, pose_name="calm_stance", scale=1.0, tag_name="karna")
    saffron = k.mat("saffron_uttariya", (0.92, 0.48, 0.06), rough=0.65)
    plum = k.mat("plum_dhoti", (0.32, 0.07, 0.22), rough=0.7)
    ut = k.ribbon("uttariya", [(-0.22, -0.08, 1.44), (-0.65, -0.14, 1.15), (-0.82, 0.1, 0.65)], [0.2, 0.25, 0.15], saffron, up=(0, 1, 0))
    dh = k.ribbon("plum_drape", [(-0.58, -0.16, 0.92), (-0.45, -0.18, 0.55), (-0.32, -0.14, 0.22)], [0.34, 0.38, 0.28], plum, up=(0, 1, 0))
    for o in (ut, dh):
        k.tag(o, "karna")

    # Luminous Surya halo behind Karna's head/shoulders
    cam = (-0.1, -4.1, 1.12)
    hl = k.halo((-0.45, 0.65, 1.45), 0.78, color=(1.0, 0.74, 0.2), strength=9.5, face_to=cam, rings=2, rays=12, name="surya_halo")
    k.tag(hl, "halo")

    # Sunken ornate chariot wheel + tilted chariot wreck beside him
    bronze = k.mat("wheel_bronze", (0.52, 0.34, 0.12), rough=0.38, metal=0.75)
    gold = k.mat("wheel_gold", (0.9, 0.65, 0.18), rough=0.28, metal=0.9)
    wh = k.wheel((0.95, 0.15, 0.28), r=1.15, spokes=12, m=bronze, rim_m=gold, face=72, name="sunken_wheel")
    wh.rotation_euler[0] = math.radians(18)
    wr = k.kit("krk_chariot_wreck", (2.1, 1.6, -0.25), face=48, scale=0.95, m=bronze)
    for o in (wh, wr):
        k.tag(o, "wheel")

    # Deep burgundy war banners & poles behind
    burg = k.mat("burgundy_banner", (0.45, 0.04, 0.08), rough=0.72)
    BN = []
    for bx, by, bh in [(-2.4, 4.2, 4.6), (-1.3, 5.2, 4.2), (1.8, 4.8, 4.5), (3.1, 5.8, 4.0)]:
        BN.append(k.cyl(f"pole_{bx}", 0.045, bh, (bx, by, 0.0), bronze, seg=8))
        BN.append(k.ribbon(f"flag_{bx}", [(bx, by - 0.05, bh - 0.2), (bx + 0.15, by - 0.1, bh - 1.5), (bx - 0.08, by - 0.05, bh - 2.7)],
                           [0.52, 0.45, 0.14], burg, up=(0, 1, 0)))
    for o in BN:
        k.tag(o, "banners")

    # Cold slate-teal ground mist + electric violet storm lightning bolt in sky
    ms = A.solid_clouds((0.0, 2.2, 0.35), (5.5, 2.5, 0.35), n=12, r=(1.1, 2.2), c1=(0.18, 0.28, 0.34), c2=(0.35, 0.46, 0.52),
                        seed=122, emit=0.5, name="ground_mist")
    bolt = k.ribbon("violet_bolt", [(2.8, 16.0, 9.5), (2.2, 16.0, 6.8), (2.7, 16.0, 4.5), (2.1, 16.0, 2.2)],
                    [0.14, 0.1, 0.07, 0.02], k.emission("bolt_v", (0.68, 0.45, 1.0), 18.0), up=(0, 1, 0))
    bolt.visible_shadow = False
    for o in (ms, bolt):
        k.tag(o, "mist")

    k.light("AREA", (0.6, -3.2, 2.0), color=(0.55, 0.72, 0.88), energy=120, size=2.4, target=(-0.4, 0.0, 1.2))
    k.light("SPOT", (1.6, 2.8, 2.8), color=(1.0, 0.72, 0.28), energy=950, size=0.35, target=(-0.45, 0.0, 1.25), spot=42)

    k.camera(cam, (0.15, 0.5, 1.32), lens=36)
    k.post(mist=(10, 65, (0.2, 0.26, 0.32), 0.45), bloom=0.7, posterize=10, ink=0.82, contrast=10, saturation=1.08, vignette=0.28)
