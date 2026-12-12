"""CON-0105 EP01 Arjuna vs Karna: extreme wide celestial-scale shot of Indra's thunderstorm arriving over Kurukshetra.
Slow monumental low-angle tilt up into dark thunderheads swirling into a vortex funnel; lightning flashes inside the
clouds, golden celestial light breaking through the eye, a tiny Arjuna on a rock ridge rim-lit in gold below."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Parjanyastra Sky: The Heavens Tremble"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Monumental dark thunderheads filling the sky", src="camera_plan / lighting_plan", tags=["storm_clouds"], min=0.30),
    dict(item="Swirling cloud vortex funnel with golden divine light in its eye", src="vfx_elements / story_purpose", tags=["vortex"], min=0.03),
    dict(item="Jagged cyan-white lightning bolts inside the storm", src="lighting_plan / vfx_elements", tags=["lightning"], min=0.004),
    dict(item="Tiny hero figure on a ridge for celestial scale", src="original_shot_description", tags=["arjuna"], min=0.004),
    dict(item="Low monumental angle tilted up into the clouds, wide lens", src="camera_plan", cam=dict(z_max=2.5, pitch_min=15, lens_max=24)),
    dict(item="Storm charcoal/indigo with electric cyan-white flashes and divine gold rim", src="lighting_plan palette", visual=True),
    dict(item="Awe-inspiring 'even the heavens tremble' scale", src="story_purpose", visual=True),
]
VISUAL = {5: "partial: indigo/charcoal thunderheads with cyan-white bolts and a gold eye, but the flat foreground plain reads pale grey-ivory instead of storm-dark", 6: "pass: tiny arms-raised Arjuna silhouetted against a blazing vortex eye under a sky-filling storm; clouds are solid painted lumps, not volumetric"}


def build(k):
    import _agent2 as A
    k.render_setup(samples=20, style="painterly", exposure=0.3)
    k.world_sky(zenith=(0.03, 0.03, 0.07), horizon=(0.22, 0.16, 0.16), ground=(0.02, 0.02, 0.03), strength=0.8)
    k.ground(size=400, c1=(0.015, 0.015, 0.02), c2=(0.04, 0.035, 0.04), scale=0.4, bump=0.5)
    rock = k.mat_noise("ridge_m", (0.04, 0.04, 0.05), (0.12, 0.1, 0.1), scale=2.0, bump=0.6)
    ridge = k.sphere("ridge", 4.0, (0.8, 7, -2.6), rock, seg=24, scale=(2.2, 1.0, 0.85))
    k.displace(ridge, 0.6, 1.5, 1)
    # tiny Arjuna on the ridge, looking up into the storm, gold rim from the vortex eye
    k.hero("arjuna", (0.6, 7.2, 0.75), face=170, pose_name="arms_raised")
    k.light("SPOT", (0.6, 13, 9), color=(1.0, 0.75, 0.35), energy=5000, size=0.5, target=(0.6, 7.2, 1.6), spot=20)
    # thunderheads: dark slate masses, a lower warm band near the horizon
    cm = k.mat_noise("cloud_m", (0.05, 0.05, 0.09), (0.16, 0.15, 0.22), scale=1.5, rough=1.0, bump=0.2)
    k.tag(A.cloud_bank((0, 125, 80), (130, 25, 30), n=40, r=(20, 36), m=cm, seed=3, name="thunderheads", disp=6), "storm_clouds")
    mm = k.mat_noise("hills_m", (0.02, 0.02, 0.03), (0.06, 0.05, 0.06), scale=1.0)
    k.mountains((0, 220, 0), 600, 30, depth=40, m=mm, seed=4)
    # vortex funnel: stacked swirling rings narrowing to a glowing golden eye
    vm = k.mat_noise("vortex_m", (0.1, 0.1, 0.16), (0.3, 0.28, 0.38), scale=2.0, rough=1.0)
    V = []
    for i in range(7):
        t = k.torus(f"vring{i}", 30 - 3.8 * i, 4.0 - 0.35 * i, (0, 0, 0), vm, seg=64, minor=10, rot=(0, 0, 0))
        t.location = (0, 80, 52 - 3.0 * i)
        t.rotation_euler = (0.25, 0, 0.4 * i)
        V.append(t)
    vo = k.join(V, "vortex")
    k.displace(vo, 2.5, 4.0, 2)
    k.tag(vo, "vortex")
    eye = k.halo((0, 80, 36), 14, color=(1.0, 0.78, 0.38), strength=14, face_to=(0, -1, 0.6), rays=16, name="vortex_eye")
    k.tag(eye, "vortex")
    k.light("POINT", (0, 78, 30), color=(1.0, 0.75, 0.4), energy=5e5, size=6)
    # lightning: bolts striking out of the thunderheads + flashes inside them
    for i, (a, b) in enumerate((((-40, 100, 60), (-30, 95, 3)), ((35, 105, 55), (48, 100, 2)), ((-10, 95, 50), (-60, 105, 62)),
                                ((18, 90, 62), (70, 110, 70)))):
        k.tag(A.bolt(a, b, n=16, amp=3.5, width=1.4, color=(0.75, 0.92, 1.0), strength=40, seed=i, name=f"bolt{i}"), "lightning")
    for p in ((-40, 102, 62), (35, 108, 58), (-70, 125, 72), (60, 125, 80)):
        k.light("POINT", p, color=(0.6, 0.85, 1.0), energy=1.2e6, size=10)
    k.camera((0, -1, 0.6), (0, 60, 24), lens=18)
    k.post(mist=(60, 220, (0.25, 0.2, 0.22), 0.3), bloom=0.8, kuwahara=4, saturation=1.1, contrast=14, vignette=0.4)
