"""CON-0182 STORY: Vishwaroopa scale. Krishna and Arjuna, tiny tumbling silhouettes, hang inside a blinding triangular
pillar of white-violet light that pierces a dark starfield and slate / violet nebula clouds. Static symmetrical graphic
wide, sharp silver-blue rim edges, magenta and gold dust specks."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "STORY: Inside the Cosmic Pillar"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Blinding triangular cosmic light-beam, centred", src="description / camera", tags=["beam"], min=0.06, where="center"),
    dict(item="Krishna, small suspended / tumbling silhouette inside the beam", src="description", tags=["krishna"], min=0.002,
         where="center"),
    dict(item="Second deity (Arjuna) tumbling inside the beam", src="description", tags=["arjuna"], min=0.0015, where="center"),
    dict(item="Swirling nebula clouds", src="description / palette", tags=["nebula"], min=0.15),
    dict(item="Magenta / gold nebula dust specks", src="palette", tags=["dust"], min=0.001),
    dict(item="Static symmetrical extreme wide frame", src="camera", cam=dict(lens_max=40)),
    dict(item="White-violet shaft backlighting the figures into silhouettes with silver-blue rims against deep space", src="lighting",
         visual=True),
    dict(item="Obsidian-navy space, icy lavender glow, slate-charcoal clouds: transcendent Puranic scale", src="palette / story",
         visual=True),
]
VISUAL = {6: "partial: blinding white-violet wedge backlights two small tumbling figures (Krishna rig + kit archer as Arjuna) into grey-navy silhouettes; the silver-blue rim edges are soft, not razor sharp", 7: "partial: obsidian space, violet/slate nebula, magenta and gold specks, symmetrical wedge give the scale; the nebula plates show a faint straight seam at right and the dust specks are denser than the reference calls for"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent3 as B
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.002, 0.003, 0.012), horizon=(0.006, 0.008, 0.025), ground=(0.002, 0.003, 0.01), strength=1.0,
                stars=1.0, star_color=(0.8, 0.85, 1.0))
    # beam: stacked triangles, apex high, widening to the bottom of frame (tapered ribbons facing the camera)
    for i, (w, col, st, pw) in enumerate(((22, (0.55, 0.5, 1.0), 1.2, 1.6), (12, (0.75, 0.75, 1.0), 3.0, 1.4),
                                          (5, (1.0, 1.0, 1.0), 9.0, 1.0), (1.4, (1.0, 1.0, 1.0), 30.0, 0.8))):
        m = k.glow_falloff(f"beam_m{i}", col, st, pw)
        o = k.ribbon(f"beam{i}", [(0, 2 - i * 0.05, 25), (0, 2 - i * 0.05, 11), (0, 2 - i * 0.05, -3)], [0.0, w * 0.3, w * 0.6],
                     m, up=(0, 1, 0))
        o.visible_shadow = False
        k.tag(o, "beam")
    # nebula plates behind and around
    neb = [((0.05, 0.05, 0.08), (0.35, 0.12, 0.5), 1.2, (-28, 30, 18), 0.06),
           ((0.04, 0.05, 0.07), (0.15, 0.17, 0.25), 1.0, (26, 28, 4), 0.07),
           ((0.03, 0.02, 0.06), (0.45, 0.1, 0.35), 0.9, (-22, 25, -6), 0.08),
           ((0.03, 0.04, 0.06), (0.25, 0.22, 0.45), 1.1, (24, 32, 22), 0.05)]
    for i, (c1, c2, st, c, sc) in enumerate(neb):
        m = B.noise_emission_mat(f"neb_m{i}", c1, c2, strength=st, scale=sc * 30, alpha=0.9, lo=0.4, hi=0.75)
        p = k.plane(f"nebula{i}", 50, 34, c, m, rot=(90, 0, 0))
        p.visible_shadow = False
        k.tag(p, "nebula")
    back = B.noise_emission_mat("neb_back", (0.0, 0.0, 0.0), (0.12, 0.08, 0.22), strength=1.0, scale=2.5, alpha=1.0, lo=0.45, hi=0.8)
    bp = k.plane("nebula_back", 200, 120, (0, 60, 10), back, rot=(90, 0, 0)); k.tag(bp, "nebula")
    # dust specks
    for o in (k.motes((0, 15, 10), (30, 10, 20), n=500, r=(0.04, 0.12), color=(1.0, 0.3, 0.8), strength=6, seed=1, name="dust_m"),
              k.motes((0, 15, 10), (30, 10, 20), n=400, r=(0.04, 0.1), color=(1.0, 0.75, 0.3), strength=6, seed=2, name="dust_g")):
        k.tag(o, "dust")
    # the two deities: dark-navy silhouettes, tumbling, rim lit from inside the beam
    sil = k.mat("deity_sil", (0.01, 0.012, 0.03), 0.3, spec=0.8)
    h = k.hero("krishna", (-0.8, -0.5, 11.6), face=20, pose_name="levitate", scale=1.6, silhouette=sil)
    h.rig.rotation_euler = (math.radians(-25), math.radians(30), math.radians(20))
    a = k.kit("krk_pandava_archer", (1.0, -0.5, 6.8), -40, 1.6, sil)
    a.rotation_euler = (math.radians(35), math.radians(-150), math.radians(-40))
    k.tag(a, "arjuna")
    for x in (-3, 3):
        k.light("SPOT", (x, 4, 10), color=(0.7, 0.8, 1.0), energy=3000, size=0.3, target=(0, -0.5, 10), spot=30)
    k.camera((0, -27, 10.5), (0, 0, 10.5), lens=35)
    k.post(bloom=0.9, bloom_threshold=0.9, vignette=0.4, saturation=1.05, contrast=10)
