"""CON-0185 OTS foreground silhouette: sculpted recurve bow held left-of-center against glowing sunset sea of clouds."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Silhouette Recurve Bow Against Sunset Cloud Sea"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sculpted recurve bow held in silhouette left-of-center", src="description / assets", tags=["bow"], min=0.02, where="left"),
    dict(item="Foreground archer shoulder/arm silhouette holding the bow", src="description / camera", tags=["archer"], min=0.06, where="left"),
    dict(item="Molten amber-gold sunset sun cresting behind the bow grip", src="lighting", tags=["sun"], min=0.015),
    dict(item="Endless glowing sunset sea of clouds below the horizon", src="description / lighting", tags=["clouds"], min=0.12),
    dict(item="Low-angle OTS medium silhouette framing", src="camera", cam=dict(lens_min=26, lens_max=45)),
    dict(item="Intense sunset backlighting carving razor golden rim highlights along bow limbs", src="lighting", visual=True),
    dict(item="Epic serene sunset look with umber-black silhouette vs saffron-amber cloud glow", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import moves
    from bows import Bow
    import _agent3
    rnd = random.Random(42)
    k.render_setup(samples=20, style="3d", exposure=-0.2)
    k.world_sky(zenith=(0.11, 0.045, 0.075), horizon=(0.95, 0.44, 0.11), ground=(0.07, 0.025, 0.015),
                strength=1.05, sun_dir=(0, 1, 0.1), sun_color=(1.0, 0.78, 0.34), sun_glow=2.4, glow_size=0.22)

    # Endless sunset sea of clouds (layered displaced cloud banks + glowing horizon mist)
    cloud_m = k.mat_noise("sunset_clouds", (0.14, 0.05, 0.04), (0.62, 0.24, 0.08), scale=0.35, rough=0.92, bump=0.35)
    cloud_rim = k.mat_noise("cloud_gold", (0.35, 0.12, 0.05), (0.95, 0.48, 0.14), scale=0.5, rough=0.85, emit=(0.9, 0.38, 0.08), emit_strength=0.45)
    for row, (y, z, h, w) in enumerate(((12, -1.2, 2.2, 34), (24, -0.6, 3.2, 60), (42, 0.2, 4.5, 110), (68, 1.0, 6.0, 180))):
        m = cloud_rim if row >= 2 else cloud_m
        c = k.mountains((0, y, z), w, h, depth=8, m=m, seed=row + 10, name=f"cloud_sea_{row}", peaks=9)
        k.tag(c, "clouds")
    sea_floor = k.plane("cloud_floor", 240, 180, (0, 70, -1.6), cloud_m)
    k.tag(sea_floor, "clouds")

    # Blazing sunset sun cresting the cloud bank behind the bow grip
    cam_pos = (0.45, -2.45, 1.42)
    sun_halo = k.halo((-0.15, 44.0, 3.6), 4.8, (1.0, 0.78, 0.32), strength=18.0, face_to=cam_pos, rings=1, rays=12, name="sunset_sun")
    k.tag(sun_halo, "sun")
    for r in k.light_rays((-0.15, 42.0, 3.6), (0.0, 0.0, 1.3), n=10, length=40, spread=14, width=(0.4, 1.8),
                          color=(1.0, 0.65, 0.22), strength=2.2, seed=9, name="sunset_rays"):
        k.tag(r, "clouds")

    # Foreground archer silhouette & sculpted recurve bow left-of-center
    sil = k.silhouette_mat("archer_sil", (0.015, 0.01, 0.01))
    arj = k.hero("arjuna", (-0.48, 0.0, 0.0), face=-16, pose_name="stand", tag_name="archer", silhouette=sil)
    arj.reset()
    moves.bow_draw(arj, 1.35)
    arj.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.set_mat(arj.rig, sil)
    _agent3.no_hero_subsurf()

    bow = Bow.gandiva()
    bow.attach(arj)
    bow.draw_to(moves.bow_string_point(arj), bpy.context.scene.frame_current)
    # Dark specular rim material on bow limbs so backlight catches golden edge highlight
    k.set_mat(bow.obj, k.mat("bow_rim", (0.025, 0.018, 0.012), rough=0.22, metal=0.85, spec=0.9))
    k.tag(bow.obj, "bow")

    # Subtle drifting atmospheric dust motes
    k.tag(k.motes((-0.2, 2.5, 1.6), (2.2, 2.5, 1.2), n=90, r=(0.005, 0.014), color=(1.0, 0.72, 0.28), strength=7.0, seed=3), "clouds")

    # Intense golden-hour sunset backlight carving razor rim highlights
    k.sun(azimuth=176, elevation=7, color=(1.0, 0.64, 0.22), strength=6.5, angle=2.5)
    k.light("SPOT", (-0.3, 4.5, 2.1), color=(1.0, 0.68, 0.25), energy=2400, size=0.6, target=(-0.35, 0.0, 1.5), spot=42)

    k.camera(cam_pos, (-0.15, 2.0, 1.55), lens=35)
    k.post(mist=(12, 72, (0.88, 0.42, 0.14), 0.55), bloom=0.8, bloom_threshold=0.78, contrast=12, vignette=0.35)
