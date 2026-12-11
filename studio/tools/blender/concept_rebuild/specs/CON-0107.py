"""CON-0107 EP01 Arjuna vs Karna: Agneyastra fire FX study, flats vs final. Locked-off three-quarter profile on a
dusky forearm and upturned open palm conjuring stepped 3-value cel flame tongues (lemon core, tangerine mid, crimson
tips). Two stacked panels on a dark-navy void: top = flat colour 'Before', bottom = composited 'After' with additive
glow, floating embers and warm orange bounce on the arm. Forearm and hand are built from primitives (no hand rig)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Agneyastra Palm Flame: Flats vs Final"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Isolated forearm and upturned open palm (both panels)", src="shot_scale / camera_angle", tags=["forearm"], min=0.06),
    dict(item="Multi-layered 3-value stepped cel flame tongues rising from the palm", src="vfx_requirements / art_style", tags=["flame"], min=0.05),
    dict(item="Detached floating ember specks", src="vfx_elements", tags=["embers"], min=0.002),
    dict(item="Side-by-side Before (flat) vs After (composited glow) panels", src="art_style", tags=["panel_flat"], min=0.15),
    dict(item="Static locked-off close framing", src="camera_plan", cam=dict(lens_min=50)),
    dict(item="Lemon-yellow core, tangerine mid, crimson tips on deep navy-black", src="lighting_plan palette", visual=True),
    dict(item="After panel: self-illuminated fire casting warm orange bounce/rim on the dark forearm, additive bloom", src="lighting", visual=True),
]
VISUAL = {5: "pass: stepped lemon core / tangerine mid / crimson tips on a navy-black void in both panels", 6: "partial: After panel has a warm glow pool, embers and orange bounce on the forearm; the primitive hand reads blocky (twig-like fingers) and the Before panel is near-black rather than a clean flat"}


def arm_hand(k, o, skin, name):
    """forearm along +X ending in an upturned open palm at o + (0.3, 0, 0); returns the palm centre"""
    x0, y0, z0 = o
    P = [k.cyl(name + "_fore", 0.045, 0.3, (0, 0, 0), skin, seg=20, r2=0.034)]
    P[0].rotation_euler = (0, math.radians(90), 0)
    P[0].location = (x0 + 0.15, y0, z0)
    palm = (x0 + 0.35, y0, z0 + 0.005)
    P.append(k.sphere(name + "_palm", 0.05, palm, skin, seg=16, scale=(1.1, 1.0, 0.38)))
    for i, dy in enumerate((-0.033, -0.011, 0.011, 0.033)):
        L = (0.07, 0.085, 0.08, 0.06)[i]
        for j in range(2):   # two phalanges curling gently upward
            a = math.radians(15 + 30 * j)
            base = (palm[0] + 0.05 + j * L * 0.55 * math.cos(math.radians(15)), palm[1] + dy, palm[2] + 0.005 + j * L * 0.3)
            f = k.cyl(f"{name}_f{i}{j}", 0.0105 - 0.002 * j, L * 0.55, (0, 0, 0), skin, seg=10)
            f.rotation_euler = (0, math.radians(90) - a, 0)
            f.location = (base[0] + math.cos(a) * L * 0.27, base[1], base[2] + math.sin(a) * L * 0.27)
            P.append(f)
    t = k.cyl(name + "_thumb", 0.013, 0.06, (0, 0, 0), skin, seg=10)
    t.rotation_euler = (math.radians(-60), math.radians(60), 0)
    t.location = (palm[0] + 0.01, palm[1] - 0.06, palm[2] + 0.02)
    P.append(t)
    return k.join(P, name), palm


def flames(k, palm, mats, name):
    """three nested stepped cel flame layers (crimson outer, tangerine mid, lemon core): flat S-curved tongues"""
    import random
    from mathutils import Vector
    rnd = random.Random(len(name))
    out = []
    p0 = Vector(palm) + Vector((0, 0, 0.012))
    for li, (m, sc, n) in enumerate(zip(mats, (1.0, 0.7, 0.42), (5, 4, 3))):
        P = []
        for t in range(n):
            dx = (t - (n - 1) / 2) * 0.028 * sc
            h = 0.24 * sc * rnd.uniform(0.75, 1.1) * (1.15 if t == n // 2 else 1.0)
            w = 0.05 * sc
            pts, ws = [], []
            for j in range(9):
                u = j / 8
                sway = math.sin(u * math.pi * 1.6 + t) * 0.018 * sc * u
                pts.append(p0 + Vector((dx * (1 - u * 0.5) + sway + 0.02 * u, -0.01 * li - 0.002 * t, h * u)))
                ws.append(w * (math.sin(math.pi * min(1, u * 1.25 + 0.15)) ** 0.7) * (1 - u) ** 0.4 + 0.001)
            P.append(k.ribbon(f"{name}{li}_{t}", pts, ws, m, up=(0, 1, 0)))
        o = k.join(P, f"{name}{li}")
        o.visible_shadow = False
        out.append(o)
    return out


def build(k):
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.008, 0.012, 0.03), horizon=(0.01, 0.015, 0.035), ground=(0.005, 0.008, 0.02), strength=1.0)
    navy = k.emission("navy_m", (0.04, 0.07, 0.16), 1.0)
    k.plane("void_back", 20, 20, (0, 1.5, 0.0), navy, rot=(90, 0, 0))
    # bottom band (After): lit dark skin, glowing flame, embers, orange bounce
    skin = k.mat("skin_m", (0.3, 0.18, 0.11), rough=0.55)
    arm, palm = arm_hand(k, (-0.2, 0, 0.1), skin, "arm_after")
    k.tag(arm, "forearm")
    gl = [k.emission("fl_crimson", (1.0, 0.1, 0.03), 3), k.emission("fl_tang", (1.0, 0.42, 0.04), 4),
          k.emission("fl_lemon", (1.0, 0.92, 0.4), 5)]
    for o in flames(k, palm, gl, "flame_after"):
        k.tag(o, "flame")
    k.tag(k.sphere("flame_glow", 0.15, (palm[0], palm[1], palm[2] + 0.09), k.glow_falloff("flglow_m", (1.0, 0.35, 0.05), 0.35, 3.0), seg=16), "flame")
    k.light("POINT", (palm[0], palm[1] - 0.02, palm[2] + 0.08), color=(1.0, 0.45, 0.1), energy=18, size=0.05)
    k.light("AREA", (0.0, -0.6, -0.25), color=(1.0, 0.5, 0.2), energy=6, size=0.3, target=(0.0, 0, 0.1))
    k.tag(k.motes((palm[0] + 0.02, -0.03, palm[2] + 0.2), (0.14, 0.05, 0.1), n=30, r=(0.003, 0.007), color=(1.0, 0.55, 0.12), strength=20, seed=4, name="embers"), "embers")
    # top band (Before): the same hand and flame as flat unlit colour fills
    dz = 0.0
    flat_skin = k.emission("flat_skin", (0.2, 0.12, 0.075), 1.0)
    arm2, palm2 = arm_hand(k, (-0.8, 0, 0.1), flat_skin, "arm_flat")
    k.tag(arm2, "forearm")
    fm = [k.emission("ff_crimson", (0.55, 0.05, 0.03), 1.0), k.emission("ff_tang", (0.95, 0.35, 0.03), 1.0),
          k.emission("ff_lemon", (1.0, 0.9, 0.35), 1.0)]
    for o in flames(k, palm2, fm, "flame_flat"):
        k.tag(o, "flame")
    k.tag(k.plane("panel_flat", 0.6, 0.8, (-0.565, 0.3, 0.22), k.emission("panel_flat_m", (0.025, 0.035, 0.08), 1.0), rot=(90, 0, 0)), "panel_flat")
    k.box("divider", (0.004, 0.01, 1.0), (-0.265, -0.25, 0.22), k.emission("divider_m", (0.6, 0.6, 0.65), 1.0))
    k.camera((-0.265, -2.4, 0.24), (-0.265, 0, 0.24), lens=72)
    k.post(bloom=0.6, bloom_threshold=1.2, posterize=8, ink=0.7, saturation=1.15, contrast=8, vignette=0.2)
