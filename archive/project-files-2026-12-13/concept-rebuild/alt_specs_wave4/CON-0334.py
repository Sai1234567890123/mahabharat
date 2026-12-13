"""CON-0334 Prophetic-vision compositing look (Kurukshetra chariot-duel foreboding): a greybox palace corridor graded
to stark black-and-white chiaroscuro, hard window light raking the floor, Arjuna backlit in the corridor beside a broken
chariot wheel, hand-drawn 2D fire wisps, a horizontal anamorphic lens flare and an ink mantra speech bubble."""
import math
TITLE = "Monochrome vision corridor: Arjuna, broken wheel, 2D fire wisps, flare, mantra bubble"
CHECKLIST = [
    dict(item="Greybox stone corridor receding from eye level", src="description / camera", tags=["corridor"], min=0.35),
    dict(item="Arjuna backlit in the corridor", src="story (chariot duel)", tags=["arjuna"], min=0.01),
    dict(item="Broken chariot wheel leaning on the wall", src="district / story", tags=["wheel"], min=0.008),
    dict(item="2D grease-pencil-style fire wisps", src="vfx", tags=["fire"], min=0.004),
    dict(item="Horizontal anamorphic lens flare streak", src="vfx / lighting", tags=["flare"], min=0.004),
    dict(item="Ink speech/mantra bubble overlay", src="vfx", tags=["bubble"], min=0.01),
    dict(item="Eye-level corridor framing", src="camera", cam=dict(pitch_min=-6, pitch_max=6)),
    dict(item="Stark monochrome high-contrast chiaroscuro, bright directional window rim light", src="lighting / palette", visual=True),
]
TARGET_CELL = (5, 7)
VISUAL = {7: "pass: stark B&W chiaroscuro, hard window light raking the floor, bright doorway and anamorphic streak; fire wisps read as white ribbons more than boil-brush flames"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import bpy
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(334)
    k.render_setup(samples=20, style="3d", exposure=-1.2)
    k.world_sky(zenith=(0.8, 0.8, 0.8), horizon=(1, 1, 1), strength=0.6)
    grey = k.mat_noise("greybox", (0.32, 0.32, 0.32), (0.45, 0.45, 0.45), scale=2, rough=0.8, bump=0.2)
    parts = [k.box("floor", (4, 30, 0.2), (0, 12, -0.1), grey),
             k.box("ceiling", (4, 30, 0.3), (0, 12, 3.6), grey),
             k.box("wall_l", (0.3, 30, 3.6), (-2.1, 12, 1.8), grey),
             k.box("end_wall_l", (1.4, 0.3, 3.6), (-1.3, 27, 1.8), grey),
             k.box("end_wall_r", (1.4, 0.3, 3.6), (1.3, 27, 1.8), grey)]
    # right wall with tall window openings (pillars between) so sun rakes in
    for i in range(10):
        parts.append(k.box(f"wall_r{i}", (0.3, 1.6, 3.6), (2.1, -2 + i * 3.0, 1.8), grey))
    parts.append(k.box("door_beam", (1.2, 0.3, 1.0), (0, 27, 3.1), grey))
    for o in parts:
        k.tag(o, "corridor")
    k.sun(azimuth=70, elevation=28, color=(1, 1, 1), strength=7.0)
    k.light("AREA", (0, 29, 1.5), (1, 1, 1), 2000, 2.0, target=(0, 0, 1.2))
    h = k.hero("arjuna", (0.2, 6.0, 0), face=10, pose_name="stand")
    A.slim(h, 1)
    k.tag(h.rig, "arjuna")
    w = k.wheel((-1.75, 6.5, 1.0), r=0.95, spokes=10, m=k.mat("wheel_m", (0.2, 0.2, 0.2), 0.7), face=90)
    w.rotation_euler = (math.radians(-12), 0, math.radians(90))
    k.tag(w, "wheel")
    # 2D fire wisps: tapered white-hot ribbons licking up beside the hero
    fm = k.emission("wisp_m", (1, 1, 1), 6.0)
    for i in range(7):
        x0 = rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.5); y0 = rnd.uniform(5.0, 7.0)
        hgt = rnd.uniform(0.6, 1.6)
        pts = [Vector((x0 + 0.15 * math.sin(t * 5 + i), y0, hgt * t)) for t in [j / 8 for j in range(9)]]
        k.tag(k.ribbon(f"wisp{i}", pts, [0.18 * (1 - j / 8) + 0.01 for j in range(9)], fm, up=(0, 1, 0)), "fire")
    cam = k.camera((0.3, -1.5, 1.55), (0.0, 12, 1.45), lens=28)
    bpy.context.view_layer.update()

    def cam_plane(nm, w_, h_, cx, cy, m, depth=0.5):
        p = k.plane(nm, w_, h_, (0, 0, 0), m)
        p.parent = cam
        p.location = (cx, cy, -depth)
        return p
    # anamorphic flare: thin bright horizontal streak across the doorway glow
    k.tag(cam_plane("flare", 0.45, 0.003, 0.0, 0.012, k.emission("flare_m", (1, 1, 1), 8.0)), "flare")
    k.tag(cam_plane("flare_soft", 0.3, 0.008, 0.0, 0.012, k.glow_falloff("flare_soft_m", (1, 1, 1), 1.0, 2.0), 0.49), "flare")
    # ink mantra bubble: white disc, black ring, abstract scribble strokes (no text)
    bub = k.disc("bubble", 0.05, (0, 0, 0), k.emission("bubble_m", (1, 1, 1), 1.2))
    bub.parent = cam; bub.location = (-0.17, 0.07, -0.5); bub.scale = (1, 0.7, 1)
    k.tag(bub, "bubble")
    ring = k.torus("bubble_ring", 0.05, 0.002, (0, 0, 0), k.emission("ink_m", (0, 0, 0), 1.0), scale=(1, 0.7, 1))
    ring.parent = cam; ring.location = (-0.17, 0.07, -0.499); ring.rotation_euler = (0, 0, 0)
    k.tag(ring, "bubble")
    ink = k.emission("ink2", (0, 0, 0), 1.0)
    for i in range(4):
        pts = [Vector((-0.2 + 0.015 * i + 0.012 * t, 0.075 + 0.012 * math.sin(t * 2 + i), 0)) for t in range(5)]
        s = k.ribbon(f"scribble{i}", pts, [0.0025] * 5, ink, up=(0, 0, 1))
        s.parent = cam; s.location = (0, 0, -0.498)
        k.tag(s, "bubble")
    k.post(saturation=0.0, contrast=30, bloom=0.5, bloom_threshold=0.9, kuwahara=3, ink=0.8, vignette=0.35, grain=0.03)
