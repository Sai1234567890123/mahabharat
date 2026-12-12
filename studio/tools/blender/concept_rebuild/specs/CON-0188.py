"""CON-0188 Hastinapura court portrait: low-angle medium 3/4 portrait of Karna, crowned king of Anga in dark-gold armour,
standing before towering pointed palace arches and a gilded throne on its dais. Warm golden-hour shafts pour across the
carved pillars behind, leaving his torso and brow in sculptural shadow with a warm gold rim; smoky slate-blue arched
recesses, dust in the beams. Stylized Arcane-like painterly 3D."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Court Portrait: Karna Before the Hastinapura Throne"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crowned warrior-king in dark-gold armour, medium 3/4 portrait (Karna)", src="description / animation", tags=["karna"],
         min=0.07),
    dict(item="Towering carved palace arches and pillars behind", src="description / assets", tags=["arches"], min=0.15),
    dict(item="Gilded shrine/throne behind the king", src="description", tags=["throne"], min=0.01),
    dict(item="Warm golden volumetric shafts across the pillars", src="lighting / vfx", tags=["rays"], min=0.03),
    dict(item="Palace dust in the beams", src="vfx / assets", tags=["dust"], min=0.001),
    dict(item="Subtle low-angle 3/4 hero framing", src="camera", cam=dict(z_max=1.4, pitch_min=4, lens_min=28)),
    dict(item="Arcane-like chiaroscuro: torso and brow in shadow with warm gold rim; burnished gold, sandstone amber, slate-blue "
              "recesses", src="lighting / palette", visual=True),
    dict(item="Regal, monumental, painterly matte-painted architecture", src="story / style", visual=True),
]
VISUAL = {6: "pass: Karna's torso and brow in sculptural shadow with a warm gold rim, burnished-gold pillars, slate-dark recesses, glowing gilded throne behind", 7: "partial: monumental pillars and pointed arches read in low angle with dust in the beams, but the god-ray cards read as a flat yellow haze over the right half rather than crisp shafts, and the throne is a glow more than carved gilt"}


def build(k):
    import bpy
    import _agent2 as A
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.16, 0.24), horizon=(0.9, 0.6, 0.3), ground=(0.2, 0.15, 0.1), strength=0.6)
    k.sun(azimuth=200, elevation=28, color=(1.0, 0.68, 0.3), strength=5.0, angle=2)
    floor = k.mat_noise("sandstone_floor", (0.32, 0.2, 0.1), (0.5, 0.34, 0.18), scale=0.8, rough=0.5, bump=0.2)
    k.ground(c1=(0.32, 0.2, 0.1), c2=(0.5, 0.34, 0.18), scale=0.8, bump=0.2)
    stone = k.mat_noise("palace_stone", (0.42, 0.28, 0.14), (0.62, 0.44, 0.22), scale=1.2, rough=0.7, bump=0.5)
    slate = k.mat("slate_recess", (0.1, 0.13, 0.18), 0.8)
    H = k.hall(length=40, width=12, h=10, spacing=5, m=stone, wall_m=slate, arches=True, back_wall=True, roof=False, name="sabha")
    for o in H:
        k.tag(o, "arches")
    # gilded throne on a stepped dais at the end of the nave
    gold = k.mat("gilt", (0.85, 0.58, 0.18), 0.25, metal=1.0)
    T = [k.box("dais1", (7, 4, 0.4), (0, 14, 0.2), stone), k.box("dais2", (5, 3, 0.4), (0, 14.3, 0.6), stone),
         k.box("throne_seat", (2.2, 1.4, 0.9), (0, 14.5, 1.25), gold),
         k.box("throne_back", (2.4, 0.35, 3.4), (0, 15.1, 2.4), gold)]
    for s in (-1, 1):
        T.append(k.cyl(f"throne_post{s}", 0.16, 3.6, (s * 1.35, 15.0, 0.8), gold, seg=12))
        T.append(k.sphere(f"throne_finial{s}", 0.24, (s * 1.35, 15.0, 4.5), gold, seg=12))
    T.append(k.arch((-1.35, 15.0, 4.4), (1.35, 15.0, 4.4), 1.0, 0.25, gold, name="throne_arch", pointed=1.0))
    T.append(k.torus("throne_chakra", 0.8, 0.06, (0, 14.9, 3.3), gold, rot=(90, 0, 0), seg=48, minor=8))
    for o in T:
        k.tag(o, "throne")
    # Karna, 3/4 turn, crowned king
    h = k.hero("karna", (0, 0, 0), face=-25, pose_name="stand")
    k.tag(h.rig, "karna")
    # golden shafts slanting in from high left, across the pillars behind him
    rays = k.light_rays((-14, 22, 26), (3, 6, 0), n=6, length=40, spread=7, width=(0.4, 2.0), color=(1.0, 0.72, 0.35),
                        strength=0.15, seed=4, name="godrays")
    for o in (rays if isinstance(rays, (list, tuple)) else [rays]):
        k.tag(o, "rays")
    k.tag(A.embers((0, 6, 3), (5, 6, 3), n=260, color=(1.0, 0.8, 0.45), strength=5, seed=2, name="dust"), "dust")
    # lights: warm gold rim from behind-left, faint cool slate fill from the front-right so the torso stays in shadow
    k.light("SPOT", (-3.0, 4.0, 3.5), color=(1.0, 0.65, 0.25), energy=1600, size=0.3, target=(0, 0, 1.5), spot=30)
    k.light("SPOT", (2.5, 3.5, 2.5), color=(1.0, 0.7, 0.35), energy=600, size=0.3, target=(0, 0, 1.6), spot=30)
    k.light("AREA", (2.5, -4.0, 1.0), color=(0.45, 0.6, 0.9), energy=40, size=3.0, target=(0, 0, 1.4))
    k.light("POINT", (0, 13, 3.5), color=(1.0, 0.7, 0.3), energy=500, size=1.0)
    k.camera((0.7, -2.3, 1.0), (0.0, 1.0, 2.0), lens=32)
    k.post(mist=(6, 40, (0.55, 0.38, 0.22), 0.35), bloom=0.5, bloom_threshold=1.0, kuwahara=4, vignette=0.35, saturation=1.1,
           contrast=12)
