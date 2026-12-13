"""CON-0145 Elemental astra clash (Varunastra tidal wave vs Parvatastra/Bhumiastra earth-giant) & colossal-vs-human
scale. Photorealistic dark-fantasy CGI: extreme wide bird's-eye clash of a colossal sandstone earth-giant fist
slamming from left into a swirling abyssal ocean whirlpool vortex on right with a golden-shielded warrior at center."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Elemental Astra Clash: Earth Colossus Fist vs Ocean Vortex"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal sandstone earth-giant fist and forearm slamming in from the left", src="original_shot_description / style", tags=["earth_giant"], min=0.10, where="left"),
    dict(item="Swirling abyssal ocean whirlpool vortex and helical cyan water waves on right", src="original_shot_description / vfx_elements", tags=["ocean_vortex"], min=0.14, where="right"),
    dict(item="Human-scale warrior with glowing golden rune shield at impact center", src="story_purpose / vfx_elements", tags=["hero"], min=0.004),
    dict(item="Desert sandstone floor colliding with abyssal ocean waters", src="style palette / lighting", tags=["ground"], min=0.10),
    dict(item="Extreme wide top-down bird's-eye aerial clash framing", src="camera_plan / original_shot_description", cam=dict(lens_max=30, z_min=12.0, pitch_max=-35.0)),
    dict(item="Split-temperature lighting: warm desert sandstone gold vs abyssal navy and electric cyan", src="style lighting / palette", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
}


def build(k):
    import random
    import _s2
    import _w19_B as W
    from mathutils import Vector

    rnd = random.Random(145)
    k.render_setup(samples=20, style="photoreal", exposure=-0.1)
    k.world_sky(zenith=(0.05, 0.12, 0.22), horizon=(0.4, 0.44, 0.5), ground=(0.04, 0.1, 0.16), strength=0.8)
    k.sun(azimuth=-70, elevation=34, color=(1.0, 0.84, 0.55), strength=3.2, angle=1.5)

    # Desert floor (carved sandstone ruins) on the left, abyssal ocean + whirlpool on the right
    sand_m = k.mat_noise("desert_stone", (0.5, 0.34, 0.16), (0.8, 0.6, 0.33), scale=0.25, rough=0.85, bump=0.6)
    tile_m = k.mat_noise("carved_floor", (0.44, 0.3, 0.15), (0.66, 0.48, 0.26), scale=1.2, rough=0.8, bump=0.8)
    G = [k.box("sand_floor", (60.0, 90.0, 0.4), (-27.5, 4.0, -0.2), sand_m)]
    for ix in range(-6, 1):
        for iy in range(-4, 5):
            if rnd.random() < 0.8:
                G.append(k.box(f"tile_{ix}_{iy}", (2.85, 2.85, 0.3), (ix * 3.0 + 0.2, iy * 3.0 + 1.0, -0.05 + rnd.uniform(-0.06, 0.06)),
                               tile_m, rot=(rnd.uniform(-2, 2), rnd.uniform(-2, 2), rnd.uniform(-3, 3))))
    for i in range(9):
        x, y = rnd.uniform(-22, -4), rnd.uniform(-10, 16)
        G.append(k.pillar((x, y, 0.0), h=rnd.uniform(1.2, 4.5), r=0.6, m=tile_m, bands=2, name=f"ruin{i}"))
    for i in range(10):
        G.append(k.box(f"block{i}", (rnd.uniform(1, 2.5), rnd.uniform(1, 2.5), rnd.uniform(0.6, 1.4)),
                       (rnd.uniform(-24, 0), rnd.uniform(-12, 16), 0.3), tile_m, rot=(0, 0, rnd.uniform(0, 90))))

    VC = (11.5, 2.0, -0.3)
    zf = lambda r, a: -5.0 * math.exp(-(r - 0.8) / 3.2)
    ocean_m = k.mat_noise("abyss_ocean", (0.01, 0.06, 0.12), (0.05, 0.22, 0.32), scale=0.35, rough=0.08, bump=0.35)
    oc = W.radial_surface(k, "ocean", VC, 0.8, 48.0, zf, ocean_m, rings=60, seg=128)
    G.append(oc)
    for o in G:
        k.tag(o, "ground")

    # Massive whirlpool: white foam and electric-cyan spiral arms over the funnel, black abyss eye
    foam = k.mat("sea_foam", (0.92, 0.96, 1.0), rough=0.5, emit=(0.85, 0.95, 1.0), emit_strength=0.25)
    cyan = k.emission("cyan_foam", (0.16, 0.82, 1.0), 2.6)
    teal = k.mat("teal_water", (0.04, 0.4, 0.5), rough=0.08)
    OV = []
    for a in range(7):
        pts = W.spiral_pts(VC, 1.2, 12.5 + rnd.uniform(-1, 1), 1.1, a * 2 * math.pi / 7, zf, n=48)
        w = [0.25 + 1.1 * (1 - j / 47) for j in range(48)]
        OV.append(k.ribbon(f"foam_arm{a}", pts, w, foam, up=(0, 0, 1)))
        pts2 = W.spiral_pts(VC, 1.0, 11.0, 1.1, a * 2 * math.pi / 7 + 0.35, zf, n=48, lift=0.05)
        OV.append(k.ribbon(f"cyan_arm{a}", pts2, [0.12 + 0.3 * (1 - j / 47) for j in range(48)], cyan if a % 2 else teal, up=(0, 0, 1)))
    OV.append(k.disc("abyss_eye", 1.2, (VC[0], VC[1], VC[2] - 4.9), k.emission("abyss_m", (0.0, 0.01, 0.02), 1.0)))
    # helical water ribbons rising off the rim
    for w in range(3):
        pts = [(VC[0] + math.cos(t + w * 2.1) * (9 - t * 0.9), VC[1] + math.sin(t + w * 2.1) * (9 - t * 0.9), 0.2 + t * 1.3)
               for t in [i * 0.4 for i in range(10)]]
        OV.append(k.ribbon(f"helix_{w}", pts, [0.9 - j * 0.06 for j in range(10)], foam, up=(0, 0, 1)))
    # shoreline foam where the sand meets the sea
    sl = [(2.1 + rnd.uniform(-0.4, 0.4), y, 0.02) for y in range(-30, 40, 4)]
    OV.append(k.ribbon("shore_foam", sl, [0.8] * len(sl), foam, up=(0, 0, 1)))
    for o in OV:
        o.visible_shadow = False
        k.tag(o, "ocean_vortex")
    k.tag(oc, "ground")

    # Colossal sandstone earth-giant forearm and clenched fist slamming down from the left
    rock = k.mat_noise("earth_colossus", (0.3, 0.18, 0.08), (0.62, 0.42, 0.22), scale=0.5, rough=0.88, bump=0.9)
    gold_crack = k.emission("gold_crack", (1.0, 0.78, 0.3), 6.0)
    F = (-3.2, 0.6, 2.4)
    EG = [
        k.sphere("palm", 2.9, F, rock, seg=24, scale=(1.15, 1.05, 0.95)),
        W.rod(k, "forearm", (-5.0, 1.0, 3.2), (-30.0, 7.0, 15.0), 2.2, 3.0, rock, seg=20),
        W.rod(k, "wrist", (-4.2, 0.8, 2.8), (-6.5, 1.3, 3.8), 2.0, 2.2, rock, seg=20),
        k.sphere("elbow", 3.0, (-30.0, 7.0, 15.0), rock, seg=16),
    ]
    for f in range(4):
        y = F[1] - 2.1 + f * 1.4
        EG.append(k.sphere(f"knuckle{f}", 0.9, (F[0] + 2.5, y, F[2] + 0.8), rock, seg=14, scale=(1.0, 0.85, 1.0)))
        EG.append(k.sphere(f"finger{f}", 0.82, (F[0] + 2.8, y, F[2] - 0.9), rock, seg=14, scale=(1.0, 0.85, 1.1)))
    EG.append(W.rod(k, "thumb", (F[0] + 0.4, F[1] - 2.8, F[2] - 0.2), (F[0] + 2.6, F[1] - 2.0, F[2] - 0.3), 0.85, 0.7, rock, seg=12))
    for i in range(6):
        t0 = rnd.uniform(0.05, 0.8)
        a = Vector((-5.0, 1.0, 3.2)).lerp(Vector((-30.0, 7.0, 15.0)), t0)
        pts = [a + Vector((0, -2.3, 0.6)), a + Vector((-1.5, -2.2, 1.6)), a + Vector((-3.0, -2.6, 2.0))]
        EG.append(k.ribbon(f"crack{i}", [tuple(p) for p in pts], [0.12, 0.09, 0.05], gold_crack, up=(0, -1, 0.3)))
    for o in EG:
        k.tag(o, "earth_giant")
    plume = _s2.solid_clouds(k, (-6.5, 5.0, 0.4), (3.5, 3.0, 0.3), n=7, r=(0.8, 1.5), c1=(0.42, 0.3, 0.16),
                             c2=(0.6, 0.45, 0.26), seed=145, emit=0.05, name="sand_plume")
    k.tag(plume, "sand_plume")

    # Human-scale warrior bracing a golden rune shield at the impact centre
    h = k.hero("arjuna", (1.6, -2.4, 0.0), face=-90, pose_name="braced", scale=1.0, tag_name="hero")
    rd = _s2.rune_disc(k, (0.8, -2.4, 1.4), 1.8, (1.0, 0.8, 0.32), strength=5.0, rings=3, ticks=24, name="rune_shield",
                       rot=(0, -60, 0))
    k.tag(rd, "hero")
    sh = k.cyl("shield_plate", 1.1, 0.08, (0.0, 0.0, 0.0), k.mat("shield_gold", (1.0, 0.75, 0.25), rough=0.3, metal=0.9,
                emit=(1.0, 0.72, 0.25), emit_strength=1.5), seg=40)
    sh.location = (0.9, -2.4, 1.4)
    sh.rotation_euler = (0, math.radians(-60), 0)
    k.tag(sh, "hero")
    flare = k.sphere("clash_flare", 0.6, (0.9, 0.6, 1.6), k.glow_falloff("flare_m", (1.0, 0.92, 0.7), 1.5, 2.0), seg=16)
    flare.visible_shadow = False
    k.tag(flare, "flare")

    k.light("POINT", (VC[0], VC[1], 3.0), color=(0.16, 0.82, 1.0), energy=6000, size=3.0)
    k.light("POINT", (1.0, -3.4, 2.4), color=(1.0, 0.8, 0.35), energy=300, size=0.5)

    k.camera((0.0, -13.0, 17.0), (3.0, 1.0, 0.0), lens=24)
    k.post(mist=(30, 140, (0.4, 0.42, 0.44), 0.15), bloom=0.6, contrast=12, saturation=1.12, vignette=0.25)
