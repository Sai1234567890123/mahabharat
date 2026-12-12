"""REF-0373 Karna chariot-wheel lifting silhouette (9:16 vertical 2D painterly/comic look): golden-amber side-profile
of Karna straining to lift a huge spoked chariot wheel sunken in the dusty Kurukshetra plain against a blazing
burnished solar-gold sunset sky."""
import math

TITLE = "Karna straining to lift the sunken chariot wheel in solar-gold light"
TARGET_CELL = (4, 4)
CHECKLIST = [
    dict(item="Karna in side profile straining forward with golden armor", src="middle_beats / blender_tasks", tags=["karna"], min=0.06, where="center"),
    dict(item="Large spoked wooden-and-gold chariot wheel sunken into the mud", src="middle_beats / mahabharata_application", tags=["wheel"], min=0.05),
    dict(item="Dusty Kurukshetra battlefield ground and distant chariot wreck", src="atmosphere / palette", tags=["ground_dust"], min=0.14, where="bottom"),
    dict(item="Blazing burnished solar-gold and amber sunset sky backdrop", src="lighting / palette", tags=["sun_sky"], min=0.20, where="top"),
    dict(item="Eye-level to slight low-angle dramatic side-profile framing", src="camera_angle", cam=dict(z_min=0.7, z_max=1.7, pitch_min=-4, pitch_max=10)),
    dict(item="High-contrast solar-gold sunset backlight casting deep amber shadows", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses2(k)

    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.14, 0.03), horizon=(0.98, 0.64, 0.14), ground=(0.18, 0.09, 0.03),
                strength=1.0, sun_dir=(-0.2, 0.94, 0.25), sun_color=(1.0, 0.72, 0.18), sun_glow=0.85, glow_size=0.35)
    k.sun(azimuth=155, elevation=16, color=(1.0, 0.70, 0.18), strength=4.8)

    # Dusty Kurukshetra mud/earth ground + distant sunken wreck
    earth = k.mat_noise("kuru_mud", (0.16, 0.09, 0.04), (0.34, 0.20, 0.08), scale=1.4, rough=0.92, bump=0.55)
    gnd = k.plane("ground_dust", 90.0, 90.0, (0.0, 12.0, 0.0), earth)
    wreck = k.kit("krk_chariot_wreck", (-1.8, 7.5, -0.15), 35, scale=0.85)
    k.tag(gnd, "ground_dust")
    k.tag(wreck, "ground_dust")

    # Blazing solar-gold sunset sky backdrop & solar halo
    sky_p = k.plane("sun_sky_card", 16.0, 24.0, (0.0, 18.0, 6.0),
                    A.gradient_emit("solar_grad", (0.98, 0.56, 0.10), (0.52, 0.20, 0.03), 1.6, axis="Y", lo=-10, hi=10),
                    rot=(90, 0, 0))
    sun_h = k.halo((-0.6, 15.0, 4.2), 3.6, (1.0, 0.78, 0.22), 10.0, face_to=(0.0, -4.6, 1.1), rings=1, rays=12, name="sun_h")
    k.tag(sky_p, "sun_sky")
    k.tag(sun_h, "sun_sky")

    # Karna in side profile straining at the sunken wheel
    ka = k.hero("karna", (0.28, 1.0, 0.0), 85, "wheel_guard", tag_name="karna")
    A.slim(ka, 1)

    # Large spoked chariot wheel partially sunken into the earth on the left
    wood_w = k.mat_noise("wheel_wood", (0.12, 0.06, 0.03), (0.24, 0.12, 0.05), scale=3.0, rough=0.75)
    gold_rim = k.mat("wheel_gold", (0.88, 0.62, 0.16), rough=0.28, metal=0.9)
    wh = k.wheel((-0.42, 0.95, 0.72), r=0.92, spokes=12, m=wood_w, rim_m=gold_rim, face=85, name="sunk_wheel")
    wh.rotation_euler = (math.radians(8), math.radians(-12), math.radians(85))
    k.tag(wh, "wheel")

    # Dust kick puffs around the sunken rim
    k.tag(A.blobs(k, "wheel_dust", (-0.4, 1.1, 0.12), (0.8, 0.5, 0.18), 8, (0.18, 0.38),
                  k.mat("dust_amb", (0.48, 0.28, 0.10), 0.95), seed=73), "ground_dust")

    k.light("AREA", (-2.5, 3.0, 3.5), (1.0, 0.68, 0.16), 1400, 3.0, target=(0.0, 1.0, 1.2))
    k.light("AREA", (2.2, -2.5, 2.5), (1.0, 0.78, 0.35), 420, 2.5, target=(0.0, 1.0, 1.2))

    k.camera((0.0, -4.6, 1.1), (0.0, 1.0, 1.35), lens=38)
    k.post(mist=(10, 42, (0.82, 0.48, 0.12), 0.35), kuwahara=5, bloom=0.55, contrast=10, saturation=1.16, vignette=0.25)
