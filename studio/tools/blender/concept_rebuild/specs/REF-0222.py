"""REF-0222 Reel rebuild: young Krishna carves a curved leaf-board across a turquoise Yamuna gorge, throwing a white spray
wake, under a mossy fallen-branch arch, a giant waterfall and round tree canopies behind, sunbeams through the canopy.
Low side-tracking angle near the water."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Krishna Leaf-Surfing the Yamuna Gorge"
TARGET_CELL = (1, 3)   # 9:16 grid on a 16:9 sheet: whitewater-under-the-arch beats
CHECKLIST = [
    dict(item="Young Krishna crouched on a curved leaf-board", src="mahabharata_application / start_beats", tags=["krishna", "leaf"], min=0.004),
    dict(item="Turquoise river water", src="palette", tags=["river"], min=0.15),
    dict(item="Crisp white spray wake off the board", src="vfx_elements", tags=["spray"], min=0.005),
    dict(item="Mossy branch arch over the river", src="middle_beats", tags=["arch"], min=0.04),
    dict(item="Giant waterfall with mist curtain behind", src="end_beats / vfx", tags=["waterfall"], min=0.02),
    dict(item="Mossy canyon walls and spherical tree canopies", src="start_beats", tags=["canyon"], min=0.1),
    dict(item="Low-angle side tracking near the water surface", src="camera_angle", cam=dict(z_max=2.0)),
    dict(item="Bright midday sun through canopy, moss green / turquoise / foam white palette", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: turquoise water, moss green arch and canyon, foam spray, canopy overhead; the waterfall reads as a flat white wall, Krishna stands upright instead of crouching into a carve, and the spray is a cluster of white balls"}


def build(k):
    import bpy
    from mathutils import Vector
    rnd = random.Random(8)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.45, 0.7, 0.85), horizon=(0.85, 0.95, 0.95), ground=(0.2, 0.35, 0.3), strength=0.7,
                sun_dir=(-0.3, 0.6, 0.75), sun_color=(1.0, 0.95, 0.8))
    k.sun(200, 55, color=(1.0, 0.95, 0.82), strength=4.0)
    # river
    k.plane("riverbed", 200, 300, (0, 100, -1.5), k.mat("bed", (0.02, 0.25, 0.25), 0.8))
    k.tag(k.plane("river", 200, 300, (0, 100, 0), k.mat_noise("river", (0.03, 0.45, 0.48), (0.15, 0.7, 0.68), scale=0.4, rough=0.05, bump=0.2)), "river")
    # canyon walls, mossy
    moss = k.mat_noise("moss", (0.08, 0.22, 0.04), (0.35, 0.62, 0.17), scale=1.2, rough=0.85, bump=1.0)
    rock = k.mat_noise("rock", (0.12, 0.14, 0.12), (0.32, 0.35, 0.3), scale=1.0, rough=0.9, bump=1.0)
    C = []
    for side in (-1, 1):
        for i in range(8):
            y = -5 + i * 14
            o = k.sphere(f"wall{side}{i}", 12, (side * (16 + rnd.uniform(0, 6) + i * 1.5), y, 8), rock if i % 3 == 2 else moss, seg=24,
                         scale=(0.8, 1.2, 2.6))
            k.displace(o, 2.0, 1.5, i)
            C.append(o)
    # round tree canopies along the rims
    leaf = k.mat_noise("canopy", (0.06, 0.25, 0.12), (0.3, 0.6, 0.35), scale=2, rough=0.7, bump=0.6)
    for i in range(18):
        side = rnd.choice([-1, 1])
        C.append(k.sphere(f"can{i}", rnd.uniform(3, 6), (side * rnd.uniform(12, 30), rnd.uniform(20, 110), rnd.uniform(22, 38)), leaf,
                          seg=16, scale=(1, 1, 0.7)))
    for o in C:
        k.tag(o, "canyon")
    # overhanging canopy closing the top of the gorge
    for i in range(10):
        C.append(k.sphere(f"over{i}", rnd.uniform(5, 8), (rnd.uniform(-14, 14), rnd.uniform(18, 40), rnd.uniform(26, 34)), leaf, seg=16,
                          scale=(1.2, 1, 0.6)))
        k.tag(C[-1], "canyon")
    # giant waterfall at the end of the gorge + mist
    wf = k.mat("falls", (0.85, 0.95, 0.97), 0.3, emit=(0.8, 0.95, 1.0), emit_strength=1.2)
    f = k.plane("waterfall", 34, 70, (0, 75, 30), wf, rot=(80, 0, 0))
    k.tag(f, "waterfall")
    k.volume_box((50, 20, 20), (0, 70, 8), density=0.008, color=(0.9, 0.97, 1.0))
    # fallen mossy branch arch over the river, just behind the surfer
    bark = k.mat_noise("bark", (0.15, 0.08, 0.04), (0.35, 0.22, 0.12), scale=3, rough=0.8, bump=1.0)
    A = [k.arch((-11, 14, 0), (11, 14, 0), 9, 2.2, bark, name="branch", seg=24)]
    for i in range(14):   # moss clumps along the top
        a = math.pi * (i + 0.5) / 14
        A.append(k.sphere(f"am{i}", rnd.uniform(0.9, 1.5), (-11 * math.cos(a), 14, math.sin(a) * 9 + 2.0), moss, seg=12, scale=(1.3, 1.2, 0.6)))
    k.tag(k.join(A, "arch"), "arch")
    # leaf-board: long curved leaf, tips up
    lm = k.mat_noise("leafboard", (0.2, 0.45, 0.06), (0.5, 0.75, 0.2), scale=6, rough=0.4)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(0, 0, 0.12))
    lb = bpy.context.active_object
    lb.name = "leaf"
    for v in lb.data.vertices:
        v.co.x *= 1.25; v.co.y *= 0.42; v.co.z *= 0.05
        v.co.z += 0.18 * v.co.x ** 2
    lb.data.materials.append(lm)
    lb.rotation_euler = (0, math.radians(-4), math.radians(-12))
    k.tag(lb, "leaf")
    # young Krishna crouched in a carve (hero scaled to a boy)
    k.hero("krishna", (0, 0.05, 0.2), 70, "braced", scale=0.8)
    import _agent3; _agent3.no_hero_subsurf()
    # spray wake: white fan of droplets + foam ribbons trailing behind the board
    foam = k.mat("foam", (0.95, 0.98, 1.0), 0.4)
    S = []
    for i in range(260):
        t = rnd.random()
        x = 1.0 + t * 4.0 + rnd.uniform(-0.3, 0.3)
        S.append(k.sphere(f"sp{i}", rnd.uniform(0.02, 0.06) * (1.2 - t), (x, rnd.uniform(-0.6, 0.6), 0.1 + 1.4 * math.sin(math.pi * min(1, t * 1.3)) * rnd.random()),
                          foam, seg=6))
    for j in range(3):
        S.append(k.ribbon(f"wake{j}", [(1.0, 0.0, 0.03), (3.5, (j - 1) * 0.8, 0.03), (7.0, (j - 1) * 1.8, 0.03)], [0.5, 0.8, 0.3], foam, up=(0, 0, 1)))
    k.tag(k.join(S, "spray"), "spray")
    k.camera((-0.6, -4.6, 0.7), (0.6, 6, 2.6), lens=24)
    k.post(mist=(30, 120, (0.75, 0.9, 0.9), 0.25), bloom=0.5, vignette=0.2, contrast=8, saturation=1.15)
