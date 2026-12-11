"""CON-0164 Night Drifter look: Krishna and Arjuna's chariot riding a painted boat across an endless starry cobalt ocean.
The reel opens on a horse-prowed boat with round hull lights on a starry sea, then crimson-lit two-shots by a mirror."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Chariot-Boat Drifting Across the Starry Cobalt Ocean"
TARGET_CELL = (2, 0)   # 9:16 slice over frame rows 7-9: deck two-shot by the crimson mirror
CHECKLIST = [
    dict(item="Painted boat deck with the chariot and horse team riding toward the prow", src="description / style shot_scale", tags=["boat", "chariot", "horses"], min=0.01),
    dict(item="Krishna and Arjuna in a medium two-shot on deck", src="hero_focus / style shot_scale", tags=["krishna", "arjuna"], min=0.04),
    dict(item="Ornate mirror frame on deck (crimson glow on face and mirror)", src="style lighting", tags=["mirror"], min=0.002),
    dict(item="Glowing circular boat lights", src="style vfx", tags=["boat_lights"], min=0.001),
    dict(item="Endless night ocean with drifting starry flecks", src="style atmosphere / vfx", tags=["ocean", "flecks"], min=0.003),
    dict(item="Eye-level boat perspective, wide lens", src="camera / style camera_angle", cam=dict(z_min=1.0, z_max=6.0, lens_max=40)),
    dict(item="Cobalt night ambient vs saturated crimson key, gold accents, white star flecks", src="palette / lighting", visual=True),
    dict(item="Painterly handcrafted surreal finish (impasto, card geometry)", src="style art_style", visual=True),
]
VISUAL = {6: "partial: crimson key on mirror, figures and chariot against a cobalt starry sky; red now dominates (reel is bluer), gold accents weak",
          7: "partial: kuwahara gives soft painted planes, but no impasto texture or card geometry; horses and hull lights fell out of frame at preview 3 (not re-previewed)"}


def build(k):
    import bpy
    rnd = random.Random(4)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.02, 0.12), horizon=(0.05, 0.1, 0.45), strength=1.0, stars=5.0,
                star_color=(0.9, 0.92, 1.0))
    ocean = k.plane("ocean", 600, 600, (0, 0, 0),
                    k.mat_noise("ocean_m", (0.006, 0.02, 0.12), (0.06, 0.16, 0.55), scale=1.2, rough=0.25, bump=0.8, detail=8))
    k.tag(ocean, "ocean")
    # hull: elongated half-sunk ellipsoid, crimson lacquer with gold deck and rail
    red = k.mat_noise("hull_red", (0.1, 0.01, 0.025), (0.3, 0.03, 0.05), scale=8, rough=0.45, bump=0.5)
    gold = k.mat("gold", (1.0, 0.68, 0.25), 0.3, metal=1.0)
    deck_m = k.mat_noise("deck", (0.08, 0.03, 0.03), (0.2, 0.07, 0.05), scale=12, rough=0.6)
    hull = [k.sphere("hull", 1.0, (0, 0, -0.3), red, seg=40, scale=(9.0, 2.6, 1.6)),
            k.box("deck", (15.5, 4.2, 0.15), (0, 0, 1.28), deck_m),
            k.torus("rail", 1.0, 0.05, (0, 0, 1.75), gold, scale=(7.8, 2.2, 1.0)),
            k.cyl("prow_post", 0.25, 3.2, (8.6, 0, 1.0), gold, seg=12, r2=0.1, rot=(0, -25, 0)),
            k.cyl("stern_post", 0.25, 3.6, (-8.6, 0, 1.0), gold, seg=12, r2=0.1, rot=(0, 30, 0))]
    for i in range(14):
        x = -7 + i * (14 / 13)
        hull.append(k.cyl(f"stanchion{i}", 0.04, 0.45, (x, -2.05, 1.52), gold, seg=6))
    boat = k.join(hull, "boat")
    k.tag(boat, "boat")
    # chariot amidships, horse team toward the prow (+X)
    ch = k.kit("krk_rank_chariot", (-0.8, 0, 1.35), face=90)
    k.tag(ch, "chariot")
    hs = k.kit("krk_horse_team", (4.6, 0, 1.35), face=90)
    k.tag(hs, "horses")
    # heroes on the chariot platform
    kr = k.hero("krishna", (-3.6, 0.5, 1.35), -55, "mudra")
    ar = k.hero("arjuna", (-4.2, -0.9, 1.35), -75, "stand")
    import _agent3; _agent3.no_hero_subsurf()
    # ornate mirror frame standing at the stern, crimson-lit glass
    mframe = k.torus("mirror_frame", 0.75, 0.08, (-4.6, 1.6, 2.4), gold, rot=(90, 0, -60), scale=(0.8, 1.15, 1.0))
    glass = k.disc("mirror_glass", 0.72, (-4.58, 1.58, 2.4), k.mat("mirror", (0.9, 0.3, 0.35), 0.05, metal=1.0),
                   rot=(90, 0, -60))
    glass.scale = (0.8, 1.15, 1.0)
    k.tag(mframe, "mirror"); k.tag(glass, "mirror")
    # round hull lights along the near side
    lm = k.emission("boat_light", (1.0, 0.95, 0.85), 12)
    for i in range(6):
        x = -7.5 + i * 2.6
        d = k.disc(f"blight{i}", 0.25, (x, -2.25, 1.05), lm, rot=(90, 0, 0), seg=24)
        k.tag(d, "boat_lights")
    # crimson key + rim on the figures and mirror, cobalt moon fill
    k.light("AREA", (-6.8, 0.5, 3.0), color=(1.0, 0.04, 0.12), energy=900, size=2, target=(-3.9, 0, 2.6))
    k.light("AREA", (-1.0, 1.0, 4.0), color=(1.0, 0.6, 0.2), energy=400, size=2, target=(-3.9, 0, 2.6))
    k.light("AREA", (-7.0, -4.0, 3.0), color=(0.2, 0.3, 1.0), energy=300, size=3, target=(-3.9, 0, 2.4))
    k.light("AREA", (2.0, -3.0, 5.0), color=(1.0, 0.1, 0.2), energy=250, size=3, target=(2, 0, 2.2))
    k.sun(150, 25, color=(0.35, 0.45, 1.0), strength=1.0)
    # starry white flecks drifting over the water and in the sky, plus wake foam
    fl = [k.motes((0, -6, 1.5), (30, 14, 6), n=900, r=(0.02, 0.06), color=(0.9, 0.95, 1.0), strength=12, seed=1, name="flecks"),
          k.motes((0, 30, 14), (80, 25, 12), n=500, r=(0.06, 0.15), color=(0.9, 0.95, 1.0), strength=10, seed=3, name="flecks2"),
          k.motes((-9.5, 0, 0.1), (2.5, 3.5, 0.08), n=250, r=(0.05, 0.12), color=(0.8, 0.9, 1.0), strength=3, seed=5, name="wake")]
    for o in fl:
        k.tag(o, "flecks")
    k.camera((-7.6, -3.6, 2.5), (-3.4, 0.6, 2.75), lens=35)
    k.post(bloom=0.8, bloom_threshold=0.8, kuwahara=6, vignette=0.35, saturation=1.35, contrast=12)
