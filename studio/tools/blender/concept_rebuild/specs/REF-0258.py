"""REF-0258 hero-intro promo card: Karna (rig) as a centred three-quarter portrait bust against a black void, the
"shadowed warrior explodes in blue-gold aura" beat. Dual studio rims (electric cyan from the left, crimson-orange flame
from the right), blue lightning aura arcs crackling around him, rising flame embers and golden spark trails, a plain
gold top banner bar (no type) and a dark lower inset band for the narrator layer. Painterly, saturated (9:16)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hero Card: Karna in the Blue-Gold Aura"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Centred heroic portrait bust of the warrior (Karna)", src="shot_scale / camera_angle", tags=["karna"],
         min=0.15, where="center"),
    dict(item="Blue lightning aura bursting around him", src="end_beats / vfx_elements", tags=["aura"], min=0.01),
    dict(item="Rising flame embers and golden spark trails", src="vfx_elements", tags=["embers"], min=0.004),
    dict(item="Bold top banner band of the card layout", src="art_style", tags=["banner"], min=0.02, where="top"),
    dict(item="Frontal / three-quarter bust at eye level", src="camera_angle", cam=dict(lens_min=45, pitch_min=-8, pitch_max=8)),
    dict(item="Extreme dual cyan-vs-orange rim lighting on a dark ground", src="lighting", visual=True),
    dict(item="Deep crimson, electric cyan-blue, radiant gold and flash white", src="palette", visual=True),
]
# no on-screen type: the banner is a plain gold bar (text and logos are out of scope)
VISUAL = {
    5: "pass: hard cyan rim and lightning on the left, crimson-orange flame rim on his right side and crown, near-black ground with a crimson wash behind",
    6: "pass: deep crimson backdrop, electric cyan-blue bolts, gold banner and sparks, white-hot bolt cores; the emerald accent of other cards is not in this beat",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(258)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.01), horizon=(0.01, 0.01, 0.02), ground=(0.0, 0.0, 0.0), strength=1.0)
    h = k.hero("karna", (0, 0, 0), face=-20, pose_name="braced", tag_name="karna")
    bpy.context.view_layer.update()
    head = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    cam = Vector((0.0, -2.0, head.z - 0.1))
    # dark backdrop with a soft crimson glow behind the shoulders
    k.plane("backdrop", 12, 12, (0, 3, 1.5), k.mat("bd", (0.12, 0.03, 0.03), 0.9), rot=(90, 0, 0))
    k.light("SPOT", (0.6, 0.8, head.z + 1.6), color=(1.0, 0.1, 0.04), energy=2500, size=0.5, target=(0, 3, head.z - 0.6), spot=45)
    # blue lightning aura arcs radiating around the silhouette
    bm = k.emission("aura_blue", (0.12, 0.45, 1.0), 5)
    B = []
    for i in range(11):
        a = math.radians(rnd.uniform(-20, 200))
        r0, r1 = rnd.uniform(0.35, 0.5), rnd.uniform(0.9, 1.4)
        c = Vector((0, 0.35, head.z - 0.35))
        p0 = c + Vector((math.cos(a) * r0, 0, math.sin(a) * r0 * 1.2))
        p1 = c + Vector((math.cos(a) * r1, 0.1, math.sin(a) * r1 * 1.2))
        B.append(A4.zigzag_bolt(k, tuple(p0), tuple(p1), bm, n=9, jitter=0.07, w=0.025, seed=i, name=f"aura{i}"))
    for o in B:
        k.tag(o, "aura")
    # rising embers and golden spark trails
    em = k.emission("ember", (1.0, 0.45, 0.1), 10)
    gm = k.emission("gold_spark", (1.0, 0.8, 0.35), 10)
    E = []
    for i in range(70):
        p = Vector((rnd.uniform(-1.0, 1.0), rnd.uniform(-0.6, 0.6), rnd.uniform(head.z - 1.2, head.z + 0.8)))
        E.append(k.sphere(f"ember{i}", rnd.uniform(0.006, 0.015), tuple(p), em, seg=6))
    for i in range(10):
        p = Vector((rnd.uniform(-0.9, 0.9), rnd.uniform(-0.3, 0.3), rnd.uniform(head.z - 1.0, head.z + 0.3)))
        E.append(A3.streak(k, f"trail{i}", [tuple(p), tuple(p + Vector((rnd.uniform(-0.1, 0.1), 0, 0.25))),
                                            tuple(p + Vector((rnd.uniform(-0.2, 0.2), 0, 0.5)))], [0.012, 0.008, 0.0], gm, tuple(cam)))
    k.tag(k.join(E, "embers"), "embers")
    # card layout: gold top banner bar + dark lower inset band, both parented in front of the camera
    gold = k.emission("banner_gold", (0.85, 0.5, 0.1), 0.9)
    k.tag(k.plane("banner", 1.0, 0.08, (0, -1.2, cam.z + 0.255), gold, rot=(90, 0, 0)), "banner")
    k.plane("banner_edge", 1.0, 0.008, (0, -1.21, cam.z + 0.212), k.emission("banner_edge", (1, 0.95, 0.85), 2.0), rot=(90, 0, 0))
    # dual rims: cyan from the left-back, crimson-orange from the right-back, faint frontal fill
    k.light("SPOT", (-1.6, 1.2, head.z + 0.3), color=(0.3, 0.75, 1.0), energy=900, size=0.3, target=tuple(head), spot=40)
    k.light("SPOT", (1.6, 1.2, head.z + 0.1), color=(1.0, 0.35, 0.08), energy=1000, size=0.3, target=tuple(head), spot=40)
    k.light("SPOT", (0.4, -2.5, head.z + 0.4), color=(1.0, 0.85, 0.7), energy=60, size=1.0, target=tuple(head), spot=40)
    k.camera(tuple(cam), (0, 0, head.z - 0.2), lens=50)
    k.post(bloom=0.7, bloom_threshold=1.0, kuwahara=4, vignette=0.35, saturation=1.25, contrast=12)
