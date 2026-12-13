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
    5: 'partial: warm sand left vs electric cyan vortex right splits well, but the sand is pale not gold, the ocean is teal not abyssal navy, and the fist reads as a block',
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.06, 0.14, 0.24), horizon=(0.45, 0.48, 0.52), ground=(0.04, 0.1, 0.16), strength=1.0,
                sun_dir=(-0.7, 0.5, 0.5), sun_color=(1.0, 0.85, 0.55), sun_glow=2.0, glow_size=0.2)
    k.sun(azimuth=-85, elevation=38, color=(1.0, 0.86, 0.56), strength=5.0, angle=2.5)

    # Split floor: warm desert sandstone on left, deep abyssal navy ocean on right
    sand_m = k.mat_noise("desert_stone", (0.58, 0.42, 0.22), (0.78, 0.58, 0.32), scale=0.35, rough=0.82, bump=0.45)
    abyss_m = k.mat_noise("abyss_ocean", (0.02, 0.08, 0.16), (0.04, 0.18, 0.28), scale=0.45, rough=0.12, bump=0.25)
    g1 = k.box("sand_floor", (60.0, 80.0, 0.4), (-29.0, 4.0, -0.2), sand_m)
    g2 = k.box("ocean_floor", (60.0, 80.0, 0.4), (29.0, 4.0, -0.25), abyss_m)
    for o in (g1, g2):
        k.tag(o, "ground")

    # Colossal sandstone earth-giant forearm & fist slamming from the left
    rock_col = k.mat_noise("earth_colossus", (0.62, 0.44, 0.24), (0.82, 0.6, 0.34), scale=0.3, rough=0.85, bump=0.7)
    EG = [
        k.cyl("giant_forearm", 2.4, 13.0, (-14.5, 4.0, 3.8), rock_col, seg=14, r2=1.9, rot=(0, 84, -12)),
        k.box("giant_fist", (4.2, 4.4, 3.6), (-3.2, 2.2, 1.8), rock_col, rot=(10, -15, -12)),
    ]
    for f in range(4):
        EG.append(k.box(f"knuckle_{f}", (1.1, 0.9, 1.4), (-1.4, 0.8 + f * 0.95, 1.4), rock_col, rot=(0, 22, -12)))
    EG.append(A.solid_clouds((-3.5, 2.2, 0.8), (3.0, 2.8, 0.6), n=9, r=(1.1, 2.1), c1=(0.68, 0.5, 0.28),
                             c2=(0.88, 0.68, 0.4), seed=145, emit=0.45, name="sand_plume"))
    for o in EG:
        k.tag(o, "earth_giant")

    # Swirling abyssal ocean whirlpool vortex & helical water ribbons on the right
    foam_em = k.emission("cyan_foam", (0.18, 0.85, 1.0), 8.0)
    water_r = k.mat_noise("tidal_wave", (0.04, 0.28, 0.42), (0.14, 0.62, 0.78), scale=0.6, rough=0.14, bump=0.35)
    OV = []
    for r, z in [(2.2, 0.1), (3.8, 0.25), (5.6, 0.45), (7.6, 0.75)]:
        OV.append(k.torus(f"vortex_{r}", r, 0.28, (5.5, 2.8, z), water_r, seg=56, minor=8))
        OV.append(k.torus(f"vfoam_{r}", r * 0.96, 0.09, (5.5, 2.8, z + 0.18), foam_em, seg=56, minor=6))
    for w in range(4):
        pts = [(5.5 + math.cos(t + w * 1.5) * (2.5 + t * 1.2), 2.8 + math.sin(t + w * 1.5) * (2.5 + t * 1.2), 0.2 + t * 0.65)
               for t in [i * 0.45 for i in range(10)]]
        OV.append(k.ribbon(f"helix_{w}", pts, [0.4 + j * 0.12 for j in range(10)], foam_em if w % 2 else water_r, up=(0, 0, 1)))
    for o in OV:
        k.tag(o, "ocean_vortex")

    # Human-scale warrior with golden circular rune shield at the impact center
    h = k.hero("arjuna", (0.5, 2.0, 0.05), face=-75, pose_name="braced", scale=1.0, tag_name="hero")
    rune_em = k.emission("rune_shield", (1.0, 0.82, 0.34), 14.0)
    sh1 = k.torus("shield_ring", 1.35, 0.06, (0.5, 2.0, 1.4), rune_em, rot=(45, -35, 0), seg=48, minor=6)
    sh2 = k.disc("shield_disc", 1.32, (0.5, 2.0, 1.4), k.glow_falloff("rune_fill", (1.0, 0.78, 0.28), 5.0, 1.2), rot=(45, -35, 0), seg=48)
    sh1.visible_shadow = sh2.visible_shadow = False
    for o in (sh1, sh2):
        k.tag(o, "hero")

    k.light("POINT", (5.5, 2.8, 3.5), color=(0.18, 0.85, 1.0), energy=1800, size=1.5)
    k.light("POINT", (0.5, 2.0, 2.0), color=(1.0, 0.8, 0.35), energy=650, size=0.8)

    k.camera((-1.5, -13.5, 17.5), (0.8, 2.5, 0.8), lens=24)
    k.post(mist=(20, 110, (0.32, 0.42, 0.52), 0.3), bloom=0.75, contrast=10, saturation=1.12, vignette=0.22)
