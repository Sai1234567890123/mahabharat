"""CON-0278 Krishna Leela river-skimming action: dynamic parallel camera skimming inches above churning
midnight-blue Yamuna water as blue-skinned Krishna glides forward with flowing saffron-cream silk drapery,
his hand trailing crisp white water spray and sparkling bokeh motes."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "River-Skimming Krishna: Midnight-Blue Waves and Trailing Spray"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Cobalt-blue Krishna skimming dynamically inches above the river", src="original_shot_description / lighting_plan", tags=["krishna"], min=0.06),
    dict(item="Churning midnight-blue Yamuna water surface with reflections", src="original_shot_description / lighting_plan", tags=["water"], min=0.18, where="bottom"),
    dict(item="Crisp white water-splash foam trail behind Krishna's hand", src="original_shot_description / lighting_plan", tags=["spray"], min=0.012),
    dict(item="Floating sparkling water-droplet bokeh motes", src="style vfx_elements", tags=["motes"], min=0.002),
    dict(item="Low wave-skimming parallel tracking camera", src="camera_plan / style", cam=dict(z_max=0.8)),
    dict(item="Deep sapphire midnight-blue water, white spray foam, celestial blue skin, and warm golden-cream saffron silk rim", src="lighting_plan", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(278)
    k.render_setup(samples=20, style="3d", exposure=0.15)
    k.world_sky(zenith=(0.02, 0.05, 0.16), horizon=(0.06, 0.18, 0.36), ground=(0.01, 0.03, 0.09), strength=1.25,
                sun_dir=(0.4, 0.85, 0.35), sun_color=(1.0, 0.86, 0.58), sun_glow=1.1, glow_size=0.35)
    k.sun(azimuth=155, elevation=22, color=(1.0, 0.86, 0.6), strength=3.2, angle=6)
    # churning midnight-blue water surface with displaced swells
    water_m = k.mat_noise("midnight_yamuna", (0.01, 0.04, 0.14), (0.04, 0.15, 0.32), scale=1.4, rough=0.06, bump=0.45)
    water = k.plane("yamuna_waves", 180, 180, (0, 20, 0), water_m)
    k.displace(water, strength=0.22, size=1.6, seed=278)
    k.tag(water, "water")
    # Krishna skimming low above the water, leaning forward with trailing saffron silk
    kr = k.hero("krishna", (0.0, 0.6, 0.28), -35, "levitate", scale=1.02, tag_name="krishna")
    kr.rig.rotation_euler = (math.radians(-26), math.radians(14), math.radians(-35))
    silk_m = k.mat("golden_cream_silk", (1.0, 0.72, 0.25), rough=0.35, emit=(1.0, 0.62, 0.15), emit_strength=0.35)
    pita = k.ribbon("skim_silk", [(0.1, 0.7, 0.95), (0.7, 1.35, 1.15), (1.45, 2.05, 0.92)], [0.22, 0.35, 0.08], silk_m, up=(0, 0, 1))
    k.tag(pita, "krishna")
    # crisp white water-splash foam trail & cresting spray beads
    foam_m = k.mat("white_spray", (0.9, 0.95, 1.0), rough=0.2, emit=(0.8, 0.92, 1.0), emit_strength=0.6)
    spray = [
        k.ribbon("wake_trail", [(-0.45, 0.1, 0.06), (0.15, 0.7, 0.14), (0.85, 1.5, 0.28), (1.7, 2.5, 0.12)],
                 [0.14, 0.32, 0.45, 0.2], foam_m, up=(0, 0, 1)),
    ]
    for i in range(42):
        t = i / 41
        sx = -0.4 + t * 2.2 + rnd.uniform(-0.25, 0.25)
        sy = 0.05 + t * 2.4 + rnd.uniform(-0.25, 0.25)
        sz = 0.05 + math.sin(t * math.pi) * 0.55 + rnd.uniform(-0.08, 0.18)
        spray.append(k.sphere(f"drop{i}", rnd.uniform(0.02, 0.055), (sx, sy, sz), foam_m, seg=8))
    for o in spray:
        k.tag(o, "spray")
    mt = k.motes((0.0, 0.8, 0.8), (2.2, 2.0, 0.8), n=120, r=(0.008, 0.02), color=(0.7, 0.92, 1.0), strength=8.0, seed=278)
    k.tag(mt, "motes")
    k.light("AREA", (1.2, 2.5, 2.2), color=(1.0, 0.84, 0.5), energy=550, size=2.0, target=(0, 0.6, 0.9))
    k.light("AREA", (-1.8, -1.5, 1.2), color=(0.25, 0.65, 1.0), energy=220, size=2.5, target=(0, 0.6, 0.8))
    k.camera((-1.65, -2.35, 0.36), (0.15, 0.85, 0.85), lens=34, roll=-7, dof_target=(0.0, 0.6, 0.9), fstop=4.0)
    k.post(mist=(8, 55, (0.04, 0.12, 0.28), 0.5), bloom=0.45, bloom_threshold=1.1, vignette=0.3, contrast=10, saturation=1.18)
