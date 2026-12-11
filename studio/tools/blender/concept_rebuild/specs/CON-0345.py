"""CON-0345 Joyful young Krishna Yamuna canyon leaf-surf chase (Pixar/DreamWorks stylized CG look): young Krishna
carving across a sparkling turquoise-teal river on a curved vibrant moss-green leaf board throwing crisp white
spray wakes, framed beneath an overhanging mossy root arch and sunlit canyon waterfall."""
import math
import random

TITLE = "Young Krishna carving the turquoise Yamuna canyon on a green leaf-board"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Young Krishna crouched dynamically on a curved moss-green leaf-board", src="description / animation", tags=["surfer"], min=0.04),
    dict(item="Sparkling turquoise-teal canyon river surface", src="palette / description", tags=["river"], min=0.18, where="bottom"),
    dict(item="Crisp white water spray wake trailing the leaf-board", src="vfx", tags=["spray"], min=0.02),
    dict(item="Mossy root/stone arch and lush spherical forest canopies overhead", src="description / assets", tags=["canopy_arch"], min=0.10, where="top"),
    dict(item="Cascading white sunlit waterfall curtain in the canyon", src="vfx / description", tags=["waterfall"], min=0.03),
    dict(item="Low-angle dynamic water-surface tracking framing", src="camera", cam=dict(lens_max=32, z_max=1.6, pitch_min=-6, pitch_max=10)),
    dict(item="Bright midday canopy sunbeams, vibrant moss green, turquoise teal, and sunlit foam white", src="lighting", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.14, 0.54, 0.88), horizon=(0.56, 0.86, 0.92), ground=(0.06, 0.24, 0.12), strength=1.1)
    k.sun(azimuth=48, elevation=62, color=(1.0, 0.96, 0.84), strength=4.5)

    # Turquoise-teal canyon river surface
    river_m = k.mat("yamuna_teal", (0.04, 0.48, 0.52), rough=0.06, metal=0.0, spec=0.92)
    river = k.plane("yamuna_river", 24.0, 70.0, (0.0, 20.0, 0.0), river_m)
    k.tag(river, "river")

    # Mossy canyon walls & mossy root arch tunnel
    moss = k.mat_noise("canyon_moss", (0.14, 0.38, 0.08), (0.30, 0.58, 0.16), scale=1.4, rough=0.82, bump=0.5)
    deep_moss = k.mat_noise("tunnel_moss", (0.05, 0.16, 0.05), (0.12, 0.30, 0.08), scale=2.0, rough=0.85, bump=0.5)
    bark = k.mat_noise("root_bark", (0.16, 0.11, 0.07), (0.28, 0.20, 0.12), scale=3.0, rough=0.9, bump=0.5)

    for sx in (-1, 1):
        wall = k.mountains((sx * 11.5, 22.0, -1.0), width=60.0, height=18.0, depth=6.0, m=moss, seed=4 + sx, peaks=8, name=f"canyon{sx}")
        k.tag(wall, "canopy_arch")

    # Overhead mossy root/stone arch tunnel & lush spherical tree canopies
    for ay in (4.5, 11.5):
        ra = k.arch((-7.0, ay, 0.0), (7.0, ay, 0.0), 6.5, 1.35, deep_moss, name=f"root_arch{ay}", pointed=0.3)
        k.tag(ra, "canopy_arch")
    for tx, ty, tz, sd in ((-5.5, 7.0, 4.5, 1), (5.8, 8.0, 4.8, 2), (-4.5, 16.0, 5.5, 3), (4.8, 17.5, 5.2, 4)):
        tr, lf = k.tree((tx, ty, tz), h=7.0, trunk_r=0.45, canopy_r=4.2, bark=bark, leaf=moss, seed=sd, roots=8, name=f"can{sd}")
        k.tag(tr, "canopy_arch")
        k.tag(lf, "canopy_arch")

    # Cascading sunlit white waterfall curtain in the background canyon
    wf_m = k.emission("wf_white", (0.78, 0.96, 0.98), 2.2)
    wf = k.plane("waterfall_sheet", 5.5, 14.0, (1.8, 28.0, 6.8), wf_m, rot=(82, 0, -6))
    wf_foam = A.blobs(k, "wf_foam", (1.8, 26.5, 0.5), (3.2, 1.5, 0.6), 12, (0.6, 1.3), k.mat("foam_w", (0.94, 0.98, 0.98), 0.7), seed=7)
    k.tag(wf, "waterfall")
    k.tag(wf_foam, "waterfall")

    # Curved vibrant moss-green leaf board + young Krishna carving across the river
    leaf_board = k.join([
        k.sphere("lboard_hull", 0.72, (-0.3, 2.2, 0.16), k.mat("leaf_board_m", (0.24, 0.58, 0.12), 0.45), seg=18, scale=(0.65, 1.55, 0.10)),
        k.box("lboard_spine", (0.04, 2.1, 0.05), (-0.3, 2.2, 0.22), k.mat("spine_m", (0.45, 0.72, 0.22), 0.5)),
    ], "leaf_board")
    leaf_board.rotation_euler = (math.radians(-6), math.radians(16), math.radians(-28))
    k.tag(leaf_board, "surfer")

    kr = k.hero("krishna", (-0.3, 2.2, 0.22), -28, "braced", scale=0.92, tag_name="surfer")
    A.slim(kr, 1)
    kr.rig.rotation_euler = (math.radians(-4), math.radians(14), math.radians(-28))

    # Crisp white river spray wake behind the leaf-board
    spray_w = k.mat("spray_white", (0.95, 0.98, 1.0), 0.5, emit=(0.8, 0.95, 1.0), emit_strength=0.4)
    wake = A.blobs(k, "wake_blobs", (-1.1, 3.6, 0.12), (0.9, 1.4, 0.22), 14, (0.16, 0.42), spray_w, seed=12, squash=(1.4, 1.0, 0.55))
    arc1 = k.smear((-0.5, 2.7, 0.22), 0.95, 130, 260, width=0.18, color=(0.95, 0.99, 1.0), strength=4.0, plane_rot=(70, 15, -20), name="spray_arc")
    drops = k.motes((-0.9, 3.0, 0.6), (1.0, 1.2, 0.6), 70, (0.015, 0.04), (0.95, 0.99, 1.0), 4.0, seed=5, name="spray_drops")
    for o in (wake, arc1, drops):
        k.tag(o, "spray")

    k.light("AREA", (0.0, 2.0, 10.0), (1.0, 0.96, 0.85), 3500, 6.0, target=(-0.3, 2.5, 0.5))
    k.camera((-3.4, -2.6, 0.9), (0.2, 6.0, 1.3), lens=24)
    k.post(mist=(18, 65, (0.45, 0.82, 0.82), 0.28), bloom=0.35, contrast=6, saturation=1.20, vignette=0.15)
