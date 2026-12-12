"""REF-0043 Three-pass breakdown lookdev for a spectral forest curse (Amba's curse): the same medium close-up of a
pale-haired cursed spirit raising a crimson-stained hand, stacked three times in one vertical frame: top = parchment
pencil line pass, middle = flat cel colour pass, bottom = final emerald composite with rim light and lime bio-glow
shards. Built in 3D (three strips under one orthographic camera); figure is primitives (no female rig exists)."""
import math
TITLE = "Amba's spectral curse: line / flat colour / composite pass stack"
TARGET_CELL = (0, 4)
CHECKLIST = [
    dict(item="Top strip: parchment-grey pencil line pass", src="animation_style / blender_tasks", tags=["line_pass"], min=0.2, where="upper_half"),
    dict(item="Middle strip: flat cel colour pass (icy blue, crimson, orange)", src="animation_style / palette", tags=["color_pass"], min=0.2),
    dict(item="Bottom strip: emerald forest composite pass", src="animation_style / lighting", tags=["comp_pass"], min=0.2, where="bottom"),
    dict(item="Pale-haired cursed figure raising a hand (medium close-up)", src="start_beats / shot_scale", tags=["figure"], min=0.08),
    dict(item="Crimson-stained reaching hand", src="start_beats / atmosphere", tags=["red_hand"], min=0.004),
    dict(item="Glowing lime shards / petal burst and black ink crack", src="middle_beats / vfx_elements", tags=["shards"], min=0.003),
    dict(item="Flat unlit middle strip vs moody emerald rim light + additive glow in the bottom strip", src="lighting", visual=True),
    dict(item="Pencil grey; icy blue / crimson / orange; deep emerald with neon lime", src="palette", visual=True),
]
VISUAL = {6: "pass: middle strip is flat unlit emission colour; bottom strip has emerald rim lights, glowing lime shards and bloom", 7: "partial: pencil grey / icy blue-white, crimson, orange / emerald + lime all present; the line pass is flat grey shapes with ink edges, not real pencil linework (no Grease Pencil in the cloud)"}

H = 1.13          # strip height (m); frame is 2.0 m wide x 3.556 m tall


