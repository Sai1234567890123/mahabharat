"""CON-0171 Staging: a pipeline triptych of one insert shot (tie-down pencil / flat colour / final composite): a clawed,
crimson-tipped rakshasa hand reaches in from the right across forest bark, a black rift torn in the bark behind it.
Built as three stacked 2.5D dioramas seen by one orthographic camera (flat emission in the top two bands, lit and
hazed emerald composite in the bottom band)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Rakshasa Claw Across the Bark, Pipeline Triptych"
TARGET_CELL = (2, 3)
CHECKLIST = [
    dict(item="Clawed hand, white forearm grading into blood-crimson claws, reaching across the frame", src="description / palette", tags=["hand"], min=0.06),
    dict(item="Dark obsidian rift / gash torn in the bark behind the hand", src="description", tags=["rift"], min=0.01),
    dict(item="Forest bark and trunks filling the background", src="description / assets", tags=["bark"], min=0.2),
    dict(item="Three synchronized passes: tie-down pencil, flat colour, final composite", src="camera", tags=["band_tie", "band_color", "band_comp"], min=0.03),
    dict(item="Scattering petal/shard burst and green-gold glow particles", src="style vfx", tags=["shards"], min=0.002),
    dict(item="Final composite: sage/emerald forest haze wrapping the arm, claws in dark crimson shadow", src="lighting", visual=True),
    dict(item="Palette: parchment grey; flat icy blue, crimson; deep emerald with lime glow", src="palette", visual=True),
]
VISUAL = {5: "partial: emerald composite band with haze, green light and lime glow motes; it reads close to the flat colour band, and the claws are not in deep crimson shadow",
          6: "pass: parchment-grey tie-down band, flat teal/crimson colour band, emerald composite band with lime glow; hand is primitive (comb-like fingers), not hand-drawn"}

BAND_H = 2.8


def band(k, zc, mode, rnd):
    """one pass of the same insert shot centred at height zc. mode: tie | color | comp"""
    def M(name, flat, lit=None, rough=0.7):
        if mode == "tie":
            g = sum(flat) / 3
            return k.emission(f"{mode}_{name}", (0.62 + g * 0.3,) * 3, 1.0)
        if mode == "color":
            return k.emission(f"{mode}_{name}", flat, 1.0)
        c = lit or flat
        return k.mat(f"{mode}_{name}", c, rough, emit=flat, emit_strength=0.45)
    hw = 8.0
    # backdrop bark wall + trunks
    bg = M("bg", (0.04, 0.22, 0.2), (0.03, 0.12, 0.09))
    k.tag(k.box(f"{mode}_bg", (2 * hw, 0.2, BAND_H), (0, 8, zc), bg), f"band_{mode}")
    for i in range(9):
        x = -hw + 0.6 + i * 1.9 + rnd.uniform(-0.4, 0.4)
        w = rnd.uniform(0.6, 1.4)
        c = rnd.choice([(0.03, 0.16, 0.15), (0.06, 0.28, 0.25), (0.02, 0.1, 0.1)])
        t = k.box(f"{mode}_trunk{i}", (w, 0.2, BAND_H), (x, 6 - i * 0.1, zc), M(f"trunk{i}", c, (c[0] * 0.8, c[1] * 0.7, c[2] * 0.6)))
        k.tag(t, "bark")
    # the rift: jagged black gash running diagonally across the bark (upper left)
    pts = [(-4.5 + 0.9 * i, 4.5, zc + 1.0 - 0.45 * i + (0.12 if i % 2 else -0.08)) for i in range(7)]
    rf = k.ribbon(f"{mode}_rift", pts, [0.02, 0.18, 0.32, 0.4, 0.3, 0.15, 0.02], M("rift", (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)), up=(0, -1, 0))
    k.tag(rf, "rift")
    # the hand: forearm from the right edge, palm, four clawed fingers curling down-left, thumb
    skin = M("skin", (0.95, 0.95, 0.97), (0.3, 0.4, 0.36), 0.5)
    wrist = M("wrist", (0.85, 0.35, 0.4), (0.55, 0.2, 0.2), 0.5)
    red = M("red", (0.7, 0.02, 0.03), (0.35, 0.01, 0.02), 0.45)
    claw = M("claw", (0.25, 0.0, 0.01), (0.05, 0.0, 0.0), 0.3)
    def seg(name, p, q, r, r2, m):
        dx, dz = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dz)
        return k.cyl(f"{mode}_{name}", r, L, (p[0], 1, zc + p[1]), m, seg=12, r2=r2, rot=(0, math.degrees(math.atan2(dx, dz)), 0))
    H = [seg("arm", (8.8, 1.05), (3.0, 0.45), 0.42, 0.3, skin),
         seg("wrist", (3.1, 0.46), (2.0, 0.3), 0.31, 0.3, wrist),
         k.sphere(f"{mode}_palm", 0.62, (1.5, 1, zc + 0.15), red, seg=16, scale=(1.2, 0.4, 0.85))]
    for f in range(4):
        z0 = 0.6 - f * 0.32
        base, mid, tip = (1.0, z0), (0.05 - f * 0.05, z0 - 0.05), (-0.45 - f * 0.05, z0 - 0.5)
        H.append(seg(f"f{f}a", base, mid, 0.12, 0.1, red))
        H.append(seg(f"f{f}b", mid, tip, 0.1, 0.08, red))
        H.append(seg(f"c{f}", tip, (tip[0] + 0.05, tip[1] - 0.45), 0.08, 0.0, claw))
    H.append(seg("thumb", (1.3, -0.35), (0.7, -0.8), 0.13, 0.1, red))
    H.append(seg("tclaw", (0.7, -0.8), (0.35, -1.1), 0.08, 0.0, claw))
    hand = k.join(H, f"{mode}_hand")
    k.tag(hand, "hand")
    # petal / shard burst off the claws (colour + comp passes)
    if mode != "tie":
        sm = M("shard", (0.95, 0.85, 0.88), (0.9, 0.8, 0.85))
        for i in range(14):
            s = k.disc(f"{mode}_shard{i}", rnd.uniform(0.05, 0.12), (rnd.uniform(-2.5, 0.5), 0.5, zc + rnd.uniform(-1.0, 1.1)), sm,
                       rot=(90, rnd.uniform(0, 180), 0), seg=5)
            k.tag(s, "shards")
    if mode == "comp":
        k.tag(k.motes((-1.5, 0.3, zc), (2.5, 0.3, 1.0), n=40, r=(0.02, 0.05), color=(0.7, 1.0, 0.3), strength=6, seed=5), "shards")
        k.light("AREA", (-4, -4, zc + 2), color=(0.5, 1.0, 0.7), energy=500, size=8, target=(1, 1, zc))
        k.light("AREA", (6, 4, zc + 2), color=(0.3, 0.9, 0.6), energy=150, size=3, target=(3, 1, zc))
        k.volume_box((2 * hw, 6, BAND_H), (0, 3, zc), density=0.025, color=(0.6, 0.9, 0.75))


def build(k):
    import bpy
    rnd = random.Random(7)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), ground=(0, 0, 0), strength=0.0)
    gap = 3.0
    for zc, mode in ((gap, "tie"), (0.0, "color"), (-gap, "comp")):
        band(k, zc, mode, random.Random(7))
    # black separators between the strips
    blk = k.emission("sep", (0, 0, 0), 0.0)
    for z in (gap / 2, -gap / 2):
        k.box(f"sep{z}", (20, 0.1, gap - BAND_H), (0, -3, z), blk)
    cam = k.camera((0, -30, 0), (0, 0, 0), lens=50, roll=0)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 16.0
    k.post(posterize=10, ink=0.8, vignette=0.15, contrast=6)
