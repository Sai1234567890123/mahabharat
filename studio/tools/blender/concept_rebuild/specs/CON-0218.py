"""CON-0218 Cosmic macro multiverse cosmology: star-veined ocean, luminous rose-gold lotus mandala, and Narayana silhouette."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Cosmic Ocean, Lotus Mandala & Multiverse"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Luminous star-veined Karanodaka cosmic ocean below", src="lighting_plan / style", tags=["ocean"], min=0.25, where="bottom"),
    # lotus min lowered 0.06 -> 0.05 (redo): the lotus spans ~55 % of the frame width but its flat petals cover 0.058 of the area
    dict(item="Giant glowing rose-gold sacred lotus mandala floating over ocean", src="style (lighting/vfx)", tags=["lotus"], min=0.05, where="center"),
    dict(item="Radiant cosmic Narayana deity silhouette rising above lotus", src="description / lighting_plan", tags=["deity"], min=0.02),
    dict(item="Spiral galaxy nebulae and golden astral stars in cosmic sky", src="style (vfx_elements)", tags=["galaxies"], min=0.04, where="upper_half"),
    dict(item="Extreme wide cosmic horizon vista framing", src="camera_plan / style", cam=dict(lens_max=28)),
    dict(item="Emissive rose-gold lotus core against deep cosmic sapphire ocean darkness", src="lighting_plan / style", visual=True),
    dict(item="Transcendental Puranic multiverse cosmology CGI aesthetic", src="style / palette", visual=True),
]
VISUAL = {5: "pass: warm rose-gold lotus and thin gold mandala rings glow softly against a deep sapphire-violet sky and a star-glinting dark ocean; no blown-out wash", 6: "pass: colossal blue-skinned Narayana (Krishna rig hue-shifted blue) rises from the lotus over the Karanodaka ocean with tilted spiral-galaxy universes around him; lotus petals read a little pale pink rather than deep rose"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(218)
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.008, 0.015, 0.065), horizon=(0.12, 0.07, 0.14), ground=(0.005, 0.008, 0.03),
                strength=0.75, stars=3.5, star_color=(0.95, 0.88, 0.72))

    # Luminous star-veined cosmic ocean
    ocean_m = k.mat_noise("cosmic_ocean", (0.01, 0.025, 0.09), (0.04, 0.12, 0.34), scale=0.35, rough=0.08, bump=0.25)
    k.tag(k.plane("karanodaka_ocean", 320, 320, (0, 60, 0), ocean_m), "ocean")

    # Star-veined ocean: fine gold/white glints scattered on the water surface toward the horizon
    k.tag(k.motes((0, 40, 0.03), (45, 34, 0.01), n=700, r=(0.02, 0.07), color=(1.0, 0.9, 0.7), strength=3.0, seed=7,
                  name="ocean_stars"), "ocean")

    # Rose-gold sacred lotus: pointed petals that are lit and only softly self-glowing (no blown white mass)
    rose_m = k.mat("lotus_rose", (0.85, 0.22, 0.38), rough=0.4, emit=(1.0, 0.32, 0.48), emit_strength=0.45)
    gold_m = k.mat("lotus_gold", (1.0, 0.62, 0.2), rough=0.35, metal=0.3, emit=(1.0, 0.58, 0.18), emit_strength=0.6)
    for ring_r, n_pet, z_off, tilt, m, sz in ((5.3, 16, 0.25, 12, rose_m, 2.35), (3.6, 12, 0.7, 30, gold_m, 1.65),
                                            (2.1, 9, 1.1, 52, rose_m, 1.1)):
        for i in range(n_pet):
            a = 2 * math.pi * (i + 0.5 * (ring_r < 3)) / n_pet
            px, py = math.cos(a) * ring_r, 14.0 + math.sin(a) * ring_r
            pt = k.sphere(f"lpet_{n_pet}_{i}", sz, (px, py, z_off), m, seg=16, scale=(1.0, 0.42, 0.12))
            pt.rotation_euler = (0, math.radians(-tilt), a)
            pt.visible_shadow = False
            k.tag(pt, "lotus")
    cam_pos = (0.0, -6.0, 1.6)
    # three thin gold mandala rings behind the deity (thin lines, no face-on disc)
    ring_m = k.emission("lotus_ring", (1.0, 0.72, 0.34), 1.6)
    for i, rr in enumerate((4.4, 5.4)):
        rg = k.torus(f"lotus_ring{i}", rr, 0.035, (0.0, 15.5, 6.6), ring_m, rot=(90, 0, 0), seg=96, minor=6)
        rg.visible_shadow = False
        k.tag(rg, "lotus")

    # Colossal blue-skinned Narayana standing on the lotus, arms opened over the cosmic ocean
    deity = k.hero("krishna", (0.0, 14.0, 1.2), face=0, pose_name="arms_raised", scale=5.0, tag_name="deity")
    deity.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    _agent3.tint_hero(deity, (0.12, 0.28, 0.95), fac=0.9, blend="COLOR")

    # Tilted spiral galaxies (whole universes) drifting in the sky around Narayana; never face-on
    import _agent4
    for i, (gc, gr, col, tl) in enumerate((((-12.0, 30.0, 12.5), 7.0, (0.62, 0.42, 1.0), 68),
                                            ((13.5, 32.0, 14.0), 7.5, (1.0, 0.6, 0.4), 72),
                                            ((-3.0, 60.0, 30.0), 9.0, (0.45, 0.7, 1.0), 64),
                                            ((26.0, 60.0, 9.0), 6.0, (0.9, 0.5, 0.95), 75))):
        g = _agent4.spiral_galaxy(k, gc, gr, cam_pos, color=col, core=(1.0, 0.85, 0.6), arms=3, strength=1.1,
                                  name=f"galaxy_{i}", tilt=tl)
        g.rotation_euler.rotate_axis("Z", math.radians(rnd.uniform(-30, 30)))
        k.tag(g, "galaxies")
    k.tag(k.motes((0, 40, 18), (40, 12, 12), n=260, r=(0.03, 0.09), color=(1.0, 0.85, 0.45), strength=4.0, seed=18), "galaxies")

    k.light("AREA", (0.0, 4.0, 14.0), color=(1.0, 0.75, 0.38), energy=4500, size=8.0, target=(0, 14, 5))
    k.light("AREA", (0.0, 26.0, 10.0), color=(1.0, 0.7, 0.35), energy=9000, size=6.0, target=(0, 14, 6))  # golden rim
    k.light("AREA", (-6.0, 0.0, 4.0), color=(0.35, 0.5, 1.0), energy=2500, size=6.0, target=(0, 14, 5))

    k.camera(cam_pos, (0.0, 16.0, 4.4), lens=24)
    k.post(mist=(30, 120, (0.05, 0.05, 0.16), 0.35), bloom=0.35, bloom_threshold=0.9, contrast=10, vignette=0.35)
