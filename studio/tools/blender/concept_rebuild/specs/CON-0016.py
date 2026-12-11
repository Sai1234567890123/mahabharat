"""CON-0016 Diya-to-Vasavi-Shakti Match Cut (Kurukshetra). REF-0006's candle beat: a single flame dead-centre in a black
void. Rebuilt as the macro lock-off: a gold-trimmed brass diya, its flame curling crimson smoke up into Karna's glowing
Vasavi Shakti spear hovering above. Scale is enlarged (diya ~1.2 m) and shot as a macro with a long lens + shallow dof."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Diya-to-Vasavi-Shakti Match Cut"
TARGET_CELL = (5, 6)
CHECKLIST = [
    dict(item="Gold-trimmed brass diya dead centre", src="description / assets", tags=["diya"], min=0.03, where="center"),
    dict(item="Diya flame as the single key", src="description / lighting", tags=["flame"], min=0.005, where="center"),
    dict(item="Curling crimson smoke wisps rising from the flame", src="description / animation / assets", tags=["smoke"],
         min=0.01),
    dict(item="Karna's glowing Vasavi Shakti spear emerging above", src="description / assets", tags=["spear"], min=0.01),
    dict(item="Macro lock-off: long lens, shallow depth of field", src="camera", cam=dict(lens_min=70, dof=True)),
    dict(item="Intense orange flame key in pitch darkness", src="lighting", visual=True),
    dict(item="Abyssal black, candle gold, crimson/magenta omen, clean 3D polish", src="style / palette / vfx",
         visual=True),
]
VISUAL = {5: "pass: one hot orange flame is the key in a near-black void, matching the reel's candle beat",
          6: "partial: black/candle-gold/crimson-magenta palette reads and the spear glows; the brass diya stays dark and "
             "soft (dof) so its gold trim barely reads, smoke is neon ribbon rather than soft billowing wisps"}


def build(k):
    import math
    import random
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.004, 0.0, 0.006), ground=(0.0, 0.0, 0.0), strength=0.2)
    brass = k.mat("brass", (0.75, 0.48, 0.18), rough=0.3, metal=1.0)
    gold = k.mat("gold_trim", (1.0, 0.75, 0.3), rough=0.2, metal=1.0)
    D = []
    # bowl: flattened sphere sunk into a shallow pedestal; pinched spout toward +x
    D.append(k.sphere("diya_bowl", 0.5, (0, 0, 0.32), brass, seg=48, scale=(1.15, 0.85, 0.42)))
    D.append(k.torus("diya_rim", 0.5, 0.03, (0, 0, 0.47), gold, scale=(1.12, 0.84, 1)))
    D.append(k.cyl("diya_spout", 0.16, 0.42, (0.42, 0, 0.42), brass, rot=(0, 72, 0), r2=0.06, seg=24))
    D.append(k.cyl("diya_stem", 0.12, 0.25, (0, 0, 0.0), brass, seg=24, r2=0.08))
    D.append(k.cyl("diya_foot", 0.38, 0.06, (0, 0, -0.02), gold, seg=32, r2=0.33))
    D.append(k.sphere("ghee", 0.42, (0, 0, 0.44), k.mat("ghee", (0.5, 0.3, 0.05), 0.1), seg=32, scale=(1.0, 0.72, 0.05)))
    for o in D:
        k.tag(o, "diya")
    # wick + flame at the spout tip
    tip = Vector((0.78, 0, 0.56))
    k.cyl("wick", 0.015, 0.1, tip, k.mat("wick", (0.05, 0.03, 0.02)), seg=6)
    fl = [k.sphere("flame_core", 0.07, tip + Vector((0, 0, 0.12)), k.emission("flame_core_m", (1.0, 0.85, 0.5), 25),
                   seg=16, scale=(1, 1, 2.2)),
          k.sphere("flame_outer", 0.13, tip + Vector((0, 0, 0.17)), k.glow_falloff("flame_m", (1.0, 0.42, 0.08), 12, 1.6),
                   seg=16, scale=(1, 1, 2.5))]
    for o in fl:
        o.visible_shadow = False
        k.tag(o, "flame")
    k.light("POINT", tip + Vector((0, -0.1, 0.25)), color=(1.0, 0.5, 0.15), energy=60, size=0.08)
    k.light("AREA", (-1.6, 1.2, 1.4), color=(0.9, 0.1, 0.5), energy=25, size=1.0, target=(0, 0, 0.4))   # faint magenta rim
    k.light("AREA", (0.9, -1.2, 0.9), color=(1.0, 0.55, 0.2), energy=18, size=0.5, target=(0, 0, 0.35))   # flame bounce on the brass
    # curling crimson smoke: helical ribbons rising from the flame, fanning toward the spear
    rnd = random.Random(7)
    smoke = []
    for j in range(7):
        m = k.glow_falloff(f"smoke_m{j}", (0.7, 0.02, 0.08), 1.2 + j * 0.25, 2.0)
        pts, ws = [], []
        ph = rnd.uniform(0, 6.28)
        drift = rnd.uniform(-0.9, 0.9)
        for i in range(30):
            t = i / 29
            z = tip.z + 0.45 + t * 0.75
            r = 0.04 + t * 0.22
            pts.append((tip.x + drift * t * t - 0.3 * t + math.cos(ph + t * 9) * r, math.sin(ph + t * 9) * r * 0.5, z))
            ws.append(0.006 + 0.025 * math.sin(math.pi * t))
        smoke.append(k.ribbon(f"smoke{j}", pts, ws, m, up=(0, 1, 0)))
    for o in smoke:
        o.visible_shadow = False
        k.tag(o, "smoke")
    # Vasavi Shakti: long spear hovering horizontally above, blade toward +x, glowing crimson edge + gold core
    sp = []
    shaft_m = k.mat("shakti_shaft", (0.08, 0.02, 0.03), rough=0.3, metal=0.8)
    zc = 1.62
    sp.append(k.cyl("shakti_shaft", 0.022, 2.2, (-1.35, 0, zc), shaft_m, rot=(0, 90, 0), seg=12))
    sp.append(k.cyl("shakti_blade", 0.09, 0.6, (0.85, 0, zc), k.glow_falloff("shakti_m", (1.0, 0.25, 0.35), 14, 1.2),
                    rot=(0, 90, 0), r2=0.0, seg=4))
    sp.append(k.cyl("shakti_core", 0.03, 0.55, (0.86, 0, zc), k.emission("shakti_core_m", (1.0, 0.8, 0.45), 30),
                    rot=(0, 90, 0), r2=0.0, seg=8))
    for x in (-0.95, 0.82):
        sp.append(k.torus(f"shakti_band{x}", 0.04, 0.012, (x, 0, zc), gold, rot=(0, 90, 0)))
    sp.append(k.ribbon("shakti_glow", [(-1.3, 0, zc), (1.4, 0, zc)], [0.03, 0.06],
                       k.emission("shakti_streak", (0.9, 0.1, 0.4), 6), up=(0, 1, 0)))
    for o in sp:
        o.visible_shadow = False
        k.tag(o, "spear")
    k.light("POINT", (0.9, -0.2, zc), color=(1.0, 0.2, 0.35), energy=15, size=0.2)
    k.motes((0.6, 0, 1.2), (0.8, 0.3, 0.6), n=50, r=(0.004, 0.01), color=(1.0, 0.4, 0.15), strength=10, seed=2,
            name="embers")
    k.camera((0.7, -8.5, 1.05), (0.7, 0, 1.0), lens=85, dof_target=(0.5, 0, 0.6), fstop=5.6)
    k.post(bloom=0.8, bloom_threshold=0.8, vignette=0.5, contrast=10, saturation=1.1)