def _strip(k, S, z0, mode):
    rnd = __import__("random").Random(7)
    if mode == "line":
        f = lambda n, c: k.emission(n + "_l", (0.78, 0.78, 0.76), 1.0)   # noqa: E731
        bgm = k.emission("bg_l", (0.86, 0.86, 0.84), 1.0)
        trm = k.emission("tr_l", (0.8, 0.8, 0.79), 1.0)
        skin = hair = top = red = k.emission("fig_l", (0.93, 0.93, 0.92), 1.0)
        dark = k.emission("dark_l", (0.25, 0.25, 0.25), 1.0)
    elif mode == "color":
        bgm = k.emission("bg_c", (0.01, 0.05, 0.045), 1.0)
        trm = k.emission("tr_c", (0.02, 0.14, 0.11), 1.0)
        skin = k.emission("skin_c", (0.95, 0.95, 0.97), 1.0)
        hair = k.emission("hair_c", (0.62, 0.72, 0.95), 1.0)
        top = k.emission("top_c", (0.95, 0.45, 0.08), 1.0)
        red = k.emission("red_c", (0.6, 0.02, 0.02), 1.0)
        dark = k.emission("dark_c", (0.02, 0.03, 0.04), 1.0)
    else:
        bgm = k.mat("bg_k", (0.02, 0.2, 0.14), rough=0.9, emit=(0.05, 0.35, 0.25), emit_strength=0.6)
        trm = k.mat("tr_k", (0.02, 0.1, 0.07), rough=0.8, emit=(0.02, 0.12, 0.08), emit_strength=0.5)
        skin = k.mat("skin_k", (0.25, 0.45, 0.38), rough=0.5)
        hair = k.mat("hair_k", (0.25, 0.4, 0.38), rough=0.5)
        top = k.mat("top_k", (0.15, 0.3, 0.2), rough=0.6)
        red = k.mat("red_k", (0.35, 0.02, 0.02), rough=0.4)
        dark = k.mat("dark_k", (0.0, 0.0, 0.0), rough=1.0)
    tagp = {"line": "line_pass", "color": "color_pass", "comp": "comp_pass"}[mode]
    k.tag(k.plane(f"bg_{mode}", 2.0, H, (0, 3.0, z0 + H / 2), bgm, rot=(90, 0, 0)), tagp)
    for i in range(6):          # vertical forest trunks
        x = -0.95 + i * 0.38 + rnd.uniform(-0.05, 0.05)
        k.tag(k.box(f"trunk_{mode}{i}", (rnd.uniform(0.08, 0.2), 0.1, H), (x, 2.0, z0 + H / 2), trm), tagp)
    fig = []
    cx = 0.18
    fig.append(k.box(f"chest_{mode}", (0.78, 0.2, 0.42), (cx, 0, z0 + 0.21), top))
    fig.append(k.ribbon(f"sash_{mode}", [(cx - 0.3, -0.11, z0 + 0.4), (cx + 0.3, -0.11, z0 + 0.0)], [0.09, 0.09], red, up=(0, 1, 0)))
    fig.append(k.cyl(f"neck_{mode}", 0.06, 0.16, (cx, 0, z0 + 0.4), skin, seg=12))
    fig.append(k.sphere(f"hair_{mode}", 0.22, (cx, 0.05, z0 + 0.7), hair, seg=24, scale=(1.0, 0.8, 1.0)))
    for sx in (-1, 1):
        fig.append(k.box(f"lock_{mode}{sx}", (0.13, 0.08, 0.5), (cx + sx * 0.19, -0.02, z0 + 0.5), hair, rot=(0, -sx * 6, 0)))
    fig.append(k.sphere(f"head_{mode}", 0.14, (cx, -0.08, z0 + 0.62), skin, seg=20, scale=(0.9, 0.9, 1.15)))
    fig.append(k.box(f"fringe_{mode}", (0.34, 0.08, 0.12), (cx, -0.18, z0 + 0.75), hair))
    for sx in (-1, 1):
        fig.append(k.sphere(f"eye_{mode}{sx}", 0.018, (cx + sx * 0.05, -0.21, z0 + 0.64), dark, seg=8, scale=(1.5, 1, 0.6)))
    arm = k.ribbon(f"arm_{mode}", [(cx - 0.36, -0.02, z0 + 0.36), (cx - 0.5, -0.02, z0 + 0.7), (cx - 0.58, -0.02, z0 + 1.0)],
                   [0.15, 0.12, 0.1], skin, up=(0, 1, 0))
    fig.append(arm)
    for o in fig:
        k.tag(o, "figure")
    hand = [k.ribbon(f"stain_{mode}", [(cx - 0.52, -0.04, z0 + 0.82), (cx - 0.58, -0.04, z0 + 1.0)], [0.11, 0.1], red, up=(0, 1, 0)),
            k.sphere(f"hand_{mode}", 0.065, (cx - 0.6, -0.04, z0 + 1.05), red, seg=12, scale=(1, 0.5, 1.4))]
    for i in range(4):
        a = math.radians(70 + i * 15)
        hand.append(k.ribbon(f"fing_{mode}{i}", [(cx - 0.6, -0.05, z0 + 1.07), (cx - 0.6 + math.cos(a) * 0.08, -0.05, z0 + 1.07 + math.sin(a) * 0.1)],
                             [0.025, 0.015], red, up=(0, 1, 0)))
    for o in hand:
        k.tag(o, "red_hand")
    if mode != "line":
        # petal / shard burst to the right of the figure
        sm = (k.emission("petal_c", (0.95, 0.72, 0.78), 1.0) if mode == "color" else k.emission("lime_k", (0.7, 1.0, 0.2), 12))
        P = []
        for i in range(22):
            p = (rnd.uniform(0.45, 0.95), -0.3, z0 + rnd.uniform(0.15, 1.0))
            P.append(k.box(f"shard_{mode}{i}", (rnd.uniform(0.03, 0.08), 0.01, rnd.uniform(0.015, 0.04)), p, sm,
                           rot=(0, rnd.uniform(0, 180), 0)))
        k.tag(k.join(P, f"shards_{mode}"), "shards")
    if mode == "comp":
        k.tag(S.ribbon_crack(k, (-0.9, -0.25, z0 + 0.15), (-0.55, -0.25, z0 + 0.95), dark), "shards")
        k.light("AREA", (1.2, -0.6, z0 + 0.8), color=(0.2, 1.0, 0.6), energy=40, size=0.5, target=(cx, 0, z0 + 0.6))
        k.light("AREA", (-1.0, 1.0, z0 + 1.0), color=(0.3, 1.0, 0.5), energy=30, size=0.5, target=(cx, 0, z0 + 0.6))
        k.light("POINT", (0.7, -0.5, z0 + 0.6), color=(0.7, 1.0, 0.2), energy=8, size=0.2)
        k.light("AREA", (0, -2, z0 + 0.6), color=(0.4, 0.7, 0.6), energy=25, size=2, target=(cx, 0, z0 + 0.6))


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), ground=(0, 0, 0), strength=0.0)
    gap = (3.556 - 3 * H) / 3
    zb = -3.556 / 2
    for i, mode in enumerate(("comp", "color", "line")):
        _strip(k, S, zb + gap / 2 + i * (H + gap), mode)
    cam = k.camera((0, -6, 0), (0, 0, 0), lens=50)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 3.556
    k.post(bloom=0.6, bloom_threshold=1.0, posterize=10, ink=0.7, contrast=6)
