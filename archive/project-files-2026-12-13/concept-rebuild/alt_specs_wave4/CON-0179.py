"""CON-0179 Impact insert: Karna's shocked face in tight close-up, sliced across the foreground by a jagged horizontal
streak of Arjuna's thunder-arrow (white-hot gold core, electric-cyan arcs), stark cyan/gold rim on jaw and collar,
dark brown-black night around him. Anime cel look (posterize + ink) with bloom.
The reel is a phone filming a TV in a dark room, so TARGET_CELL (6, 5) (a face-with-lightning frame on the TV) is
rough: the concept text wins (no TV/room)."""
import math
import random
TITLE = "Thunder-arrow streak slicing past Karna's shocked face"
TARGET_CELL = (6, 5)
CHECKLIST = [
    dict(item="Opponent's (Karna's) shocked face in tight close-up", src="description", tags=["karna"], min=0.12),
    dict(item="Jagged horizontal blade-streak of lightning across the foreground", src="description / vfx", tags=["streak"], min=0.03),
    dict(item="Electric-cyan arcs crackling off the core", src="palette", tags=["arcs"], min=0.004),
    dict(item="Dark brown-black environment", src="palette", tags=["env"], min=0.2),
    dict(item="Speed streaks of the camera snap", src="camera", tags=["speed"], min=0.003),
    dict(item="Extreme close-up lens", src="camera", cam=dict(lens_min=60)),
    dict(item="White-hot gold core + electric cyan rim-glow on jaw and collar against deep dark", src="lighting / palette", visual=True),
    dict(item="Ufotable-style 2D cel character + additive 3D lightning FX", src="style", visual=True),
]
VISUAL = {6: "partial: gold-orange streak with white core across the lower face, cyan rim on hair/crown, brown-black void; the cyan arcs clip to white so the electric-blue half of the palette is weak",
          7: "partial: posterize + ink give a cel-shaded look with additive streaks and speed lines, but the face is the 3D rig (stern, not shocked) and the head top is cropped; reel cell is a TV in a dark room (score rough)"}


def bolt(p0, p1, n, amp, rnd):
    from mathutils import Vector
    pts = []
    for i in range(n + 1):
        t = i / n
        p = Vector(p0).lerp(Vector(p1), t)
        if 0 < i < n:
            p += Vector((0, rnd.uniform(-amp, amp) * 0.3, rnd.uniform(-amp, amp)))
        pts.append(p)
    return pts


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(179)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.015, 0.01, 0.008), horizon=(0.04, 0.025, 0.015), strength=0.5)
    wall = k.mat_noise("dark_wood", (0.02, 0.012, 0.008), (0.08, 0.045, 0.025), scale=3, rough=0.8, bump=0.5)
    k.tag(k.plane("backdrop", 30, 20, (0, 6, 1.6), wall, rot=(90, 0, 0)), "env")
    h = k.hero("karna", (0, 0, 0), face=-8, pose_name="braced")
    A.slim(h, 0)
    k.tag(h.rig, "karna")
    hd = A.bone_world(h, "head")
    c = Vector((hd.x, hd.y, hd.z + 0.08))
    # the streak: layered jagged ribbons crossing just in front of the face, slightly below the eyes
    y = c.y - 0.35
    z = c.z - 0.1
    p0, p1 = (c.x - 2.2, y, z + 0.12), (c.x + 2.2, y - 0.1, z - 0.1)
    base = bolt(p0, p1, 26, 0.035, rnd)
    for nm, col, s, w in (("core", (1.0, 1.0, 0.92), 30, 0.006), ("gold", (1.0, 0.72, 0.15), 12, 0.016), ("halo", (1.0, 0.5, 0.1), 2.5, 0.035)):
        r = k.ribbon(f"streak_{nm}", [p + Vector((0, -0.002 * len(nm), 0)) for p in base], [w] * len(base),
                     k.glow_falloff(f"streak_{nm}_m", col, s, 0.9 if nm == "core" else 1.4), up=(0, 1, 0))
        r.visible_shadow = False
        k.tag(r, "streak")
    cyan = k.emission("arc_cyan", (0.35, 0.85, 1.0), 30)
    for i in range(9):
        s0 = base[rnd.randrange(4, 22)]
        s1 = s0 + Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.05, 0.05), rnd.uniform(-0.35, 0.35)))
        a = k.ribbon(f"arc{i}", bolt(s0, s1, 7, 0.05, rnd), [0.008] * 8, cyan, up=(0, 1, 0))
        a.visible_shadow = False
        k.tag(a, "arcs")
    # speed lines streaming along the streak
    sp = k.emission("speed", (0.9, 0.95, 1.0), 6)
    S = []
    for i in range(40):
        zz = z + rnd.uniform(-0.6, 0.6)
        x0 = c.x + rnd.uniform(-2.5, 1.0)
        S.append(k.ribbon(f"sp{i}", [Vector((x0, y + 0.3, zz)), Vector((x0 + rnd.uniform(0.4, 1.2), y + 0.3, zz))], [0.004, 0.0], sp, up=(0, 1, 0)))
    k.tag(k.join(S, "speed"), "speed")
    k.light("POINT", tuple(c + Vector((0.3, -0.45, -0.05))), (1.0, 0.75, 0.3), 60, 0.1)
    k.light("POINT", tuple(c + Vector((-0.5, -0.3, -0.15))), (0.3, 0.8, 1.0), 40, 0.1)
    k.light("AREA", tuple(c + Vector((0.8, 0.6, 0.3))), (0.35, 0.85, 1.0), 60, 0.5, target=tuple(c))
    k.camera(tuple(c + Vector((0.12, -1.55, 0.02))), tuple(c + Vector((0, 0, -0.07))), lens=62, roll=-6)
    k.post(posterize=10, ink=0.9, bloom=0.5, contrast=12, saturation=1.2, vignette=0.4)
