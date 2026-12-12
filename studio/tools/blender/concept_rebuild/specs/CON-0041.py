"""CON-0041 Divyastra Ground Shockwave Pulse: wide low horizon shot as expanding luminous horizontal shockwave rings
skim across tall grass while a hero invokes an Astra beneath dark twilight trees. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Divyastra Ground Shockwave Pulse"
CHECKLIST = [
    dict(item="Expanding luminous horizontal shockwave rings skimming the grass", src="description / vfx", tags=["shockwave"], min=0.025, where="bottom"),
    dict(item="Hero invoking the Astra at center beneath the trees", src="description / animation", tags=["hero"], min=0.02, where="center"),
    dict(item="Tall grass catching shockwave rim bounce", src="description / assets", tags=["grass"], min=0.10, where="bottom"),
    dict(item="Dark twilight trees framing the invocation", src="description", tags=["trees"], min=0.12),
    dict(item="Wide low horizon camera", src="camera", cam=dict(lens_max=28, z_max=1.0)),
    dict(item="Luminous saffron-magenta shockwave rings lighting grass & bark", src="lighting", visual=True),
    dict(item="Mystical supernatural forest ritual resonance", src="story / vfx", visual=True),
]
TARGET_CELL = (12, 5)
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.015, 0.015, 0.05), horizon=(0.09, 0.045, 0.16), ground=(0.015, 0.012, 0.03), strength=0.75)
    k.sun(azimuth=180, elevation=7, color=(0.35, 0.35, 0.72), strength=0.7)
    k.ground(c1=(0.025, 0.025, 0.045), c2=(0.045, 0.04, 0.07), scale=0.6)

    # Tall grass field catching horizontal shockwave rim bounce
    grass_m = k.mat("shock_grass_m", (0.06, 0.07, 0.10), rough=0.65, spec=0.6)
    k.tag(k.grass((0.0, 3.0, 0.0), (13, 9), n=5500, h=(0.40, 0.95), m=grass_m, seed=41, lean=0.32), "grass")

    # Dark twilight trees behind & flanking
    bark = k.mat_noise("twilight_bark", (0.04, 0.035, 0.05), (0.08, 0.065, 0.10), scale=3.0, rough=0.9, bump=0.6)
    leaf = k.mat("twilight_leaf", (0.025, 0.03, 0.055), rough=0.88)
    for i, (tx, ty, th) in enumerate(((-6.8, 10.5, 11), (0.0, 12.0, 12), (7.0, 10.5, 11))):
        tr, ca = k.tree((tx, ty, 0.0), h=th, trunk_r=0.95, canopy_r=7.2, bark=bark, leaf=leaf, seed=41 + i, roots=8, name=f"twi_tree{i}")
        k.tag(tr, "trees"); k.tag(ca, "trees")

    # Hero invoking Astra at center
    k.hero("arjuna", (0.0, 6.0, 0.0), face=0, pose_name="arms_raised", tag_name="hero")

    # Expanding luminous horizontal shockwave rings skimming across grass
    s1 = k.shock_rings((0.0, 6.0, 0.38), [2.0, 4.2, 6.6], color=(1.0, 0.52, 0.22), strength=22.0, thick=0.055, name="pulse_saffron")
    s2 = k.shock_rings((0.0, 6.0, 0.52), [3.1, 5.5], color=(0.82, 0.30, 0.95), strength=16.0, thick=0.04, name="pulse_violet")
    for o in s1 + s2:
        k.tag(o, "shockwave")

    # Low dynamic bounce lights skimming foliage and tree trunks
    k.light("POINT", (0.0, 4.5, 0.75), color=(1.0, 0.48, 0.20), energy=2200, size=1.5)
    k.light("POINT", (0.0, 6.0, 1.5), color=(0.85, 0.35, 0.95), energy=1400, size=1.2)
    k.light("POINT", (-3.5, 2.5, 0.6), color=(1.0, 0.55, 0.25), energy=650, size=1.0)
    k.light("POINT", (3.5, 2.5, 0.6), color=(0.80, 0.35, 0.95), energy=650, size=1.0)

    k.camera((0.0, -4.5, 0.65), (0.0, 6.0, 1.75), lens=24)
    k.post(mist=(6, 42, (0.14, 0.09, 0.24), 0.38), bloom=1.0, bloom_threshold=0.80, vignette=0.4, contrast=11, saturation=1.15)
