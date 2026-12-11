"""REF-0364 Ink-panel Karna: monochrome chiaroscuro, low-angle full-body plate of Karna crouched behind a raised chariot
wheel (his last defence, the wheel sunk in mud), an intense white radial burst behind him, ash embers drifting,
his sunk chariot wreck beside him. Pure black / charcoal / white."""
import math
TITLE = "Karna's chariot-wheel defence in stark ink chiaroscuro"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna full-body heroic silhouette, centre frame", src="shot_scale / mahabharata_application", tags=["karna"], min=0.05, where="center"),
    dict(item="Chariot wheel raised as a shield before him", src="start_beats / blender_tasks", tags=["wheel"], min=0.03),
    dict(item="Intense white radial light burst behind the hero", src="lighting / vfx_elements", tags=["burst"], min=0.04),
    dict(item="Sunk chariot wreck and churned mud ground", src="mahabharata_application", tags=["wreck"], min=0.01),
    dict(item="Floating white ash embers", src="vfx_elements", tags=["embers"], min=0.001),
    dict(item="Dramatic low-angle hero stance", src="camera_angle", cam=dict(z_max=1.0, pitch_min=0)),
    dict(item="Stark chiaroscuro: white radial backlight, rim-lit hair, deep ink shadows", src="lighting", visual=True),
    dict(item="Pure monochrome black / charcoal / white palette", src="palette", visual=True),
]
VISUAL = {6: "pass: blinding white radial burst behind him, rim light on Karna and wheel, deep ink-black sky and mud",
          7: "pass: pure monochrome black / charcoal / white (saturation 0); note ash embers read as dark-ringed dots under the ink pass"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k); A.register_poses2(k)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.01, 0.01), horizon=(0.12, 0.12, 0.12), ground=(0.02, 0.02, 0.02), strength=0.6)
    mud = k.mat_noise("mud", (0.004, 0.004, 0.004), (0.03, 0.03, 0.03), scale=1.5, rough=0.95, bump=0.8)
    g = k.plane("ground", 120, 120, (0, 20, 0), mud)
    k.tag(g, "wreck")
    # storm clouds as dark grey ridges on the horizon
    k.mountains((0, 70, 0), 160, 14, m=k.mat("ridge", (0.05, 0.05, 0.05), 0.9), seed=3)
    # the sunk chariot behind his right shoulder
    wr = k.kit("krk_chariot_wreck", (2.6, 2.2, -0.35), 160, scale=1.0, m=k.mat("wreck_m", (0.06, 0.06, 0.06), 0.7))
    k.tag(wr, "wreck")
    # Karna crouched behind the wheel he has torn free
    ka = k.hero("karna", (0, 0.3, 0), 8, "wheel_guard")
    A.slim(ka, 1)
    A_m = k.mat("wheel_wood", (0.08, 0.08, 0.08), 0.6)
    rim = k.mat("wheel_iron", (0.25, 0.25, 0.25), 0.3, metal=0.8)
    w = k.wheel((-0.4, -0.5, 1.3), r=0.7, spokes=12, m=A_m, rim_m=rim, face=95)
    w.rotation_euler[0] = math.radians(8)
    k.tag(w, "wheel")
    # white radial burst behind him + rim lights
    cam = (0.4, -3.0, 0.45)
    burst = k.halo((0, 5.0, 2.2), 2.4, (1, 1, 1), 22.0, face_to=cam, rings=2, rays=20)
    k.tag(burst, "burst")
    k.light("AREA", (0, 3.0, 2.4), (1, 1, 1), 2600, 2.0, target=(0, 0.3, 1.5))
    k.light("AREA", (-2.5, 1.5, 3.0), (1, 1, 1), 500, 1.0, target=(0, 0.3, 1.7))
    k.light("AREA", (1.5, -3.0, 1.0), (0.9, 0.9, 0.9), 45, 3.0, target=(0, 0.3, 1.2))   # faint front fill
    em = k.motes((0, 1.0, 2.5), (3.0, 2.5, 2.5), 90, (0.015, 0.04), (1, 1, 1), 20.0, seed=5, name="embers")
    k.tag(em, "embers")
    k.camera(cam, (-0.1, 0.4, 1.45), lens=30)
    k.post(mist=(10, 60, (0.15, 0.15, 0.15), 0.3), bloom=0.7, bloom_threshold=0.9, kuwahara=4, ink=1.0, ink_color=(0, 0, 0),
           saturation=0.0, contrast=18, vignette=0.4)
