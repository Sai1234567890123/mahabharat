"""CON-0119 Gurukul reed-field standoff: young Arjuna and a rival sparring partner face off in profile in a sea of tall
kash grass, the low golden-hour sun sitting dead centre between them on a low horizon. Rim-lit umber silhouettes, cream
plumes glowing translucent, golden dust kicked up at their feet; painterly cinemascope look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Kash-Grass Standoff at the Gurukul"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two warriors facing off in profile (medium-wide two-shot)", src="original_shot_description", tags=["arjuna", "rival"], min=0.01),
    dict(item="Tall kash grass with cream plumes", src="original_shot_description / palette", tags=["grass"], min=0.15),
    dict(item="Low golden sun centred behind the fighters", src="style.lighting", tags=["sun"], min=0.003, where="center"),
    dict(item="Kicked-up golden dust", src="vfx_elements", tags=["dust"], min=0.01),
    dict(item="Low-angle horizontal framing, horizon low, sky luminous", src="camera_angle", cam=dict(z_max=1.2, pitch_min=0)),
    dict(item="Golden-hour backlight, rim-lit umber silhouettes, warm ochre/amber/cream palette", src="lighting_plan / palette", visual=True),
    dict(item="Painterly brushstroke sky and grass texture", src="art_style", visual=True),
]
VISUAL = {5: "pass: low golden sun haloed dead centre between the two profile fighters, warm ochre-cream haze, rim-lit umber silhouettes and amber kash grass in the foreground", 6: "partial: kuwahara gives a soft painted sky and dust, but the grass reads as flat posterized blades rather than brushstrokes, the dust band is a pale wall hiding the fighters' legs, and the cream plumes lack the translucent glow"}


def build(k):
    import bpy
    from mathutils import Vector
    rnd = random.Random(119)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.22, 0.32, 0.36), horizon=(1.0, 0.62, 0.25), ground=(0.3, 0.18, 0.08), strength=1.1,
                sun_dir=(0.0, 1.0, 0.04), sun_color=(1.0, 0.7, 0.3), sun_glow=2.5, glow_size=0.012)
    k.sun(azimuth=180, elevation=4, color=(1.0, 0.62, 0.28), strength=4.0, angle=1.5)
    k.ground(size=600, c1=(0.3, 0.18, 0.08), c2=(0.45, 0.3, 0.14), scale=0.4, bump=0.3)
    # sun disc low on the horizon between them, with a soft flare
    k.tag(k.sphere("sun_disc", 12, (0, 320, 30), k.emission("sun_m", (1.0, 0.85, 0.5), 8), seg=24), "sun")
    cam = Vector((0, -6.0, 0.75))
    k.tag(k.halo((0, 300, 29), 18, color=(1.0, 0.7, 0.3), strength=1.2, face_to=tuple(cam), rays=12, name="flare"), "flare")
    # far tree line and soft clouds
    far = k.mat("far_m", (0.35, 0.2, 0.1), 0.9)
    k.tag(k.mountains((0, 260), 500, 14, depth=10, m=far, seed=3, name="far_hills"), "hills")
    cl = k.mat("cloud_m", (1.0, 0.75, 0.45), 1.0, emit=(1.0, 0.65, 0.3), emit_strength=0.8)
    import _agent2 as A
    k.tag(A.cloud_bank((0, 330, 45), (200, 10, 8), n=14, r=(10, 22), m=cl, seed=5, name="clouds", squash=0.35, disp=4), "clouds")
    # kash grass: dense stems plus cream plumes (translucent, faintly emissive so they glow when backlit)
    stem = k.mat("stem_m", (0.45, 0.32, 0.14), 0.8)
    plume = k.mat("plume_m", (0.9, 0.72, 0.45), 0.7, emit=(1.0, 0.75, 0.4), emit_strength=0.2)
    G = [k.grass((0, 17), (40, 14), n=20000, h=(0.6, 1.1), m=stem, seed=1, name="stems", lean=0.2)]   # behind the fighters
    G.append(k.grass((0, 17), (40, 14), n=10000, h=(0.9, 1.4), m=plume, seed=2, name="plumes", lean=0.4))
    G.append(k.grass((0, -1.5), (12, 3.5), n=7000, h=(0.2, 0.5), m=stem, seed=3, name="near_grass", lean=0.3))
    for s_ in (-1, 1):   # tall plume clumps framing the lower corners
        G.append(k.grass((s_ * 3.6, -3.2), (1.2, 0.8), n=900, h=(0.5, 1.0), m=plume, seed=4 + s_, name=f"fg_plumes{s_}", lean=0.4))
    for g in G:
        k.tag(g, "grass")
    # a trampled sparring circle so they read above the grass
    k.tag(k.disc("circle", 2.8, (0, 0, 0.01), k.mat("trampled_m", (0.42, 0.28, 0.12), 0.95)), "ground")
    # the two fighters, profile, facing each other across the sun
    h = k.hero("arjuna", (-1.45, 0, 0), face=90, pose_name="sword_draw")
    bpy.context.view_layer.update()
    A.hold_sword(h, "R", 1.0, k.mat("blade_m", (0.8, 0.75, 0.6), 0.2, metal=1.0))
    rival_m = k.mat("rival_m", (0.09, 0.05, 0.03), 0.6)
    k.tag(k.kit("krk_kaurava_soldier", (1.45, 0, 0), -90, 1.02, m=rival_m), "rival")
    # golden dust kicked up around their feet
    dm = k.glow_falloff("dust_m", (1.0, 0.68, 0.32), 1.1, 1.6)
    D = [k.sphere(f"dust{i}", rnd.uniform(0.5, 1.1), (rnd.uniform(-2.6, 2.6), rnd.uniform(-0.6, 1.2), rnd.uniform(0.2, 0.7)), dm,
                  seg=16, scale=(1.6, 1.0, 0.55)) for i in range(10)]
    d = k.join(D, "dust"); d.visible_shadow = False
    k.tag(d, "dust")
    k.tag(k.motes((0, 0.5, 1.0), (3.5, 1.5, 1.0), n=200, r=(0.01, 0.03), color=(1.0, 0.8, 0.45), strength=8, seed=4, name="dust_motes"), "dust")
    # rim: strong warm backlight, very low umber fill from camera side
    k.light("AREA", (0, 6, 2.0), color=(1.0, 0.65, 0.3), energy=900, size=4, target=(0, 0, 1.3))
    k.light("AREA", (0, -6, 1.0), color=(0.55, 0.38, 0.25), energy=60, size=5, target=(0, 0, 1.2))
    k.camera(tuple(cam), (0, 0, 1.3), lens=35)
    k.post(mist=(25, 300, (1.0, 0.7, 0.38), 0.35), bloom=0.6, kuwahara=5, saturation=1.1, contrast=8, vignette=0.3)
