"""REF-0216 Brahmashira slices a fortress wall: low belly 3/4 view (9:16) of a clay-grey stone rampart and gate tower
being cut along one diagonal plane. A cyan-white plasma seam glows along the slice, the upper wedge has slid along it
and is breaking into blocky rigid-body chunks that stream away in a directional debris wake, the astra's bolt exiting
past the far end. Deep black star sky, flat grey clay shading, the only colour is the cyan-white seam light plus a few
orange embers at the cut. Kept the screencast's clay look, dropped all UI and the spaceship."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Brahmashira Slices the Fortress Wall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Fortress wall and gate tower being fractured", src="mahabharata_application / blender_tasks", tags=["wall"],
         min=0.15),
    dict(item="Emissive cyan-white fracture seam along one planar slice", src="vfx_elements / lighting", tags=["seam"],
         min=0.006),
    dict(item="Rigid-body chunks and a directional debris wake", src="vfx_elements / end_beats", tags=["debris"], min=0.02),
    dict(item="Divine weapon bolt cutting along the slice axis", src="mahabharata_application", tags=["astra"], min=0.003),
    dict(item="Low belly 3/4 view of the structure", src="camera_angle", cam=dict(pitch_min=3, z_max=3.0)),
    dict(item="Flat clay-grey shading with a self-illuminated cyan-white plasma rim", src="lighting", visual=True),
    dict(item="Charcoal, neutral grey, deep black, cyan-white flare, orange accents", src="palette", visual=True),
]
VISUAL = {
    5: "pass: matte clay-grey blocks under one soft key, the diagonal cyan-white seam self-lit and spilling onto the cut faces",
    6: "partial: charcoal ground, grey clay, black sky and cyan-white flare match; orange is only a few small embers along the cut and the stars barely show",
}
# no hull / spaceship and no UI: the fracture is moved onto a Hastinapura-style rampart; the gate tower is a plain clay cylinder


def build(k):
    import bpy
    from mathutils import Vector, Matrix
    import _agent3 as A3
    rnd = random.Random(216)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.005, 0.01), horizon=(0.03, 0.035, 0.05), ground=(0.02, 0.02, 0.025), strength=1.0,
                stars=0.6)
    clay = k.mat("clay", (0.42, 0.42, 0.43), 0.75)
    clay_d = k.mat("clay_dark", (0.2, 0.2, 0.21), 0.8)
    ang = math.radians(22)
    tdir = Vector((math.cos(ang), 0, math.sin(ang)))       # slice line rising to the right
    ndir = Vector((-math.sin(ang), 0, math.cos(ang)))      # slice plane normal (upper side)
    P0 = Vector((-2.0, 0, 3.2))
    wall, upper, debris = [], [], []
    bw, bh, th = 1.2, 0.7, 3.0
    for ix in range(17):
        for iz in range(15):
            x = -10 + ix * bw + (bw / 2 if iz % 2 else 0)
            z = 0.35 + iz * bh
            if x > 9:
                continue
            c = Vector((x, 0, z))
            d = (c - P0).dot(ndir)
            m = clay if rnd.random() > 0.15 else clay_d
            if abs(d) < 0.55 and rnd.random() < 0.7:
                # shattered at the seam: fly out toward camera and along the cut
                p = c + tdir * rnd.uniform(2, 14) + Vector((0, rnd.uniform(-9, -1), rnd.uniform(0, 3))) + ndir * rnd.uniform(0.5, 3)
                s = rnd.uniform(0.35, 0.9)
                debris.append(k.box(f"chunk{ix}_{iz}", (s * 1.4, s, s * 0.8), tuple(p), m,
                                    rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90))))
                continue
            if d > 0:
                # upper wedge: slid along the plane and lifted, slight tumble growing with distance
                f = 1.8 + 0.12 * (x + 10)
                p = c + tdir * f + ndir * (1.4 + 0.06 * (x + 10)) + Vector((0, -0.1 * (x + 10), 0))
                upper.append(k.box(f"u{ix}_{iz}", (bw * 0.97, th, bh * 0.95), tuple(p), m,
                                   rot=(rnd.uniform(-3, 3), -math.degrees(ang) * 0.15 + rnd.uniform(-4, 4), rnd.uniform(-3, 3))))
            else:
                wall.append(k.box(f"w{ix}_{iz}", (bw * 0.97, th, bh * 0.95), tuple(c), m))
    # crenellations on the upper wedge and gate tower at the left end
    for i in range(8):
        x = -9.5 + i * 2.5
        z = 0.35 + 15 * bh
        c = Vector((x, 0, z))
        upper.append(k.box(f"cren{i}", (1.2, th, 0.9), tuple(c + tdir * (1.8 + 0.12 * (x + 10)) + ndir * (1.8 + 0.06 * (x + 10))), clay))
    tw = k.cyl("tower", 3.2, 16, (-12.5, 0.5, 0), clay, seg=20)
    tw2 = k.cyl("tower_cap", 3.6, 1.2, (-12.5, 0.5, 16), clay_d, seg=20)
    k.tag([k.join(wall, "wall_low"), k.join(upper, "wall_upper"), tw, tw2], "wall")
    # foundation plinth + ground
    k.tag(k.box("plinth", (26, 5, 0.5), (-1, 0, 0.0), clay_d), "wall")
    gm = k.mat_noise("ground", (0.015, 0.015, 0.018), (0.04, 0.04, 0.045), scale=0.5, rough=0.95, bump=0.3)
    k.tag(k.plane("ground", 300, 300, (0, 0, -0.26), gm), "ground")
    # debris wake streaming along the cut beyond the right end
    for i in range(110):
        u = rnd.uniform(0, 1)
        p = P0 + tdir * (9 + u * 22) + Vector((0, rnd.uniform(-6, 2), rnd.uniform(-2, 3) + u * 2))
        s = rnd.uniform(0.2, 0.8) * (1.3 - u)
        debris.append(k.box(f"wake{i}", (s, s, s), tuple(p), clay if i % 3 else clay_d,
                            rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90))))
    for i in range(45):
        s = rnd.uniform(0.3, 0.9)
        debris.append(k.box(f"rubble{i}", (s * 1.3, s, s * 0.7), (rnd.uniform(-10, 12), rnd.uniform(-9, -2.6), s * 0.3), clay_d if i % 2 else clay,
                            rot=(rnd.uniform(-20, 20), rnd.uniform(-20, 20), rnd.uniform(0, 90))))
    k.tag(k.join(debris, "debris"), "debris")
    # the seam: thin cyan-white plasma slab along the plane, wider soft glow around it
    seam_m = k.emission("seam", (0.55, 0.97, 1.0), 6.0)
    L = 24
    mid = P0 + tdir * 2 + ndir * 0.35
    s1 = k.box("seam_core", (L, th + 0.3, 0.3), tuple(mid), seam_m, rot=(0, -math.degrees(ang), 0))
    k.tag(s1, "seam")
    glow = k.glow_falloff("seam_glow", (0.45, 0.95, 1.0), 1.4, 1.6)
    s2 = k.box("seam_glow", (L, th + 1.4, 1.2), tuple(mid), glow, rot=(0, -math.degrees(ang), 0))
    k.tag(s2, "seam")
    # Brahmashira bolt exiting past the far end along the slice axis, plus motion streaks
    bolt_m = k.emission("bolt", (0.85, 1.0, 1.0), 8.0)
    cam = Vector((-9.0, -24.0, 1.3))
    b0 = P0 + tdir * 24 + ndir * 0.4
    B = [A3.streak(k, "astra", [P0 + tdir * 10, P0 + tdir * 17, b0], [0.1, 0.7, 1.3], bolt_m, tuple(cam)),
         k.sphere("astra_head", 1.1, tuple(b0), bolt_m, seg=16, scale=(2.0, 0.7, 0.7))]
    B[1].rotation_euler = (0, -ang, 0)
    for i in range(8):
        off = Vector((0, rnd.uniform(-3, 1), rnd.uniform(-1.5, 1.5)))
        B.append(A3.streak(k, f"wake_line{i}", [P0 + tdir * rnd.uniform(9, 14) + off, P0 + tdir * rnd.uniform(20, 28) + off],
                           [0.04, 0.12], k.emission(f"wl{i}", (0.6, 0.95, 1.0), 3.0), tuple(cam)))
    k.tag(B, "astra")
    # orange embers along the cut
    em = k.emission("ember", (1.0, 0.45, 0.1), 6.0)
    E = [k.sphere(f"ember{i}", rnd.uniform(0.04, 0.1), tuple(P0 + tdir * rnd.uniform(-9, 14) +
                                                                  Vector((0, rnd.uniform(-4, -1.6), rnd.uniform(-1, 2)))), em, seg=6)
         for i in range(60)]
    k.tag(k.join(E, "embers"), "embers")
    # lights: flat soft clay key, cyan seam spill
    k.light("AREA", (-20, -24, 18), color=(0.85, 0.88, 0.92), energy=9000, size=20, target=(0, 0, 4))
    for i in range(5):
        p = P0 + tdir * (-9 + i * 5) + Vector((0, -2.5, 0.6))
        k.light("POINT", tuple(p), color=(0.5, 0.95, 1.0), energy=1500, size=0.5)
    k.light("POINT", tuple(b0 + Vector((0, -2, 0))), color=(0.6, 1.0, 1.0), energy=6000, size=1.0)
    k.camera(tuple(cam), (2.0, 0.0, 6.0), lens=18)
    k.post(bloom=0.5, bloom_threshold=1.0, saturation=1.0, contrast=8, vignette=0.3)
