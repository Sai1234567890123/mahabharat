"""CON-0016 Diya-to-Vasavi-Shakti Match Cut (Kurukshetra): dead-centre macro of a gold-trimmed brass diya flame whose
curling crimson smoke rises and resolves into Karna's glowing Vasavi Shakti spear hanging above it in pitch darkness;
intense orange flame key. 3D lookdev."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Diya-to-Vasavi-Shakti Match Cut"
CHECKLIST = [
    dict(item="Gold-trimmed brass diya, dead centre", src="description / assets", tags=["diya"], min=0.03, where="center"),
    dict(item="Diya flame", src="description / lighting", tags=["flame"], min=0.004),
    dict(item="Curling crimson smoke wisps", src="description / animation", tags=["smoke"], min=0.03),
    dict(item="Glowing Vasavi Shakti spear forming from the smoke", src="description / assets", tags=["spear"], min=0.01),
    dict(item="Macro lock-off, long lens, shallow focus", src="camera", cam=dict(lens_min=60, dof=True)),
    dict(item="Intense orange flame key in pitch darkness", src="lighting", visual=True),
    dict(item="Ominous dark-mythic omen, clean polish", src="vfx / story", visual=True),
]
TARGET_CELL = None
VISUAL = {5: "pass: single intense orange flame key with a brass diya, glowing spear and crimson smoke in near-total black; warm floor pool keeps it from a void", 6: "partial: diya-to-spear omen reads cleanly centred; the crimson smoke reads as a flat red puff rather than curling wisps, and the diya brass is small/dim"}


def build(k):
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.002, 0.002, 0.003), horizon=(0.006, 0.004, 0.004), ground=(0.003, 0.002, 0.002), strength=0.3)
    k.ground(c1=(0.03, 0.02, 0.015), c2=(0.06, 0.04, 0.03), scale=2.0)
    brass = k.mat("brass", (0.8, 0.5, 0.18), 0.25, metal=1.0)
    gold = k.mat("gold_trim", (1.0, 0.75, 0.3), 0.15, metal=1.0)
    D = [k.cyl("diya_foot", 0.05, 0.04, (0, 0, 0), brass, seg=32, r2=0.035),
         k.cyl("diya_stem", 0.018, 0.07, (0, 0, 0.04), brass, seg=24, r2=0.025),
         k.sphere("diya_bowl", 0.075, (0, 0, 0.13), brass, seg=32, scale=(1.0, 0.8, 0.38)),
         k.torus("diya_rim", 0.072, 0.006, (0, 0, 0.145), gold, scale=(1.0, 0.8, 1.0)),
         k.torus("diya_band", 0.05, 0.005, (0, 0, 0.06), gold),
         k.sphere("diya_spout", 0.022, (0.0, -0.07, 0.15), brass, seg=16, scale=(0.8, 1.6, 0.6))]
    for o in D:
        k.tag(o, "diya")
    fm = k.emission("diya_flame", (1.0, 0.6, 0.2), 40)
    fl = k.sphere("flame", 0.022, (0, -0.085, 0.19), fm, seg=16, scale=(1.0, 1.0, 2.6))
    fl.visible_shadow = False
    k.tag(fl, "flame")
    k.light("POINT", (0, -0.1, 0.2), color=(1.0, 0.5, 0.15), energy=6, size=0.01)
    k.light("AREA", (0.15, -0.5, 0.2), color=(1.0, 0.55, 0.2), energy=3, size=0.1, target=(0, 0, 0.1))   # flame bounce on the brass
    # curling crimson smoke ribbons rising from the wick and wrapping into the spear
    sm = k.glow_falloff("smoke_m", (0.7, 0.05, 0.06), 1.2, 2.0)
    rnd = random.Random(3)
    for j in range(6):
        pts, ws = [], []
        ph = rnd.uniform(0, 2 * math.pi)
        for i in range(30):
            t = i / 29
            r = 0.006 + 0.04 * math.sin(math.pi * t) * (1 + 0.2 * j)
            a = ph + t * 4 * math.pi
            pts.append((math.cos(a) * r, -0.085 + math.sin(a) * r * 0.6, 0.2 + t * 0.08))
            ws.append(0.02 + 0.028 * t)
        rb = k.ribbon(f"smoke{j}", pts, ws, sm, up=(0, 1, 0))
        rb.visible_shadow = False
        k.tag(rb, "smoke")
    # Vasavi Shakti spear hanging vertically above, point down toward the flame, glowing gold-white
    sp_m = k.mat("shakti_m", (1.0, 0.8, 0.4), 0.2, metal=1.0, emit=(1.0, 0.7, 0.3), emit_strength=6)
    S = [k.cyl("shakti_shaft", 0.01, 0.4, (0, -0.085, 0.40), sp_m, seg=12),
         k.cyl("shakti_blade", 0.04, 0.13, (0, -0.085, 0.40), sp_m, seg=4, r2=0.0, rot=(180, 0, 0)),
         k.torus("shakti_collar", 0.02, 0.006, (0, -0.085, 0.40), sp_m)]
    for o in S:
        k.tag(o, "spear")
    k.light("POINT", (0, -0.15, 0.38), color=(1.0, 0.65, 0.3), energy=4, size=0.02)
    k.camera((0.0, -3.6, 0.3), (0.0, -0.05, 0.2), lens=150, dof_target=(0, -0.08, 0.15), fstop=4.0)
    k.post(bloom=0.8, bloom_threshold=0.7, vignette=0.5, contrast=12, saturation=1.1)
