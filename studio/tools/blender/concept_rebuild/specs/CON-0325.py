"""CON-0325 Vana Parva spirit encounter: in a midnight-sapphire forest of dark trunks, a luminous white stag with
ember-flame antlers stands in a glade; bare-chested Arjuna, small in the foreground, watches it in reverence."""
import math
TITLE = "Vana Parva: luminous white stag with flame antlers before Arjuna"
CHECKLIST = [
    dict(item="Luminous white stag with burning ember antlers, centre frame", src="description / vfx", tags=["stag"], min=0.03, where="center"),
    dict(item="Arjuna small in the foreground, watching the spirit", src="hero focus / camera", tags=["arjuna"], min=0.01),
    dict(item="Dark forest trunks framing the glade (moonlit blue woods)", src="description / assets", tags=["forest"], min=0.2),
    dict(item="Floating fireflies and antler embers", src="vfx", tags=["embers"], min=0.0008),
    dict(item="Mossy emerald forest floor with ferns", src="palette / assets", tags=["moss"], min=0.08),
    dict(item="Low-angle reveal of the creature", src="camera", cam=dict(z_max=1.6, pitch_min=-2)),
    dict(item="Midnight-sapphire moonlit shadow with warm amber-fire emissive accents, painterly stylized 3D", src="lighting / style", visual=True),
    dict(item="Palette: midnight sapphire, mossy emerald, amber-orange fire, warm moonlit cream", src="palette", visual=True),
]
TARGET_CELL = (1, 3)
VISUAL = {6: "pass: midnight-sapphire woods of tall trunks, cool moonlit haze, amber ember antlers and fireflies; stag body blows out to a flat white shape (antler branching reads weakly)",
          7: "partial: sapphire, amber fire and cream read; mossy emerald only a thin teal-green strip on the floor; Hanuman not included (no hero rig)"}


