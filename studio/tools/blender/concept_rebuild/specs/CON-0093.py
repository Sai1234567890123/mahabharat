"""CON-0093 Monochromatic Crimson Eye-Glow Loom (Kurukshetra, ChariotDuel). Low 85 mm close-up: the rival's torso sunk in
dense crimson haze so only his dark contours and two white-gold eyes break through."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Monochromatic Crimson Eye-Glow Loom"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Villain torso and head as dark contours looming in the frame", src="description / assets", tags=["villain"], min=0.12),
    dict(item="Bright white-gold glowing eyes breaking through", src="description / lighting", tags=["eyes"], min=0.0004),
    dict(item="Dense monochromatic crimson haze around and behind him", src="lighting / assets", tags=["haze"], min=0.2),
    dict(item="Glowing embers drifting through the haze", src="atmosphere", tags=["embers"], min=0.001),
    dict(item="Low 85 mm close-up looking up", src="camera", cam=dict(lens_min=75, z_max=1.5, pitch_min=2)),
    dict(item="Monochrome crimson with pitch-black contours and white-gold eye cores only", src="lighting / palette", visual=True),
    dict(item="Looming dread: the eyes are the only thing that cuts through", src="story_purpose / vfx", visual=True),
]
VISUAL = {5: "pass: flat crimson field, near-black contoured torso, only the two white-gold eyes and embers break it (some speckle grain in the haze at 8 samples)", 6: "pass: low looming figure, eyes are the focal point; embers read as streaks rather than soft drifting specks"}


def build(k):
    import random
    import bpy
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.005, 0.005), horizon=(0.45, 0.03, 0.02), ground=(0.08, 0.0, 0.0), strength=1.0)
    k.ground(size=200, c1=(0.05, 0.005, 0.004), c2=(0.1, 0.01, 0.006), scale=0.4, bump=0.0)
    # the looming rival: dark, near-black red body
    dark = k.mat("contour_dark", (0.03, 0.004, 0.004), rough=0.6)
    h = k.hero("karna", (0, 0, 0), face=8, pose_name="braced", scale=1.0, silhouette=dark, tag_name="villain")
    bpy.context.view_layer.update()
    hd = h.rig.matrix_world @ h.pb["head"].matrix
    top = h.rig.matrix_world @ h.pb["head"].tail
    base = hd.translation
    upv = (top - base).normalized()
    fwd = (hd.to_3x3() @ Vector((0, -1, 0))).normalized() if False else Vector((math.sin(math.radians(8)), -math.cos(math.radians(8)), 0))
    side = fwd.cross(Vector((0, 0, 1))).normalized()
    hl = (top - base).length
    eye_c = base + upv * hl * 0.42 + fwd * 0.095
    em = k.emission("eyes_m", (1.0, 0.9, 0.6), 60)
    for s in (-1, 1):
        e = k.sphere(f"eye{s}", 0.014, tuple(eye_c + side * 0.033 * s), em, seg=10, scale=(1.6, 0.6, 0.7))
        k.tag(e, "eyes")
        g = k.halo(tuple(eye_c + side * 0.033 * s + fwd * 0.01), 0.022, color=(1.0, 0.8, 0.45), strength=10,
                   face_to=(0.1, -5, 0.9), rings=0, rays=4, name=f"eyeglow{s}")
        k.tag(g, "eyes")
    k.light("POINT", tuple(eye_c + fwd * 0.08), color=(1.0, 0.75, 0.4), energy=1.5, size=0.02)
    # crimson haze: stacked translucent cards behind and around him, glowing red back-volume
    for i in range(6):
        k.tag(A.haze_card(f"haze{i}", (0.3 * (i % 2) - 0.15, 1.2 + i * 1.6, 1.6), (30, 14), color=(1.0, 0.08 + 0.02 * i, 0.04),
                          alpha=0.35, rot=(90, 0, 0), strength=1.2 - 0.12 * i), "haze")
    for i in range(0):
        k.tag(A.haze_card(f"hazeside{i}", (2.2 * (1 if i % 2 else -1), 0.4 + i, 1.2), (3, 6), color=(0.9, 0.06, 0.03), alpha=0.25,
                          rot=(90, 0, 0), strength=0.8), "haze")
    # crimson rim from behind so the contours read as dark edges against the glow
    k.light("SPOT", (1.5, 3.5, 2.6), color=(1.0, 0.1, 0.05), energy=900, size=0.4, target=(0, 0, 1.4), spot=40)
    k.light("SPOT", (-1.6, 3.2, 2.2), color=(1.0, 0.15, 0.05), energy=700, size=0.4, target=(0, 0, 1.4), spot=40)
    k.tag(A.embers((0, -0.5, 1.4), (1.4, 1.5, 0.9), n=120, color=(1.0, 0.5, 0.15), strength=25, seed=2, streak=0.08,
                   dirn=(0.2, 0, 1), name="embers"), "embers")
    k.camera((0.12, -4.2, 0.95), (0, 0, 1.42), lens=85, dof_target=tuple(eye_c), fstop=4.0)
    k.post(mist=(3.0, 8.0, (0.55, 0.03, 0.02), 0.5), bloom=0.9, posterize=9, ink=0.9, tint=(1.0, 0.25, 0.2, 0.35), saturation=1.2,
           contrast=10, vignette=0.4)
