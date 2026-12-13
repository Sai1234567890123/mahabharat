"""REF-0350 Parva hero introduction card: Krishna in a mudra pose stands on a carved lotus pedestal centred on a warm
ivory parchment studio backdrop, clean warm rim light, marigold petals and glowing lotus motes drifting, a bold crimson
card stripe behind him where the title would sit (start beats: deity cards on ivory). No lettering. The reel is
landscape; TARGET_CELL (0, 6) is a 9:16 strip of stacked ivory deity cards, so its score is rough."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Krishna Introduction Card on Ivory Parchment"
TARGET_CELL = (0, 6)
CHECKLIST = [
    dict(item="Hero in a heroic pose, centred", src="mahabharata_application / camera_angle", tags=["krishna"], min=0.08),
    dict(item="Lotus pedestal", src="start_beats", tags=["lotus"], min=0.03),
    dict(item="Warm ivory parchment backdrop", src="palette / lighting", tags=["backdrop"], min=0.3),
    dict(item="Crimson title stripe (no text)", src="palette / vfx", tags=["crimson_stripe"], min=0.03),
    dict(item="Marigold petals / glowing lotus particles", src="vfx_elements", tags=["petals"], min=0.002),
    dict(item="Eye-level to slight low heroic framing", src="camera_angle", cam=dict(pitch_min=-5, pitch_max=12)),
    dict(item="Clean warm studio rim light on ivory; gold ornaments, marigold, crimson accents", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending"}


def build(k):
    import math
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.3)
    cam = Vector((0, -6.5, 1.3))
    k.world_sky(zenith=(0.7, 0.62, 0.5), horizon=(0.8, 0.72, 0.6), ground=(0.7, 0.62, 0.5), strength=1.0)
    ivory = k.mat_noise("parchment", (0.72, 0.64, 0.5), (0.82, 0.75, 0.62), scale=8, rough=0.9, bump=0.1)
    bd = [k.box("backdrop_floor", (40, 30, 0.1), (0, 5, -0.05), ivory), k.box("backdrop_wall", (40, 0.2, 30), (0, 8, 15), ivory)]
    _s5.tag_all(k, bd, "backdrop")
    k.tag(k.box("crimson_stripe", (3.2, 0.1, 6.5), (-1.7, 7.8, 2.6), k.mat("crimson", (0.55, 0.03, 0.03), 0.7)), "crimson_stripe")
    pet = k.mat("lotus_petal", (0.92, 0.85, 0.8), 0.4)
    gold = k.mat("gold", (0.85, 0.6, 0.25), 0.3, metal=1.0)
    L = [k.cyl("lotus_base", 0.9, 0.35, (0, 0, 0), gold, seg=32, r2=0.75)]
    for i in range(16):
        a = 2 * math.pi * i / 16
        p = k.sphere(f"petal{i}", 0.35, (math.cos(a) * 0.75, math.sin(a) * 0.75, 0.45), pet, seg=12, scale=(1.4, 0.55, 0.35))
        p.rotation_euler = (0, math.radians(-30), a)
        L.append(p)
    _s5.tag_all(k, L, "lotus")
    h = k.hero("krishna", (0, 0, 0.42), face=-10, pose_name="mudra")
    k.tag(h.rig, "krishna")
    mg = k.mat("marigold", (1.0, 0.45, 0.02), 0.6)
    rnd = random.Random(3)
    P = [k.sphere(f"mpetal{i}", 0.05, (rnd.uniform(-2, 2), rnd.uniform(-1.5, 2), rnd.uniform(0.2, 3)), mg, seg=8,
                  scale=(1.4, 1.0, 0.25)) for i in range(60)]
    P.append(k.motes((0, 0, 1.5), (1.6, 1.0, 1.5), n=80, r=(0.01, 0.025), color=(1.0, 0.85, 0.5), strength=12, seed=4, name="lotus_motes"))
    _s5.tag_all(k, P, "petals")
    k.light("AREA", (-3, -4, 4), color=(1.0, 0.92, 0.8), energy=500, size=4, target=(0, 0, 1.3))
    k.light("AREA", (2.5, 2.5, 3), color=(1.0, 0.8, 0.55), energy=400, size=2, target=(0, 0, 1.5))
    k.camera(tuple(cam), (0, 0, 1.5), lens=40)
    k.post(bloom=0.4, vignette=0.25, saturation=1.05, contrast=8)
