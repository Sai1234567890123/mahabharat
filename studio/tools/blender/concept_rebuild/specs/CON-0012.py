"""CON-0012 Fortress Parapet Cliffside Plunge: a defeated sentinel tumbles backward off a dark sandstone parapet into
sweeping blue-grey storm clouds, sparks falling with him. Low upward cliff-edge tilt into negative sky space.
2D anime / cel look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Fortress Parapet Cliffside Plunge"
CHECKLIST = [
    dict(item="Defeated sentinel tumbling backward into the sky", src="description", tags=["sentinel"], min=0.015),
    dict(item="Dark sandstone crenellated parapet and cliff wall", src="description / assets", tags=["parapet"], min=0.12),
    dict(item="Sweeping blue-grey storm clouds", src="description / assets", tags=["clouds"], min=0.08),
    dict(item="Falling sparks", src="lighting / vfx", tags=["sparks"], min=0.003),
    dict(item="Dropped sword and slash smear left in the air", src="animation", tags=["blade"], min=0.002),
    dict(item="Low upward tilt from the cliff edge into open sky", src="camera", cam=dict(pitch_min=15, lens_max=30)),
    dict(item="Large negative sky space; dizzying verticality", src="camera / story", visual=True),
    dict(item="Stormy blue-grey vs warm spark palette, cel-shaded anime look", src="vfx / style", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: upward tilt fills the frame with storm sky over merlons and tower; sentinel silhouette small and hard to read against the clouds, so the plunge beat is weak", 7: "partial: blue-grey lumpy storm masses vs warm sparks read in cel look; sparks read as oversized stakes, near merlons too warm/bright for dark sandstone"}


def build(k):
    import _agent1 as a1
    import bpy
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.11, 0.17), horizon=(0.38, 0.43, 0.5), ground=(0.1, 0.1, 0.12), strength=1.0,
                sun_dir=Vector((0.6, 0.5, 0.4)).normalized(), sun_color=(0.8, 0.85, 1.0), sun_glow=3.0, glow_size=0.15)
    k.sun(azimuth=210, elevation=35, color=(0.75, 0.82, 1.0), strength=1.1)
    # cliff + fortress wall + crenellated parapet (wall runs along X, sky beyond at +Y)
    sand = k.mat_noise("sandstone_dark", (0.11, 0.065, 0.045), (0.21, 0.13, 0.085), scale=2.5, rough=0.85, bump=0.5)
    rock = k.mat_noise("cliff_rock", (0.1, 0.08, 0.07), (0.2, 0.16, 0.13), scale=1.2, rough=0.9, bump=0.8)
    P = [k.box("cliff", (60, 14, 10), (0, -4, 5), rock),
         k.box("ledge", (60, 6, 3), (0, 6, 11.5), rock),
         k.box("wall", (40, 3, 8), (0, -1.5, 14), sand),
         k.box("walk", (40, 4.2, 0.4), (0, -1.6, 18.2), sand)]
    for i in range(14):
        x = -19 + i * 3.0
        P.append(k.box(f"merlon{i}", (1.6, 1.0, 1.6), (x, -0.1, 19.2), sand))
    P.append(k.box("tower", (5, 5, 16), (-9, -2.5, 18), sand))
    P.append(k.box("tower_cap", (6, 6, 0.8), (-9, -2.5, 26.4), sand))
    for i in range(4):
        P.append(k.box(f"tmerlon{i}", (1.1, 1.1, 1.3), (-11.2 + i * 1.5, 0.3, 27.4), sand))
    for o in P:
        k.displace(o, 0.12, 0.6, seed=len(o.name)) if o.name.startswith("cliff") else None
        k.tag(o, "parapet")
    # storm clouds: big displaced grey masses sweeping across the sky beyond the wall
    cm = k.mat_noise("storm_cloud", (0.18, 0.21, 0.27), (0.42, 0.46, 0.53), scale=0.6, rough=1.0, bump=0.2)
    rnd = random.Random(5)
    C = []
    for i in range(42):
        c = k.sphere(f"cloud{i}", 1.0, (rnd.uniform(-80, 80), rnd.uniform(-120, -45), rnd.uniform(45, 160)), cm, seg=24,
                     scale=(rnd.uniform(9, 20), rnd.uniform(7, 12), rnd.uniform(6, 11)))
        k.displace(c, 6.0, 2.0, seed=i)
        C.append(c)
    for o in C:
        o.visible_shadow = False
        k.tag(o, "clouds")
    # sentinel tumbling backward off the parapet, out over the drop toward the camera
    sil = k.mat("sentinel_m", (0.06, 0.05, 0.06), 0.7)
    h = k.hero("karna", (1.5, 2.8, 21.0), face=0, pose_name="arms_raised", silhouette=sil, tag_name="sentinel")
    h.rig.rotation_euler = (math.radians(-125), math.radians(20), 0)
    bpy.context.view_layer.update()
    blade = k.mat("blade", (0.85, 0.88, 0.95), 0.15, metal=1.0)
    k.tag(k.sword((4.0, 4.2, 23.8), length=1.0, m=blade, rot=(70, 40, 10), name="dropped_sword"), "blade")
    k.tag(k.smear((1.6, 1.0, 21.5), 2.2, 10, 160, width=0.3, color=(0.75, 0.9, 1.0), strength=8, plane_rot=(70, 0, 20),
                  name="slash"), "blade")
    # falling sparks from the clash
    k.tag(a1.embers(k, (1.8, 2.5, 22.0), (2.5, 1.5, 2.5), n=150, color=(1.0, 0.6, 0.2), strength=20, seed=4, name="sparks",
                    length=(0.25, 0.7), width=(0.03, 0.07), dir=(0.2, 0.3, -1.0)), "sparks")
    k.light("POINT", (2, 3, 22), color=(1.0, 0.55, 0.2), energy=1200, size=0.5)
    k.light("AREA", (-4, -12, 34), color=(0.6, 0.7, 1.0), energy=6000, size=8, target=(1.5, 2.8, 21))   # cold storm rim
    k.light("AREA", (6, 14, 14), color=(0.5, 0.55, 0.75), energy=2500, size=10, target=(0, 0, 18))
    k.camera((3.0, 6.0, 17.0), (1.0, -3.0, 25.5), lens=24, roll=-8)
    k.post(mist=(40, 120, (0.35, 0.4, 0.48), 0.4), bloom=0.7, bloom_threshold=0.85, posterize=9, ink=0.9, vignette=0.35,
           saturation=1.05)
