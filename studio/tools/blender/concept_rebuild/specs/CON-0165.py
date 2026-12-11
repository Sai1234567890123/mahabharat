"""CON-0165 Staging: Arjuna's blazing golden arrow hurtles diagonally across a misty teal river valley and shatters an
incoming Astra volley. The reel is a split-screen (talking heads between film strips); we stage only the film shot."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Golden Arrow Streak Intercepts an Astra Volley over the Misty River"
TARGET_CELL = (1, 3)   # sheet = film strips between talking-head rows: every 9:16 cell is ~70 % talking head, so all cells score 8-24
CHECKLIST = [
    dict(item="Blazing white-gold projectile streak hurtling diagonally across frame", src="description / animation", tags=["streak"], min=0.01),
    dict(item="Arjuna (archer) on the river rocks loosing the shot", src="story_purpose / hero_focus", tags=["arjuna"], min=0.02),
    dict(item="Impact burst with ember sparks and shockwave haze", src="vfx", tags=["impact", "embers"], min=0.004),
    dict(item="Incoming Astra volley being intercepted", src="story_purpose", tags=["volley"], min=0.001),
    dict(item="Misty teal river, slate rocks and jade mountains", src="style atmosphere / palette", tags=["river", "rocks", "mountains"], min=0.02),
    dict(item="Flying debris and river spray", src="vfx", tags=["debris"], min=0.001),
    dict(item="Canted low tracking angle, medium-wide", src="camera", cam=dict(z_max=2.0, lens_max=35)),
    dict(item="Cool teal-slate ambient pierced by a white-hot orange-gold core", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: white-hot gold streak and impact burst over a teal-slate misty river with slate rocks; mountains read as low-poly cones, sky a little flat grey-teal"}
# notes after preview 3 (not re-previewed): halo shrunk 3.0->1.8 and astra volley moved to the camera side of the impact,
# it was hidden behind the burst (volley 0.000). Arjuna stays small at lower-left (0.004): the side-on track favours the streak.


def build(k):
    import bpy
    import moves
    from bows import Bow
    from mathutils import Vector
    rnd = random.Random(7)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.12, 0.15), horizon=(0.22, 0.32, 0.34), ground=(0.1, 0.15, 0.16), strength=1.0)
    k.sun(30, 35, color=(0.75, 0.85, 0.9), strength=1.2)
    river = k.plane("river", 400, 400, (0, 0, 0),
                    k.mat_noise("river_m", (0.05, 0.13, 0.14), (0.35, 0.5, 0.5), scale=0.6, rough=0.15, bump=0.6))
    k.tag(river, "river")
    slate = k.mat_noise("slate", (0.06, 0.07, 0.08), (0.25, 0.28, 0.3), scale=3, rough=0.8, bump=0.8)
    rocks = []
    for i, (p, r) in enumerate([((-2.6, -3.2, -0.3), 1.4), ((-0.8, -2.0, -0.5), 1.0), ((-4.5, -1.5, -0.4), 1.2), ((-2, -6, -0.4), 1.3),
                                ((6, 12, -1), 3.5), ((14, 20, -1.5), 5), ((-9, 15, -1), 4)]):
        o = k.sphere(f"rock{i}", r, p, slate, seg=16, scale=(1.3, 1.0, 0.8))
        k.displace(o, r * 0.25, 1.0, i)
        rocks.append(o); k.tag(o, "rocks")
    jade = k.mat_noise("jade", (0.06, 0.16, 0.12), (0.18, 0.3, 0.24), scale=2, rough=0.9, bump=0.5)
    mts = [k.mountains((10, 110, 0), 260, 70, depth=20, m=jade, seed=3),
           k.mountains((-60, 150, 0), 160, 60, depth=10, m=jade, seed=8, name="mts2")]
    for o in mts:
        k.tag(o, "mountains")
    # Arjuna standing on the near rock, bow drawn toward upper-right distance
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (-2.6, -3.2, 0.55), 40, "stand")
    h.reset(); moves.bow_draw(h, 1.6); h.key_all(f)
    bow = Bow.gandiva(); bow.attach(h); sp = moves.bow_string_point(h); bow.draw_to(sp, f)
    import _agent3; _agent3.no_hero_subsurf()
    grip = bow.grip_world()
    d = (grip - sp).normalized()
    d = Vector((d.x, d.y, 0.2)).normalized()
    # golden streak: white-hot core ribbon + wider orange glow
    p0 = grip + d * 0.6
    hit = grip + d * 17
    core = k.emission("core", (1.0, 0.95, 0.8), 60)
    glow = k.glow_falloff("streak_glow", (1.0, 0.55, 0.12), 25, 1.0)
    pts = [p0.lerp(hit, t) for t in (0, 0.3, 0.7, 1.0)]
    s1 = k.ribbon("streak_core", pts, [0.0, 0.05, 0.1, 0.16], core, up=(0, 0, 1))
    s2 = k.ribbon("streak_glow", pts, [0.0, 0.3, 0.6, 1.0], glow, up=(0, 0, 1))
    s3 = k.ribbon("streak_glow_v", pts, [0.0, 0.3, 0.6, 1.0], glow, up=(d.y, -d.x, 0))
    for o in (s1, s2, s3):
        o.visible_shadow = False; k.tag(o, "streak")
    # impact: halo burst, shock rings, light
    n = Vector((d.y, -d.x, 0)).normalized()
    if n.y > 0:
        n = -n
    mid = p0.lerp(hit, 0.45)
    cam = Vector((mid.x + n.x * 9.5, mid.y + n.y * 9.5, 1.0))
    hb = k.halo(hit, 1.8, color=(1.0, 0.65, 0.2), strength=14, face_to=cam, rays=16, name="impact")
    k.tag(hb, "impact")
    sr = k.shock_rings(hit, [2.5, 4.5], color=(1.0, 0.6, 0.25), strength=8, thick=0.08, squash=0.5)
    for o in (sr if isinstance(sr, (list, tuple)) else [sr]):
        k.tag(o, "impact")
    k.light("POINT", hit, color=(1.0, 0.55, 0.2), energy=25000, size=2)
    k.light("POINT", p0.lerp(hit, 0.3), color=(1.0, 0.7, 0.35), energy=4000, size=1)
    # incoming dark astra volley converging on the impact point
    shaft = k.mat("astra", (0.03, 0.04, 0.05), 0.5)
    tip = k.emission("astra_tip", (0.4, 0.8, 1.0), 15)
    for i in range(9):
        o0 = hit + d * rnd.uniform(4, 7) + n * rnd.uniform(1, 4) + Vector((0, 0, rnd.uniform(-1, 3)))
        o1 = o0.lerp(hit, rnd.uniform(0.3, 0.6))
        a = k.arrow(o0, o1, r=0.2, m=shaft, head_m=tip, name=f"astra{i}")
        k.tag(a, "volley")
    # embers, debris, spray
    em = k.motes(hit, (6, 6, 5), n=400, r=(0.03, 0.09), color=(1.0, 0.55, 0.15), strength=30, seed=2, name="embers")
    em2 = k.motes(p0.lerp(hit, 0.5), (10, 8, 2), n=200, r=(0.02, 0.05), color=(1.0, 0.7, 0.3), strength=20, seed=4, name="trail_embers")
    k.tag(em, "embers"); k.tag(em2, "embers")
    deb = []
    for i in range(30):
        c = hit + Vector((rnd.uniform(-6, 6), rnd.uniform(-6, 6), rnd.uniform(-4, 4)))
        deb.append(k.box(f"deb{i}", (rnd.uniform(0.1, 0.5),) * 3, c, slate, rot=(rnd.uniform(0, 90),) * 3))
    spray = k.motes((-1.5, -1.0, 0.3), (2.5, 2.0, 0.5), n=250, r=(0.01, 0.04), color=(0.8, 0.9, 0.92), strength=2, seed=6, name="spray")
    for o in deb + [spray]:
        k.tag(o, "debris")
    k.camera(cam, (mid.x, mid.y, mid.z - 0.3), lens=18, roll=-10)
    k.post(mist=(25, 150, (0.3, 0.42, 0.44), 0.45), bloom=0.9, bloom_threshold=0.9, vignette=0.3, contrast=12, saturation=1.1)
