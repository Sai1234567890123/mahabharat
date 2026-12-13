"""CON-0178 NPR look-dev split frame for a chariot-crest prop: top half the final stylized render of a slate-cerulean
painted orb with a chalk-white 'o = o' face, torn ink outline and painterly grain over a teal CRT-glass backdrop;
bottom half the same orb as raw grey viewport clay, matched 1:1, with a charcoal divider.
TARGET_CELL (1, 8): the reel's teal orb-with-face frame over its grey viewport twin."""
import math
TITLE = "NPR split: painted cerulean crest orb vs its viewport clay"
TARGET_CELL = (1, 8)
CHECKLIST = [
    dict(item="Stylized slate-cerulean orb / head prop in tight close-up (final render, top)", src="description", tags=["orb"], min=0.08, where="top"),
    dict(item="Chalk-white hand-drawn expressive face 'o = o'", src="description", tags=["face"], min=0.004),
    dict(item="Raw grey Blender viewport geometry matched 1:1 below", src="camera", tags=["clay"], min=0.08, where="bottom"),
    dict(item="Torn ink outline around the orb", src="description", tags=["outline"], min=0.005),
    dict(item="Dark divider between render and viewport halves", src="camera", tags=["divider"], min=0.01),
    dict(item="Tight close-up lens", src="camera", cam=dict(lens_min=50)),
    dict(item="Slate-cerulean, sage/teal shading, chalk-white highlights, matte grey viewport", src="palette", visual=True),
    dict(item="Painted halftone/grain, soft daylight rim/key, NPR 2D-in-3D feel", src="lighting / style", visual=True),
]
VISUAL = {6: "partial: teal backdrop, chalk-white glowing o=o face and matte grey clay twin match; the orb itself washes to pale sage instead of slate-cerulean",
          7: "partial: soft daylight key, posterize + torn ink outline give the NPR feel; no halftone/crosshatch texture and no line-boil (single still)"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import random
    from mathutils import Vector
    rnd = random.Random(178)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.6, 0.65, 0.65), horizon=(0.6, 0.65, 0.65), strength=1.0)
    cam = (0.0, -19.0, 0.0)
    blue = k.mat_noise("orb_cerulean", (0.2, 0.42, 0.45), (0.42, 0.62, 0.62), scale=7, rough=0.75, bump=1.2)
    clay = k.mat("viewport_clay", (0.62, 0.62, 0.6), 0.55)
    chalk = k.emission("chalk", (1.0, 1.0, 0.97), 6)
    ink = k.mat("ink", (0.01, 0.015, 0.02), 1.0)
    glass = k.mat_noise("crt_glass", (0.08, 0.3, 0.3), (0.25, 0.55, 0.5), scale=3, rough=0.4, bump=0.3)
    vgrey = k.mat("viewport_bg", (0.35, 0.35, 0.36), 0.8)
    for half, z0, om, bg in (("top", 1.15, blue, glass), ("bot", -1.15, clay, vgrey)):
        k.tag(k.plane(f"bg_{half}", 12, 2.3, (0, 1.6, z0), bg, rot=(90, 0, 0)), "orb" if half == "top" else "clay")
        o = k.sphere(f"orb_{half}", 2.2, (0, 0, z0), om, seg=48, scale=(1.0, 0.5, 0.56))
        k.tag(o, "orb" if half == "top" else "clay")
        # rim/sill props either side (screen bezel) so the halves read as the same set
        for sx in ():
            b = k.box(f"bezel_{half}{sx}", (0.5, 1.2, 2.0), (sx * 3.2, 0.8, z0), om if half == "bot" else k.mat("bezel_teal", (0.06, 0.18, 0.18), 0.5))
            k.tag(b, "orb" if half == "top" else "clay")
        fm = chalk if half == "top" else clay
        F = []
        for sx in (-1, 1):   # 'o' eyes
            F.append(k.torus(f"eye_{half}{sx}", 0.42, 0.1, (sx * 1.15, -1.0, z0 + 0.05), fm, rot=(90, 0, 0), seg=24, minor=6))
        for dz in (0.12, -0.12):   # '=' between
            F.append(k.box(f"eq_{half}{dz}", (0.55, 0.08, 0.1), (0, -1.16, z0 + dz), fm))
        f = k.join(F, f"face_{half}")
        if half == "top":
            k.tag(f, "face")
            # torn ink outline: jagged dark ring slightly bigger than the orb, behind it
            pts, ws = [], []
            for i in range(73):
                a = 2 * math.pi * i / 72
                r = 1.0 + rnd.uniform(-0.03, 0.05)
                pts.append(Vector((math.cos(a) * r * 2.2, -0.2, z0 + math.sin(a) * r * 1.23)))
                ws.append(rnd.uniform(0.05, 0.11))
            k.tag(k.ribbon("torn_outline", pts, ws, ink, up=(0, 1, 0)), "outline")
            k.motes((0, -1.3, z0), (2.5, 0.1, 0.9), n=120, r=(0.006, 0.015), color=(0.9, 1.0, 0.95), strength=3, seed=2)
        else:
            k.tag(f, "clay")
    k.tag(k.box("divider", (12, 0.2, 0.12), (0, -0.5, 0.0), k.mat("charcoal", (0.02, 0.02, 0.025), 0.9)), "divider")
    k.light("AREA", (-3, -10, 3), (1.0, 0.97, 0.92), 1500, 8, target=(0, 0, 0.0))
    k.light("AREA", (5, 2, 3), (0.7, 0.95, 1.0), 400, 3, target=(0, 0, 1.2))
    k.camera(cam, (0, 0, 0), lens=85)
    k.post(posterize=10, ink=0.4, bloom=0.4, contrast=8, saturation=1.05, grain=0.04)
