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
VISUAL = {5: "partial: pale ash-grey fog sky, a horned titan rooted on a jagged mound with a blazing crimson-orange chest fissure and red ember motes read as high contrast; the body is dark red-brown under a dense orange crack web, not pitch black"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(288)
    k.render_setup(samples=20, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.45, 0.47, 0.49), horizon=(0.78, 0.78, 0.76), ground=(0.04, 0.03, 0.03), strength=1.25)
    k.sun(azimuth=175, elevation=30, color=(0.95, 0.94, 0.92), strength=1.6, angle=25)
    # scorched cracked obsidian ground
    g_m = a4.magma_mat(k, "ground_fissure", rock=(0.008, 0.008, 0.009), lava=(1.0, 0.16, 0.03), strength=4.0, scale=0.6, width=0.02)
    k.tag(k.plane("obsidian_ground", 220, 220, (0, 25, 0), g_m), "ground")
    # towering jagged obsidian spire/titan silhouette (horned monolith + wings + molten fissures)
    obs_m = a4.magma_mat(k, "titan_magma", rock=(0.005, 0.005, 0.006), lava=(1.0, 0.14, 0.02), strength=4.0, scale=1.1, width=0.012)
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
    # jagged obsidian pedestal mound rooting the titan in the ground (no floating base)
    import bpy
    ped = k.sphere("titan_pedestal", 1.0, (0.0, 8.5, 0.0), obs_m, seg=24, scale=(5.2, 3.6, 3.4))
    bpy.context.view_layer.objects.active = ped
    ped.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ped.select_set(False)
    k.displace(ped, strength=0.55, size=1.0, seed=2881)
    ti.append(ped)
    for o in ti:
        k.tag(o, "titan")
    # jagged scorched obsidian ridge rocks in the foreground, framing the titan's base
    rock_m = a4.magma_mat(k, "ridge_magma", rock=(0.006, 0.006, 0.007), lava=(1.0, 0.16, 0.03), strength=3.0, scale=0.9, width=0.015)
    for i, (x, y, r, h) in enumerate([(-5.2, 0.5, 2.2, 1.6), (5.6, 1.5, 2.6, 2.0), (-8.5, 4.0, 3.0, 2.6), (8.8, 5.0, 3.2, 2.4), (-2.6, -2.5, 1.1, 0.6), (3.0, -2.0, 1.2, 0.7)]):
        r_o = k.sphere(f"ridge{i}", 1.0, (x, y, 0.0), rock_m, seg=20, scale=(r, r * 0.8, h))
        bpy.context.view_layer.objects.active = r_o
        r_o.select_set(True)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        r_o.select_set(False)
        k.displace(r_o, strength=0.45, size=0.8, seed=288 + i)
        k.tag(r_o, "ground")
    # intense molten-red core fissure ribbons running down the chest and spire
    fis_m = k.emission("molten_fissure", (1.0, 0.18, 0.03), 18.0)
    fiss = [
        k.ribbon("chest_fissure", [(0.0, 5.3, 11.8), (-0.4, 4.85, 9.4), (0.3, 4.7, 6.8), (-0.2, 4.3, 3.6), (0.2, 4.0, 0.4)],
                 [0.3, 0.72, 0.6, 0.45, 0.2], fis_m, up=(0, 1, 0)),
        k.ribbon("branch_l", [(-0.4, 4.85, 9.4), (-1.8, 5.0, 10.6), (-2.9, 5.4, 11.2)], [0.36, 0.22, 0.06], fis_m, up=(0, 1, 0)),
        k.ribbon("branch_r", [(0.3, 4.7, 6.8), (1.9, 4.95, 7.8), (3.1, 5.5, 8.5)], [0.36, 0.22, 0.06], fis_m, up=(0, 1, 0)),
    ]
    for o in fiss:
        o.visible_shadow = False
        k.tag(o, "fissures")
    em = k.motes((0.0, 5.5, 5.5), (6.5, 4.0, 6.5), n=320, r=(0.04, 0.1), color=(1.0, 0.3, 0.06), strength=9.0, seed=288)
    k.tag(em, "embers")
    k.light("POINT", (0.0, 4.5, 8.5), color=(1.0, 0.2, 0.04), energy=300, size=1.5)
    k.camera((0.0, -11.0, 1.1), (0.0, 7.5, 7.4), lens=20)
    k.post(mist=(10, 55, (0.76, 0.77, 0.75), 0.62), bloom=0.45, bloom_threshold=1.0, vignette=0.35, contrast=14, saturation=1.15)
