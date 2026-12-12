"""CON-0074 Dual-Tone Cave Fire & Smoke Rim: dark-skinned hero split by blazing amber fire rim (right) and cold blue
mist rim (left), flying hair, low 35 mm hero medium, smoke behind (painterly / Arcane hybrid)."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Dual-Tone Cave Fire & Smoke Rim"
TARGET_CELL = (6, 3)
CHECKLIST = [
    dict(item="Dark-skinned hero in a medium shot, centre of frame", src="description", tags=["hero"], min=0.08, where="center"),
    dict(item="Flying hair cards streaming off the head", src="description / assets", tags=["hair"], min=0.004),
    dict(item="Blazing amber fire on the right", src="description / lighting", tags=["fire"], min=0.03, where="right"),
    dict(item="Cold blue mist / smoke plane on the left", src="description / assets", tags=["mist"], min=0.05, where="left"),
    dict(item="Low 35 mm hero medium looking up", src="camera", cam=dict(lens_max=40, lens_min=30, pitch_min=2)),
    dict(item="Dual warm/cool opposing rim light separating the dark skin", src="lighting", visual=True),
    dict(item="Fiery orange vs icy cyan on deep black palette, painterly", src="style / palette", visual=True),
]
VISUAL = {5: "partial: amber rim on the right shoulder and blue wash on the left read, but the face stays too dark", 6: "pass: orange fire vs cyan mist on near-black, kuwahara paint; target cell is a phone-filmed screen in a black hall, so vs_target_cell is rough (old frame scores higher on black-surround cells)"}


def build(k):
    import _s4 as s
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.002), horizon=(0.003, 0.004, 0.008), strength=1.0)
    cam = (0.1, -2.3, 0.95)
    h = k.hero("krishna", (0, 0, 0), 0, "braced", tag_name="hero")
    head = s.bone(h, "head")
    hair_m = k.mat("hair", (0.01, 0.008, 0.008), rough=0.5)
    hair = s.hair_cards(k, head + Vector((0, 0.08, 0.12)), 40, 0.9, hair_m, direction=(0.6, 0.5, 0.45), seed=2, width=0.06)
    k.tag(hair, "hair")
    # rims: amber fire right-back, icy blue left-back, almost no front fill
    k.light("SPOT", (2.6, 1.8, 2.0), (1.0, 0.42, 0.1), 2600, size=0.4, target=head, spot=40)
    k.light("SPOT", (-2.6, 1.8, 2.0), (0.25, 0.6, 1.0), 2200, size=0.4, target=head, spot=40)
    k.light("AREA", (0, -3, 0.5), (0.5, 0.45, 0.5), 30, size=3, target=head)
    # cave floor and back wall
    k.ground(size=40, c1=(0.02, 0.018, 0.016), c2=(0.05, 0.04, 0.035), scale=2.0)
    rock = k.mat_noise("cave", (0.01, 0.01, 0.012), (0.04, 0.035, 0.035), scale=1.5, bump=0.8)
    s.rocks(k, "cave_wall", (0, 7, 2), (8, 1, 4), 26, (1.5, 3.0), rock, seed=4)
    # fire on the right: flame tongues + embers + glow
    fire_m = k.emission("fire", (1.0, 0.3, 0.04), 5)
    core_m = k.emission("fire_core", (1.0, 0.65, 0.2), 8)
    fl = []
    import random
    rnd = random.Random(3)
    for i in range(18):
        x, y = rnd.uniform(1.2, 3.0), rnd.uniform(1.0, 3.5)
        hh = rnd.uniform(0.8, 2.6)
        fl.append(k.cyl(f"flame{i}", rnd.uniform(0.12, 0.3), hh, (x, y, 0), fire_m if i % 3 else core_m, seg=10, r2=0.0,
                        rot=(rnd.uniform(-10, 10), rnd.uniform(-15, 5), 0)))
    fire = k.join(fl, "fire")
    k.tag(fire, "fire")
    em = s.embers(k, (1.8, 0.5, 1.8), (1.4, 1.2, 1.4), n=60, seed=5, color=(1.0, 0.5, 0.12), dir=(-0.3, 0, 1), length=(0.05, 0.15), width=(0.01, 0.025))
    k.tag(em, "fire")
    glow = k.sphere("fire_glow", 1.4, (2.4, 2.6, 1.2), k.glow_falloff("fire_gm", (1.0, 0.3, 0.05), 0.5, 2.5), seg=24)
    k.tag(glow, "fire")
    k.light("POINT", (2.4, 1.6, 1.0), (1.0, 0.4, 0.1), 900, size=1.0)
    # blue mist / smoke plane on the left
    mist_m = k.glow_falloff("mist_m", (0.12, 0.4, 1.0), 0.5, 2.5)
    mist = s.blobs(k, "mist", (-2.0, 2.2, 1.2), (1.0, 1.0, 1.2), 12, (0.4, 0.9), mist_m, seed=7)
    k.tag(mist, "mist")
    smoke = s.panel(k, "smoke_plane", 4.0, 4.0, (-2.0, 2.5, 1.8), cam, s.gradient_emit("smoke_g", (0.0, 0.01, 0.03), (0.03, 0.12, 0.3), 1.0, "Y", -2, 2))
    k.tag(smoke, "mist")
    bolt_m = k.emission("bolt", (0.6, 0.85, 1.0), 12)
    k.tag(s.bolt(k, (-1.8, 2.8, 3.6), (-2.4, 2.6, 0.6), 9, 0.25, bolt_m, 2, "bolt", w=0.05), "mist")
    k.camera(cam, (0.05, 0, 1.25), lens=35)
    k.post(bloom=0.7, bloom_threshold=0.8, kuwahara=5, vignette=0.4, contrast=12, saturation=1.15)
