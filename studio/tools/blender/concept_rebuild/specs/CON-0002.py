"""CON-0002 Ghatotkacha Battlefield Silhouette Reveal (Kurukshetra). Ghatotkacha has no rig yet: a hero rig scaled
x9 and turned into a dark silhouette stands in for him (research: 'Ghatotkacha rig (future)')."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ghatotkacha Battlefield Silhouette Reveal"
CHECKLIST = [
    dict(item="Colossal Ghatotkacha silhouette rising above the battlefield", src="description", tags=["ghatotkacha"], min=0.05, where="upper_half"),
    dict(item="Broken chariot rim in the near foreground", src="description", tags=["broken_rim"], min=0.04),
    dict(item="Infantry ring around the giant", src="description", tags=["infantry"], min=0.01),
    dict(item="Battlefield wrecks", src="assets", tags=["wreck"], min=0.01),
    dict(item="24 mm low camera locked below the horizon, tilted up", src="camera", cam=dict(lens_max=26, z_max=1.0, pitch_min=6)),
    dict(item="Bright mist the giant rises out of", src="description / lighting", tags=["mist"], min=0.02),
    dict(item="Cold moonlight / ember rim on a silhouette against bright mist", src="lighting", visual=True),
    dict(item="2D rising embers and ash splinters", src="vfx", tags=["embers", "ash"], min=0.002),
]
TARGET_CELL = (6, 5)
VISUAL = {6: "partial: bright mist halo behind a dark giant with warm ember rim on the arms; giant still reads grey-bronze, not a crisp black silhouette, and moonlight is weak (concept asks cold moon, reel cell is hazy white day: kept the bright mist)"}


def build(k):
    import bpy
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    # sky: bright pale mist low, cold moon-blue overhead
    k.world_sky(zenith=(0.42, 0.5, 0.66), horizon=(0.95, 0.93, 0.9), ground=(0.5, 0.45, 0.4), strength=1.2,
                sun_dir=Vector((0.0, 1.0, 0.35)).normalized(), sun_color=(0.85, 0.9, 1.0), sun_glow=3.0, glow_size=0.05)
    k.sun(azimuth=180, elevation=25, color=(0.7, 0.8, 1.0), strength=2.0)          # cold moon backlight
    k.light("AREA", (1.5, 52, 10), color=(1.0, 0.45, 0.15), energy=250000, size=20, target=(1.5, 30, 12))   # ember glow behind
    k.light("AREA", (-6, -10, 6), color=(0.55, 0.65, 0.9), energy=1500, size=10, target=(0, 4, 1))  # weak cold fill
    k.ground(c1=(0.1, 0.065, 0.035), c2=(0.24, 0.15, 0.07), scale=0.5)
    # Ghatotkacha stand-in: giant silhouette, arms raised, far behind the wreck line
    sil = k.mat("giant_sil", (0.018, 0.012, 0.008), rough=0.45, spec=0.7, metal=0.3)
    g = k.hero("arjuna", (1.5, 33, -3.5), face=0, pose_name="arms_raised", scale=16.0, silhouette=sil, tag_name="ghatotkacha")
    # bright mist bank at his knees
    for i, (x, y, z, sx) in enumerate([(-30, 36, 1.5, 70), (0, 28, 0.6, 60), (25, 46, 2.5, 70)]):
        mist = k.plane(f"mistbank{i}", sx, 8, (x, y, z), k.glow_falloff(f"mist_m{i}", (0.95, 0.92, 0.88), 1.6, 1.5), rot=(80, 0, 0))
        mist.visible_shadow = False
        k.tag(mist, "mist")
    # wrecks and debris piles: dark bronze heaps
    bronze = k.mat_noise("bronze_dark", (0.12, 0.07, 0.03), (0.35, 0.2, 0.08), scale=3, rough=0.5, metal=0.6)
    w1 = k.kit("krk_chariot_wreck", (-7, 14, 0), face=30, m=bronze)
    w2 = k.instance(w1, (9, 20, 0), face=-50, scale=1.2)
    w3 = k.instance(w1, (-1, 24, 0), face=120, scale=1.0)
    w4 = k.instance(w1, (-14, 26, 0), face=200, scale=1.4)
    w5 = k.instance(w1, (16, 30, 0), face=80, scale=1.3)
    w6 = k.instance(w1, (4, 9, 0), face=10, scale=0.8)
    for w in (w1, w2, w3, w4, w5, w6):
        k.tag(w, "wreck")
    # infantry ring (dark silhouettes) around the giant
    soldier_m = k.silhouette_mat("inf_sil", (0.04, 0.03, 0.025))
    a1.ring_of_soldiers(k, (1.5, 34, 0), 18, 195, 345, 24, kind="krk_kaurava_soldier", m=soldier_m, seed=2, tag_name="infantry")
    # broken chariot rim in the foreground, low left
    wood = k.mat_noise("rim_wood", (0.1, 0.06, 0.03), (0.3, 0.18, 0.08), scale=6, rough=0.7)
    rim = k.wheel((-1.9, -2.6, 0.55), r=1.5, spokes=12, m=wood, face=-25)
    rim.rotation_euler = (math.radians(-8), math.radians(-12), math.radians(-25))
    k.tag(rim, "broken_rim")
    for i, (x, y, rx) in enumerate([(-0.6, -1.8, 70), (-0.2, -2.4, 95)]):
        sp = k.cyl(f"spoke_broken{i}", 0.05, 1.1, (x, y, 0.08), wood, seg=6, rot=(rx, 0, 30 * i))
        k.tag(sp, "broken_rim")
    # embers + ash rising
    e = a1.embers(k, (0, 6, 3), (8, 6, 3.5), n=160, seed=3)
    k.tag(e, "embers")
    ash = a1.ash_splinters(k, (0, 4, 3), (7, 5, 3), n=80, seed=5)
    k.tag(ash, "ash")
    k.camera((0.6, -6.5, 0.45), (1.0, 30, 7.5), lens=24)
    k.post(mist=(20, 90, (0.93, 0.9, 0.86), 0.45), bloom=0.5, bloom_threshold=1.0, vignette=0.25, contrast=8)
