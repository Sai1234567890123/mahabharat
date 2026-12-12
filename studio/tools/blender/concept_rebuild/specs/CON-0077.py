"""CON-0077 Color-Coded Multi-Astra Sky Vortex (Kurukshetra): a low wide 24 mm line-up of warriors on cracked earth,
each sending a differently coloured astra shaft (gold, crimson, cyan, violet, orange) up into one swirling storm-cloud
vortex with a blinding core. Arjuna (rigged, arms raised) at centre, the rest kit warriors."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Color-Coded Multi-Astra Sky Vortex"
CHECKLIST = [
    dict(item="Line-up of hero warriors along the ground", src="description / camera", tags=["warriors"], min=0.02, where="lower_third"),
    dict(item="Warm/cool vertical energy shafts rising from the warriors", src="description / lighting", tags=["beams"], min=0.04),
    dict(item="Swirling cloud vortex / celestial convergence overhead", src="description / vfx", tags=["vortex"], min=0.06, where="upper_half"),
    dict(item="Storm cloud dome", src="lighting_plan / atmosphere", tags=["clouds"], min=0.08),
    dict(item="Cracked glowing earth", src="style.atmosphere / vfx", tags=["ground_cracks"], min=0.003),
    dict(item="Low wide 24 mm line-up camera", src="camera_plan", cam=dict(lens_max=26, z_max=2.0, pitch_min=0)),
    dict(item="Overdriven multi-colour emissive pillars, rim-lit storm clouds", src="lighting", visual=True),
    dict(item="Palette storm slate, gold, crimson-orange, cyan, violet-white", src="palette", visual=True),
]
TARGET_CELL = (7, 6)
VISUAL = {6: "partial: overdriven multi-colour shafts and bloom read; shafts fan diagonally rather than vertical pillars, clouds only dimly rim-lit", 7: "partial: slate storm, gold, crimson, cyan, violet-white present; vortex reads as a pale blocky spiral, not a rich nebula"}


def build(k):
    import _s2
    from mathutils import Vector
    import random
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.035, 0.06), horizon=(0.12, 0.1, 0.12), ground=(0.04, 0.035, 0.03), strength=0.8)
    k.ground(c1=(0.06, 0.05, 0.045), c2=(0.14, 0.12, 0.1), scale=0.8, bump=0.8)
    cam = Vector((0, -3, 0.8))
    vort = Vector((0, 60, 34))
    # warriors line-up
    h = k.hero("arjuna", (0, 8, 0), face=180, pose_name="arms_raised", tag_name="warriors")
    sil = k.silhouette_mat("war_sil", (0.05, 0.035, 0.03))
    xs = (-7.5, -4.8, -2.4, 2.4, 4.8, 7.5)
    k.soldier_line(-7.5, 7.5, 8.2, 7, kind="krk_pandava_archer", m=sil, seed=3, face=180, jitter=0.2, tag_name="warriors")
    cols = [(1.0, 0.75, 0.2), (1.0, 0.2, 0.08), (0.2, 0.8, 1.0), (0.7, 0.4, 1.0), (1.0, 0.5, 0.1), (0.3, 0.55, 1.0), (1.0, 0.9, 0.6)]
    B = []
    for i, x in enumerate((-7.5, -5.0, -2.5, 0.0, 2.5, 5.0, 7.5)):
        c = cols[i]
        p0 = Vector((x, 8.2, 2.2))
        p1 = vort + Vector((x * 0.08, 0, -2))
        B.append(_s2.beam(k, f"beam{i}", p0, p1, 0.12, 0.6, k.emission(f"beam_m{i}", c, 25.0)))
        B.append(_s2.beam(k, f"beamh{i}", p0, p1, 0.45, 1.6, k.emission(f"beamh_m{i}", c, 3.0, alpha=0.2)))
        k.light("POINT", (x, 7, 1.5), color=c, energy=1500, size=0.5)
    _s2.tag_all(k, B, "beams")
    v = _s2.spiral(k, vort, 16, cam, color=(0.65, 0.5, 1.0), core=(1.0, 0.95, 0.9), arms=6, strength=3.0, turns=0.7, width=0.3, name="vortex")
    k.tag(v, "vortex")
    ring = k.torus("vortex_ring", 4, 0.25, tuple(vort + Vector((0, -1, 0))), k.emission("vring_m", (1.0, 0.7, 0.4), 15), rot=(80, 0, 0))
    k.tag(ring, "vortex")
    cl = _s2.solid_clouds(k, (0, 70, 30), (60, 8, 10), n=40, r=(7, 14), c1=(0.05, 0.05, 0.07), c2=(0.16, 0.14, 0.22),
                          seed=2, name="clouds", emit=0.35, squash=(1.8, 0.7, 0.8))
    k.tag(cl, "clouds")
    # glowing ground cracks radiating from the line-up
    rnd = random.Random(4)
    cm = k.emission("crack_m", (1.0, 0.45, 0.12), 12.0)
    C = []
    for i in range(22):
        p = Vector((rnd.uniform(-25, 25), rnd.uniform(12, 40), 0.02))
        pts = [p]
        for j in range(6):
            pts.append(pts[-1] + Vector((rnd.uniform(-3, 3), rnd.uniform(-3, 1), 0)))
        C.append(k.ribbon(f"crack{i}", pts, [0.3] * len(pts), cm, up=(0, 0, 1)))
    _s2.tag_all(k, C, "ground_cracks")
    k.light("AREA", (0, 20, 40), color=(0.6, 0.5, 1.0), energy=2e4, size=30, target=(0, 0, 0))
    k.motes((0, 5, 6), (14, 6, 6), n=150, color=(1.0, 0.8, 0.5), strength=10, seed=1, name="sparks")
    k.camera(tuple(cam), (0, 20, 7.5), lens=24)
    k.post(mist=(30, 120, (0.12, 0.1, 0.16), 0.3), bloom=0.9, bloom_threshold=0.8, vignette=0.3, contrast=8, saturation=1.15)
