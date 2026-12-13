"""CON-0022 Divyastra Radial God-Ray Detonation. Locked wide climax: a golden divyastra detonates inside black
illusion clouds and throws crisp golden god-rays past a line of silhouetted warriors on slate-blue misty ground.
REF-0008 cell (6,3): white-gold core with radial amber spikes in grey-violet storm cloud (16:9 strip in a black 9:16
cell, so the score is rough)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Divyastra Radial God-Ray Detonation"
TARGET_CELL = (6, 3)
CHECKLIST = [
    dict(item="Blinding golden astra detonation core", src="description / lighting", tags=["blast"], min=0.008,
         where="center"),
    dict(item="Crisp radial golden god-rays", src="description / assets", tags=["rays"], min=0.06),
    dict(item="Black illusion storm clouds around the blast", src="description / assets", tags=["clouds"], min=0.08),
    dict(item="Silhouetted warriors in the foreground", src="description", tags=["warriors"], min=0.015),
    dict(item="Locked wide static camera", src="camera", cam=dict(lens_max=28)),
    dict(item="Slate-blue misty ambient vs bright amber-gold burst", src="style / lighting", visual=True),
    dict(item="Apocalyptic misty mythic climax", src="vfx", visual=True),
]
VISUAL = {5: "partial: amber-gold burst over slate-blue sky and dark ground reads, but the soft god-ray ribbons are flat hard-edged strips (glow_falloff on a camera-facing ribbon does not fade) and wash out the black illusion clouds behind them",
          6: "partial: silhouetted warrior line before a blinding core gives the climax beat; no volumetric fog, clouds barely read, so less apocalyptic than the cell's storm"}


def build(k):
    import math
    import random
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="photoreal", exposure=-0.3)
    k.world_sky(zenith=(0.12, 0.15, 0.2), horizon=(0.32, 0.38, 0.44), ground=(0.12, 0.13, 0.15), strength=0.5)
    k.ground(c1=(0.08, 0.09, 0.1), c2=(0.16, 0.17, 0.19), scale=0.4)
    C = Vector((0, 44, 14))
    core = [k.sphere("blast_core", 2.2, C, k.emission("core_m", (1.0, 0.95, 0.8), 30), seg=24),
            k.sphere("blast_glow", 5.5, C, k.glow_falloff("core_glow", (1.0, 0.7, 0.3), 10, 1.5), seg=24)]
    core.append(k.halo(C + Vector((0, -2, 0)), 7, color=(1.0, 0.72, 0.3), strength=14, face_to=(0, -30, 2), rings=2))
    for o in core:
        o.visible_shadow = False
        k.tag(o, "blast")
    k.light("POINT", C + Vector((0, -6, 0)), color=(1.0, 0.72, 0.35), energy=2.5e5, size=3)
    # radial god-rays: tapered glowing ribbons fanning out in the camera plane, widening with distance
    rnd = random.Random(4)
    rm = k.emission("ray_m", (1.0, 0.62, 0.22), 6)
    sm = k.glow_falloff("ray_soft_m", (1.0, 0.6, 0.25), 0.8, 2.0)
    R = []
    for i in range(22):
        a = 2 * math.pi * i / 22 + rnd.uniform(-0.08, 0.08)
        d = Vector((math.cos(a), -0.15, math.sin(a) * 0.8))
        L = rnd.uniform(22, 50)
        R.append(k.ribbon(f"godray{i}", [C + d * 3, C + d * L], [rnd.uniform(1.4, 2.8), 0.0], rm, up=(0, 1, 0)))
        R.append(k.ribbon(f"godray_soft{i}", [C + d * 2 + Vector((0, 0.5, 0)), C + d * L * 1.2 + Vector((0, 0.5, 0))], [2.5, 9.0], sm, up=(0, 1, 0)))
    for o in R:
        o.visible_shadow = False
        k.tag(o, "rays")
    # black illusion clouds ringing the blast
    cl = k.cloud_blobs((0, 49, 14), (42, 7, 14), 22, r=(6, 13), color=(0.02, 0.02, 0.03), density=1.6, seed=2,
                       name="illusion_cloud")
    for o in cl:
        k.tag(o, "clouds")
    # silhouetted warriors on a ridge in the foreground
    sil = k.silhouette_mat("warrior_sil", (0.012, 0.013, 0.016))
    k.soldier_line(-14, 14, 4, 13, kind="krk_pandava_archer", m=sil, seed=3, face=180, tag_name="warriors", scale=1.0)
    k.soldier_line(-20, 18, 10, 16, kind="krk_pandava_archer", m=sil, seed=5, face=180, tag_name="warriors", scale=1.0)
    k.camera((0, -14, 1.6), (0, 30, 9), lens=24)
    k.post(mist=(10, 120, (0.26, 0.3, 0.36), 0.35), bloom=1.0, bloom_threshold=0.9, vignette=0.3, contrast=8,
           saturation=0.95)
