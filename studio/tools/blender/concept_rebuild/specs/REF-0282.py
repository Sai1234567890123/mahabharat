"""REF-0282 (reel, start beats: the temple-gate layout) as a Mahabharata frame: the entry of a forest ashram temple.
Slightly low, symmetrical view through an arched stone gate flanked by twin dvarapala guardians, into a misty
courtyard where a lamp-lit shrine glows at the foot of a tall tiered shikhara. Foreground boulders and an overhanging
branch frame the shot. Rendered as the reel's moody monochrome silhouette pass (greyscale, rim-lit, layered mist);
the pastel viewport half and the promo text are not rebuilt. No rigged hero (two small robed pilgrims), 9:16."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ashram temple gate: twin guardians frame the glowing shrine"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Multi-tiered temple pagoda / shikhara rising behind the gate", src="start_beats", tags=["temple"],
         min=0.06),
    dict(item="Twin guardian statues flanking the entry", src="mahabharata_application", tags=["guardians"],
         min=0.04),
    dict(item="Arched stone gate looking straight into the inner courtyard", src="camera_angle / mahabharata_application",
         tags=["gate"], min=0.03),
    dict(item="Distant glowing focal shrine through the gate", src="mahabharata_application", tags=["shrine"],
         min=0.003),
    dict(item="Layered foreground rocks and branches framing the view", src="shot_scale / start_beats",
         tags=["foreground"], min=0.06),
    dict(item="Slightly low-angle symmetrical framing", src="camera_angle", cam=dict(z_max=1.6, pitch_min=0)),
    dict(item="Moody rim-lit monochrome silhouettes with atmospheric mist depth layering", src="lighting / vfx_elements",
         visual=True),
    dict(item="Pure greyscale palette, stylized 3D environment look", src="palette / art_style", visual=True),
]
VISUAL = {
    6: "partial: guardians, gate and boulders read as dark rim-lit silhouettes against layered grey mist with a "
       "bright shrine doorway, but the sun rim is soft and the overhanging leaves read as blobby dark clumps",
    7: "pass: pure greyscale stylized 3D environment; the reel's pastel random-colour viewport half and mint promo "
       "text are deliberately not rebuilt",
}


def build(k):
    import bpy
    import _agent3 as A3
    rnd = random.Random(282)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.36, 0.38), horizon=(0.75, 0.76, 0.78), ground=(0.2, 0.2, 0.2), strength=0.9)
    k.sun(azimuth=170, elevation=20, color=(1, 1, 1), strength=3.0, angle=3)

    stone = k.mat_noise("gate_stone", (0.22, 0.22, 0.22), (0.32, 0.32, 0.32), scale=3, rough=0.9, bump=0.3)
    dark = k.mat_noise("dark_rock", (0.05, 0.05, 0.05), (0.1, 0.1, 0.1), scale=2, rough=0.95, bump=0.4)
    temple_m = k.mat_noise("temple_stone", (0.3, 0.3, 0.3), (0.42, 0.42, 0.42), scale=2, rough=0.85, bump=0.2)
    k.ground(size=300, c1=(0.14, 0.14, 0.14), c2=(0.2, 0.2, 0.2), scale=0.5, loc=(0, 0, -0.02))
    # paved path through the gate
    k.box("path", (3.0, 50, 0.1), (0, 25, 0.03), k.mat("path_m", (0.35, 0.35, 0.35), 0.9))

    # gate: two square piers, a pointed arch, a cornice
    G = []
    for sx in (-1, 1):
        G.append(k.box(f"gate_pier{sx}", (1.2, 1.4, 6.0), (sx * 2.6, 16, 3.0), stone))
    G.append(k.arch((-2.6, 16, 6.0), (2.6, 16, 6.0), 2.2, 0.7, stone, name="gate_arch", pointed=0.6))
    G.append(k.box("gate_cornice", (7.6, 1.8, 0.8), (0, 16, 9.0), stone))
    G.append(k.cyl("gate_finial", 0.5, 1.4, (0, 16, 9.4), stone, r2=0.05))
    for o in G:
        k.tag(o, "gate")
    # twin guardians on plinths just in front of the gate
    for sx in (-1, 1):
        g = k.guardian_statue((sx * 4.6, 13.5, 0), h=8.0, m=stone, face=180 * 0, weapon="gada", name=f"guard{sx}")
        k.tag(g, "guardians")

    # tiered shikhara far behind
    T = []
    w, z = 14.0, 0.0
    for i in range(7):
        hh = 4.2 - i * 0.3
        T.append(k.box(f"tier{i}", (w, w, hh), (0, 46, z + hh / 2), temple_m))
        T.append(k.box(f"tier_eave{i}", (w + 1.4, w + 1.4, 0.5), (0, 46, z + hh), stone))
        z += hh + 0.5
        w *= 0.8
    T.append(k.cyl("amalaka", w * 0.9, 1.4, (0, 46, z), temple_m, r2=w * 0.6))
    T.append(k.cyl("kalasha", 0.5, 2.4, (0, 46, z + 1.4), temple_m, r2=0.05))
    for o in T:
        k.tag(o, "temple")
    # side halls of the courtyard
    for sx in (-1, 1):
        k.tag(k.box(f"hall{sx}", (4, 22, 5), (sx * 11, 30, 2.5), temple_m), "temple")

    # glowing shrine at the foot of the temple: a lit doorway and two lamps
    S = [k.box("shrine_door", (2.4, 0.3, 3.4), (0, 38.8, 1.7), k.emission("shrine_glow", (1, 1, 1), 6.0))]
    lamp = k.emission("lamp_m", (1, 1, 1), 8.0)
    for sx in (-1, 1):
        S.append(k.sphere(f"lamp{sx}", 0.25, (sx * 2.2, 37.5, 1.4), lamp, seg=10))
    for o in S:
        k.tag(o, "shrine")
    k.light("POINT", (0, 37.5, 2.0), color=(1, 1, 1), energy=800, size=1.0)

    # two small robed pilgrims walking to the gate
    k.tag(A3.figures(k, -0.8, 0.8, 9, 11, 2, k.silhouette_mat("pilgrim_m"), seed=3), "pilgrims")

    # foreground: boulders bottom corners, overhanging branch at top-left
    F = A3.rocks(k, (-2.2, 2.6, 0), (0.6, 0.8), 3, r=(0.8, 1.3), m=dark, seed=2, name="rockL")
    F += A3.rocks(k, (2.3, 3.0, 0), (0.6, 0.8), 3, r=(0.7, 1.2), m=dark, seed=7, name="rockR")
    leaf = k.mat("leaf_dark", (0.04, 0.04, 0.04), 0.9)
    br = k.ribbon("branch", [(-4, 3.5, 5.6), (-2, 3.6, 4.9), (-0.2, 3.7, 5.1)], [0.25, 0.14, 0.05], leaf, up=(0, 1, 0))
    F.append(br)
    F.append(k.cyl("trunk", 0.35, 5.8, (-2.1, 3.6, 0), leaf, seg=10, r2=0.2))
    for i in range(10):
        F.append(k.sphere(f"leaf{i}", rnd.uniform(0.3, 0.55), (rnd.uniform(-3.0, -0.3), 3.6 + rnd.uniform(-0.3, 0.3),
                                                              rnd.uniform(4.7, 5.6)), leaf, seg=8, scale=(1.3, 0.6, 0.6)))
    for o in F:
        k.tag(o, "foreground")

    k.camera((0, -1.0, 1.3), (0, 30, 6.5), lens=24)
    k.post(mist=(8, 50, (0.7, 0.7, 0.72), 0.4), bloom=0.3, vignette=0.35, saturation=0.0, contrast=12)
