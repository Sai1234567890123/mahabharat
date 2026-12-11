"""CON-0179 FX insert impact frame: Karna's shocked face in tight close-up, sliced across the foreground by a jagged
horizontal streak of crackling Indrastra lightning that carries Arjuna's supersonic arrow. Gold-white core, cyan arcs,
obsidian slash trail, dark Kurukshetra dusk behind. 2D anime / cel sakuga look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "FX: Lightning Arrow Impact Frame"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Opponent's shocked face in tight close-up (Karna)", src="description / animation", tags=["karna"], min=0.08),
    dict(item="Jagged horizontal lightning blade-streak slicing across the foreground", src="description / vfx", tags=["lightning"], min=0.03),
    dict(item="Arrow riding the streak (bow_arrow_vfx)", src="assets", tags=["arrow"], min=0.002),
    dict(item="Motion-blurred speed lines", src="vfx / style", tags=["speedlines"], min=0.004),
    dict(item="Tight close-up with a Dutch snap", src="camera", cam=dict(lens_min=50)),
    dict(item="Gold-white core and electric cyan arcs lighting a dark environment, rim-glow on jaw and collar", src="lighting / palette",
         visual=True),
    dict(item="Split-second thunderclap freeze frame: ink-jagged edges + volumetric glow, cel look", src="vfx / style", visual=True),
]
VISUAL = {5: "partial: gold-white streak with cyan arcs and an amber under-glow on jaw/collar against a near-black ground, cyan rim on the far cheek; the warm light still blows the near shoulder armour out to cream", 6: "partial: cel posterize + ink edges + white speed lines give a freeze-frame read, but the face is cropped at the brow by the Dutch tilt and the bolt reads more as a white zigzag than a sumi-e ink slash"}


def build(k):
    from mathutils import Vector
    import _agent5 as F
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.01, 0.02), horizon=(0.05, 0.03, 0.05), ground=(0.01, 0.01, 0.01), strength=0.5)
    k.ground(c1=(0.03, 0.025, 0.02), c2=(0.06, 0.045, 0.035), scale=1.0)
    # Karna, face toward camera, recoiling (head back a touch)
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="stand")
    h.turn("head", "X", -10)
    import bpy
    h.key_all(bpy.context.scene.frame_current)
    cam = Vector((0.35, -1.25, 1.62))
    face = Vector((0.0, -0.05, 1.62))
    # lightning streak: in front of the face, horizontal, slightly falling to the right
    rnd = random.Random(3)
    core = k.emission("bolt_core", (1.0, 0.92, 0.6), 14)
    gold = k.glow_falloff("bolt_gold", (1.0, 0.6, 0.1), 2, 1.6)
    cyan = k.emission("bolt_cyan", (0.25, 0.8, 1.0), 6)
    ink = k.mat("slash_ink", (0.01, 0.005, 0.015), 0.9)
    y = -0.32
    L = []
    L.append(F.bolt(k, (-1.4, y, 1.55), (1.4, y, 1.45), 22, 0.03, core, 1, "bolt_main", w=0.022, up=(0, 1, 0)))
    L.append(F.bolt(k, (-1.4, y + 0.02, 1.56), (1.4, y + 0.02, 1.46), 14, 0.03, gold, 2, "bolt_glow", w=0.09, up=(0, 1, 0)))
    for i in range(7):
        x0 = rnd.uniform(-0.9, 0.9)
        z0 = 1.5 - x0 * 0.035
        x1 = x0 + rnd.uniform(-0.2, 0.2)
        z1 = z0 + rnd.choice((-1, 1)) * rnd.uniform(0.06, 0.16)
        L.append(F.bolt(k, (x0, y - 0.01, z0), (x1, y - 0.01, z1), 6, 0.04, cyan, 10 + i, f"bolt_arc{i}", w=0.008))
    for o in L:
        k.tag(o, "lightning")
    sl = F.bolt(k, (-1.4, y + 0.05, 1.42), (1.4, y + 0.05, 1.32), 10, 0.015, ink, 30, "slash_trail", w=0.03)
    k.tag(sl, "lightning")
    # arrow riding the head of the streak
    shaft = k.mat("arrow_shaft", (0.35, 0.22, 0.1), 0.5)
    head = k.mat("arrow_head", (0.9, 0.8, 0.5), 0.2, metal=1.0)
    a = k.arrow((0.15, y - 0.03, 1.52), (0.75, y - 0.03, 1.495), r=0.008, m=shaft, head_m=head)
    k.tag(a, "arrow")
    # speed lines: thin white streaks across the frame, behind and in front
    wm = k.emission("speed_w", (0.9, 0.95, 1.0), 2.5)
    S = []
    for i in range(26):
        z = rnd.uniform(1.15, 2.1)
        yy = rnd.choice((-0.7, -0.3, 0.6, 1.5))
        x0 = rnd.uniform(-1.6, 0.2)
        S.append(k.ribbon(f"speed{i}", [(x0, yy, z), (x0 + rnd.uniform(0.6, 1.6), yy, z - 0.02)], [0.004, 0.0], wm, up=(0, 1, 0)))
    so = k.join(S, "speedlines"); so.visible_shadow = False
    k.tag(so, "speedlines")
    # light: streak casts gold from below-front, cyan rim from behind
    k.light("AREA", (0.0, -0.75, 1.45), color=(1.0, 0.7, 0.25), energy=12, size=1.5, target=tuple(face))
    k.light("SPOT", (-0.8, 0.9, 2.0), color=(0.3, 0.75, 1.0), energy=120, size=0.2, target=tuple(face), spot=30)
    k.light("SPOT", (0.9, 0.7, 1.4), color=(0.3, 0.75, 1.0), energy=80, size=0.2, target=tuple(face), spot=30)
    k.camera(tuple(cam), (0.0, 0.0, 1.55), lens=55, roll=-12)
    k.post(bloom=0.6, bloom_threshold=1.0, posterize=8, ink=1.0, vignette=0.45, saturation=1.2, contrast=10)
