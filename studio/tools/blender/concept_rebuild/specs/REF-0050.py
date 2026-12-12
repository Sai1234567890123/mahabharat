"""REF-0050 Agneyastra palm-flame conjuration (reel 9:16, 2D cel VFX): locked side-profile medium close-up of a dark
dusty-brown forearm and upturned palm (Drona / Ashwatthama) in a navy-black void; a stepped cel flame twists up from the
palm in S-curve tongues (lemon core, orange mid, crimson edge) shedding ember specks, casting warm bounce on the hand."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Agneyastra Palm-Flame Conjuration"
CHECKLIST = [
    dict(item="Isolated forearm and upturned open palm", src="shot_scale / start beats", tags=["arm"], min=0.04),
    dict(item="Twisting multi-tongue cel flame from the palm", src="middle beats / vfx", tags=["flame"], min=0.06, where="center"),
    dict(item="Detached floating ember specks", src="vfx_elements", tags=["embers"], min=0.001),
    dict(item="Deep navy-black void backdrop", src="atmosphere / palette", tags=["void"], min=0.4),
    dict(item="Locked side-profile medium close-up", src="camera_angle", cam=dict(lens_min=40)),
    dict(item="Self-lit fire casting warm orange bounce on the dark hand", src="lighting", visual=True),
    dict(item="Stepped cel colours: lemon core, orange mid, crimson-amber edge, bloom", src="palette / blender_tasks", visual=True),
]
TARGET_CELL = (8, 3)
VISUAL = {5: "pass: flame is the only light, warm orange rim on the fingers and wrist, hand stays dark", 6: "partial: stepped cel bands lemon/orange/crimson with ink edges and bloom; tongues read more cream than lemon, single static frame of the loop"}


def build(k):
    import _s2
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.012, 0.03), horizon=(0.01, 0.012, 0.03), strength=0.2)
    void = _s2.grad_card(k, "void", (0, 1.5, 0.1), (3.0, 4.0), (0.012, 0.01, 0.008), (0.025, 0.04, 0.11), strength=1.0)
    k.tag(void, "void")
    skin = k.mat("arm_skin", (0.2, 0.13, 0.1), 0.6)
    P = [_s2.beam(k, "forearm", (-0.55, 0, -0.62), (-0.08, 0, -0.2), 0.055, 0.042, skin),
         k.sphere("wrist", 0.045, (-0.08, 0, -0.2), skin, seg=12),
         k.box("palm", (0.1, 0.03, 0.09), (-0.02, 0, -0.15), skin, rot=(0, -35, 0))]
    for i, a in enumerate((-30, -10, 10, 28)):
        f = _s2.beam(k, f"finger{i}", (0.01 + i * 0.008, -0.02 + i * 0.013, -0.12), (0.06 + i * 0.012, -0.03 + i * 0.016,
                     -0.06 - abs(a) * 0.0005), 0.011, 0.008, skin)
        P.append(f)
    P.append(_s2.beam(k, "thumb", (-0.05, -0.03, -0.17), (-0.01, -0.06, -0.1), 0.012, 0.009, skin))
    for o in P:
        o.visible_shadow = True
    _s2.tag_all(k, P, "arm")
    F = []
    base = Vector((0.01, 0.0, -0.11))
    for j, (hgt, amp, ph, w) in enumerate(((0.55, 0.09, 0.0, 0.2), (0.42, 0.07, 2.0, 0.13), (0.34, 0.06, 4.0, 0.1),
                                           (0.26, 0.05, 1.0, 0.09))):
        pts = _s2.s_curve(base + Vector((0.02 * j - 0.03, -0.01 * j, 0)), hgt, amp, turns=1.1, n=22, phase=ph, lean=(0.05, 0))
        F += _s2.flame_ribbon(k, pts, w, layers=((1.0, 0.95, 0.4, 2.2, 0.35), (1.0, 0.5, 0.05, 1.4, 0.7),
                                                  (0.7, 0.08, 0.02, 1.0, 1.0)), name=f"tongue{j}")
    core = (k.sphere("flame_core", 0.05, tuple(base + Vector((0, 0, 0.08))), k.glow_falloff("core_m", (1.0, 0.85, 0.4), 2.0, 1.5)))  # see-through: untagged (mixed tags lose solid parts)
    _s2.tag_all(k, F, "flame")
    em = k.motes((0.02, 0, 0.3), (0.2, 0.05, 0.25), n=40, r=(0.004, 0.009), color=(1.0, 0.55, 0.1), strength=4, seed=3,
                 name="embers")
    k.tag(em, "embers")
    k.light("POINT", (0.02, -0.06, 0.0), color=(1.0, 0.55, 0.15), energy=0.6, size=0.05)
    k.light("AREA", (-0.6, -0.6, 0.6), color=(0.35, 0.4, 0.7), energy=0.3, size=0.5, target=(-0.2, 0, -0.3))
    k.camera((0.0, -1.7, 0.0), (0.0, 0, 0.0), lens=50)
    k.post(bloom=0.5, bloom_threshold=0.9, posterize=10, ink=0.6, vignette=0.2)
