"""CON-0090 Anamorphic Flare Hand-Charge Beat (Kurukshetra, Karna_Vs_Arjuna). REF-0030 look: tight close-up on
Arjuna's bow hand at full draw, a thin horizontal + vertical anamorphic streak flare igniting from the Gandiva grip the
frame before release; golden aura licks round the fist, crimson-black arena melts into bokeh behind."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Anamorphic Flare Hand-Charge Beat"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bow hand gripping the bow at full draw, close up", src="description / camera", tags=["arjuna", "bow"], min=0.02),
    dict(item="Thin horizontal + vertical anamorphic streak flare from the grip", src="description / lighting", tags=["flare"], min=0.004),
    dict(item="Nocked arrow shaft along the bow", src="description", tags=["arrow"], min=0.002),
    dict(item="Golden aura flames and rising embers round the hand", src="vfx_elements", tags=["aura"], min=0.005),
    dict(item="Dark crimson arena out of focus behind", src="palette / atmosphere", tags=["arena"], min=0.1),
    dict(item="Tight hand/weapon CU with shallow focus", src="camera", cam=dict(lens_min=70, dof=True)),
    dict(item="Dark crimson-black lit by gold + cyan flare (directional glare)", src="lighting / palette", visual=True),
    dict(item="Charged, the-frame-before-release tension", src="animation", visual=True),
]
VISUAL = {6: "partial: gold + cyan anamorphic streak and embers on dark crimson-teal read", 7: "fail: the bow itself never renders in frame (bow covers 0 %), so the hand reads as an arm in a flare, not a grip at full draw"}


def build(k):
    import bpy
    import random
    import moves
    from bows import Bow
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.0, 0.006), horizon=(0.1, 0.008, 0.015), ground=(0.02, 0.0, 0.0), strength=1.0)
    # arena behind: crimson pillars + tiers, lit warm from torches (bokeh)
    crim = k.mat("arena_wall", (0.2, 0.015, 0.025), rough=0.8)
    P = []
    for i in range(18):
        a = math.radians(-80 + i * 160 / 17)
        P.append(k.cyl(f"col{i}", 0.8, 14, (math.sin(a) * 22, math.cos(a) * 22, 7), crim, seg=10))
    P.append(k.cyl("tiers", 26, 4, (0, 0, -0.5), crim, seg=64))
    arena = k.join(P, "arena")
    k.tag(arena, "arena")
    k.ground(size=200, c1=(0.08, 0.01, 0.01), c2=(0.12, 0.02, 0.015), scale=0.3, bump=0.0)
    tm = k.emission("torch", (1.0, 0.45, 0.12), 30)
    rnd = random.Random(3)
    for i in range(14):
        a = math.radians(rnd.uniform(-70, 70))
        k.tag(k.sphere(f"torch{i}", 0.25, (math.sin(a) * 20, math.cos(a) * 20 + rnd.uniform(-1, 1), rnd.uniform(2, 9)), tm, seg=8), "arena")
    # Arjuna at full draw, arrow pointing to his left (+X)
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="bow_full_draw")
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    k.tag(bow.obj, "bow")
    bpy.context.view_layer.update()
    grip = bow.grip_world()
    sp = moves.bow_string_point(h)
    d = (grip - sp).normalized()
    shaft = k.mat("shaft", (0.45, 0.3, 0.15), rough=0.5)
    head = k.mat("arrowhead", (1.0, 0.8, 0.4), rough=0.2, metal=1.0, emit=(1.0, 0.7, 0.2), emit_strength=4)
    k.tag(k.arrow(tuple(sp), tuple(grip + d * 0.35), r=0.006, m=shaft, head_m=head), "arrow")
    # anamorphic flare at the grip: long thin horizontal streak, shorter vertical, starburst core
    cam = grip + Vector((-0.5, -2.0, 0.12))
    fc = grip + d * 0.02 + Vector((0, -0.06, 0.02))
    to_cam = (cam - fc).normalized()
    right = to_cam.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(to_cam).normalized()
    hot = k.glow_falloff("flare_core", (1.0, 0.95, 0.85), 14, 0.7)
    cyan = k.glow_falloff("flare_cyan", (0.3, 0.85, 1.0), 8, 1.2)
    gold = k.glow_falloff("flare_gold", (1.0, 0.7, 0.2), 8, 1.2)
    F = [k.ribbon("streak_h", [fc - right * 3.0, fc, fc + right * 3.0], [0.0, 0.007, 0.0], cyan, up=tuple(to_cam)),
         k.ribbon("streak_h2", [fc - right * 1.0, fc, fc + right * 1.0], [0.0, 0.004, 0.0], hot, up=tuple(to_cam)),
         k.ribbon("streak_v", [fc - up * 0.35, fc, fc + up * 0.35], [0.0, 0.004, 0.0], gold, up=tuple(to_cam)),
         k.sphere("flare_dot", 0.012, tuple(fc), k.emission("flare_dot_m", (1, 1, 0.95), 60), seg=12)]
    for i in range(8):
        a = math.pi * i / 4 + 0.2
        dd = right * math.cos(a) + up * math.sin(a)
        F.append(k.ribbon(f"star{i}", [fc, fc + dd * (0.05 if i % 2 else 0.09)], [0.003, 0.0], gold, up=tuple(to_cam)))
    for o in F:
        o.visible_shadow = False
        k.tag(o, "flare")
    # golden aura licks + rising embers round the fist
    for i in range(5):
        a = 2 * math.pi * i / 5
        base = grip + Vector((math.cos(a) * 0.07, math.sin(a) * 0.07, -0.04))
        pts = [base + Vector((0.02 * math.sin(t * 1.7 + i), 0.0, 0.07 * t)) for t in range(6)]
        for o in A.flame_ribbon(pts, 0.05, name=f"aura{i}", up=tuple(to_cam)):
            k.tag(o, "aura")
    k.tag(A.embers(tuple(grip + Vector((0, 0, 0.2))), (0.35, 0.25, 0.3), n=50, color=(1.0, 0.6, 0.15), strength=25, seed=2, streak=0.05,
                   dirn=(0.1, 0, 1), name="aura_embers"), "aura")
    # light: warm gold key from the flare, cyan kicker, crimson rim
    k.light("POINT", tuple(fc + Vector((0, -0.15, 0.05))), color=(1.0, 0.7, 0.3), energy=25, size=0.05)
    k.light("AREA", tuple(grip + Vector((-1.2, -1.0, 0.8))), color=(0.3, 0.8, 1.0), energy=60, size=1.0, target=tuple(grip))
    k.light("AREA", tuple(grip + Vector((0.5, 2.0, 1.0))), color=(1.0, 0.1, 0.08), energy=150, size=1.5, target=tuple(grip))
    k.camera(tuple(cam), tuple(grip + Vector((-0.12, 0, 0.0))), lens=85, dof_target=tuple(grip), fstop=2.8)
    k.post(bloom=0.7, bloom_threshold=1.0, contrast=10, saturation=1.2, vignette=0.4)
