"""REF-0068 Vajrastra lightning blitz: Arjuna crouches low in a dark wooden palace corridor as branching cyan lightning
floods the hall; warm torch-lit floorboards below (start/middle beats). The reel is a phone recording of a TV in a dark
room (brown wall above, warm lamp glow below); TARGET_CELL (3, 5) is the full-screen cyan lightning storm."""
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arjuna's Vajrastra Lightning Floods the Wooden Hall"
TARGET_CELL = (3, 5)
CHECKLIST = [
    dict(item="Hero crouched for the blitz, sword drawn", src="start_beats", tags=["arjuna"], min=0.02),
    dict(item="Jagged branching cyan lightning arcs across the frame", src="vfx_elements / middle_beats", tags=["lightning"], min=0.03),
    dict(item="Dark wooden corridor / dojo interior", src="start_beats / palette", tags=["hall"], min=0.25),
    dict(item="Impact dust plumes", src="vfx_elements", tags=["dust"], min=0.005),
    dict(item="Golden spark accents (dragon fire hint)", src="end_beats / palette", tags=["sparks"], min=0.001),
    dict(item="Extreme low-angle with Dutch tilt", src="camera_angle", cam=dict(z_max=0.8, pitch_min=0)),
    dict(item="Pitch-dark wood strobed by blinding cyan, warm gold accents, anime look", src="lighting / palette", visual=True),
]
VISUAL = {6: "pass: pitch-dark wooden hall strobed by cyan bolts, warm gold sparks and floor bounce, posterized anime look"}


def build(k):
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=-0.3)
    cam = Vector((0.4, -4.0, 0.45))
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.02, 0.01, 0.0), strength=0.1)
    wood = k.mat_noise("dark_wood", (0.06, 0.03, 0.015), (0.14, 0.07, 0.03), scale=6, rough=0.5)
    floor = k.mat_noise("floor_wood", (0.25, 0.13, 0.05), (0.4, 0.22, 0.09), scale=10, rough=0.35)
    H = [k.box("floor", (8, 40, 0.2), (0, 10, -0.1), floor), k.box("wallL", (0.3, 40, 6), (-3.5, 10, 3), wood),
         k.box("wallR", (0.3, 40, 6), (3.5, 10, 3), wood), k.box("ceiling", (8, 40, 0.3), (0, 10, 5.5), wood)]
    for i in range(8):
        y = -2 + i * 4
        H.append(k.box(f"postL{i}", (0.35, 0.35, 5.5), (-3.2, y, 2.75), wood))
        H.append(k.box(f"postR{i}", (0.35, 0.35, 5.5), (3.2, y, 2.75), wood))
        H.append(k.box(f"beam{i}", (7, 0.35, 0.35), (0, y, 5.2), wood))
    _s5.tag_all(k, H, "hall")
    h = k.hero("arjuna", (0, 0, 0), face=-15, pose_name="sword_draw")
    k.tag(h.rig, "arjuna")
    cy = k.emission("bolt", (0.35, 0.85, 1.0), 10)
    core = k.emission("bolt_core", (0.9, 0.97, 1.0), 14)
    L = []
    rnd = random.Random(4)
    for i in range(14):
        p0 = Vector((rnd.uniform(-3, 3), rnd.uniform(4, 16), rnd.uniform(2.5, 5)))
        p1 = Vector((rnd.uniform(-3, 3), rnd.uniform(2, 10), rnd.uniform(1.8, 4.5)))
        L.append(_s5.jagged_bolt(k, p0, p1, n=12, jag=0.5, m=cy if i % 3 else core, seed=i, w=rnd.uniform(0.05, 0.09),
                                 name=f"bolt{i}"))
        mid = p0.lerp(p1, 0.5)
        L.append(_s5.jagged_bolt(k, mid, mid + Vector((rnd.uniform(-2, 2), rnd.uniform(-1, 1), rnd.uniform(-1.5, 1.5))), n=6,
                                 jag=0.3, m=cy, seed=100 + i, w=0.03, name=f"branch{i}"))
    for i in range(4):
        L.append(_s5.jagged_bolt(k, (rnd.choice((-0.5, 0.5)), 0.3, 1.0), (rnd.choice((-2.5, 2.5)), rnd.uniform(0, 3), rnd.uniform(0, 2.5)), n=8, jag=0.25,
                                 m=core, seed=50 + i, w=0.03, name=f"aura{i}"))
    for o in L:
        o.visible_shadow = False
    _s5.tag_all(k, L, "lightning")
    _s5.tag_all(k, k.dust_kick((0, 2.5, 0.15), (2.5, 1.0, 0.15), n=10, color=(0.3, 0.33, 0.4), density=0.8, seed=2), "dust")
    k.tag(k.motes((0, 0, 1), (2.5, 2, 1.5), n=120, r=(0.01, 0.03), color=(1.0, 0.7, 0.15), strength=20, seed=3, name="sparks"), "sparks")
    k.light("POINT", (0, 3, 2), color=(0.3, 0.8, 1.0), energy=500, size=0.5)
    k.light("POINT", (1.5, -1.5, 0.6), color=(1.0, 0.6, 0.25), energy=300, size=0.3)
    k.camera(tuple(cam), (0, 4, 1.6), lens=24, roll=-10)
    k.post(bloom=0.9, bloom_threshold=0.9, posterize=9, ink=0.8, vignette=0.35, saturation=1.15, contrast=12)
