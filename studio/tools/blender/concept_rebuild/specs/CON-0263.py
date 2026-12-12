"""CON-0263 Brahmastra / Gita dream-prologue panel: wide angle framed over a foreground ink-wash warrior silhouette
(Duryodhana) toward a distant sky-to-earth descent of divine golden radiance onto the plain. High-contrast monochrome
ink (white, ash grey, stark black) ruptured by one vertical blinding gold column with concentric gold rings."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Ink-Wash Prologue: the Golden Column Descends"
CHECKLIST = [
    dict(item="Foreground ink-wash warrior silhouette framing the shot", src="description", tags=["silhouette"], min=0.08),
    dict(item="Vertical blinding column of golden heavenly radiance, sky to earth", src="lighting / description", tags=["beam"], min=0.03),
    dict(item="Distant divine figure descending inside the beam", src="description", tags=["deity"], min=0.0008),
    dict(item="Concentric glowing golden rings around the descent", src="style vfx", tags=["rings"], min=0.004),
    dict(item="Ink-hatched stormy plain with distant army and ruins", src="style atmosphere", tags=["plain"], min=0.12),
    dict(item="Wide-angle narrative framing", src="description / camera", cam=dict(lens_max=28)),
    dict(item="Monochrome ink (white, ash-grey, black) broken only by incandescent gold", src="palette / lighting", visual=True),
    dict(item="Manga/graphic-novel ink-wash look", src="style", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "pass: black ink silhouette, ash-grey washes and hatched plain; the only colour is the gold column, rings and motes (grey sky reads mid-grey rather than paper white)",
          7: "partial: graphic ink-panel read with hatch shading and solid-ink silhouette; washes are soft CG gradients, not brushy ink, and the deity in the beam is a tiny primitive figure (no rig)"}
# beam_glow radius 9 -> 11 after preview 2, scored with --check-only (not re-rendered)


def build(k):
    import bpy
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(63)
    k.render_setup(samples=16, style="3d", exposure=0.0, look="None")
    k.world_sky(zenith=(0.12, 0.12, 0.12), horizon=(0.5, 0.5, 0.48), strength=1.0)
    Ld = (0.3, 0.8, 0.5)
    ground_m = a4.ink_hatch_mat("ink_ground", Ld, tone=0.3, scale=34, ao=0.9, ao_dist=1.5)
    ruin_m = a4.ink_hatch_mat("ink_ruin", Ld, tone=0.4, scale=38)
    black = k.emission("ink_black", (0.01, 0.01, 0.01), 1.0)
    g = k.plane("plain", 600, 600, (0, 0, 0), ground_m)
    k.displace(g, strength=0.6, size=4.0)
    k.tag(g, "plain")
    # ruined pillars and a broken arch, army silhouettes on the horizon
    for i in range(7):
        x, y = rnd.uniform(-40, 40), rnd.uniform(25, 70)
        if abs(x - 8) < 8:
            continue
        p = k.cyl(f"ruin{i}", 0.9, rnd.uniform(4, 11), (x, y, 0), ruin_m, seg=10)
        p.rotation_euler = (rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), 0)
        k.tag(p, "plain")
    for o in k.soldier_line(-60, 60, 110, 70, kind="krk_kaurava_soldier", m=black, seed=3):
        pass
    # ink-wash storm clouds: grey washes over a dark sky
    for i in range(9):
        c = k.disc(f"wash{i}", rnd.uniform(25, 50), (rnd.uniform(-120, 120), rnd.uniform(240, 300), rnd.uniform(40, 120)),
                   a4.soft_glow(f"wash{i}_m", (0.55, 0.55, 0.53), rnd.uniform(0.6, 1.1), 1.0, noise=1.0), rot=(90, 0, 0))
        c.visible_shadow = False
    # the golden column of heavenly radiance falling onto the plain
    B = Vector((10, 120, 0))
    core = k.cyl("beam_core", 1.6, 260, tuple(B), k.emission("beam_core_m", (1.0, 0.85, 0.4), 30), seg=24)
    glow = k.cyl("beam_glow", 11.0, 260, tuple(B), k.glow_falloff("beam_glow_m", (1.0, 0.7, 0.2), 4.0, 2.0), seg=32)
    pool = k.disc("beam_pool", 30, tuple(B + Vector((0, 0, 0.3))), a4.soft_glow("pool_m", (1.0, 0.7, 0.25), 3.0, 2.0), rot=(0, 0, 0))
    for o in (core, glow, pool):
        o.visible_shadow = False
        k.tag(o, "beam")
    cam = Vector((0, -3.0, 1.0))
    # descending deity: a small radiant figure in the beam (primitive, no rig)
    gold = k.emission("deity_gold", (1.0, 0.75, 0.25), 60)
    D = B + Vector((0, -10, 34))
    fig = k.join([k.sphere("d_head", 0.9, D + Vector((0, 0, 4.4)), gold), k.cyl("d_body", 1.1, 3.6, D + Vector((0, 0, 0.6)), gold, r2=0.7),
                  k.cyl("d_legs", 0.8, 3.0, D + Vector((0, 0, -2.4)), gold, r2=0.4),
                  k.cyl("d_armL", 0.3, 3.4, D + Vector((-0.9, 0, 3.6)), gold, rot=(0, -35, 0)),
                  k.cyl("d_armR", 0.3, 3.4, D + Vector((0.9, 0, 3.6)), gold, rot=(0, 35, 0))], "deity")
    k.tag(fig, "deity")
    for i, (z, r) in enumerate(((60, 14), (42, 20), (20, 28))):
        h = k.halo(tuple(B + Vector((0, -12, z))), r, color=(1.0, 0.72, 0.25), strength=8, face_to=cam, rings=2, name=f"ring{i}")
        h.rotation_euler.rotate_axis("X", math.radians(65))
        k.tag(h, "rings")
    k.motes(tuple(B + Vector((0, -20, 30))), (25, 10, 30), n=200, r=(0.15, 0.4), color=(1.0, 0.75, 0.3), strength=8, seed=4,
            name="gold_motes")
    # foreground warrior silhouette in solid ink, back three-quarter to us, at the left edge
    h = k.hero("karna", (-1.0, -1.0, -0.1), face=195, pose_name="stand", tag_name="silhouette", silhouette=black)
    k.camera(tuple(cam), (4, 60, 9), lens=24)
    k.post(ink=1.0, ink_color=(0.0, 0.0, 0.0), contrast=16, saturation=1.2, vignette=0.25, bloom=0.6, bloom_threshold=1.0)
