"""REF-0392 as a Mahabharata frame (9:16, photoreal travel cinematography): Pandava Vanavasam. Arjuna, a bare-chested
forest exile, stands seen from behind on a mossy bank, over-the-shoulder, before a tall multi-stream waterfall pouring
down a towering mossy canyon cliff into a slate-green pool; emerald jungle shade, ferns and trees framing, spray mist
at the base, and a warm golden-hour rim light and flare spilling over the cliff top. Slow push toward the falls."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Vanavasam: Arjuna before the forest waterfall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna seen from behind on the mossy bank, contemplating the falls", src="start_beats", tags=["arjuna"], min=0.03),
    dict(item="Tall multi-stream forest waterfall", src="start_beats / end_beats", tags=["waterfall"], min=0.02),
    dict(item="Towering mossy canyon cliff", src="blender_tasks", tags=["cliff"], min=0.15),
    dict(item="Waterfall spray mist at the base", src="vfx_elements", tags=["mist"], min=0.01),
    dict(item="Lush jungle framing: ferns and trees", src="palette / atmosphere", tags=["jungle"], min=0.04),
    dict(item="Over-the-shoulder, eye-level portrait framing", src="camera_angle", cam=dict(z_min=1.2, z_max=2.4, pitch_min=-5)),
    dict(item="Soft diffused emerald jungle shade with a warm golden-hour rim and flare", src="lighting", visual=True),
    dict(item="Deep emerald green, earthy brown, golden amber, slate blue, white foam; serene natural grandeur",
         src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: soft green shade over the canyon with a warm rim on Arjuna's shoulder; the golden-hour flare over the cliff top is weak and the sky reads pale grey-green",
          7: "pass: deep emerald moss cliffs and trees, earthy brown bank, white wavering foam strands and spray, slate pool; serene. Spray is opaque toon blobs, fern cards are dark spikes"}


def build(k):
    import random
    import bpy
    from mathutils import Matrix
    import _agent5 as A
    rnd = random.Random(392)
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.35, 0.5, 0.45), horizon=(0.9, 0.75, 0.45), ground=(0.05, 0.08, 0.03), strength=1.5)
    k.sun(azimuth=170, elevation=30, color=(1.0, 0.72, 0.38), strength=2.5)
    moss = k.mat_noise("moss_cliff", (0.05, 0.11, 0.03), (0.18, 0.3, 0.08), scale=2.5, rough=0.9, bump=0.6)
    rock = k.mat_noise("wet_rock", (0.04, 0.04, 0.035), (0.12, 0.11, 0.09), scale=3, rough=0.5, bump=0.6)
    # canyon cliff: two dense displaced masses with a notch between them where the falls drop
    C = []
    for i, (x, sc) in enumerate(((-13, (12, 7, 34)), (13, (12, 7, 34)), (0, (8, 5, 34)))):
        o = k.sphere(f"cliff{i}", 1.0, (x, 32 + (4 if i == 2 else 0), 10), moss if i < 2 else rock, seg=48)
        o.data.transform(Matrix.Diagonal((*sc, 1)))
        k.displace(o, 2.5, 3.0, seed=i)
        C.append(o)
    for o in C:
        k.tag(o, "cliff")
    # multi-stream waterfall: white strands down the notch face
    foam = k.mat_noise("foam", (0.45, 0.52, 0.52), (0.9, 0.94, 0.94), scale=9, rough=0.3, bump=0.5)
    W = []
    for i, (x, w) in enumerate(((-3.6, 0.7), (-2.2, 1.2), (-0.5, 1.8), (1.2, 0.6), (2.4, 1.3), (3.9, 0.5))):
        top = 38 - rnd.uniform(0, 4)
        pts, ws = [], []
        for j in range(13):                     # organic strand: wavers sideways, fans out and arcs forward lower down
            t = j / 12
            pts.append((x + rnd.uniform(-0.25, 0.25) + (x * 0.15) * t, 26.0 - abs(x) * 0.15 - 1.6 * t * t, top - (top - 1.0) * t))
            ws.append(w * (0.6 + 0.8 * t) * rnd.uniform(0.85, 1.15))
        W.append(k.ribbon(f"fall{i}", pts, ws, foam, up=(0, 1, 0)))
    for o in W:
        k.tag(o, "waterfall")
    # pool and bank
    k.tag(k.plane("pool", 60, 24, (0, 20, 0.05), k.mat("pool", (0.04, 0.09, 0.09), 0.05, spec=0.8)), "pool")
    bank = k.mat_noise("bank", (0.04, 0.06, 0.02), (0.14, 0.12, 0.05), scale=2, rough=0.95, bump=0.4)
    k.tag(k.plane("bank", 60, 20, (0, 0, 0.1), bank), "ground")
    for o in A.rocks(k, (0, 8.5, 0.1), (9, 1.2), 10, r=(0.5, 1.2), m=rock, seed=4, name="bankrock"):
        k.tag(o, "ground")
    # spray mist at the base of the falls
    spray = k.mat("spray", (0.85, 0.9, 0.9), 0.9, alpha=0.3)
    for i, x in enumerate((-3, 0, 3)):
        o = A.blobs(k, f"mist{i}", (x, 23.5, 1.4), (2.5, 1.5, 1.0), 14, (0.6, 1.5), spray, seed=i)
        o.visible_shadow = False
        k.tag(o, "mist")
    # jungle framing: trees on the sides, ferns in the foreground
    leaf = k.mat_noise("jungle_leaf", (0.02, 0.08, 0.02), (0.06, 0.18, 0.04), scale=4, rough=0.7, bump=0.3)
    bark = k.mat("jungle_bark", (0.08, 0.06, 0.04), 0.9)
    J = []
    for i, (x, y) in enumerate(((-9, 6), (9.5, 9), (-7, 16))):
        t = k.tree((x, y, 0), h=16, trunk_r=0.5, canopy_r=5, bark=bark, leaf=leaf, seed=i, name=f"jtree{i}", canopy_blobs=8)
        J.append(t[0] if isinstance(t, (list, tuple)) else t)
    fern_m = k.mat("fern", (0.02, 0.1, 0.02), 0.7)
    for i, (x, y, z, s) in enumerate(((-2.6, -3.2, 0, 2.0), (2.8, -3.0, 0, 2.2), (-4.5, 1, 0, 2.5), (4.8, 2, 0, 2.6))):
        J.append(k.fern_card((x, y, z), size=s, m=fern_m, rot=(0, 0, rnd.uniform(-30, 30)), seed=i, name=f"fern{i}"))
    for o in J:
        k.tag(o, "jungle")
    # Arjuna on the bank, back to camera
    h = k.hero("arjuna", (0.5, -0.5, 0.1), face=180, pose_name="stand", tag_name="arjuna")
    A.no_hero_subsurf()
    k.light("AREA", (3, 6, 4), color=(1.0, 0.7, 0.35), energy=120, size=2, target=(0.5, -0.5, 1.4))
    k.light("AREA", (-3, -4, 4), color=(0.6, 0.85, 0.6), energy=80, size=4, target=(0.5, -0.5, 1.2))
    k.camera((1.6, -5.0, 1.75), (0.0, 25, 9.0), lens=26)
    k.post(mist=(15, 60, (0.6, 0.7, 0.55), 0.25), bloom=0.35, bloom_threshold=1.0, vignette=0.3,
           tint=(0.9, 0.85, 0.6, 0.08), saturation=1.1, contrast=10)