def stag(k, loc, glow, ember):
    """stylized standing stag (faces -Y) built from primitives, glowing cream body, branching antlers with flame tips"""
    import random
    rnd = random.Random(7)
    x, y, z = loc
    P = [k.sphere("st_body", 0.55, (x, y + 0.2, z + 1.35), glow, scale=(0.75, 1.6, 0.85)),
         k.cyl("st_neck", 0.2, 1.0, (x, y - 0.45, z + 1.5), glow, seg=12, r2=0.14, rot=(-30, 0, 0)),
         k.sphere("st_head", 0.2, (x, y - 0.9, z + 2.4), glow, scale=(0.9, 1.5, 0.9)),
         k.sphere("st_snout", 0.11, (x, y - 1.18, z + 2.32), glow, scale=(0.9, 1.4, 0.8))]
    for i, (lx, ly) in enumerate(((-0.25, -0.45), (0.25, -0.45), (-0.25, 0.9), (0.25, 0.9))):
        P.append(k.cyl(f"st_leg{i}", 0.08, 1.0, (x + lx, y + ly, z), glow, seg=8, r2=0.05))
    for s in (-1, 1):
        P.append(k.sphere(f"st_ear{s}", 0.07, (x + s * 0.2, y - 0.8, z + 2.55), glow, scale=(1.6, 0.6, 0.8)))
    k.tag(k.join(P, "stag_body"), "stag")
    # antlers: recursive branches, ember spheres at the tips
    tips, A = [], []
    def branch(p, d, L, r, depth, idx):
        from mathutils import Vector
        q = p + d * L
        c = k.cyl(f"ant{idx}", r, L, tuple(p), glow, seg=6, r2=r * 0.7)
        c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        A.append(c)
        if depth == 0:
            tips.append(q); return
        for j in range(2):
            nd = (d + Vector((rnd.uniform(-0.7, 0.7), rnd.uniform(-0.3, 0.3), rnd.uniform(0.1, 0.6)))).normalized()
            branch(q, nd, L * 0.72, r * 0.7, depth - 1, f"{idx}{j}")
    from mathutils import Vector
    for s in (-1, 1):
        branch(Vector((x + s * 0.1, y - 0.85, z + 2.55)), Vector((s * 0.7, 0.1, 0.7)).normalized(), 0.45, 0.035, 3, f"{s}")
    k.tag(k.join(A, "antlers"), "stag")
    F = []
    for i, t in enumerate(tips):
        F.append(k.sphere(f"flame{i}", 0.06, tuple(t + Vector((0, 0, 0.06))), ember, scale=(0.8, 0.8, 1.8)))
    fl = k.join(F, "antler_flames")
    fl.visible_shadow = False
    k.tag(fl, "stag")
    return tips


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(325)
    k.render_setup(samples=20, style="painterly", exposure=-0.2)
    k.world_sky(zenith=(0.005, 0.012, 0.04), horizon=(0.02, 0.05, 0.12), ground=(0.01, 0.015, 0.02), strength=0.6)
    k.light("AREA", (4, 6, 14), (0.4, 0.55, 1.0), 900, 6.0, target=(0, 6, 0))  # moonlight from above-behind
    moss = k.mat_noise("moss", (0.03, 0.08, 0.04), (0.07, 0.16, 0.07), scale=2.0, rough=0.9, bump=0.4)
    g = k.plane("floor", 120, 120, (0, 20, 0), moss)
    k.tag(g, "moss")
    fern_m = k.mat("fern", (0.05, 0.14, 0.06), 0.7)
    for i in range(18):
        f = k.fern_card((rnd.uniform(-7, 7), rnd.uniform(0, 10), 0), size=rnd.uniform(0.8, 1.6), m=fern_m,
                        rot=(90, 0, rnd.uniform(-40, 40)), seed=i, name=f"fern{i}")
        k.tag(f, "moss")
    k.tag(k.grass((0, 6), (16, 12), n=3000, h=(0.2, 0.5), m=fern_m, seed=2), "moss")
    # dark trunks: a cathedral of tall straight trees around the glade
    bark = k.mat_noise("bark", (0.02, 0.035, 0.07), (0.05, 0.08, 0.15), scale=6, rough=0.9, bump=0.6)
    T = []
    for i in range(40):
        side = -1 if i % 2 else 1
        x = side * rnd.uniform(2.6, 14)
        yy = rnd.uniform(1, 30)
        if abs(x) < 3.5 and yy < 9:
            x = side * rnd.uniform(3.5, 5)
        r = rnd.uniform(0.3, 0.8)
        T.append(k.cyl(f"trunk{i}", r, 30, (x, yy, 0), bark, seg=12, r2=r * 0.8))
    for i in range(10):
        T.append(k.cyl(f"btrunk{i}", rnd.uniform(0.2, 0.4), 30, (rnd.uniform(-3, 3), rnd.uniform(14, 30), 0), bark, seg=10))
    k.tag(k.join(T, "trunks"), "forest")
    canopy = k.plane("canopy", 60, 60, (0, 15, 18), k.mat("canopy", (0.01, 0.02, 0.03), 0.9))
    k.displace(canopy, 2.0, 3.0)
    # the stag in the glade
    glow = k.mat("stag_glow", (0.95, 0.92, 0.82), 0.5, emit=(0.85, 0.88, 1.0), emit_strength=2.2)
    ember = k.emission("ember", (1.0, 0.4, 0.05), 25)
    tips = stag(k, (0, 6, 0), glow, ember)
    for t in tips[::3]:
        k.light("POINT", tuple(t), (1.0, 0.45, 0.1), 15, 0.1)
    k.light("POINT", (0, 5.5, 1.5), (0.8, 0.85, 1.0), 120, 1.0)  # cool bounce from the stag body
    k.tag(k.motes((0, 5.4, 3.6), (1.2, 0.6, 0.8), n=80, r=(0.01, 0.025), color=(1.0, 0.5, 0.1), strength=20, seed=4), "embers")
    k.tag(k.motes((0, 6, 2.5), (8, 6, 2.5), n=160, r=(0.012, 0.03), color=(1.0, 0.7, 0.25), strength=15, seed=5), "embers")
    # Arjuna small in the foreground, seen three-quarter from behind
    h = k.hero("arjuna", (-1.3, 2.0, 0), face=165, pose_name="stand", scale=1.0)
    A.slim(h, 1)
    k.tag(h.rig, "arjuna")
    k.light("AREA", (-3, 0, 3), (0.35, 0.45, 0.9), 60, 2.0, target=(-1.3, 2.0, 1.2))
    k.camera((0.3, -1.8, 1.0), (0.0, 6.0, 2.1), lens=30)
    k.post(mist=(6, 30, (0.03, 0.06, 0.14), 0.45), bloom=0.8, bloom_threshold=0.9, kuwahara=5, vignette=0.35,
           saturation=1.15, contrast=8)
