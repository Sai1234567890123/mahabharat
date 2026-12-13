"""CON-0166 Festival night in a Hastinapura courtyard: a vast tapestry of painted paper parasols (indigo, violet,
crimson, terracotta, olive, teal) seen from a high three-quarter angle, glowing warm cream-gold where the festival
lamps bloom through them at lower centre; Krishna and Arjuna stand tiny at lower right beside a lamp-lit pool.
Painterly kuwahara storybook look. The reel holds one still frame, so any cell works: TARGET_CELL (1, 4)."""
import math
import random
TITLE = "Krishna and Arjuna beneath the festival parasol tapestry"
TARGET_CELL = (1, 4)
CHECKLIST = [
    dict(item="Vast tapestry wall of painted paper parasols filling the frame", src="description", tags=["parasols"], min=0.5),
    dict(item="Two tiny figures in the lower-right foreground", src="description", tags=["figures"], min=0.001, where="right"),
    dict(item="Warm golden lamp glow blooming through the parasols", src="lighting", tags=["lamps"], min=0.005),
    dict(item="Lamp-lit water with floating lotus lanterns", src="style vfx", tags=["pool"], min=0.01),
    dict(item="Drifting golden motes", src="vfx", tags=["motes"], min=0.0005),
    dict(item="Static high-angle three-quarter look-down", src="camera", cam=dict(pitch_max=-25)),
    dict(item="Jewel tapestry: indigo, violet, crimson, saffron, teal with warm cream-gold highlights", src="palette", visual=True),
    dict(item="Soft textured 2D storybook painting with bokeh-like circular lanterns", src="style", visual=True),
]
VISUAL = {6: "pass: jewel tapestry of violet, crimson, terracotta, olive, teal and indigo parasols with a warm cream-gold glow heart at lower centre",
          7: "partial: kuwahara + bloom read as soft painted bokeh discs, but parasols are plain cones (no ribs or paper pattern) and brighter/more saturated than the reel's muted gouache; the two figures are barely legible; vs_target_cell is rough (16:9 frames packed in a 9:16 cell, shape 0) and the old frame wins only on overall warm colour"}

COLS = [(0.05, 0.22, 0.2), (0.5, 0.13, 0.06), (0.28, 0.2, 0.5), (0.32, 0.32, 0.08), (0.55, 0.04, 0.07),
        (0.12, 0.12, 0.38), (0.6, 0.35, 0.08)]


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(166)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.02, 0.02), horizon=(0.03, 0.05, 0.05), strength=0.5)
    k.ground(size=200, c1=(0.03, 0.05, 0.04), c2=(0.08, 0.1, 0.07), scale=0.5)
    G = Vector((2.0, -0.5, 0.0))      # heart of the festival glow
    FIG = Vector((5.2, -3.6, 0.0))   # the two figures
    cream = (1.0, 0.68, 0.32)
    mats = {}
    P = []
    for i in range(650):
        x, y = rnd.uniform(-22, 22), rnd.uniform(-12, 28)
        if (Vector((x, y, 0)) - FIG).length < 2.6 or (Vector((x, y, 0)) - Vector((3.2, -2.4, 0))).length < 2.2:
            continue
        r = rnd.uniform(0.9, 1.6)
        d = (Vector((x, y, 0)) - G).length
        lvl = min(4, int(d / 2.2))
        ci = rnd.randrange(len(COLS))
        key = (ci, lvl)
        if key not in mats:
            c = Vector(COLS[ci]).lerp(Vector(cream), max(0.0, 0.6 - 0.2 * lvl))
            mats[key] = k.mat(f"parasol{ci}_{lvl}", tuple(c), 0.7, emit=tuple(c), emit_strength=[2.0, 1.0, 0.6, 0.4, 0.28][lvl])
        z = rnd.uniform(1.4, 2.6)
        p = k.cyl(f"parasol{i}", r, 0.55, (x, y, z), mats[key], seg=16, r2=0.04,
                  rot=(rnd.uniform(-25, 25), rnd.uniform(-25, 25), 0))
        P.append(p)
        k.cyl(f"stick{i}", 0.02, z, (x, y, 0), mats[key], seg=4)
    pm = {}
    for p in P:
        pm.setdefault(p.active_material.name, []).append(p)
    for n, objs in pm.items():
        k.tag(k.join(objs, "ps_" + n), "parasols")
    # festival lamps under the parasols around the glow heart
    lampm = k.emission("lamp", (1.0, 0.8, 0.45), 25)
    L = []
    for i in range(40):
        a, rr = rnd.uniform(0, 6.28), abs(rnd.gauss(0, 3.0))
        L.append(k.sphere(f"lamp{i}", rnd.uniform(0.18, 0.32), (G.x + math.cos(a) * rr, G.y + math.sin(a) * rr, rnd.uniform(0.6, 1.2)), lampm, seg=8))
    k.tag(k.join(L, "lamps"), "lamps")
    k.light("POINT", (G.x, G.y, 1.0), (1.0, 0.72, 0.4), 3500, 3)
    # pool with floating lotus lanterns by the figures
    water = k.mat("pool", (0.02, 0.06, 0.07), 0.05)
    k.tag(k.disc("pool", 2.2, (3.2, -2.4, 0.02), water), "pool")
    lotus = k.emission("lotus_lantern", (1.0, 0.78, 0.45), 15)
    for i in range(7):
        a = rnd.uniform(0, 6.28); rr = rnd.uniform(0.3, 1.8)
        k.tag(k.sphere(f"lotus{i}", 0.12, (3.2 + math.cos(a) * rr, -2.4 + math.sin(a) * rr, 0.06), lotus, seg=8, scale=(1, 1, 0.5)), "pool")
    k.light("POINT", (3.2, -2.4, 0.6), (1.0, 0.7, 0.4), 250, 1)
    # Krishna and Arjuna, tiny
    kr = k.hero("krishna", (FIG.x - 0.4, FIG.y, 0), face=120, pose_name="stand")
    A.slim(kr, 0)
    k.tag(kr.rig, "figures")
    ar = k.hero("arjuna", (FIG.x + 0.4, FIG.y + 0.2, 0), face=150, pose_name="stand")
    A.slim(ar, 0)
    k.tag(ar.rig, "figures")
    k.light("AREA", (FIG.x - 1, FIG.y - 2, 3), (1.0, 0.8, 0.6), 150, 2, target=tuple(FIG + Vector((0, 0, 1))))
    k.tag(k.motes((2, 2, 3), (10, 8, 2), n=300, r=(0.02, 0.05), color=(1.0, 0.8, 0.4), strength=12, seed=4), "motes")
    k.camera((5.0, -17.0, 15.0), (1.5, 2.0, 0.5), lens=32)
    k.post(bloom=0.9, kuwahara=7, saturation=0.95, contrast=8, vignette=0.25)
