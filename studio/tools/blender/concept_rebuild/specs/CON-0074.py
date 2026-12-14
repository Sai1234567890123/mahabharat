"""CON-0074 Dual-Tone Cave Fire & Smoke Rim: dark-skinned hero split by blazing amber fire rim (right) and cold blue
mist rim (left), flying hair, low 35 mm hero medium, smoke behind (painterly / Arcane hybrid)."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Dual-Tone Cave Fire & Smoke Rim"
TARGET_CELL = None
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
    k.light("SPOT", (-2.6, 1.8, 2.0), (0.25, 0.6, 1.0), 3200, size=0.4, target=head, spot=40)
    k.light("AREA", (0, -3, 0.5), (0.5, 0.45, 0.5), 30, size=3, target=head)
    # cave floor and back wall
    k.ground(size=40, c1=(0.02, 0.018, 0.016), c2=(0.05, 0.04, 0.035), scale=2.0)
    rock = k.mat_noise("cave", (0.01, 0.01, 0.012), (0.04, 0.035, 0.035), scale=1.5, bump=0.8)
    s.rocks(k, "cave_wall", (0, 7, 2), (8, 1, 4), 26, (1.5, 3.0), rock, seed=4)
    # fire on the right: stone brazier with layered cel flame tongues (flat, facing the camera), embers, warm light
    import random
    import _agent3
    rnd = random.Random(3)
    bowl_m = k.mat_noise("brazier", (0.05, 0.035, 0.03), (0.12, 0.08, 0.06), scale=4, rough=0.7, bump=0.4)
    F = [k.cyl("brazier_foot", 0.25, 0.55, (1.75, 2.4, 0), bowl_m, seg=16, r2=0.18),
         k.cyl("brazier_bowl", 0.35, 0.3, (1.75, 2.4, 0.55), bowl_m, seg=20, r2=0.7)]
    layers = ((k.emission("fl_out", (1.0, 0.22, 0.03), 3.0), 1.0, 0.75, 1.62),
              (k.emission("fl_mid", (1.0, 0.45, 0.08), 4.0), 0.75, 0.5, 1.58),
              (k.emission("fl_core", (1.0, 0.78, 0.35), 4.0), 0.45, 0.28, 1.54))
    for li, (m, hs, ws, yy) in enumerate(layers):
        for t in range(5):
            x = 1.75 + (t - 2) * 0.11 * ws / 0.5
            F.append(_agent3.flame_shape(k, f"fl{li}{t}", (x, 0.8), hs * rnd.uniform(0.7, 1.15), ws * rnd.uniform(0.45, 0.65), m,
                                         sway=0.3, phase=rnd.uniform(0, 6), lean=-0.4, y=yy + 0.8 - t * 0.01))
    fire = k.join(F, "fire")
    k.tag(fire, "fire")
    em = s.embers(k, (1.5, 1.4, 2.2), (0.9, 0.6, 1.2), n=50, seed=5, color=(1.0, 0.5, 0.12), dir=(-0.3, 0, 1), length=(0.05, 0.12), width=(0.01, 0.02))
    k.tag(em, "fire")
    pl = k.light("POINT", (1.7, 2.0, 1.5), (1.0, 0.4, 0.1), 700, size=0.6)
    pl.visible_camera = False
    # cold blue mist on the left: a real volume lit from behind by a moonlight spot
    fog = k.volume_box((3.6, 4.0, 4.0), (-2.4, 2.6, 2.0), density=0.05, color=(0.55, 0.75, 1.0), anisotropy=0.5, name="cold_mist")
    k.tag(fog, "mist")
    s.rocks(k, "mist_rocks", (-2.3, 3.0, 0.6), (1.2, 1.2, 1.0), 9, (0.35, 0.9), rock, seed=9)   # stalagmites inside the fog
    k.light("SPOT", (-4.6, 1.2, 4.2), (0.3, 0.6, 1.0), 1300, size=0.5, target=(-1.2, 3.8, 0.4), spot=55)
    k.light("AREA", (-0.6, -2.4, 1.4), (0.9, 0.75, 0.6), 8, size=1.0, target=head)
    k.camera(cam, (0.05, 0, 1.25), lens=35)
    k.post(bloom=0.7, bloom_threshold=0.8, kuwahara=5, vignette=0.4, contrast=12, saturation=1.15)
