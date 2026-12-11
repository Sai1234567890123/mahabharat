"""REF-0364 Heroic backlit reveal in monochrome ink: Karna, low angle, long hair streaming, an intense white radial
burst behind his shoulder against a stormy charcoal sky, ash embers drifting; a broken chariot wheel at his side
(the final wheel-defense beat). Pure black / charcoal / white."""
import math
TITLE = "Karna's backlit reveal: ink-monochrome radial burst and storm"
CHECKLIST = [
    dict(item="Karna as a full-chested heroic figure filling the frame", src="shot_scale / mahabharata_application", tags=["karna"], min=0.18, where="center"),
    dict(item="Intense white radial light burst behind the hero", src="vfx_elements / lighting", tags=["burst"], min=0.03),
    dict(item="Stormy swirling charcoal sky behind", src="atmosphere", tags=["storm"], min=0.15),
    dict(item="Floating white ash embers", src="vfx_elements", tags=["ash"], min=0.001),
    dict(item="Broken chariot wheel beside him (wheel-defense beat)", src="mahabharata_application / blender_tasks", tags=["wheel"], min=0.01),
    dict(item="Dramatic low-angle hero stance", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Stark chiaroscuro: white rim and backlight, deep ink shadows", src="lighting", visual=True),
    dict(item="Pure monochrome black / charcoal / white with ink-comic texture", src="palette / art_style", visual=True),
]
TARGET_CELL = (7, 6)
VISUAL = {6: "partial: hard white backlight, dark ink-shadowed figure and black ground read (low angle); the soft glow plane behind him shows hard rectangular edges instead of a radial burst",
          7: "pass: pure greyscale with ink lines and grain; storm strokes read as grey brush arcs; Karna under-fills the frame vs the tight reel close-up"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(364)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.02, 0.02), horizon=(0.12, 0.12, 0.12), ground=(0.02, 0.02, 0.02), strength=0.6)
    k.ground(c1=(0.02, 0.02, 0.02), c2=(0.05, 0.05, 0.05), scale=0.4)
    h = k.hero("karna", (0, 0, 0), face=-15, pose_name="braced", scale=1.0)
    k.tag(h.rig, "karna")
    head = A.bone_world(h, "head")
    cam = Vector((0.15, -1.9, 0.55))
    # radial white burst behind his right shoulder (as seen) + charcoal storm streaks swirling around it
    bc = head + Vector((-0.35, 1.2, -0.3))
    k.tag(A.facing_plane(k, "burst_glow", 1.8, 1.8, tuple(bc + Vector((0, 0.3, 0))), tuple(cam),
                         k.glow_falloff("burst_soft", (1, 1, 1), 3.0, 1.6)), "burst")
    storm = A.facing_plane(k, "storm", 16, 16, (0, 7.0, 2.5), tuple(cam),
                           A.gradient_emit("storm_m", (0.03, 0.03, 0.03), (0.3, 0.3, 0.3), 1.0, axis="Z", lo=-8, hi=8, noise=6.0, noise_scale=2.5))
    k.tag(storm, "storm")
    # swirling cloud arcs (ink brush strokes) around the burst
    grey = k.emission("stroke_m", (0.55, 0.55, 0.55), 1.2)
    for i in range(9):
        r = 1.6 + i * 0.35; a0 = rnd.uniform(60, 140); a1 = a0 + rnd.uniform(70, 130)
        pts = [tuple(bc + Vector((math.cos(math.radians(a0 + (a1 - a0) * t / 16)) * r, 0.6 + i * 0.1,
                                  math.sin(math.radians(a0 + (a1 - a0) * t / 16)) * r))) for t in range(17)]
        s = k.ribbon(f"stroke{i}", pts, [0.05 + 0.18 * math.sin(math.pi * t / 16) for t in range(17)], grey, up=(0, 1, 0))
        k.tag(s, "storm")
    # broken chariot wheel leaning at his side
    wm = k.mat("wheel_ink", (0.08, 0.08, 0.08), 0.6)
    w = k.wheel((0.75, 0.3, 0.75), r=0.8, spokes=10, m=wm, rim_m=wm, face=70)
    for o in (w if isinstance(w, (list, tuple)) else [w]):
        o.rotation_euler.y += math.radians(-12)
        k.tag(o, "wheel")
    # ash embers
    k.tag(k.motes(tuple(head + Vector((0, 0.3, -0.3))), (1.6, 1.0, 1.4), n=160, r=(0.006, 0.018), color=(1, 1, 1), strength=10, seed=4), "ash")
    # light: hard white backlight/rim from the burst, faint cool fill so the chest shows charcoal detail
    k.light("AREA", tuple(bc + Vector((0, 0.5, 0))), (1, 1, 1), 900, 1.0, target=tuple(head))
    k.light("SPOT", tuple(head + Vector((1.2, 1.4, 0.6))), (1, 1, 1), 500, 0.3, target=tuple(head), spot=35)
    k.light("AREA", tuple(head + Vector((-0.8, -2.5, -0.6))), (1, 1, 1), 8, 2.0, target=tuple(head))
    k.camera(tuple(cam), tuple(head + Vector((0, 0, -0.3))), lens=28)
    k.post(bloom=0.9, bloom_threshold=0.9, kuwahara=4, ink=1.0, ink_color=(0.0, 0.0, 0.0), saturation=0.0, contrast=18, vignette=0.45, grain=0.04)
