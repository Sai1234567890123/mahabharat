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
TARGET_CELL = None
VISUAL = {
    6: "partial: seven colour-coded shafts now rise straight up from the line-up and bend into a violet spiral vortex overhead, with orange glowing cracks and coloured bounce on the ground; the vortex is cut by the top edge and the storm clouds read as one dim slate wall with little rim light",
    7: "pass: storm slate, lightning gold, crimson-orange, electric cyan and violet-white all read clearly",
}


def build(k):
    import _s2
    from mathutils import Vector
    import random
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.035, 0.06), horizon=(0.12, 0.1, 0.12), ground=(0.04, 0.035, 0.03), strength=0.8)
    k.ground(c1=(0.06, 0.05, 0.045), c2=(0.14, 0.12, 0.1), scale=0.8, bump=0.8)
    cam = Vector((0, -3, 0.8))
    vort = Vector((0, 32, 22))
    # warriors line-up
    h = k.hero("arjuna", (0, 8, 0), face=180, pose_name="arms_raised", tag_name="warriors")
    sil = k.silhouette_mat("war_sil", (0.05, 0.035, 0.03))
    xs = (-7.5, -4.8, -2.4, 2.4, 4.8, 7.5)
    k.soldier_line(-7.5, 7.5, 8.2, 7, kind="krk_pandava_archer", m=sil, seed=3, face=180, jitter=0.2, tag_name="warriors")
    cols = [(1.0, 0.75, 0.2), (1.0, 0.2, 0.08), (0.2, 0.8, 1.0), (0.7, 0.4, 1.0), (1.0, 0.5, 0.1), (0.3, 0.55, 1.0), (1.0, 0.9, 0.6)]
    B = []
    for i, x in enumerate((-7.5, -5.0, -2.5, 0.0, 2.5, 5.0, 7.5)):
        c = cols[i]
        p0 = Vector((x, 8.2, 2.0))
        pm = Vector((x, 8.2, 12.0))                      # rise straight up, then bend into the vortex
        p1 = Vector((x * 0.45, vort.y - 2.0, vort.z - 1.5))
        bm_c, bm_h = k.emission(f"beam_m{i}", c, 12.0), k.emission(f"beamh_m{i}", c, 2.0, alpha=0.2)
        B.append(_s2.beam(k, f"beam{i}", p0, pm, 0.10, 0.18, bm_c))
        B.append(_s2.beam(k, f"beamb{i}", pm, p1, 0.18, 0.35, bm_c))
        B.append(_s2.beam(k, f"beamh{i}", p0, pm, 0.35, 0.6, bm_h))
        B.append(_s2.beam(k, f"beamhb{i}", pm, p1, 0.6, 1.0, bm_h))
        B.append(k.sphere(f"beam_knee{i}", 0.18, tuple(pm), bm_c, seg=12))
        k.light("POINT", (x, 7.4, 2.4), color=c, energy=250, size=0.5)
    _s2.tag_all(k, B, "beams")
    # redo a5: the vortex faced the camera as a pale disc; lay it flat overhead (seen from below as a swirling ellipse)
    v = _s2.spiral(k, vort, 22, vort + Vector((0, 0, -30)), color=(0.45, 0.28, 0.95), core=(1.0, 0.9, 0.75), arms=7, strength=1.0,
                   turns=0.9, width=0.22, name="vortex", core_r=0.12)
    k.tag(v, "vortex")
    for j, (rr, cc) in enumerate(((5.0, (1.0, 0.7, 0.35)), (9.0, (0.3, 0.75, 1.0)))):
        ring = k.torus(f"vortex_ring{j}", rr, 0.18, tuple(vort + Vector((0, 0, -0.5 - j * 0.3))), k.emission(f"vring_m{j}", cc, 4.0))
        k.tag(ring, "vortex")
    cl = _s2.solid_clouds(k, (0, 46, 26), (55, 12, 6), n=40, r=(7, 14), c1=(0.025, 0.025, 0.04), c2=(0.10, 0.09, 0.15),
                          seed=2, name="clouds", emit=0.2, squash=(1.8, 0.7, 0.8))
    k.tag(cl, "clouds")
    # glowing ground cracks radiating from the line-up
    rnd = random.Random(4)
    cm = k.emission("crack_m", (1.0, 0.45, 0.12), 4.0)
    C = []
    for i in range(22):
        p = Vector((rnd.uniform(-18, 18), rnd.uniform(9, 26), 0.02))
        pts = [p]
        for j in range(6):
            pts.append(pts[-1] + Vector((rnd.uniform(-3, 3), rnd.uniform(-3, 1), 0)))
        C.append(k.ribbon(f"crack{i}", pts, [0.4] * len(pts), cm, up=(0, 0, 1)))
    _s2.tag_all(k, C, "ground_cracks")
    k.light("AREA", (0, 30, 20), color=(0.6, 0.5, 1.0), energy=2500, size=20, target=(0, 8, 0))
    k.motes((0, 5, 6), (14, 6, 6), n=120, r=(0.01, 0.025), color=(1.0, 0.8, 0.5), strength=4, seed=1, name="sparks")
    k.camera(tuple(cam), (0, 20, 7.5), lens=24)
    k.post(mist=(30, 120, (0.12, 0.1, 0.16), 0.3), bloom=0.5, bloom_threshold=0.9, vignette=0.3, contrast=8, saturation=1.15)
