"""CON-0288 Brahmashira aftermath / nocturnal demon-scale monumental reveal: steep low-angle tilt-up of a towering
jagged obsidian titan silhouette with great swept horns and wings punctured by intense glowing molten-red fissures
against a pale ash-white overcast fog sky."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Obsidian Spire-Titan Silhouette with Glowing Molten Fissures"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Towering pitch-black jagged horned titan/spire silhouette", src="original_shot_description / lighting_plan", tags=["titan"], min=0.14),
    dict(item="Glowing crimson-orange molten fissures puncturing the obsidian body", src="original_shot_description / lighting_plan", tags=["fissures"], min=0.015),
    dict(item="Cracked scorched obsidian ridge ground", src="story_purpose", tags=["ground"], min=0.08),
    dict(item="Volumetric glowing crimson-orange ember trails rising through the fog", src="style / lighting_plan", tags=["embers"], min=0.003),
    dict(item="Steep low-angle tilt-up emphasizing monumental verticality", src="camera_plan", cam=dict(z_max=1.2, pitch_min=15, lens_max=28)),
    dict(item="High-contrast obsidian black silhouette against pale ash-white foggy sky punctured by magma-red cracks", src="lighting_plan", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(288)
    k.render_setup(samples=20, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.45, 0.47, 0.49), horizon=(0.78, 0.78, 0.76), ground=(0.04, 0.03, 0.03), strength=1.25)
    k.sun(azimuth=175, elevation=30, color=(0.95, 0.94, 0.92), strength=1.6, angle=25)
    # scorched cracked obsidian ground
    g_m = a4.magma_mat(k, "ground_fissure", rock=(0.008, 0.008, 0.009), lava=(1.0, 0.16, 0.03), strength=5.0, scale=1.2, width=0.035)
    k.tag(k.plane("obsidian_ground", 220, 220, (0, 25, 0), g_m), "ground")
    # towering jagged obsidian spire/titan silhouette (horned monolith + wings + molten fissures)
    obs_m = a4.magma_mat(k, "titan_magma", rock=(0.005, 0.005, 0.006), lava=(1.0, 0.14, 0.02), strength=14.0, scale=1.8, width=0.045)
    eye_m = k.emission("titan_red_eye", (1.0, 0.22, 0.04), 22.0)
    ti = [
        k.cyl("titan_base", 3.6, 10.5, (0.0, 8.0, 0.0), obs_m, seg=10, r2=2.0),
        k.sphere("titan_torso", 3.2, (0.0, 8.0, 9.2), obs_m, seg=18, scale=(1.1, 0.75, 1.35)),
        k.sphere("titan_head", 1.5, (0.0, 7.6, 13.6), obs_m, seg=16, scale=(0.85, 0.9, 1.2)),
    ]
    for sx in (-1, 1):
        # great jagged horns & swept wing spires framing the sky
        ti.append(a4.tube(k, [(sx * 0.7, 7.6, 14.5), (sx * 2.2, 7.4, 16.8), (sx * 1.4, 7.2, 19.2)], 0.55, 0.06, obs_m, name=f"horn{sx}"))
        ti.append(k.ribbon(f"wing{sx}", [(sx * 2.2, 8.4, 10.5), (sx * 6.8, 9.2, 14.2), (sx * 9.5, 9.6, 11.2), (sx * 5.2, 8.8, 7.2)],
                           [1.8, 2.6, 1.4, 0.6], obs_m, up=(0, 1, 0)))
        ti.append(k.sphere(f"t_eye{sx}", 0.22, (sx * 0.48, 6.25, 13.8), eye_m, seg=10, scale=(1.4, 0.5, 0.6)))
    for o in ti[:3]:
        k.displace(o, strength=0.65, size=1.4, seed=288)
    for o in ti:
        k.tag(o, "titan")
    # intense molten-red core fissure ribbons running down the chest and spire
    fis_m = k.emission("molten_fissure", (1.0, 0.18, 0.03), 18.0)
    fiss = [
        k.ribbon("chest_fissure", [(0.0, 5.4, 11.8), (-0.4, 5.3, 9.4), (0.3, 5.4, 6.8), (-0.2, 5.6, 3.6)],
                 [0.14, 0.34, 0.28, 0.16], fis_m, up=(0, 1, 0)),
        k.ribbon("branch_l", [(-0.4, 5.3, 9.4), (-1.8, 5.6, 10.6), (-2.9, 6.0, 11.2)], [0.16, 0.1, 0.03], fis_m, up=(0, 1, 0)),
        k.ribbon("branch_r", [(0.3, 5.4, 6.8), (1.9, 5.8, 7.8), (3.1, 6.4, 8.5)], [0.16, 0.1, 0.03], fis_m, up=(0, 1, 0)),
    ]
    for o in fiss:
        o.visible_shadow = False
        k.tag(o, "fissures")
    em = k.motes((0.0, 5.5, 5.5), (6.5, 4.0, 6.5), n=260, r=(0.015, 0.045), color=(1.0, 0.28, 0.05), strength=14.0, seed=288)
    k.tag(em, "embers")
    k.light("POINT", (0.0, 4.5, 8.5), color=(1.0, 0.2, 0.04), energy=3500, size=1.5)
    k.camera((0.0, -9.5, 0.72), (0.0, 7.5, 7.8), lens=22)
    k.post(mist=(10, 55, (0.76, 0.77, 0.75), 0.62), bloom=0.75, bloom_threshold=1.0, vignette=0.35, contrast=14, saturation=1.15)
